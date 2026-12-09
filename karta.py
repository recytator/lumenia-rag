"""Karta klienta (wywiad kosmetologiczny) — pytania i wydruk HTML (rozszerzenie R6).

Zasady bezpieczeństwa:
- pytania i ich kolejność wynikają WYŁĄCZNIE z pliku dane/karty_klienta/karty.json (nie z modelu),
- odpowiedzi „tak”/„nie” zbiera kod; model językowy nigdy nie wpisuje odpowiedzi do karty,
- odpowiedź równa `alarm_gdy` (domyślnie „tak”) oznacza pytanie jako „do omówienia z kosmetologiem”,
- karta nie zawiera danych osobowych — imię, nazwisko, datę urodzenia i telefon klient wpisuje ręcznie
  na wydruku; odpowiedzi nie trafiają do logu rozmów.
"""
import html
import json
from datetime import date
from functools import lru_cache

import konfiguracja as cfg


@lru_cache(maxsize=1)
def definicje() -> dict:
    return json.loads(cfg.PLIK_KART.read_text(encoding="utf-8"))


def zabieg(zabieg_id: str) -> dict:
    return next(z for z in definicje()["zabiegi"] if z["id"] == zabieg_id)


def pytania_dla(zabieg_id: str) -> list[dict]:
    """Pytania ogólne + pytania grupy zabiegu (z filtrem `tylko_dla`). Każde ma pole `alarm_gdy`."""
    d = definicje()
    grupa = d["grupy"][zabieg(zabieg_id)["grupa"]]
    wynik = []
    for p in d["pytania_ogolne"]:
        wynik.append({**p, "alarm_gdy": p.get("alarm_gdy", "tak"), "sekcja": "Pytania ogólne"})
    for p in grupa["pytania"]:
        if "tylko_dla" in p and zabieg_id not in p["tylko_dla"]:
            continue
        wynik.append({**p, "alarm_gdy": p.get("alarm_gdy", "tak"), "sekcja": f"Pytania dotyczące zabiegu: {grupa['nazwa']}",
                      "zrodlo": p.get("zrodlo", grupa["zrodlo"])})
    return wynik


def do_omowienia(pytanie: dict, odpowiedz: str) -> bool:
    return odpowiedz == pytanie["alarm_gdy"]


