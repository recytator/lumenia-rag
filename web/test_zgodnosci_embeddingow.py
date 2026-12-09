"""Test zgodności embeddingów: bge-m3 z Ollamy (indeks) vs @cf/baai/bge-m3 z Workers AI (pytania na stronie).

Użycie: uruchom `npx wrangler pages dev --port 8788` z DEBUG=1 w web/.dev.vars, potem (z katalogu web/):
        python test_zgodnosci_embeddingow.py

Dla 20 tekstów (10 fragmentów bazy + 10 pytań testowych) liczy:
- cosinus między wektorem z Ollamy a wektorem z Workers AI dla tego samego tekstu (≈1,0 = ten sam model),
- czy ranking top-4 fragmentów dla pytań jest taki sam przy obu wektorach pytania.
"""
import json
import sys
from pathlib import Path

import numpy as np
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(encoding="utf-8")
import konfiguracja as cfg  # noqa: E402
from llm import embeddingi  # noqa: E402

URL = "http://127.0.0.1:8788/api/debug-embed"
indeks = json.loads(cfg.PLIK_INDEKSU.read_text(encoding="utf-8"))
macierz = np.array([f["embedding"] for f in indeks["fragmenty"]], dtype=np.float32)
pytania = [json.loads(l)["pytanie"] for l in open(cfg.KATALOG / "dane" / "pytania_testowe.jsonl", encoding="utf-8")][:10]
teksty = [f["tekst"] for f in indeks["fragmenty"][::14]][:10] + pytania

lokalne = embeddingi(teksty)
odp = requests.post(URL, json={"teksty": teksty}, timeout=120)
odp.raise_for_status()
zdalne = np.array(odp.json()["data"], dtype=np.float32)
zdalne /= np.linalg.norm(zdalne, axis=1, keepdims=True)

cos = (lokalne * zdalne).sum(axis=1)
print(f"Cosinus Ollama vs Workers AI (ten sam tekst): min {cos.min():.4f}, średnio {cos.mean():.4f}")
zgodne = 0
for i, p in enumerate(pytania):
    a = np.argsort(-(macierz @ lokalne[10 + i]))[:4]
    b = np.argsort(-(macierz @ zdalne[10 + i]))[:4]
    s_a, s_b = (macierz @ lokalne[10 + i]).max(), (macierz @ zdalne[10 + i]).max()
    zgodne += list(a) == list(b)
    print(f"  top-4 {'identyczne' if list(a) == list(b) else 'RÓŻNE    '} score {s_a:.3f} vs {s_b:.3f} | {p}")
print(f"Identyczny ranking top-4: {zgodne}/{len(pytania)}")
