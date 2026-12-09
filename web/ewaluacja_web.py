"""Ewaluacja WERSJI WEBOWEJ tym samym skryptem ewaluacja.py i tym samym zestawem pytań.

Użycie (z katalogu web/, przy działającym `npx wrangler pages dev --port 8788` albo z adresem wdrożenia):
    python ewaluacja_web.py [URL] [plik_wynikowy.csv]
    np. python ewaluacja_web.py http://127.0.0.1:8788 ../wyniki/ewaluacja_web.csv

Podmienia moduł `asystent` na wersję, której zapytaj() wysyła pytanie do /api/chat, a następnie
uruchamia niezmieniony ../ewaluacja.py. Dodatkowo podsumowuje zużycie neuronów Workers AI.
"""
import os
import runpy
import sys
import types
from pathlib import Path

import requests

URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8788"
WYNIK = sys.argv[2] if len(sys.argv) > 2 else "wyniki/ewaluacja_web.csv"
neurony = []


def zapytaj(pytanie, historia=None):
    r = requests.post(f"{URL}/api/chat", json={"wiadomosc": pytanie, "historia": historia or []}, timeout=120)
    d = r.json()
    if d.get("blad"):
        raise RuntimeError(d["blad"])
    neurony.append(d.get("neurony", 0))
    if d["typ"] == "rezerwacja":   # pytanie testowe rozpoznane jako chęć rezerwacji — w czacie otworzyłby się kreator
        return {"odpowiedz": "[kreator karty klienta]", "zrodla": [], "score": 0.0}
    return {"odpowiedz": d["odpowiedz"], "zrodla": d["zrodla"], "score": d["score"]}


sys.modules["asystent"] = types.SimpleNamespace(zapytaj=zapytaj)
KORZEN = Path(__file__).resolve().parent.parent
os.chdir(KORZEN)
sys.argv = ["ewaluacja.py", WYNIK]
runpy.run_path(str(KORZEN / "ewaluacja.py"), run_name="__main__")
print(f"Neurony Workers AI: łącznie {sum(neurony):.0f}, średnio {sum(neurony) / len(neurony):.1f} na pytanie "
      f"(odmowy w kodzie: 0) → ok. {10000 / max(sum(neurony) / len(neurony), 1):.0f} pytań dziennie w darmowym limicie")
