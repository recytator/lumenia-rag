"""Budowa indeksu wektorowego bazy wiedzy.

Użycie:  python indeksuj.py

Kroki:
1. czyszczenie  — dane/surowe/*.md  ->  dane/przetworzone/*.md
2. podział      — fragment = sekcja dokumentu (nagłówek ## lub ###); długie sekcje
                  dzielone po akapitach / punktach listy do MAKS_ZNAKOW znaków
3. embeddingi   — bge-m3 przez Ollamę, wektory znormalizowane
4. zapis        — dane/indeks.json
"""
import json
import re
import sys
from datetime import datetime

import konfiguracja as cfg
from llm import embeddingi


def wyczysc(tekst: str) -> str:
    """Usuwa notki redakcyjne (cytaty '>'), komentarze HTML i nadmiarowe puste linie."""
    tekst = re.sub(r"<!--.*?-->", "", tekst, flags=re.S)
    linie = [l.rstrip() for l in tekst.splitlines() if not l.lstrip().startswith(">")]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(linie)).strip() + "\n"


def sekcje(tekst: str) -> tuple[str, list[tuple[str, str]]]:
    """Dzieli dokument Markdown na sekcje. Zwraca (tytuł, [(ścieżka nagłówków, treść), ...])."""
    tytul, h2, h3 = "", "", ""
    wynik, bufor = [], []

    def zamknij():
        tresc = "\n".join(bufor).strip()
        if tresc:
            sciezka = f"{h2} > {h3}" if h3 else (h2 or tytul)
            wynik.append((sciezka, tresc))
        bufor.clear()

    for linia in tekst.splitlines():
        if linia.startswith("# "):
            zamknij(); tytul = linia[2:].strip()
        elif linia.startswith("## "):
            zamknij(); h2, h3 = linia[3:].strip(), ""
        elif linia.startswith("### "):
            zamknij(); h3 = linia[4:].strip()
        else:
            bufor.append(linia)
    zamknij()
    return tytul, wynik


def podziel_dlugie(tresc: str, maks: int = cfg.MAKS_ZNAKOW) -> list[str]:
    """Dzieli zbyt długą treść na części ≤ maks znaków, nie rozcinając akapitów ani punktów listy."""
    if len(tresc) <= maks:
        return [tresc]
    # bloki = akapity; punkty listy traktujemy jako osobne bloki
    bloki = []
    for akapit in re.split(r"\n\s*\n", tresc):
        bloki.extend(akapit.split("\n") if len(akapit) > maks else [akapit])
    czesci, biezaca = [], ""
    for blok in bloki:
        if biezaca and len(biezaca) + len(blok) + 1 > maks:
            czesci.append(biezaca.strip()); biezaca = ""
        biezaca += blok + "\n"
    if biezaca.strip():
        czesci.append(biezaca.strip())
    return czesci


def main():
    cfg.KATALOG_PRZETWORZONE.mkdir(parents=True, exist_ok=True)
    fragmenty = []
    for plik in sorted(cfg.KATALOG_SUROWE.glob("*.md")):
        czysty = wyczysc(plik.read_text(encoding="utf-8"))
        (cfg.KATALOG_PRZETWORZONE / plik.name).write_text(czysty, encoding="utf-8")

        tytul, lista = sekcje(czysty)
        nr = 0
        for sciezka, tresc in lista:
            czesci = podziel_dlugie(tresc)
            for i, czesc in enumerate(czesci, 1):
                nr += 1
                sekcja = sciezka + (f" (cz. {i})" if len(czesci) > 1 else "")
                fragmenty.append({
                    "id": f"{plik.name}#{nr}",
                    "plik": plik.name,
                    "dokument": tytul,
                    "sekcja": sekcja,
                    # Nagłówek w treści fragmentu: fragment jest zrozumiały bez reszty dokumentu,
                    # a embedding „wie”, którego zabiegu dotyczy tekst.
                    "tekst": f"{tytul} — {sekcja}\n{czesc}",
                })

    print(f"Fragmentów: {len(fragmenty)} z {len({f['plik'] for f in fragmenty})} dokumentów. Liczę embeddingi ({cfg.MODEL_EMB})...")
    wektory = embeddingi([f["tekst"] for f in fragmenty])
    for f, w in zip(fragmenty, wektory):
        f["embedding"] = [round(float(x), 6) for x in w]

    dlugosci = [len(f["tekst"]) for f in fragmenty]
    indeks = {
        "model_emb": cfg.MODEL_EMB,
        "utworzono": datetime.now().isoformat(timespec="seconds"),
        "statystyki": {
            "dokumenty": len({f["plik"] for f in fragmenty}),
            "fragmenty": len(fragmenty),
            "srednia_dlugosc": round(sum(dlugosci) / len(dlugosci)),
            "min_dlugosc": min(dlugosci),
            "maks_dlugosc": max(dlugosci),
        },
        "fragmenty": fragmenty,
    }
    cfg.PLIK_INDEKSU.write_text(json.dumps(indeks, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(indeks["statystyki"], ensure_ascii=False))
    print(f"Zapisano: {cfg.PLIK_INDEKSU}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
