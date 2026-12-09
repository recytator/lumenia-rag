"""Wyszukiwanie słów kluczowych BM25 (rozszerzenie R3) — implementacja bez zewnętrznych bibliotek.

BM25 punktuje fragment za każde słowo pytania, które w nim występuje:
    score(d, q) = Σ_t  IDF(t) · tf(t,d)·(k1+1) / (tf(t,d) + k1·(1 − b + b·|d|/avgdl))
- tf(t,d)  — ile razy słowo t występuje we fragmencie d,
- IDF(t)   — rzadkie słowa (np. „microblading”, „autoklaw”) ważą dużo, częste (np. „zabieg”) mało,
- |d|/avgdl — długie fragmenty są lekko karane, żeby nie wygrywały samą długością.

Polski jest językiem fleksyjnym („depilacja”, „depilacji”, „depilację”), więc zamiast pełnego
lematyzatora stosujemy prosty „stemming” przez obcięcie słowa do pierwszych PREFIKS liter.
"""
import math
import re
from collections import Counter

PREFIKS = 6
K1, B = 1.5, 0.75

STOP = set("""a aby ale albo bez by być czy co do dla go i ich ile im jak jaki jaka jakie je jest
jestem jeśli już ja mi mnie mogę może można mój na nad nie nim o od oraz po pod przed przez przy
się są ta tak także te tego tej to tu ty u w we wy z za ze że czym kiedy który która które mam
moje moja mój czy u was wam wasz robicie macie""".split())


def tokenizuj(tekst: str, prefiks: int = PREFIKS) -> list[str]:
    slowa = re.findall(r"\w+", tekst.lower())
    return [s[:prefiks] for s in slowa if s not in STOP and (len(s) > 1 or s.isdigit())]


class BM25:
    def __init__(self, dokumenty: list[str], prefiks: int = PREFIKS):
        self.prefiks = prefiks
        self.dok = [Counter(tokenizuj(d, prefiks)) for d in dokumenty]
        self.dlug = [sum(c.values()) for c in self.dok]
        self.avgdl = sum(self.dlug) / len(self.dlug)
        n = len(self.dok)
        df = Counter(t for c in self.dok for t in c)
        self.idf = {t: math.log(1 + (n - m + 0.5) / (m + 0.5)) for t, m in df.items()}

    def punkty(self, zapytanie: str) -> list[float]:
        q = tokenizuj(zapytanie, self.prefiks)
        wynik = []
        for c, dl in zip(self.dok, self.dlug):
            s = 0.0
            for t in q:
                tf = c.get(t, 0)
                if tf:
                    s += self.idf[t] * tf * (K1 + 1) / (tf + K1 * (1 - B + B * dl / self.avgdl))
            wynik.append(s)
        return wynik
