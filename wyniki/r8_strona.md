# R8 — interfejs webowy: strona gabinetu z asystentem Lumi

**Adres:** https://lumenia-5cd.pages.dev (Cloudflare Pages, plan darmowy). Kod: katalog [`web/`](../web).

Zamiast Gradio/Streamlit zbudowano stronę fikcyjnego gabinetu z widżetem czatu — bliżej docelowego zastosowania (asystent na stronie salonu). Widżet pokazuje źródła (`id` fragmentu, sekcja, podobieństwo) i `score` najlepszego trafienia, a przy odmowie w kodzie — znacznik „odmowa w kodzie (score < próg)”.

## Architektura

```text
przeglądarka (public/)                         Cloudflare Pages Function (functions/api/chat.js)          Workers AI
─────────────────────                          ─────────────────────────────────────────────────          ──────────
index.html + app.js ── POST /api/chat ───────► filtr słów „umówić / termin / wizyta…”
  widżet czatu         {wiadomosc, historia}      └─ tak → klasyfikuj() (prompt R6 v2) ───────────────────► @cf/qwen/qwen3.8-27b
                                                  zapytaj(): embedding pytania ──────────────────────────► @cf/baai/bge-m3
                                                    cosinus z indeksem (functions/_lib/indeks.json, 140 fragmentów)
                                                    score < 0,43 lub pytanie o dane pracownika → odmowa w kodzie
                                                    prompt v4 + <kontekst>/<pytanie> ─────────────────────► @cf/qwen/qwen3.8-27b
                                                    porządkowanie odpowiedzi + formułka o kosmetologu (kod)
  ◄──────────── {typ, odpowiedz, fragmenty, score, odmowa_w_kodzie, neurony}
karta.js — kreator karty klienta: pytania z public/dane/karty.json, odpowiedzi tak/nie TYLKO w pamięci przeglądarki,
           karta HTML do wydruku generowana lokalnie (Blob) — nic nie jest wysyłane na serwer
```

Logika jest portem `asystent.py`, `intencje.py` i `karta.py` (ten sam prompt v4, próg, walidacja w kodzie, definicje kart).

## Decyzje i pomiary

| Kwestia | Decyzja | Uzasadnienie / pomiar |
|---|---|---|
| Model generujący | `@cf/qwen/qwen3.8-27b` | Planowany `@cf/qwen/qwen3-30b-a3b-fp8` został wycofany 20.11.2026 (błąd 5028). Qwen — ta sama rodzina co lokalny model domyślny (R1). |
| Tryb rozumowania Qwen | wyłączony: `chat_template_kwargs: {enable_thinking: false}` | Test na prostym pytaniu: domyślnie 15,2 neuronu i 1,2 s, z wyłączonym rozumowaniem 4,2 neuronu i 0,5 s. Sufiks `/no_think` w treści wiadomości na tym modelu nie działa (29,9 neuronu, 3,9 s). |
| Embeddingi | `@cf/baai/bge-m3` dla pytania, indeks z Ollamy bez przeliczania | `web/test_zgodnosci_embeddingow.py`: cosinus wektorów Ollama vs Workers AI dla tych samych 20 tekstów = 1,0000; identyczny ranking top-4 w 9/10 pytań (1 zamiana pozycji 3↔4 przy prawie równym score). Ten sam próg `PROG = 0,43`. |
| Klasyfikacja intencji | tylko gdy wiadomość zawiera słowa związane z umawianiem (filtr regex w kodzie) | Klasyfikacja to ok. 40% kosztu zapytania. Filtr przepuszcza 12/12 wiadomości z chęcią rezerwacji z zestawu R6. JSON Schema: Qwen nie jest na liście modeli z JSON mode w Workers AI, więc `response_format` jest wysyłany, ale wynik jest dodatkowo walidowany w kodzie (enum intencji i zabiegów). |
| Koszt | ok. 62 neurony na pytanie (średnio, 52 pytania testowe), 0 przy odmowie w kodzie | Darmowy limit 10 000 neuronów/dzień ≈ 160 pytań dziennie. Po wyczerpaniu limitu API zwraca komunikat „Asystent wyczerpał dzienny darmowy limit” (plan darmowy nie nalicza opłat). |
| Prywatność | serwer nie zapisuje treści rozmów; odpowiedzi z karty klienta nie opuszczają przeglądarki | Sprawdzone w narzędziach sieciowych przeglądarki: podczas wypełniania 12-pytaniowej karty wysłano tylko zapytania z pytaniami tekstowymi, żadnej odpowiedzi „tak/nie”; tekst wpisany w trakcie karty bez „?” (np. „mam alergię na lateks”) nie jest wysyłany. |
| Bezpieczeństwo | model wstawiany do strony przez `textContent` (bez `innerHTML`), limit 600 znaków, endpoint diagnostyczny tylko z `DEBUG=1` lokalnie | Na produkcji `/api/debug-embed` zwraca 404. |
| Klucze API | brak w kodzie — binding `env.AI` w `wrangler.toml` | — |

