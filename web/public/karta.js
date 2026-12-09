// Karta klienta w przeglądarce — port karta.py (pytania_dla, generuj_html).
// Odpowiedzi „tak/nie” istnieją wyłącznie w pamięci tej karty przeglądarki: nie są wysyłane na serwer.
(function () {
  let definicje = null;

  async function wczytaj() {
    if (!definicje) definicje = await (await fetch("/dane/karty.json")).json();
    return definicje;
  }

  function zabieg(id) {
    return definicje.zabiegi.find((z) => z.id === id);
  }

  // Pytania ogólne + pytania grupy zabiegu (z filtrem tylko_dla) — jak karta.pytania_dla().
  function pytaniaDla(id) {
    const grupa = definicje.grupy[zabieg(id).grupa];
    const ogolne = definicje.pytania_ogolne.map((p) => ({ ...p, alarm_gdy: p.alarm_gdy || "tak", sekcja: "Pytania ogólne" }));
    const szczegolowe = grupa.pytania
      .filter((p) => !p.tylko_dla || p.tylko_dla.includes(id))
      .map((p) => ({ ...p, alarm_gdy: p.alarm_gdy || "tak", sekcja: `Pytania dotyczące zabiegu: ${grupa.nazwa}` }));
    return [...ogolne, ...szczegolowe];
  }

  const doOmowienia = (p, odp) => odp === p.alarm_gdy;

  const esc = (s) =>
    String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

  function generujHtml(id, odpowiedzi) {
    const d = definicje;
    const z = zabieg(id);
    const pytania = pytaniaDla(id);
    const data = new Date().toLocaleDateString("pl-PL");
    let sekcja = null;
    let uwagi = 0;
    const wiersze = pytania.map((p, i) => {
      const odp = odpowiedzi[p.id] || "";
      const alarm = doOmowienia(p, odp);
      if (alarm) uwagi++;
      let naglowek = "";
      if (p.sekcja !== sekcja) {
        sekcja = p.sekcja;
        naglowek = `<tr class="sekcja"><td colspan="4">${esc(sekcja)}</td></tr>`;
      }
      let dopiski = "";
      if (p.dopisz && odp === "tak") dopiski += `<div class="dopisz">${esc(p.dopisz)}: ……………………………………………………</div>`;
      if (p.uwaga) dopiski += `<div class="uwaga">${esc(p.uwaga)}</div>`;
      return `${naglowek}<tr class="${alarm ? "alarm" : ""}"><td class="nr">${i + 1}.</td><td>${esc(p.pytanie)}${dopiski}</td>` +
        `<td class="odp">${odp === "tak" ? "☒" : "☐"} tak<br>${odp === "nie" ? "☒" : "☐"} nie</td>` +
        `<td class="status">${alarm ? "⚠ do omówienia z kosmetologiem" : ""}</td></tr>`;
    }).join("");

    return `<!DOCTYPE html><html lang="pl"><head><meta charset="utf-8"><title>Karta klienta — ${esc(z.nazwa)}</title>
<style>
@page { size: A4; margin: 14mm; }
body { font-family: "Segoe UI", Arial, sans-serif; font-size: 10.5pt; color: #222; max-width: 190mm; margin: 0 auto; }
header { display: flex; justify-content: space-between; align-items: flex-end; border-bottom: 2px solid #8a6d5a; padding-bottom: 6px; }
header .salon { font-size: 15pt; font-weight: 600; color: #6b4f3f; }
header .adres { font-size: 8.5pt; color: #666; text-align: right; }
h1 { font-size: 13pt; margin: 12px 0 4px; }
.meta { display: grid; grid-template-columns: 1fr 1fr; gap: 6px 24px; margin: 8px 0 10px; }
.pole { border-bottom: 1px dotted #888; padding-top: 14px; font-size: 8.5pt; color: #666; }
.info { background: #f6f1ec; border-left: 3px solid #8a6d5a; padding: 6px 10px; font-size: 9pt; margin-bottom: 8px; }
table { width: 100%; border-collapse: collapse; }
td { border-bottom: 1px solid #ddd; padding: 4px 6px; vertical-align: top; }
td.nr { width: 22px; color: #888; } td.odp { width: 58px; white-space: nowrap; font-size: 9.5pt; }
td.status { width: 120px; font-size: 8.5pt; font-weight: 600; color: #a0392b; }
tr.sekcja td { background: #eee6df; font-weight: 600; font-size: 9.5pt; border-bottom: none; padding-top: 6px; }
tr.alarm td { background: #fdf0ee; }
.dopisz { font-size: 9pt; color: #444; margin-top: 3px; } .uwaga { font-size: 8.5pt; color: #6b4f3f; margin-top: 2px; font-style: italic; }
.podsumowanie { margin: 10px 0; font-weight: 600; }
.ramka { border: 1px solid #bbb; min-height: 60px; padding: 4px 6px; font-size: 8.5pt; color: #666; margin: 6px 0; }
.oswiadczenie { font-size: 9pt; margin: 8px 0; }
.podpisy { display: grid; grid-template-columns: 1fr 1fr; gap: 40px; margin-top: 36px; }
.podpisy div { border-top: 1px solid #444; text-align: center; font-size: 8.5pt; padding-top: 3px; }
footer { font-size: 7.5pt; color: #888; margin-top: 14px; }
.pasek { text-align: right; margin: 8px 0; }
.drukuj { padding: 8px 14px; background: #6b4f3f; color: #fff; border: 0; border-radius: 6px; cursor: pointer; font-size: 10pt; }
@media print { .pasek { display: none; } tr { break-inside: avoid; } }
</style></head><body>
<div class="pasek"><button class="drukuj" onclick="window.print()">Drukuj / zapisz PDF</button></div>
<header><div class="salon">${esc(d.salon.nazwa)}</div>
<div class="adres">${esc(d.salon.adres)}<br>tel. ${esc(d.salon.telefon)}<br>${esc(d.salon.uwaga)}</div></header>
<h1>Karta klienta — wywiad przed zabiegiem</h1>
<div class="meta"><div><b>Zabieg:</b> ${esc(z.nazwa)}</div><div><b>Data wypełnienia:</b> ${esc(data)}</div>
<div class="pole">Imię i nazwisko (wypełnia klient ręcznie)</div><div class="pole">Data urodzenia</div>
<div class="pole">Telefon</div><div class="pole">Data zabiegu</div></div>
<div class="info">${esc(d.uwaga_asystent)}</div>
<table>${wiersze}</table>
<p class="podsumowanie">Pytania do omówienia z kosmetologiem: ${uwagi}</p>
<div class="ramka">Uwagi kosmetologa / decyzja o wykonaniu zabiegu:</div>
<p class="oswiadczenie">☐ ${esc(d.oswiadczenie)}</p>
<p class="oswiadczenie">☐ ${esc(d.zgoda_dane)}</p>
<div class="podpisy"><div>Data i podpis klienta</div><div>Data i podpis kosmetologa</div></div>
<footer>Karta wygenerowana w przeglądarce przez asystenta Lumi (wersja definicji ${esc(d.wersja)}). Odpowiedzi nie są wysyłane na serwer ani zapisywane.</footer>
</body></html>`;
  }

  window.Karta = { wczytaj, zabieg, pytaniaDla, doOmowienia, generujHtml, zabiegi: () => definicje.zabiegi };
})();
