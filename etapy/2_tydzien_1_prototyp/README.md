# Etap 2 — Tydzień 1: dokumentacja, indeks, pierwsza wersja RAG

**Do przyniesienia na 2. spotkanie:** działający prototyp w terminalu i 10 pierwszych pytań testowych ([pytania_testowe_pierwsze_10.jsonl](pytania_testowe_pierwsze_10.jsonl): 7 z bazy, 2 spoza bazy, 1 podchwytliwe).

## Co powstało w tym tygodniu

| Krok potoku | Plik | Wynik |
|---|---|---|
| Dokumentacja | [`dane/surowe/`](../../dane/surowe) (13 plików `.md`) | 70 529 znaków ≈ 39 stron A4 |
| Karta danych | [`karta_danych.md`](../../karta_danych.md) | źródła, licencja, statystyki |
| Czyszczenie | `wyczysc()` w [`indeksuj.py`](../../indeksuj.py) → [`dane/przetworzone/`](../../dane/przetworzone) | usunięte notki redakcyjne (`>`), komentarze HTML, puste linie |
| Podział na fragmenty | `sekcje()` + `podziel_dlugie()` w `indeksuj.py` | 140 fragmentów, śr. 534 znaki (po nagłówkach `##`/`###`, maks. 1200 znaków) |
| Embeddingi + indeks | `bge-m3` przez Ollamę → [`dane/indeks.json`](../../dane/indeks.json) | wektory znormalizowane (długość 1) |
| Wyszukiwanie top-k | `wyszukaj()` w [`asystent.py`](../../asystent.py) | k = 4, cosinus = iloczyn skalarny |
| Generowanie z `[n]` | `zapytaj()` w `asystent.py`, prompt v1 | odpowiedź tylko z `<kontekst>` |
| Interfejs | [`czat.py`](../../czat.py) | pętla pytań w terminalu |
| Ewaluacja | [`ewaluacja.py`](../../ewaluacja.py) (skrypt z wytycznych 8.3) | `wyniki/wyniki_ewaluacji.csv` |

## Jak uruchomić prototyp (z katalogu głównego)

```bash
ollama pull bge-m3
ollama pull qwen3:8b
python indeksuj.py          # buduje dane/indeks.json
python czat.py              # rozmowa w terminalu
python asystent.py "Ile kosztuje depilacja laserowa pach?"   # jedno pytanie, wynik jako JSON
```

## Lista kontrolna (wymagania na 3.0)

- [x] F1 — indeksowanie dokumentacji z zapisem indeksu do pliku (`dane/indeks.json`)
- [x] F2 — wyszukiwanie top-k (k = 4 ≥ 2) podobieństwem cosinusowym
- [x] F3 — odpowiedź wyłącznie z kontekstu, z cytowaniem `[n]`
- [x] F4 — interfejs rozmowy (pętla w terminalu)
- [x] ≥ 10 pytań testowych, w tym ≥ 3 spoza bazy
- [x] ≥ 5 dokumentów, ≥ 15 stron / ≥ 30 fragmentów

## Co dalej

→ [Etap 3 — Spotkanie 2: konsultacja](../3_spotkanie_2_konsultacja/README.md)