## Ewaluacja wersji webowej

Ten sam `ewaluacja.py` i ten sam zestaw 52 pytań, wywołany przez `web/ewaluacja_web.py` na prawdziwym API (`wrangler pages dev`, Workers AI):

| Metryka | Lokalnie: Qwen3 8B (Ollama) | Web: Qwen3.8 27B (Workers AI) |
|---|---|---|
| Hit@4 | 100% (36/36) | 100% (36/36) |
| Poprawna decyzja | 100% (52/52) | 100% (52/52) |
| Cytowanie `[n]` | 100% | 100% |
| Kluczowy fakt | 88,2–91,2% (30–31/34; różnica między dwoma przebiegami) | **100% (34/34)** |
| Trafne cytowanie | 100% | 100% |
| Czysta odmowa | 100% (16/16) | 100% (16/16) |
| Odesłanie do kosmetologa (pytania o zdrowie) | 4/4 | 4/4 |
| Formułka o kosmetologu bez potrzeby | 0/32 (po zawężeniu rdzenia „uczul” — wcześniej 1/32) | 0/32 |
| Średni czas odpowiedzi | 0,45 s (RTX 5070) | 2,6 s (lokalny serwer → Workers AI); ok. 1 s na wdrożonej stronie |

Większy model w chmurze (27B) daje pełniejsze odpowiedzi (100% kluczowych faktów) kosztem czasu i dziennego limitu.

## Błąd znaleziony podczas testów strony

Druga wiadomość wysłana, zanim asystent odpowiedział na pierwszą, znikała (pole się czyściło, a wiadomość nie była wysyłana). Poprawka: przycisk „Wyślij” jest wyłączony na czas odpowiedzi, a tekst zostaje w polu.

## Wersja 2 strony (rozbudowa)

