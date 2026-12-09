"""Ewaluacja klasyfikacji intencji (R6).

Użycie:  python ewaluacja_intencji.py [plik_wynikowy.csv]
Zestaw:  dane/intencje_testowe.jsonl (ręcznie oznaczone: intencja + zabieg)
Mierzy:  trafność intencji, macierz pomyłek, trafność rozpoznania zabiegu, poprawność JSON (zgodność ze schematem).
"""
import csv
import sys
import time
from collections import Counter

import konfiguracja as cfg
from intencje import INTENCJE, klasyfikuj, zabiegi

sys.stdout.reconfigure(encoding="utf-8")
import json
przyklady = [json.loads(l) for l in open("dane/intencje_testowe.jsonl", encoding="utf-8") if l.strip()]
plik = sys.argv[1] if len(sys.argv) > 1 else "wyniki/intencje_wyniki.csv"
ids_zabiegow = {z["id"] for z in zabiegi()} | {"brak"}

wiersze, pomylki = [], Counter()
for p in przyklady:
    start = time.time()
    w = klasyfikuj(p["wiadomosc"])
    czas = time.time() - start
    ok_i = w["intencja"] == p["intencja"]
    ok_z = w["zabieg"] == p["zabieg"]
    schemat_ok = w["intencja"] in INTENCJE and w["zabieg"] in ids_zabiegow and isinstance(w.get("temat"), str)
    pomylki[(p["intencja"], w["intencja"])] += 1
    wiersze.append({"id": p["id"], "wiadomosc": p["wiadomosc"], "oczekiwana": p["intencja"], "wynik": w["intencja"],
                    "intencja_ok": ok_i, "zabieg_oczekiwany": p["zabieg"], "zabieg_wynik": w["zabieg"],
                    "zabieg_ok": ok_z, "temat": w["temat"], "schemat_ok": schemat_ok, "czas_s": round(czas, 2)})
    print(f"[{p['id']:>2}] intencja={'OK ' if ok_i else 'BŁĄD'} zabieg={'OK ' if ok_z else 'BŁĄD'} "
          f"{w['intencja']:24} {w['zabieg']:24} | {p['wiadomosc']}")

with open(plik, "w", newline="", encoding="utf-8") as f:
    wr = csv.DictWriter(f, fieldnames=list(wiersze[0].keys())); wr.writeheader(); wr.writerows(wiersze)

n = len(wiersze)
print(f"\n=== KLASYFIKACJA INTENCJI ({cfg.MODEL_GEN}, prompt {cfg.PROMPT_INTENCJE}) ===")
print(f"Przykłady: {n}  " + ", ".join(f"{k}: {v}" for k, v in Counter(p['intencja'] for p in przyklady).items()))
print(f"Trafność intencji:       {100 * sum(r['intencja_ok'] for r in wiersze) / n:.1f}% ({sum(r['intencja_ok'] for r in wiersze)}/{n})")
print(f"Trafność zabiegu:        {100 * sum(r['zabieg_ok'] for r in wiersze) / n:.1f}% ({sum(r['zabieg_ok'] for r in wiersze)}/{n})")
rez = [r for r in wiersze if r["oczekiwana"] == "chec_rezerwacji"]
print(f"Zabieg przy rezerwacji:  {sum(r['zabieg_ok'] for r in rez)}/{len(rez)}")
print(f"JSON zgodny ze schematem: {sum(r['schemat_ok'] for r in wiersze)}/{n}")
print(f"Średni czas:             {sum(r['czas_s'] for r in wiersze) / n:.2f} s")
print("\nMacierz pomyłek (wiersz = oczekiwana, kolumna = wynik):")
print(" " * 26 + "".join(f"{i[:12]:>14}" for i in INTENCJE))
for o in INTENCJE:
    print(f"{o:26}" + "".join(f"{pomylki[(o, w)]:>14}" for w in INTENCJE))
print(f"Szczegóły: {plik}")