def generuj_html(zabieg_id: str, odpowiedzi: dict[str, str], data: date | None = None) -> str:
    """Zwraca samodzielny dokument HTML karty gotowy do wydruku (A4)."""
    d = definicje()
    z = zabieg(zabieg_id)
    data = data or date.today()
    e = html.escape
    pytania = pytania_dla(zabieg_id)
    liczba_uwag = sum(do_omowienia(p, odpowiedzi.get(p["id"], "")) for p in pytania)

    wiersze, sekcja = [], None
    for nr, p in enumerate(pytania, 1):
        if p["sekcja"] != sekcja:
            sekcja = p["sekcja"]
            wiersze.append(f'<tr class="sekcja"><td colspan="4">{e(sekcja)}</td></tr>')
        odp = odpowiedzi.get(p["id"], "")
        alarm = do_omowienia(p, odp)
        tak = "☒" if odp == "tak" else "☐"
        nie = "☒" if odp == "nie" else "☐"
        dopiski = ""
        if p.get("dopisz") and odp == "tak":
            dopiski += f'<div class="dopisz">{e(p["dopisz"])}: ……………………………………………………</div>'
        if p.get("uwaga"):
            dopiski += f'<div class="uwaga">{e(p["uwaga"])}</div>'
        wiersze.append(
            f'<tr class="{"alarm" if alarm else ""}"><td class="nr">{nr}.</td>'
            f'<td>{e(p["pytanie"])}{dopiski}</td>'
            f'<td class="odp">{tak} tak<br>{nie} nie</td>'
            f'<td class="status">{"⚠ do omówienia z kosmetologiem" if alarm else ""}</td></tr>')

    return f"""<!DOCTYPE html>
<html lang="pl"><head><meta charset="utf-8">
<title>Karta klienta — {e(z["nazwa"])}</title>
<style>
  @page {{ size: A4; margin: 14mm; }}
  body {{ font-family: "Segoe UI", Arial, sans-serif; font-size: 10.5pt; color: #222; max-width: 190mm; margin: 0 auto; }}
  header {{ display: flex; justify-content: space-between; align-items: flex-end; border-bottom: 2px solid #8a6d5a; padding-bottom: 6px; }}
  header .salon {{ font-size: 15pt; font-weight: 600; color: #6b4f3f; }}
  header .adres {{ font-size: 8.5pt; color: #666; text-align: right; }}
  h1 {{ font-size: 13pt; margin: 12px 0 4px; }}
  .meta {{ display: grid; grid-template-columns: 1fr 1fr; gap: 6px 24px; margin: 8px 0 10px; }}
  .pole {{ border-bottom: 1px dotted #888; padding-top: 14px; font-size: 8.5pt; color: #666; }}
  .info {{ background: #f6f1ec; border-left: 3px solid #8a6d5a; padding: 6px 10px; font-size: 9pt; margin-bottom: 8px; }}
  table {{ width: 100%; border-collapse: collapse; }}
  td {{ border-bottom: 1px solid #ddd; padding: 4px 6px; vertical-align: top; }}
  td.nr {{ width: 22px; color: #888; }}
  td.odp {{ width: 58px; white-space: nowrap; font-size: 9.5pt; }}
  td.status {{ width: 120px; font-size: 8.5pt; font-weight: 600; color: #a0392b; }}
  tr.sekcja td {{ background: #eee6df; font-weight: 600; font-size: 9.5pt; border-bottom: none; padding-top: 6px; }}
  tr.alarm td {{ background: #fdf0ee; }}
  .dopisz {{ font-size: 9pt; color: #444; margin-top: 3px; }}
  .uwaga {{ font-size: 8.5pt; color: #6b4f3f; margin-top: 2px; font-style: italic; }}
  .podsumowanie {{ margin: 10px 0; font-weight: 600; }}
  .ramka {{ border: 1px solid #bbb; min-height: 60px; padding: 4px 6px; font-size: 8.5pt; color: #666; margin: 6px 0; }}
  .oswiadczenie {{ font-size: 9pt; margin: 8px 0; }}
  .podpisy {{ display: grid; grid-template-columns: 1fr 1fr; gap: 40px; margin-top: 36px; }}
  .podpisy div {{ border-top: 1px solid #444; text-align: center; font-size: 8.5pt; padding-top: 3px; }}
  footer {{ font-size: 7.5pt; color: #888; margin-top: 14px; }}
  .pasek {{ text-align: right; margin: 8px 0; }}
  .drukuj {{ padding: 8px 14px; background: #6b4f3f; color: #fff; border: 0; border-radius: 6px; cursor: pointer; font-size: 10pt; }}
  @media print {{ .pasek {{ display: none; }} tr {{ break-inside: avoid; }} }}
</style></head>
<body>
<div class="pasek"><button class="drukuj" onclick="window.print()">Drukuj / zapisz PDF</button></div>
<header>
  <div class="salon">{e(d["salon"]["nazwa"])}</div>
  <div class="adres">{e(d["salon"]["adres"])}<br>tel. {e(d["salon"]["telefon"])}<br>{e(d["salon"]["uwaga"])}</div>
</header>
<h1>Karta klienta — wywiad przed zabiegiem</h1>
<div class="meta">
  <div><b>Zabieg:</b> {e(z["nazwa"])}</div>
  <div><b>Data wypełnienia:</b> {data:%d.%m.%Y}</div>
  <div class="pole">Imię i nazwisko (wypełnia klient ręcznie)</div>
  <div class="pole">Data urodzenia</div>
  <div class="pole">Telefon</div>
  <div class="pole">Data zabiegu</div>
</div>
<div class="info">{e(d["uwaga_asystent"])}</div>
<table>{"".join(wiersze)}</table>
<p class="podsumowanie">Pytania do omówienia z kosmetologiem: {liczba_uwag}</p>
<div class="ramka">Uwagi kosmetologa / decyzja o wykonaniu zabiegu:</div>
<p class="oswiadczenie">☐ {e(d["oswiadczenie"])}</p>
<p class="oswiadczenie">☐ {e(d["zgoda_dane"])}</p>
<div class="podpisy"><div>Data i podpis klienta</div><div>Data i podpis kosmetologa</div></div>
<footer>Karta wygenerowana w przeglądarce / lokalnie przez asystenta Lumi (wersja definicji {e(d["wersja"])}). Odpowiedzi nie są zapisywane przez asystenta.</footer>
</body></html>"""


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    zid = sys.argv[1] if len(sys.argv) > 1 else "depilacja_laserowa"
    przyklad = {p["id"]: ("tak" if p["id"] in ("leki", "opalanie") else "nie") for p in pytania_dla(zid)}
    cfg.KATALOG_KART.mkdir(parents=True, exist_ok=True)
    plik = cfg.KATALOG_KART / f"przyklad_{zid}.html"
    plik.write_text(generuj_html(zid, przyklad), encoding="utf-8")
    print(f"{len(pytania_dla(zid))} pytań, zapisano: {plik}")
