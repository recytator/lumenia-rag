// POST /api/chat — punkt wejścia asystenta na stronie.
// Body: { wiadomosc: string, historia?: [{pytanie, odpowiedz}], tryb?: "pytanie" }
//   tryb "pytanie" (używany w trakcie wypełniania karty klienta) pomija klasyfikację intencji.
// Odpowiedź:
//   { typ: "rezerwacja", intencja }                                  — przeglądarka otwiera kreator karty
//   { typ: "odpowiedz", odpowiedz, fragmenty, score, odmowa_w_kodzie, intencja }
// Serwer NIE zapisuje treści rozmów (brak logu treści), a odpowiedzi z karty klienta w ogóle tu nie trafiają.
import { klasyfikuj, zapytaj, ODMOWA } from "../_lib/rag.js";

const MAKS_DLUGOSC = 600;
const MOZLIWA_REZERWACJA = /(umówi|umawi|umów|zapis|rezerw|termin|wizyt|wpisz|kart\w* klienta|przyjść na|chc\w* (się )?na |chciał\w* (się )?na )/i;

function json(dane, status = 200) {
  return new Response(JSON.stringify(dane), {
    status,
    headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" },
  });
}

export async function onRequestPost({ request, env }) {
  let body;
  try {
    body = await request.json();
  } catch {
    return json({ blad: "Nieprawidłowe zapytanie." }, 400);
  }
  const wiadomosc = String(body?.wiadomosc || "").trim();
  if (!wiadomosc) return json({ blad: "Pusta wiadomość." }, 400);
  if (wiadomosc.length > MAKS_DLUGOSC) {
    return json({ blad: `Wiadomość jest za długa (maks. ${MAKS_DLUGOSC} znaków).` }, 400);
  }
  const historia = Array.isArray(body.historia)
    ? body.historia.slice(-2).map((h) => ({ pytanie: String(h?.pytanie || ""), odpowiedz: String(h?.odpowiedz || "") }))
    : [];

  try {
    const start = Date.now();
    const licznik = { neurony: 0 };
    let intencja = null;
    // Klasyfikacja intencji (ok. 40% kosztu w neuronach) tylko wtedy, gdy wiadomość może dotyczyć umawiania wizyty.
    // Pozostałe wiadomości od razu trafiają do RAG — odmowę dla tematów spoza zakresu zapewnia próg i prompt.
    if (body.tryb !== "pytanie" && MOZLIWA_REZERWACJA.test(wiadomosc)) {
      intencja = await klasyfikuj(env, wiadomosc, licznik);
      if (intencja.intencja === "chec_rezerwacji") {
        return json({ typ: "rezerwacja", intencja, neurony: Math.round(licznik.neurony * 10) / 10, czas_ms: Date.now() - start });
      }
    }
    const wynik = await zapytaj(env, wiadomosc, historia, licznik);
    return json({ typ: "odpowiedz", ...wynik, intencja, model: env.MODEL_GEN,
      neurony: Math.round(licznik.neurony * 10) / 10, czas_ms: Date.now() - start });
  } catch (e) {
    const tekst = String(e?.message || e);
    // 3036 / 429 — wyczerpany darmowy dzienny limit Workers AI (10 000 neuronów).
    if (/3036|429|daily free allocation/i.test(tekst)) {
      return json({ blad: "Asystent wyczerpał dzienny darmowy limit zapytań. Spróbuj jutro." }, 429);
    }
    console.error("Błąd asystenta:", tekst.slice(0, 300));
    return json({ blad: "Asystent jest chwilowo niedostępny.", odpowiedz: ODMOWA }, 500);
  }
}

export function onRequestGet() {
  return json({ status: "ok", opis: "Wyślij POST z polem 'wiadomosc'." });
}
