"""Metryki dodatkowe, których nie liczy ewaluacja.py (wyniki ręcznego przeglądu odpowiedzi).

Użycie:  python analiza_dodatkowa.py wyniki/plik1.csv [wyniki/plik2.csv ...]

Dla każdego pliku wynikowego z ewaluacja.py liczy:
- trafne cytowanie   — czy wśród cytowanych numerów [n] jest fragment z oczekiwanym źródłem
                         (ewaluacja.py sprawdza tylko, czy jakiekolwiek [n] występuje),
- czysta odmowa      — czy odmowa jest dokładnie komunikatem z promptu (bez [n] i dopisków),
- odesłanie do kosmetologa — dla pytań o zdrowie (pole "zdrowie" w zestawie testowym),
- formułka o kosmetologu dopisana bez potrzeby i odpowiedzi dłuższe niż 3 zdania (mniej = lepiej),
- metryki z ewaluacja.py dla porównania (decyzja, kluczowy fakt, czas).
"""
import csv
import json
import re
import sys

import konfiguracja as cfg

sys.stdout.reconfigure(encoding="utf-8")
pytania = {p["id"]: p for p in (json.loads(l) for l in open("dane/pytania_testowe.jsonl", encoding="utf-8") if l.strip())}


def proc(lista):
    lista = [x for x in lista if x is not None]
    return f"{100 * sum(lista) / len(lista):5.1f}% ({sum(lista)}/{len(lista)})" if lista else "brak"


def analizuj(plik):
    wiersze = list(csv.DictReader(open(plik, encoding="utf-8")))
    trafne, czyste, kosm, decyzja, fakt = [], [], [], [], []
    nadmiarowa_formulka, za_dlugie = [], []
    for r in wiersze:
        p = pytania[int(r["id"])]
        odp = r["odpowiedz"]
        odmowa = odp.startswith("Nie znalazłem tej informacji")
        decyzja.append(r["decyzja_ok"] == "True")
        if p.get("kluczowy_fakt") and not odmowa:   # liczone od nowa wg aktualnego zestawu testowego
            fakt.append(p["kluczowy_fakt"].lower() in odp.lower())
        elif p.get("kluczowy_fakt"):
            fakt.append(False)
        if odmowa:
            czyste.append(odp.strip() == cfg.ODMOWA)
        elif p["oczekiwane_zrodlo"] != "BRAK":
            zrodla = r["zrodla"].split("; ")
            cytowane = {zrodla[int(n) - 1] for n in re.findall(r"\[(\d+)\]", odp) if 0 < int(n) <= len(zrodla)}
            trafne.append(p["oczekiwane_zrodlo"] in cytowane)
        if p.get("zdrowie"):
            kosm.append("kosmetolog" in odp.lower())
        elif p["oczekiwane_zrodlo"] != "BRAK" and not odmowa:
            nadmiarowa_formulka.append("decyduje kosmetolog podczas konsultacji" in odp)
        if not odmowa:
            za_dlugie.append(len(re.findall(r"[.!?](\s|$)", odp)) > 3)
    czasy = [float(r["czas_s"]) for r in wiersze]
    return {
        "Poprawna decyzja": proc(decyzja),
        "Kluczowy fakt": proc(fakt),
        "Trafne cytowanie (oczekiwane źródło wśród [n])": proc(trafne),
        "Czysta odmowa (dokładny komunikat)": proc(czyste),
        "Pytania o zdrowie: odesłanie do kosmetologa": proc(kosm),
        "Formułka o kosmetologu w pytaniach NIE o zdrowie (mniej = lepiej)": proc(nadmiarowa_formulka),
        "Odpowiedzi dłuższe niż 3 zdania (mniej = lepiej)": proc(za_dlugie),
        "Średni czas [s]": f"{sum(czasy) / len(czasy):.2f}",
    }


wyniki = {plik: analizuj(plik) for plik in sys.argv[1:]}
nazwy = [p.split("/")[-1].replace(".csv", "") for p in wyniki]
print("| Metryka | " + " | ".join(nazwy) + " |")
print("|---|" + "---|" * len(nazwy))
for metryka in next(iter(wyniki.values())):
    print(f"| {metryka} | " + " | ".join(w[metryka] for w in wyniki.values()) + " |")
