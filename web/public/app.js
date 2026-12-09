// Widżet asystentki Lumi: rozmowa z /api/chat, linki do źródeł, pełny ekran,
// zachowanie rozmowy przy przechodzeniu między podstronami (sessionStorage — tylko w tej karcie przeglądarki)
// oraz kreator karty klienta działający wyłącznie lokalnie.
(function () {
  const czat = document.getElementById("czat");
  const lista = document.getElementById("wiadomosci");
  const formularz = document.getElementById("formularz");
  const pole = document.getElementById("pole");
  const przyciskCzatu = document.querySelector(".czat-przycisk");
  const przyciskWyslij = formularz.querySelector("button");

  const ODMOWA = "Nie znalazłem tej informacji w dokumentacji.";
  const TAK = ["tak", "t", "tak.", "jasne", "ok"];
  const NIE = ["nie", "n", "nie."];
  const KLUCZ = "lumi-rozmowa-v1";

  const stan = {
    historia: [],          // ostatnie 2 wymiany — wysyłane do API dla pytań uzupełniających
    ostatniZabieg: null,   // dla „chcę się NA NIĄ umówić”
    log: [],               // wiadomości do odtworzenia po przejściu na inną podstronę (BEZ odpowiedzi z karty)
    otwarty: false,
    pelny: false,
    wywiad: null,          // { zabiegId, pytania, odpowiedzi } — tylko w pamięci tej strony, nigdy nie zapisywane
    zajety: false,
  };

  // --- zapis/odczyt rozmowy ---------------------------------------------------------------
  function zapisz() {
    try {
      sessionStorage.setItem(KLUCZ, JSON.stringify({
        historia: stan.historia, ostatniZabieg: stan.ostatniZabieg, log: stan.log.slice(-40),
        otwarty: stan.otwarty, pelny: stan.pelny,
      }));
    } catch { /* tryb prywatny / brak miejsca — rozmowa po prostu nie przetrwa przejścia */ }
  }
  function wczytaj() {
    try { return JSON.parse(sessionStorage.getItem(KLUCZ) || "null"); } catch { return null; }
  }

  // --- elementy interfejsu -------------------------------------------------------------------
  function el(tag, klasa, tekst) {
    const e = document.createElement(tag);
    if (klasa) e.className = klasa;
    if (tekst != null) e.textContent = tekst;
    return e;
  }
  const przewin = () => { lista.scrollTop = lista.scrollHeight; };
  function dodaj(elem) { lista.appendChild(elem); przewin(); return elem; }

  // Podczas wypełniania karty linki do źródeł otwieramy w nowej karcie, żeby nie stracić odpowiedzi.
  function ustawLink(a, url) {
    a.href = url;
    if (stan.wywiad) { a.target = "_blank"; a.rel = "noopener"; }
    a.addEventListener("click", () => {
      if (a.target === "_blank") return;
      stan.otwarty = !stan.pelny ? stan.otwarty : false; // z pełnego ekranu pokazujemy najpierw dokument
      stan.pelny = false;
      zapisz();
      // ta sama podstrona — tylko zmiana kotwicy: zwiń pełny ekran, żeby fragment był widoczny
      if (new URL(a.href, location.href).pathname === location.pathname) ustawPelny(false);
    });
  }

  function rysujJa(tekst) { dodaj(el("div", "dymek dymek-ja", tekst)); }

  // Odpowiedź modelu wstawiana jako TEKST (textContent); cytowania [n] jako linki do źródeł — bez innerHTML.
  function rysujLumi(tekst, klasa = "", wynik = null) {
    const d = el("div", `dymek dymek-lumi ${klasa}`.trim());
    for (const czesc of String(tekst).split(/(\[\d+\])/)) {
      const m = czesc.match(/^\[(\d+)\]$/);
      if (m) {
        const f = wynik?.fragmenty?.[Number(m[1]) - 1];
        const c = el(f?.url ? "a" : "span", "cyt", m[1]);
        if (f?.url) { ustawLink(c, f.url); c.title = `Źródło: ${f.id} — ${f.sekcja}`; }
        d.appendChild(c);
      } else if (czesc) d.appendChild(document.createTextNode(czesc));
    }
    if (wynik) dodajZrodla(d, wynik);
    return dodaj(d);
  }

  function dodajZrodla(dymek, wynik) {
    const det = el("details", "zrodla");
    const sum = el("summary", null, `Źródła · score ${Number(wynik.score).toFixed(3)}`);
    if (wynik.odmowa_w_kodzie) sum.appendChild(el("span", "znacznik", "odmowa w kodzie"));
    det.appendChild(sum);
    const ol = el("ol");
    for (const f of wynik.fragmenty || []) {
      const li = el("li");
      const a = el(f.url ? "a" : "span", null, f.sekcja);
      if (f.url) ustawLink(a, f.url);
      li.append(a, el("span", "wynik", ` · ${f.id} · ${Number(f.score).toFixed(3)}`));
      ol.appendChild(li);
    }
    det.appendChild(ol);
    dymek.appendChild(det);
  }

  function rysujPodpowiedzi() {
    const pp = el("div", "podpowiedzi");
    for (const t of ["Ile kosztuje laminacja brwi?", "Czy w ciąży mogę zrobić depilację laserową?",
      "Do kiedy mogę bezpłatnie odwołać wizytę?", "Chcę umówić się na manicure hybrydowy"]) {
      const b = el("button", null, t);
      b.type = "button";
      b.addEventListener("click", () => { pp.remove(); stan.log = stan.log.filter((x) => x.rodzaj !== "podpowiedzi"); wyslij(t); });
      pp.appendChild(b);
    }
    dodaj(pp);
  }

  function rysuj(wpis) {
    if (wpis.rodzaj === "ja") rysujJa(wpis.tekst);
    else if (wpis.rodzaj === "lumi") rysujLumi(wpis.tekst, wpis.klasa, wpis.wynik);
    else if (wpis.rodzaj === "podpowiedzi") rysujPodpowiedzi();
  }

  // dopisz do rozmowy: narysuj i (jeśli nie jest prywatne) zapamiętaj do odtworzenia na innej podstronie
  function wpis(w, prywatny = false) {
    const elem = rysuj(w);
    if (!prywatny) { stan.log.push(w); zapisz(); }
    return elem;
  }
  const ja = (tekst, prywatny) => wpis({ rodzaj: "ja", tekst }, prywatny);
  const lumi = (tekst, klasa = "", wynik = null, prywatny = false) => {
    if (prywatny) return rysujLumi(tekst, klasa, wynik);
    stan.log.push({ rodzaj: "lumi", tekst, klasa, wynik });
    zapisz();
    return rysujLumi(tekst, klasa, wynik);
  };

  function przywitaj() {
    lumi("Cześć, jestem Lumi — asystentka gabinetu Lumenia. Odpowiadam na pytania o zabiegi, ceny, przeciwwskazania i zasady rezerwacji na podstawie dokumentacji gabinetu. Kliknij numer źródła, aby przejść do fragmentu, z którego pochodzi odpowiedź. Jeśli chcesz się umówić, pomogę Ci wypełnić kartę klienta.");
    wpis({ rodzaj: "podpowiedzi" });
  }

  // --- otwieranie, zamykanie, pełny ekran --------------------------------------------------------
  function ustawPelny(pelny) {
    stan.pelny = pelny;
    czat.classList.toggle("pelny", pelny);
    document.body.classList.toggle("czat-pelny", pelny);
    const b = czat.querySelector("[data-pelny-ekran]");
    b.setAttribute("aria-label", pelny ? "Zwiń" : "Pełny ekran");
    b.title = pelny ? "Zwiń" : "Pełny ekran";
    zapisz();
  }
  function otworz(pelny) {
    czat.hidden = false;
    przyciskCzatu.hidden = true;
    stan.otwarty = true;
    if (pelny !== undefined) ustawPelny(pelny);
    if (!lista.childElementCount) przywitaj();
    zapisz();
    pole.focus({ preventScroll: true });
    przewin();
  }
  function zamknij() {
    czat.hidden = true;
    przyciskCzatu.hidden = false;
    stan.otwarty = false;
    ustawPelny(false);
  }
  function nowaRozmowa() {
    if (stan.wywiad) przerwijWywiad();
    stan.historia = []; stan.log = []; stan.ostatniZabieg = null;
    lista.textContent = "";
    przywitaj();
  }

  // --- komunikacja z API ---------------------------------------------------------------------
  async function api(wiadomosc, tryb) {
    const odp = await fetch("/api/chat", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ wiadomosc, historia: stan.historia, tryb }),
    });
    const dane = await odp.json().catch(() => ({}));
    if (!odp.ok || dane.blad) throw new Error(dane.blad || "Asystentka jest chwilowo niedostępna.");
    return dane;
  }

  async function wyslij(tekst, tryb) {
    tekst = tekst.trim();
    if (!tekst || stan.zajety) return;
    if (stan.wywiad && !tryb) return obsluzWywiad(tekst);
    ja(tekst, !!stan.wywiad);

    stan.zajety = true;
    przyciskWyslij.disabled = true;
    czat.classList.add("mysli");
    const pisze = dodaj(el("div", "pisze"));
    pisze.append(el("i"), el("i"), el("i"));
    pisze.setAttribute("aria-label", "Lumi pisze");
    try {
      const wynik = await api(tekst, tryb);
      pisze.remove();
      if (wynik.intencja?.zabieg && wynik.intencja.zabieg !== "brak") stan.ostatniZabieg = wynik.intencja.zabieg;
      if (wynik.typ === "rezerwacja") {
        await zaproponujKarte(wynik.intencja.zabieg !== "brak" ? wynik.intencja.zabieg : stan.ostatniZabieg);
      } else {
        const okrojony = { score: wynik.score, odmowa_w_kodzie: wynik.odmowa_w_kodzie, fragmenty: wynik.fragmenty };
        lumi(wynik.odpowiedz, wynik.odpowiedz === ODMOWA ? "dymek-odmowa" : "", okrojony, !!stan.wywiad);
        stan.historia = [...stan.historia, { pytanie: tekst, odpowiedz: wynik.odpowiedz }].slice(-2);
        zapisz();
      }
    } catch (e) {
      pisze.remove();
      lumi(e.message, "dymek-blad", null, true);
    } finally {
      stan.zajety = false;
      przyciskWyslij.disabled = false;
      czat.classList.remove("mysli");
      if (stan.wywiad) zadajPytanie();
    }
  }

  // --- kreator karty klienta (lokalnie, bez serwera i bez zapisu) ----------------------------------
  function przyciski(akcje) {
    const box = el("div", "akcje");
    for (const [etykieta, fn, glowna] of akcje) {
      const b = el("button", glowna ? "glowna" : "", etykieta);
      b.type = "button";
      b.addEventListener("click", () => { box.querySelectorAll("button, select").forEach((x) => (x.disabled = true)); fn(); });
      box.appendChild(b);
    }
    return box;
  }

  async function zaproponujKarte(zabiegId) {
    await Karta.wczytaj();
    if (zabiegId) {
      const z = Karta.zabieg(zabiegId);
      const n = Karta.pytaniaDla(zabiegId).length;
      const d = lumi(`Chętnie pomogę przygotować się do wizyty. Mogę przeprowadzić Cię przez wstępną kartę klienta dla zabiegu „${z.nazwa}” (${n} pytań tak/nie, ok. 2 minuty). Kartę wydrukujesz i podpiszesz w gabinecie razem z kosmetologiem. Odpowiedzi zostają tylko w Twojej przeglądarce.`, "", null, true);
      d.appendChild(przyciski([
        ["Tak, wypełnijmy kartę", () => rozpocznijWywiad(zabiegId), true],
        ["Inny zabieg", () => zaproponujKarte(null)],
        ["Nie teraz", () => lumi("W porządku. O co jeszcze chcesz zapytać?")],
      ]));
    } else {
      const d = lumi("Na jaki zabieg chcesz się umówić? Wybierz z listy:", "", null, true);
      const box = el("div", "akcje");
      const sel = el("select");
      sel.setAttribute("aria-label", "Wybierz zabieg");
      for (const z of Karta.zabiegi()) { const o = el("option", null, z.nazwa); o.value = z.id; sel.appendChild(o); }
      const b = el("button", "glowna", "Dalej");
      b.type = "button";
      b.addEventListener("click", () => { sel.disabled = b.disabled = true; zaproponujKarte(sel.value); });
      box.append(sel, b);
      d.appendChild(box);
    }
    przewin();
  }

  function rozpocznijWywiad(zabiegId) {
    stan.wywiad = { zabiegId, pytania: Karta.pytaniaDla(zabiegId), odpowiedzi: {} };
    lumi("Odpowiadaj „tak” lub „nie”. W razie wątpliwości wybierz „tak” — kosmetolog omówi to z Tobą. W trakcie możesz zadać pytanie o zabieg (zakończ je znakiem „?”).", "", null, true);
    zadajPytanie();
  }

  function zadajPytanie() {
    const w = stan.wywiad;
    lista.querySelectorAll(".wywiad").forEach((x) => x.remove());
    const nr = Object.keys(w.odpowiedzi).length;
    const p = w.pytania[nr];
    const box = el("div", "wywiad");
    const postep = el("div", "postep");
    const pasek = el("i");
    pasek.style.width = `${(100 * nr) / w.pytania.length}%`;
    postep.appendChild(pasek);
    box.append(postep, el("div", "licznik", `Karta klienta · pytanie ${nr + 1} z ${w.pytania.length}`), el("p", null, p.pytanie));
    const tn = el("div", "tak-nie");
    for (const odp of ["tak", "nie"]) {
      const b = el("button", null, odp === "tak" ? "Tak" : "Nie");
      b.type = "button";
      b.addEventListener("click", () => odpowiedz(odp));
      tn.appendChild(b);
    }
    const przerwij = el("button", "przerwij", "Przerwij wypełnianie karty");
    przerwij.type = "button";
    przerwij.addEventListener("click", przerwijWywiad);
    box.append(tn, przerwij);
    dodaj(box);
  }

  function odpowiedz(odp) {
    const w = stan.wywiad;
    const p = w.pytania[Object.keys(w.odpowiedzi).length];
    w.odpowiedzi[p.id] = odp;
    lista.querySelectorAll(".wywiad").forEach((x) => x.remove());
    ja(`${odp === "tak" ? "Tak" : "Nie"} — ${p.pytanie}`, true);
    if (Object.keys(w.odpowiedzi).length === w.pytania.length) zakonczWywiad();
    else zadajPytanie();
  }

  function obsluzWywiad(tekst) {
    const t = tekst.toLowerCase().trim();
    if (TAK.includes(t)) return odpowiedz("tak");
    if (NIE.includes(t)) return odpowiedz("nie");
    if (t === "przerwij") return przerwijWywiad();
    if (t.endsWith("?")) return wyslij(tekst, "pytanie");
    // Inny tekst NIE jest wysyłany na serwer — może zawierać informacje o zdrowiu.
    ja(tekst, true);
    lumi("Na pytania z karty odpowiedz przyciskiem „Tak” lub „Nie”. Jeśli chcesz o coś zapytać, zakończ wiadomość znakiem zapytania.", "", null, true);
    zadajPytanie();
  }

  function przerwijWywiad() {
    stan.wywiad = null;
    lista.querySelectorAll(".wywiad").forEach((x) => x.remove());
    lumi("Przerwałam wypełnianie karty — nic nie zostało zapisane. W czym jeszcze mogę pomóc?");
  }

  function zakonczWywiad() {
    const w = stan.wywiad;
    stan.wywiad = null;
    const uwagi = w.pytania.filter((p) => Karta.doOmowienia(p, w.odpowiedzi[p.id])).length;
    const url = URL.createObjectURL(new Blob([Karta.generujHtml(w.zabiegId, w.odpowiedzi)], { type: "text/html" }));
    let tekst = "Dziękuję! Karta klienta jest gotowa do wydruku.";
    if (uwagi) tekst += ` ${uwagi} odpowiedzi oznaczyłam jako „do omówienia z kosmetologiem” — to nie oznacza odmowy zabiegu; o kwalifikacji zdecyduje kosmetolog podczas wizyty.`;
    tekst += " Wypełnienie karty nie jest rezerwacją: termin umówisz telefonicznie (+48 000 000 000), przez formularz online lub w recepcji. Wydrukowaną kartę przynieś na wizytę.";
    const d = lumi(tekst, "", null, true);
    d.appendChild(przyciski([["Otwórz kartę do druku", () => window.open(url, "_blank"), true]]));
    lumi("Karta klienta została przygotowana (odpowiedzi nie są zapisywane). W czym jeszcze mogę pomóc?");
  }

  // --- start i zdarzenia ---------------------------------------------------------------------
  const zapisane = wczytaj();
  if (zapisane) {
    Object.assign(stan, { historia: zapisane.historia || [], ostatniZabieg: zapisane.ostatniZabieg, log: zapisane.log || [] });
    stan.log.forEach(rysuj);
    if (stan.log.length) przyciskCzatu.querySelector(".czat-przycisk-tekst").textContent = "Wróć do rozmowy z Lumi";
    if (zapisane.otwarty) otworz(!!zapisane.pelny);
  }

  document.querySelectorAll("[data-otworz-czat]").forEach((b) =>
    b.addEventListener("click", () => otworz(b.hasAttribute("data-pelny") ? true : undefined)));
  czat.querySelector("[data-zamknij-czat]").addEventListener("click", zamknij);
  czat.querySelector("[data-pelny-ekran]").addEventListener("click", () => ustawPelny(!stan.pelny));
  czat.querySelector("[data-nowa-rozmowa]").addEventListener("click", nowaRozmowa);
  document.querySelectorAll("[data-start-karta]").forEach((b) =>
    b.addEventListener("click", () => { otworz(); if (!stan.wywiad) zaproponujKarte(null); }));
  document.addEventListener("keydown", (e) => {
    if (e.key !== "Escape" || czat.hidden) return;
    stan.pelny ? ustawPelny(false) : zamknij();
  });
  formularz.addEventListener("submit", (e) => {
    e.preventDefault();
    if (stan.zajety) return; // Lumi jeszcze odpowiada — tekst zostaje w polu
    const t = pole.value;
    pole.value = "";
    wyslij(t);
  });
  // Ostrzeżenie przed utratą niedokończonej karty przy opuszczaniu strony.
  addEventListener("beforeunload", (e) => { if (stan.wywiad) { e.preventDefault(); e.returnValue = ""; } });
})();