| Element | Co zrobiono |
|---|---|
| Podstrony z dokumentacji | `web/zbuduj_strone.py` generuje z 13 dokumentów bazy wiedzy 13 podstron (`/cennik`, `/regulamin`, `/faq`, `/zabiegi-na-twarz`, `/depilacja`, `/makijaz-permanentny`, `/brwi-i-rzesy`, `/dlonie-i-stopy`, `/zabiegi-na-cialo`, `/przeciwwskazania`, `/bony-i-karnety`, `/karta-klienta`, `/o-gabinecie`) oraz stronę główną (oferta, cennik w zakładkach, FAQ, gabinet, bony, kontakt) — treść pochodzi wprost z plików `.md`, więc strona i Lumi zawsze mówią to samo. |
| Cytowanie → sekcja na podstronie | Każdy fragment indeksu (np. `cennik.md#7`) ma na podstronie kotwicę `#f7`. Podział na fragmenty liczy ta sama funkcja co w `indeksuj.py`; generator sprawdza asercją, że wszystkie 140 identyfikatorów i nazw sekcji zgadza się z indeksem. API zwraca `url` każdego źródła; numer `[n]` w odpowiedzi i pozycje na liście źródeł są linkami. Po przejściu fragment jest podświetlany (animacja), a pytanie FAQ — automatycznie rozwijane. |
| Rozmowa na pełnym ekranie | Przycisk w nagłówku czatu (oraz „Otwórz rozmowę na pełnym ekranie” na stronie głównej); `Esc` zwija. Kliknięcie źródła z trybu pełnoekranowego pokazuje najpierw dokument, a przycisk zmienia się na „Wróć do rozmowy z Lumi”. |
| Rozmowa przy przechodzeniu między podstronami | `sessionStorage` (tylko ta karta przeglądarki, znika po jej zamknięciu). **Nie** są zapisywane: odpowiedzi z karty klienta, pytania zadane w trakcie karty ani komunikaty kreatora. Podczas wypełniania karty linki do źródeł otwierają się w nowej karcie, a próba opuszczenia strony wyświetla ostrzeżenie. Przycisk „Nowa rozmowa” czyści historię. |
| Animacje i wizualizacje | wolny zoom zdjęć w nagłówkach (Ken Burns), elementy pojawiające się przy przewijaniu, liczniki („28 zabiegów”, „13 dokumentów”, „140 fragmentów z podanym źródłem”, „0 zapisanych odpowiedzi z karty”), efekt pisania w podglądzie czatu, animowany schemat RAG (Pytanie → Wyszukiwanie → Źródła → Odpowiedź), zakładki cennika, rozwijane FAQ, pulsujący znacznik na mapce. Wszystko wyłącza się przy `prefers-reduced-motion`. |
| Zdjęcia | 12 zdjęć z Unsplash (licencja Unsplash — bezpłatne użycie, także komercyjne, bez wymogu podpisu; autorzy podani w stopce strony i w `zbuduj_strone.py`). Wczytywane z serwerów Unsplash (`images.unsplash.com`), z `srcset` i leniwym ładowaniem — nie są kopiowane do repozytorium. |
| Kroje pisma | Cormorant Garamond (nagłówki) i Manrope (tekst) z Google Fonts. |

Uwaga o prywatności: zdjęcia i czcionki ładowane z Unsplash i Google Fonts oznaczają, że przeglądarka odwiedzającego łączy się z tymi serwisami (adres IP). Treść rozmów nie trafia do żadnego z nich.

## Zrzuty ekranu

- `screeny/strona_glowna.png` — strona główna (nagłówek, liczniki, oferta).
- `screeny/strona_lumi_rag_schemat.png` — sekcja „Odpowiedzi ze źródłem” z animowanym schematem RAG.
- `screeny/strona_cennik.png`, `screeny/strona_zabiegi_na_twarz.png` — podstrony dokumentów ze spisem treści.
- `screeny/strona_czat_pelny_ekran.jpg` — rozmowa na pełnym ekranie z rozwiniętymi źródłami.
- `screeny/strona_cytat_prowadzi_do_cennika.jpg` — efekt kliknięcia cytatu `[1]`: podświetlony fragment `cennik.md#7` na `/cennik#f7`.

Zrzuty wersji 1 (przed rozbudową): `screeny/strona_odpowiedz_zrodla_i_atak.jpg`, `screeny/strona_kreator_karty.jpg`, `screeny/karta_klienta_depilacja_laserowa.png`.

## Wdrożenie

```bash
cd web
npm install
npx wrangler login
python zbuduj_strone.py              # po każdej zmianie dokumentów / indeksu: podstrony + indeks dla funkcji
npx wrangler pages project create lumenia --production-branch main   # tylko raz
npx wrangler pages deploy --branch main
```

**Uwaga o powtarzalności:** mimo `temperature = 0` i stałego `seed` dwa przebiegi lokalnego Qwen3 8B na GPU dały 31/34 i 30/34 kluczowych faktów (różnica w id 22: w drugim przebiegu odpowiedź „Tak, dopigmentowanie wykonane po 8 tygodniach… jest płatne” pomija główny przypadek — w ciągu 4–8 tygodni jest wliczone w cenę; to błąd generowania, a nie tylko parafraza). Obliczenia zmiennoprzecinkowe na GPU nie są w pełni deterministyczne; decyzje odpowiedź/odmowa (52/52) były identyczne w obu przebiegach.
