"""Eksperyment R3: same embeddingi vs BM25 vs wyszukiwanie hybrydowe (RRF).

Użycie:  python eksperyment_wyszukiwanie.py

Mierzy jakość samego wyszukiwania (bez modelu generującego) na pytaniach z bazy wiedzy:
hit@1, hit@2, hit@4 i MRR (średnia odwrotność pozycji oczekiwanego fragmentu).
Warianty dodatkowe: BM25 bez „stemmingu” (pełne słowa) — wpływ fleksji języka polskiego;
hybrydy z mniejszą wagą BM25 (ważone RRF) i kombinacja liniowa wyników.
Wynik: wyniki/r3_wyszukiwanie.md
"""
import json
import sys

import numpy as np

import konfiguracja as cfg
from asystent import wczytaj_indeks
from bm25 import BM25
from llm import embeddingi

sys.stdout.reconfigure(encoding="utf-8")

pytania = [json.loads(l) for l in open("dane/pytania_testowe.jsonl", encoding="utf-8") if l.strip()]
pytania = [p for p in pytania if p["oczekiwane_zrodlo"] != "BRAK"]
fragmenty, macierz = wczytaj_indeks()
ids = [f["id"] for f in fragmenty]
bm25_stem = BM25([f["tekst"] for f in fragmenty], prefiks=6)
bm25_pelne = BM25([f["tekst"] for f in fragmenty], prefiks=100)


def rrf(emb, bm, waga_bm25=1.0):
    """Ważone Reciprocal Rank Fusion: waga_bm25 < 1 zmniejsza wpływ rankingu BM25."""
    wynik = np.zeros(len(ids))
    for kol, waga in ((emb, 1.0), (bm, waga_bm25)):
        for poz, i in enumerate(kol, 1):
            wynik[i] += waga / (cfg.RRF_K + poz)
    return list(np.argsort(-wynik, kind="stable"))


def liniowa(cos, punkty_bm25, alfa):
    """Kombinacja liniowa: alfa·cos + (1−alfa)·BM25 znormalizowane do 0–1."""
    bm = np.array(punkty_bm25)
    bm = bm / bm.max() if bm.max() > 0 else bm
    return list(np.argsort(-(alfa * cos + (1 - alfa) * bm), kind="stable"))


wektory = embeddingi([p["pytanie"] for p in pytania])
WARIANTY = ["embeddingi", "BM25 (pełne słowa)", "BM25 (prefiks 6 liter)", "hybryda RRF 1:1",
            "hybryda RRF 1:0,5", "hybryda RRF 1:0,3", "hybryda liniowa α=0,8"]
pozycje = {m: [] for m in WARIANTY}
for p, q in zip(pytania, wektory):
    cos = macierz @ q
    emb = list(np.argsort(-cos))
    b_p = list(np.argsort(-np.array(bm25_pelne.punkty(p["pytanie"])), kind="stable"))
    pkt_s = bm25_stem.punkty(p["pytanie"])
    b_s = list(np.argsort(-np.array(pkt_s), kind="stable"))
    cel = ids.index(p["oczekiwane_zrodlo"])
    for nazwa, kol in [("embeddingi", emb), ("BM25 (pełne słowa)", b_p),
                       ("BM25 (prefiks 6 liter)", b_s), ("hybryda RRF 1:1", rrf(emb, b_s, 1.0)),
                       ("hybryda RRF 1:0,5", rrf(emb, b_s, 0.5)), ("hybryda RRF 1:0,3", rrf(emb, b_s, 0.3)),
                       ("hybryda liniowa α=0,8", liniowa(cos, pkt_s, 0.8))]:
        pozycje[nazwa].append(kol.index(cel) + 1)

n = len(pytania)
linie = ["# R3 — wyszukiwanie: embeddingi vs BM25 vs hybryda", "",
         f"Pytania z bazy wiedzy: {n}. Embeddingi: `{cfg.MODEL_EMB}`. RRF k = {cfg.RRF_K}.", "",
         "| Metoda | hit@1 | hit@2 | hit@4 | MRR |", "|---|---|---|---|---|"]
for nazwa, poz in pozycje.items():
    poz = np.array(poz)
    linie.append(f"| {nazwa} | {100 * (poz <= 1).mean():.1f}% ({(poz <= 1).sum()}/{n}) | "
                 f"{100 * (poz <= 2).mean():.1f}% | {100 * (poz <= 4).mean():.1f}% ({(poz <= 4).sum()}/{n}) | {np.mean(1 / poz):.3f} |")

linie += ["", "## Pytania, w których pozycja oczekiwanego fragmentu się różni", "",
          "| id | pytanie | " + " | ".join(pozycje) + " |", "|---|---|" + "---|" * len(pozycje)]
for i, p in enumerate(pytania):
    wiersz = [pozycje[m][i] for m in pozycje]
    if len(set(wiersz)) > 1:
        linie.append(f"| {p['id']} | {p['pytanie']} | " + " | ".join(str(x) for x in wiersz) + " |")

tekst = "\n".join(linie) + "\n"
open("wyniki/r3_wyszukiwanie.md", "w", encoding="utf-8").write(tekst)
print(tekst)
