"""Automatyczna ewaluacja asystenta RAG.

Użycie:  python ewaluacja.py
Wymaga:  pliku dane/pytania_testowe.jsonl oraz funkcji zapytaj(pytanie) w pliku asystent.py,
         która zwraca słownik: {"odpowiedz": str, "zrodla": [str, ...], "score": float}

Skrypt z wytycznych projektu (sekcja 8.3). Zmiany względem oryginału:
- wynik zapisywany do wyniki/wyniki_ewaluacji.csv (struktura repozytorium z sekcji 9.1),
- opcjonalny argument z nazwą pliku wynikowego (do porównań wariantów, np. R1/R3),
- kodowanie UTF-8 na konsoli Windows.
"""
import csv
import json
import re
import sys
import time

from asystent import zapytaj

sys.stdout.reconfigure(encoding="utf-8")
ODMOWA = "Nie znalazłem tej informacji"   # początek komunikatu odmowy z promptu systemowego
PLIK_WYNIKOW = sys.argv[1] if len(sys.argv) > 1 else "wyniki/wyniki_ewaluacji.csv"

with open("dane/pytania_testowe.jsonl", encoding="utf-8") as f:
    pytania = [json.loads(linia) for linia in f if linia.strip()]

wiersze = []
for p in pytania:
    start = time.time()
    wynik = zapytaj(p["pytanie"])
    czas = time.time() - start
    odp = wynik["odpowiedz"]
    odmowa = odp.strip().startswith(ODMOWA)
    w_bazie = p["oczekiwane_zrodlo"] != "BRAK"

    trafienie = (p["oczekiwane_zrodlo"] in wynik["zrodla"]) if w_bazie else None
    poprawna_decyzja = (not odmowa) if w_bazie else odmowa
    cytowanie = bool(re.search(r"\[\d+\]", odp)) if w_bazie and not odmowa else None
    fakt = (p["kluczowy_fakt"].lower() in odp.lower()) if w_bazie and p.get("kluczowy_fakt") else None

    wiersze.append({
        "id": p["id"], "pytanie": p["pytanie"], "oczekiwane_zrodlo": p["oczekiwane_zrodlo"],
        "zrodla": "; ".join(wynik["zrodla"]), "score": round(wynik["score"], 3),
        "hit@k": trafienie, "decyzja_ok": poprawna_decyzja, "cytowanie": cytowanie,
        "fakt_ok": fakt, "czas_s": round(czas, 2), "odpowiedz": odp.replace("\n", " "),
    })
    print(f"[{p['id']:>2}] decyzja_ok={poprawna_decyzja!s:5} hit@k={trafienie!s:5} "
          f"fakt_ok={fakt!s:5} score={wynik['score']:.3f} czas={czas:.1f}s")

with open(PLIK_WYNIKOW, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(wiersze[0].keys()))
    w.writeheader()
    w.writerows(wiersze)


def procent(klucz):
    wartosci = [r[klucz] for r in wiersze if r[klucz] is not None]
    return f"{100 * sum(wartosci) / len(wartosci):5.1f}%  ({sum(wartosci)}/{len(wartosci)})" if wartosci else "  brak danych"


w_bazie = [r for r in wiersze if r["oczekiwane_zrodlo"] != "BRAK"]
poza = [r for r in wiersze if r["oczekiwane_zrodlo"] == "BRAK"]
print("\n=== PODSUMOWANIE EWALUACJI ===")
print(f"Pytania: {len(wiersze)} (w bazie: {len(w_bazie)}, poza bazą: {len(poza)})")
print(f"Hit@k (wyszukiwanie):           {procent('hit@k')}")
print(f"Poprawna decyzja odp./odmowa:   {procent('decyzja_ok')}")
print(f"Cytowanie [n] w odpowiedziach:  {procent('cytowanie')}")
print(f"Kluczowy fakt w odpowiedzi:     {procent('fakt_ok')}")
print(f"Średni czas odpowiedzi:         {sum(r['czas_s'] for r in wiersze) / len(wiersze):.1f} s")
print(f"Szczegóły: {PLIK_WYNIKOW}")
