"""Wspólna konfiguracja projektu: modele, ścieżki, parametry wyszukiwania i generowania.

Każdy parametr można nadpisać zmienną środowiskową o tej samej nazwie, np.:
    MODEL_GEN=qwen3:8b python ewaluacja.py
Dzięki temu porównanie modeli (rozszerzenie R1) nie wymaga zmian w kodzie.
"""
import os
from pathlib import Path

KATALOG = Path(__file__).resolve().parent

# --- Ollama ---------------------------------------------------------------
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
MODEL_EMB = os.getenv("MODEL_EMB", "bge-m3")
MODEL_GEN = os.getenv("MODEL_GEN", "qwen3:8b")  # wybór uzasadniony w wyniki/r1_porownanie_modeli.md
# alternatywa: MODEL_GEN=SpeakLeash/bielik-11b-v2.3-instruct:Q4_K_M

# --- Powtarzalność (sekcja 5.4 wytycznych) ---------------------------------
TEMPERATURE = 0.0
SEED = 42
NUM_CTX = int(os.getenv("NUM_CTX", "8192"))   # okno kontekstu modelu w tokenach
MAKS_TOKENOW = 400                             # maksymalna długość odpowiedzi modelu (num_predict)

# --- Wyszukiwanie -------------------------------------------------------------
K = int(os.getenv("K", "4"))                  # liczba fragmentów w kontekście (top-k)
PROG = float(os.getenv("PROG", "0.43"))       # próg odmowy: score najlepszego trafienia < PROG -> odmowa w kodzie
# PROG=0,43 dobrany w kalibracja.py (52 pytania): środek luki między najsłabszym pytaniem z bazy (0,451)
# a najsilniejszymi ogólnymi pytaniami spoza bazy, które wciąż blokujemy (0,416). Wcześniej (40 pytań): 0,50.
HISTORIA_WYMIAN = 2                            # ile ostatnich wymian (pytanie + odpowiedź) trafia do modelu
WYSZUKIWANIE = os.getenv("WYSZUKIWANIE", "embeddingi")  # "embeddingi" | "bm25" | "hybryda" (R3)
RRF_K = 60                                     # stała w Reciprocal Rank Fusion (wartość z literatury)
RRF_WAGA_BM25 = 0.3                            # waga rankingu BM25 w hybrydzie (najlepsza w eksperymencie R3)
PROMPT_WERSJA = os.getenv("PROMPT", "v4")      # wersja promptu systemowego (historia zmian: prompty.md)
PROMPT_INTENCJE = os.getenv("PROMPT_INTENCJE", "v2")  # wersja promptu klasyfikacji intencji (R6)

# --- Podział na fragmenty ------------------------------------------------------
MAKS_ZNAKOW = 1200        # dłuższe sekcje są dzielone po akapitach / punktach listy

# --- Ścieżki --------------------------------------------------------------------
KATALOG_SUROWE = KATALOG / "dane" / "surowe"
KATALOG_PRZETWORZONE = KATALOG / "dane" / "przetworzone"
PLIK_INDEKSU = KATALOG / "dane" / "indeks.json"
PLIK_KART = KATALOG / "dane" / "karty_klienta" / "karty.json"
KATALOG_ROZMOW = KATALOG / "wyniki" / "rozmowy"
KATALOG_KART = KATALOG / "wyniki" / "karty"

# Dokładny tekst odmowy — ten sam w prompcie systemowym, w kodzie i w ewaluacji.
ODMOWA = "Nie znalazłem tej informacji w dokumentacji."
