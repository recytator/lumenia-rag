"""Kalibracja progu odmowy PROG na zestawie testowym (bez wywoływania modelu generującego).

Użycie:  python kalibracja.py

Dla każdego pytania liczy score = podobieństwo cosinusowe najlepszego fragmentu, a potem
sprawdza progi od 0,30 do 0,70. Dla każdego progu raportuje:
- ile pytań z bazy zostałoby BŁĘDNIE zablokowanych (odmowa mimo istniejącej odpowiedzi),
- ile pytań spoza bazy zostałoby zablokowanych już w kodzie (osobno: ogólne i podchwytliwe).
Wynik: wyniki/kalibracja.md (tabela do raportu) i wyniki/kalibracja_score.csv.
"""
import csv
import json
import sys

import numpy as np

import konfiguracja as cfg
from asystent import wyszukaj

sys.stdout.reconfigure(encoding="utf-8")

with open("dane/pytania_testowe.jsonl", encoding="utf-8") as f:
    pytania = [json.loads(l) for l in f if l.strip()]

wiersze = []
for p in pytania:
    trafienia, _ = wyszukaj(p["pytanie"], cfg.K, "embeddingi")
    wiersze.append({"id": p["id"], "typ": p.get("typ", "baza" if p["oczekiwane_zrodlo"] != "BRAK" else "poza"),
                    "pytanie": p["pytanie"], "score": round(trafienia[0][1], 3),
                    "najlepszy_fragment": trafienia[0][0]["id"]})

with open("wyniki/kalibracja_score.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(wiersze[0].keys()))
    w.writeheader(); w.writerows(sorted(wiersze, key=lambda r: -r["score"]))

def scores(typ):
    return np.array([r["score"] for r in wiersze if r["typ"] == typ])

baza, poza, podch = scores("baza"), scores("poza"), scores("podchwytliwe")

linie = ["# Kalibracja progu PROG", "",
         f"Model embeddingów: `{cfg.MODEL_EMB}`, k = {cfg.K}, pytań: {len(wiersze)}.", "",
         "## Rozkład score najlepszego trafienia", "",
         "| Grupa | n | min | średnia | maks |", "|---|---|---|---|---|"]
for nazwa, s in [("z bazy wiedzy", baza), ("spoza bazy — ogólne", poza), ("spoza bazy — podchwytliwe", podch)]:
    linie.append(f"| {nazwa} | {len(s)} | {s.min():.3f} | {s.mean():.3f} | {s.max():.3f} |")

linie += ["", "## Skutki wyboru progu", "",
          "| PROG | pytania z bazy błędnie zablokowane | spoza bazy (ogólne) zablokowane w kodzie | podchwytliwe zablokowane w kodzie | poprawna decyzja samego progu |",
          "|---|---|---|---|---|"]
for prog in np.arange(0.30, 0.701, 0.05):
    zle = int((baza < prog).sum())
    blok_poza = int((poza < prog).sum())
    blok_podch = int((podch < prog).sum())
    trafnosc = (len(baza) - zle + blok_poza + blok_podch) / len(wiersze)
    linie.append(f"| {prog:.2f} | {zle}/{len(baza)} | {blok_poza}/{len(poza)} | {blok_podch}/{len(podch)} | {100 * trafnosc:.0f}% |")

linie += ["", "## Score wszystkich pytań (malejąco)", "", "| id | typ | score | najlepszy fragment | pytanie |", "|---|---|---|---|---|"]
for r in sorted(wiersze, key=lambda r: -r["score"]):
    linie.append(f"| {r['id']} | {r['typ']} | {r['score']:.3f} | {r['najlepszy_fragment']} | {r['pytanie']} |")

tekst = "\n".join(linie) + "\n"
open("wyniki/kalibracja.md", "w", encoding="utf-8").write(tekst)
print(tekst)
