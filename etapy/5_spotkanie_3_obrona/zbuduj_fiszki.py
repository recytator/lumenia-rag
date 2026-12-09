"""Wstawia pytania z OBRONA_pytania_i_odpowiedzi.md jako fiszki do dokumentacja.html.

Użycie (z katalogu głównego repozytorium):  python etapy/5_spotkanie_3_obrona/zbuduj_fiszki.py

Dzięki temu wersja Markdown i interaktywna wersja HTML mają zawsze te same pytania i odpowiedzi.
Format źródła:
- „### A1. Pytanie” + akapity „**Krótko:** …”, „**Rozwinięcie…:** …”, „**Gdzie pokazać:** …”,
- „**B1. Pytanie?** odpowiedź” — jedna linia na pytanie (sekcje B–H).
"""
import html
import json
import re
import sys
from pathlib import Path

KATALOG = Path(__file__).resolve().parent
ZRODLO = KATALOG / "OBRONA_pytania_i_odpowiedzi.md"
CEL = KATALOG.parents[1] / "dokumentacja.html"


def md_na_html(tekst: str) -> str:
    """Minimalna konwersja: akapity, listy (- / 1.), **pogrubienie**, `kod`, [link](adres) → tekst."""
    def inline(t: str) -> str:
        t = html.escape(t, quote=False)
        t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t)
        t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
        return re.sub(r"`([^`]+)`", r"<code>\1</code>", t)

    wynik, lista = [], None
    for linia in tekst.strip().splitlines():
        linia = linia.strip()
        m = re.match(r"^(?:[-*]|\d+\.)\s+(.*)", linia)
        if m:
            if lista is None:
                lista = []
            lista.append(f"<li>{inline(m.group(1))}</li>")
            continue
        if lista is not None:
            wynik.append("<ul>" + "".join(lista) + "</ul>")
            lista = None
        if linia:
            wynik.append(f"<p>{inline(linia)}</p>")
    if lista is not None:
        wynik.append("<ul>" + "".join(lista) + "</ul>")
    return "".join(wynik)


def wczytaj() -> list[dict]:
    tekst = ZRODLO.read_text(encoding="utf-8").split("## Ściąga liczb")[0]
    fiszki, kategorie = [], {}
    for blok in re.split(r"^## ", tekst, flags=re.M)[1:]:
        naglowek, _, tresc = blok.partition("\n")
        m = re.match(r"([A-Z])\.\s+(.*)", naglowek.strip())
        if not m:
            continue
        litera, nazwa = m.groups()
        nazwa = "z wytycznych" if litera == "A" else re.sub(r"\s*\(.*\)", "", nazwa).strip()
        kategorie[litera] = nazwa
        if litera == "A":
            for pod in re.split(r"^### ", tresc, flags=re.M)[1:]:
                tytul, _, cialo = pod.partition("\n")
                kod, pytanie = re.match(r"(A\d+)\.\s+(.*)", tytul.strip()).groups()
                czesci = re.split(r"\*\*Rozwinięcie[^*]*:\*\*", cialo, maxsplit=1)
                krotko = re.sub(r"^\s*\*\*Krótko:\*\*\s*", "", czesci[0]).strip()
                rozw = czesci[1].strip() if len(czesci) > 1 else ""
                rozw = re.sub(r"\n---\s*$", "", rozw).strip()
                fiszki.append({"kod": kod, "kategoria": nazwa, "pytanie": html.escape(pytanie),
                               "krotko": md_na_html(krotko), "rozwiniecie": md_na_html(rozw)})
        else:
            for m2 in re.finditer(r"^\*\*([A-Z]\d+)\.\s+(.+?)\*\*\s+(.+)$", tresc, flags=re.M):
                kod, pytanie, odp = m2.groups()
                fiszki.append({"kod": kod, "kategoria": nazwa, "pytanie": html.escape(pytanie),
                               "krotko": md_na_html(odp), "rozwiniecie": ""})
    return fiszki


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    fiszki = wczytaj()
    dane = json.dumps(fiszki, ensure_ascii=False).replace("</", "<\\/")
    strona = CEL.read_text(encoding="utf-8")
    nowa, n = re.subn(r"/\*FISZKI_START\*/.*?/\*FISZKI_END\*/", lambda _: f"/*FISZKI_START*/{dane}/*FISZKI_END*/",
                      strona, flags=re.S)
    if n != 1:
        sys.exit("Nie znaleziono znaczników /*FISZKI_START*/ … /*FISZKI_END*/ w dokumentacja.html")
    CEL.write_text(nowa, encoding="utf-8")
    licznik = {}
    for f in fiszki:
        licznik[f["kategoria"]] = licznik.get(f["kategoria"], 0) + 1
    print(f"Wstawiono {len(fiszki)} fiszek do {CEL.name}: {licznik}")


if __name__ == "__main__":
    main()
