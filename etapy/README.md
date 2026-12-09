# Etapy projektu wg harmonogramu

Projekt jest podzielony na 5 etapów z sekcji 2 wytycznych. Każdy folder zawiera **to, co oddaje się lub przynosi na dany termin**, oraz listę kontrolną z odnośnikami do plików.

> **Dlaczego kod nie jest rozrzucony po folderach etapów?** Wytyczne (sekcja 9.1) wymagają jednej struktury repozytorium (`asystent.py`, `czat.py`, `dane/`, `wyniki/` … w katalogu głównym), a prowadzący ma uruchomić projekt na czystym Ubuntu **tylko na podstawie README**. Skrypty importują się nawzajem (`konfiguracja.py`, `llm.py`, `asystent.py`), więc rozdzielenie ich na foldery zepsułoby uruchamianie. Dlatego kod i dane zostały w katalogu głównym, a foldery etapów zbierają dokumenty etapowe i wskazują, które pliki powstały w danym etapie.

| # | Folder | Termin | Co się oddaje | Stan |
|---|---|---|---|---|
| 1 | [1_spotkanie_1_start](1_spotkanie_1_start/README.md) | Spotkanie 1 (+24 h) | karta projektu | ✅ |
| 2 | [2_tydzien_1_prototyp](2_tydzien_1_prototyp/README.md) | Tydzień 1 | dane, indeks, prototyp RAG w terminalu, 10 pierwszych pytań testowych | ✅ |
| 3 | [3_spotkanie_2_konsultacja](3_spotkanie_2_konsultacja/README.md) | Spotkanie 2 | prototyp + wstępne wyniki (lub obrona w terminie wcześniejszym) | ✅ |
| 4 | [4_tydzien_2_rozbudowa](4_tydzien_2_rozbudowa/README.md) | Tydzień 2 | asystent, kalibracja, ewaluacja, rozszerzenia, dokumentacja | ✅ |
| 5 | [5_spotkanie_3_obrona](5_spotkanie_3_obrona/README.md) | Spotkanie 3 (materiały 24 h wcześniej) | prezentacja, demonstracja, odpowiedzi na pytania | ✅ |

## Mapa plików → etap, w którym powstały

| Plik / katalog | Etap |
|---|---|
| `etapy/1_spotkanie_1_start/karta_projektu.md` | 1 |
| `dane/surowe/`, `dane/przetworzone/`, `karta_danych.md` | 2 |
| `konfiguracja.py`, `llm.py`, `indeksuj.py`, `dane/indeks.json` | 2 |
| `asystent.py` (wersja 1: wyszukiwanie + generowanie), `czat.py` (pętla w terminalu) | 2 |
| `ewaluacja.py`, `dane/pytania_testowe.jsonl` (pierwsze 10 → 52 pytania) | 2 → 4 |
| `kalibracja.py`, `wyniki/kalibracja.md` (PROG) | 3 → 4 |
| `prompty.md` (v1 → v4), `analiza_dodatkowa.py`, `wyniki/porownanie_promptow.md` | 3 → 4 |
| `bm25.py`, `eksperyment_wyszukiwanie.py`, `wyniki/r3_wyszukiwanie.md` (R3) | 4 |
| `wyniki/r1_porownanie_modeli.md` (R1) | 4 |
| `intencje.py`, `karta.py`, `ewaluacja_intencji.py`, `dane/karty_klienta/` (R6) | 4 |
| `red_team.py`, `dane/ataki_red_team.jsonl`, `wyniki/r7_red_team.md` (R7) | 4 |
| `web/` (strona + API na Cloudflare), `wyniki/r8_strona.md`, `screeny/` (R8) | 4 |
| `wyniki/analiza_bledow.md` | 4 |
| `README.md`, `RAPORT.md`, `dokumentacja.html` | 4 → 5 |
| `prezentacja.html`, `prezentacja.pdf`, `etapy/5_spotkanie_3_obrona/` | 5 |
