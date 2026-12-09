// Animacje i drobne interakcje strony (bez zależności zewnętrznych).
(function () {
  const brakRuchu = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const mysz = matchMedia("(hover: hover) and (pointer: fine)").matches;
  const html = document.documentElement;

  // Kurtyna z logo przy pierwszym wejściu — zdejmujemy klasę po animacji (CSS i tak ją ukrywa).
  if (html.classList.contains("intro")) setTimeout(() => html.classList.remove("intro"), 2800);

  // Nagłówki .dziel: każde słowo w osobnej „masce”, wjeżdża od dołu (z zachowaniem <em> itp.).
  if (!brakRuchu) {
    document.querySelectorAll(".dziel").forEach((naglowek) => {
      let w = 0;
      const podziel = (wezel) => {
        for (const dziecko of [...wezel.childNodes]) {
          if (dziecko.nodeType === 3) {
            const frag = document.createDocumentFragment();
            for (const czesc of dziecko.textContent.split(/(\s+)/)) {
              if (!czesc) continue;
              if (/^\s+$/.test(czesc)) { frag.appendChild(document.createTextNode(" ")); continue; }
              const slowo = document.createElement("span");
              slowo.className = "slowo";
              const wnetrze = document.createElement("span");
              wnetrze.textContent = czesc;
              wnetrze.style.setProperty("--w", w++);
              slowo.appendChild(wnetrze);
              frag.appendChild(slowo);
            }
            dziecko.replaceWith(frag);
          } else if (dziecko.nodeType === 1) podziel(dziecko);
        }
      };
      podziel(naglowek);
    });
  }

  // Fragmenty treści na podstronach pojawiają się po kolei (akapity, punkty list); boki sekcji też obserwujemy.
  document.querySelectorAll(".dok-sekcja-tresc > .fragment").forEach((f) => {
    f.classList.add("ujawnij");
    f.querySelectorAll("li").forEach((li, i) => li.style.setProperty("--i", Math.min(i, 10)));
  });
  document.querySelectorAll(".dok-faq .faq-pytanie").forEach((f, i) => { f.classList.add("ujawnij"); f.style.setProperty("--opoznienie", `${(i % 4) * 70}ms`); });

  // Elementy pojawiające się przy przewijaniu (sekcje, zdjęcia z odsłoną, dzielone nagłówki).
  const elementy = document.querySelectorAll(".ujawnij, .odslona, .dziel, .dok-sekcja-bok");
  if (brakRuchu || !("IntersectionObserver" in window)) {
    elementy.forEach((e) => e.classList.add("widoczne"));
  } else {
    const obserwator = new IntersectionObserver((wpisy) => {
      for (const w of wpisy) if (w.isIntersecting) { w.target.classList.add("widoczne"); obserwator.unobserve(w.target); }
    }, { threshold: 0.08, rootMargin: "0px 0px -60px 0px" });
    elementy.forEach((e) => obserwator.observe(e));
  }

  // Liczniki w pasku „Lumi w liczbach”.
  const liczniki = document.querySelectorAll("[data-licznik]");
  const animujLicznik = (el) => {
    const cel = Number(el.dataset.licznik);
    if (brakRuchu || cel === 0) { el.textContent = cel + (el.dataset.sufiks || ""); return; }
    const start = performance.now();
    const krok = (t) => {
      const p = Math.min(1, (t - start) / 1600);
      el.textContent = Math.round(cel * (1 - Math.pow(1 - p, 4))) + (el.dataset.sufiks || "");
      if (p < 1) requestAnimationFrame(krok);
    };
    requestAnimationFrame(krok);
  };
  if ("IntersectionObserver" in window) {
    const o = new IntersectionObserver((w) => w.forEach((x) => x.isIntersecting && (animujLicznik(x.target), o.unobserve(x.target))), { threshold: 0.6 });
    liczniki.forEach((l) => o.observe(l));
  } else liczniki.forEach(animujLicznik);

  // Efekt „pisania” w podglądzie czatu w nagłówku (startuje po kurtynie, jeśli była).
  document.querySelectorAll(".pisanie").forEach((el) => {
    const tekst = el.dataset.tekst || "";
    if (brakRuchu) { el.textContent = tekst; el.classList.add("gotowe"); return; }
    let i = 0;
    setTimeout(function pisz() {
      el.textContent = tekst.slice(0, ++i);
      if (i < tekst.length) setTimeout(pisz, 22 + Math.random() * 30);
      else el.classList.add("gotowe");
    }, html.classList.contains("intro") ? 3200 : 1700);
  });

  // Przewijanie: paralaksa, pasek postępu, chowanie nagłówka, galeria przesuwana w poziomie.
  const naglowek = document.getElementById("naglowek");
  const postep = document.querySelector(".postep-strony");
  const paralaksy = [...document.querySelectorAll("[data-paralaksa]")];
  const galerie = [...document.querySelectorAll("[data-tor]")];
  const sekcjeDok = [...document.querySelectorAll(".dok-sekcja, .faq-uklad")].map((s) => [s, s.querySelector(".dok-nr-duzy")]);
  const pasy = [...document.querySelectorAll(".dok-pas")].map((p) => [p, p.querySelector("[data-przesuw]")]);
  const przypiete = [...document.querySelectorAll("[data-przypnij]")];
  const szeroki = matchMedia("(min-width: 861px)");
  let ostatnieY = scrollY, zaplanowane = false, pigTop = -1;
  const ogranicz = (v) => Math.min(1, Math.max(0, v));

  // Galeria na stronie głównej: na szerokim ekranie przypięta, przewijanie w dół przesuwa ją w bok.
  function ustawPrzypiecie() {
    for (const s of przypiete) {
      const tor = s.querySelector("[data-tor]");
      const wlacz = szeroki.matches && !brakRuchu;
      s.classList.toggle("przypieta", wlacz);
      s.style.height = wlacz ? `${innerHeight + Math.max(0, tor.scrollWidth - innerWidth)}px` : "";
      if (!wlacz) tor.style.transform = "";
    }
  }
  ustawPrzypiecie();

  function klatka() {
    zaplanowane = false;
    const y = scrollY, wys = innerHeight;
    const menuOtwarte = document.getElementById("menu")?.classList.contains("otwarte");
    if (naglowek) {
      naglowek.classList.toggle("przewiniety", y > 20);
      naglowek.classList.toggle("schowany", y > 400 && y > ostatnieY + 2 && !menuOtwarte);
      if (y < ostatnieY - 2) naglowek.classList.remove("schowany");
    }
    ostatnieY = y;
    // Pigułki sekcji przyklejają się pod nagłówkiem, a gdy nagłówek się chowa — do samej góry.
    const top = naglowek && !naglowek.classList.contains("schowany") ? naglowek.offsetHeight : 0;
    if (top !== pigTop) { pigTop = top; html.style.setProperty("--pig-top", `${top}px`); }
    if (postep) postep.style.setProperty("--p", Math.min(1, y / Math.max(1, document.documentElement.scrollHeight - wys)).toFixed(4));
    if (brakRuchu) return;
    for (const el of paralaksy) {
      const r = el.parentElement.getBoundingClientRect();
      if (r.bottom < -100 || r.top > wys + 100) continue;
      const przes = (r.top + r.height / 2 - wys / 2) * -Number(el.dataset.paralaksa);
      el.style.transform = `translate3d(0, ${przes.toFixed(1)}px, 0)`;
    }
    // Duży numer sekcji wypełnia się kolorem w miarę czytania sekcji.
    for (const [s, nr] of sekcjeDok) {
      if (!nr) continue;
      const r = s.getBoundingClientRect();
      if (r.bottom < 0 || r.top > wys) continue;
      nr.style.setProperty("--wyp", ogranicz((wys * 0.8 - r.top) / Math.max(1, r.height * 0.75)).toFixed(3));
    }
    // Pasy zdjęć: okno otwiera się przy wejściu, hasło płynie w poziomie.
    for (const [p, tekst] of pasy) {
      const r = p.getBoundingClientRect();
      if (r.bottom < -50 || r.top > wys + 50) continue;
      p.style.setProperty("--o", ogranicz((r.top - wys * 0.05) / (wys * 0.75)).toFixed(3));
      if (tekst) tekst.style.transform = `translate3d(${((r.top + r.height / 2 - wys / 2) * Number(tekst.dataset.przesuw)).toFixed(1)}px, 0, 0)`;
    }
    for (const s of przypiete) {
      if (!s.classList.contains("przypieta")) continue;
      const r = s.getBoundingClientRect();
      const tor = s.querySelector("[data-tor]");
      const g = ogranicz(-r.top / Math.max(1, r.height - wys));
      tor.style.transform = `translate3d(${(-Math.max(0, tor.scrollWidth - innerWidth) * g).toFixed(1)}px, 0, 0)`;
      s.style.setProperty("--g", g.toFixed(4));
      const nr = s.querySelector("[data-galeria-nr]");
      if (nr) nr.textContent = String(1 + Math.round(g * (tor.children.length - 1))).padStart(2, "0");
    }
    for (const tor of galerie) {
      if (tor.closest(".przypieta")) continue;
      const r = tor.parentElement.getBoundingClientRect();
      if (r.bottom < 0 || r.top > wys) continue;
      const p = Math.min(1, Math.max(0, (wys - r.top) / (wys + r.height)));
      const zakres = Math.max(0, tor.scrollWidth - innerWidth);
      tor.style.transform = `translate3d(${(-zakres * p).toFixed(1)}px, 0, 0)`;
    }
  }
  const planuj = () => { if (!zaplanowane) { zaplanowane = true; requestAnimationFrame(klatka); } };
  addEventListener("scroll", planuj, { passive: true });
  addEventListener("resize", () => { ustawPrzypiecie(); planuj(); });
  addEventListener("load", () => { ustawPrzypiecie(); planuj(); });
  klatka();

  // Kursor „Zobacz” nad kartami ofert i „Zobacz także” — płynnie podąża za myszą.
  const kursor = document.querySelector(".kursor");
  if (kursor && mysz && !brakRuchu) {
    let cx = innerWidth / 2, cy = innerHeight / 2, kx = cx, ky = cy, biegnie = false;
    const ruch = () => {
      kx += (cx - kx) * 0.2; ky += (cy - ky) * 0.2;
      kursor.style.transform = `translate3d(${kx}px, ${ky}px, 0)`;
      biegnie = Math.abs(cx - kx) + Math.abs(cy - ky) > 0.5;
      if (biegnie) requestAnimationFrame(ruch);
    };
    addEventListener("pointermove", (e) => {
      cx = e.clientX; cy = e.clientY;
      if (!biegnie) { biegnie = true; requestAnimationFrame(ruch); }
    }, { passive: true });
    // Pierścień towarzyszący kursorowi: rośnie nad linkami, chowa się nad kartami z „Zobacz”.
    const pierscien = document.createElement("div");
    pierscien.className = "pierscien ukryty";
    document.body.appendChild(pierscien);
    let px = cx, py = cy, pBiegnie = false;
    const ruchP = () => {
      px += (cx - px) * 0.32; py += (cy - py) * 0.32;
      pierscien.style.transform = `translate3d(${px}px, ${py}px, 0)`;
      pBiegnie = Math.abs(cx - px) + Math.abs(cy - py) > 0.5;
      if (pBiegnie) requestAnimationFrame(ruchP);
    };
    addEventListener("pointermove", (e) => {
      if (!pBiegnie) { pBiegnie = true; requestAnimationFrame(ruchP); }
      const cel = e.target.closest?.("a, button, summary, [role=tab], label");
      pierscien.classList.toggle("nad-linkiem", !!cel);
      pierscien.classList.toggle("ukryty", !!e.target.closest?.("[data-kursor], .czat, input, textarea"));
    }, { passive: true });
    document.addEventListener("pointerleave", () => pierscien.classList.add("ukryty"));
    document.querySelectorAll("[data-kursor]").forEach((k) => {
      k.addEventListener("pointerenter", () => kursor.classList.add("aktywny"));
      k.addEventListener("pointerleave", () => kursor.classList.remove("aktywny"));
    });
  }

  if (mysz && !brakRuchu) {
    // Karty przechylają się w 3D za kursorem, z odbłyskiem światła.
    document.querySelectorAll("[data-tilt]").forEach((k) => {
      k.addEventListener("pointermove", (e) => {
        const r = k.getBoundingClientRect();
        const x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
        k.style.setProperty("--rx", `${((0.5 - y) * 7).toFixed(2)}deg`);
        k.style.setProperty("--ry", `${((x - 0.5) * 9).toFixed(2)}deg`);
        k.style.setProperty("--mx", `${(x * 100).toFixed(1)}%`);
        k.style.setProperty("--my", `${(y * 100).toFixed(1)}%`);
      });
      k.addEventListener("pointerleave", () => { k.style.removeProperty("--rx"); k.style.removeProperty("--ry"); });
    });
    // Nagłówek strony głównej: warstwy przesuwają się delikatnie za myszą (głębia).
    const hero = document.querySelector(".hero");
    if (hero) hero.addEventListener("pointermove", (e) => {
      const r = hero.getBoundingClientRect();
      hero.style.setProperty("--mx", (((e.clientX - r.left) / r.width - 0.5) * 2).toFixed(3));
      hero.style.setProperty("--my", (((e.clientY - r.top) / r.height - 0.5) * 2).toFixed(3));
    });
    // Lumi „patrzy” w stronę kursora.
    const sledzace = [...document.querySelectorAll(".lumi-duza, [data-sledzi]")];
    if (sledzace.length) addEventListener("pointermove", (e) => {
      for (const el of sledzace) {
        const r = el.getBoundingClientRect();
        if (r.bottom < 0 || r.top > innerHeight) continue;
        const dx = (e.clientX - r.left - r.width / 2) / innerWidth, dy = (e.clientY - r.top - r.height / 2) / innerHeight;
        el.style.setProperty("--lx", Math.max(-1, Math.min(1, dx * 2.2)).toFixed(3));
        el.style.setProperty("--ly", Math.max(-1, Math.min(1, dy * 2.2)).toFixed(3));
      }
    }, { passive: true });
  }

  // „Magnetyczne” przyciski — delikatnie przyciągane do kursora.
  if (mysz && !brakRuchu) {
    document.querySelectorAll(".przycisk:not(.czat-formularz .przycisk), .czat-przycisk").forEach((b) => {
      b.addEventListener("pointermove", (e) => {
        const r = b.getBoundingClientRect();
        const dx = (e.clientX - r.left - r.width / 2) * 0.18, dy = (e.clientY - r.top - r.height / 2) * 0.28;
        b.style.transform = `translate(${dx.toFixed(1)}px, ${dy.toFixed(1)}px)`;
      });
      b.addEventListener("pointerleave", () => { b.style.transform = ""; });
    });
  }

  // Menu na telefonie.
  const menu = document.getElementById("menu");
  document.querySelectorAll("[data-menu]").forEach((b) => b.addEventListener("click", () => {
    const otwarte = menu.classList.toggle("otwarte");
    b.setAttribute("aria-expanded", otwarte);
  }));

  // Zakładki cennika na stronie głównej.
  document.querySelectorAll(".zakladki").forEach((z) => {
    z.addEventListener("click", (e) => {
      const b = e.target.closest("[data-zakladka]");
      if (!b) return;
      z.querySelectorAll("button").forEach((x) => x.setAttribute("aria-selected", x === b));
      z.parentElement.querySelectorAll("[data-panel]").forEach((p) => (p.hidden = p.dataset.panel !== b.dataset.zakladka));
    });
  });

  // Przejście do fragmentu (np. z cytowania Lumi): otwórz pytanie FAQ i podświetl fragment.
  function pokazFragment() {
    const id = decodeURIComponent(location.hash.slice(1));
    if (!id) return;
    const el = document.getElementById(id);
    if (!el) return;
    if (el.tagName === "DETAILS") el.open = true;
    el.closest(".ujawnij")?.classList.add("widoczne");
    if (el.classList.contains("fragment")) {
      el.classList.remove("podswietlony");
      void el.offsetWidth;
      el.classList.add("podswietlony");
    }
    setTimeout(() => el.scrollIntoView({ behavior: brakRuchu ? "auto" : "smooth", block: "start" }), 60);
  }
  addEventListener("hashchange", pokazFragment);
  pokazFragment();
  // Po wczytaniu czcionek i zdjęć układ strony się przesuwa — przewijamy do fragmentu jeszcze raz.
  addEventListener("load", () => location.hash && setTimeout(() => {
    document.getElementById(decodeURIComponent(location.hash.slice(1)))?.scrollIntoView({ block: "start" });
  }, 100));

  // Pigułki sekcji podstrony: wskaźnik płynnie przesuwa się na bieżącą sekcję.
  const pigulki = document.querySelector(".dok-pigulki-tor");
  if (pigulki && "IntersectionObserver" in window) {
    const linki = [...pigulki.querySelectorAll("a")];
    const wskaznik = pigulki.querySelector(".dok-pigulki-wskaznik");
    const mapa = new Map(linki.map((a) => [a.getAttribute("href").slice(1), a]));
    const ustaw = (a) => {
      linki.forEach((x) => x.classList.toggle("aktywny", x === a));
      if (!a) { wskaznik.style.setProperty("--o", 0); return; }
      wskaznik.style.setProperty("--x", `${a.offsetLeft}px`);
      wskaznik.style.setProperty("--w", `${a.offsetWidth}px`);
      wskaznik.style.setProperty("--o", 1);
      pigulki.scrollTo({ left: a.offsetLeft - pigulki.clientWidth / 2 + a.offsetWidth / 2, behavior: brakRuchu ? "auto" : "smooth" });
    };
    // Bieżąca sekcja = ostatnia, której górna krawędź minęła 40% wysokości okna (odporne na szybkie przewijanie).
    const sekcje = [...document.querySelectorAll(".dok-sekcja")];
    let biezaca, czeka = false;
    const sprawdz = () => {
      czeka = false;
      let wybrana = null;
      for (const s of sekcje) if (s.getBoundingClientRect().top < innerHeight * 0.4) wybrana = s;
      if (wybrana !== biezaca) { biezaca = wybrana; ustaw(wybrana && mapa.get(wybrana.id)); }
    };
    addEventListener("scroll", () => { if (!czeka) { czeka = true; requestAnimationFrame(sprawdz); } }, { passive: true });
    addEventListener("resize", () => { biezaca = undefined; sprawdz(); });
    sprawdz();
  }
})();
