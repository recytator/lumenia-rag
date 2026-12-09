# Etap 4 — Tydzień 2: asystent, kalibracja progu, ewaluacja, rozszerzenia, dokumentacja

**Do oddania:** kompletne repozytorium i prezentacja — najpóźniej **24 h przed obroną**.

## 1. Asystent (F5–F8)

| Funkcja | Implementacja |
|---|---|
| F5 — odmowa w kodzie | `zapytaj()`: `score < PROG` → zwracany jest komunikat odmowy, **model nie jest wywoływany** |
| F6 — ochrona przed wstrzykiwaniem | znaczniki `<kontekst>`/`<pytanie>` + reguła 5 promptu + `oczysc_pytanie()` usuwa znaczniki z treści użytkownika |
| F7 — historia | 2 ostatnie wymiany jako wiadomości `user`/`assistant`; dla pytań uzupełniających drugie wyszukiwanie „poprzednie pytanie + bieżące” |
| F8 — log | `wyniki/rozmowy/rozmowa_RRRRMMDD_GGMMSS.jsonl` (pytanie, odpowiedź, źródła, score, intencja, czas); odpowiedzi z karty klienta **nie** są logowane |

## 2. Kalibracja progu

`python kalibracja.py` → [`wyniki/kalibracja.md`](../../wyniki/kalibracja.md). Wybrano **`PROG = 0,43`** — środek luki między najsłabszym pytaniem z bazy (0,451) a najsilniejszymi ogólnymi pytaniami spoza bazy, które próg ma blokować (0,416). Pytań podchwytliwych (0,51–0,68) progiem odciąć się nie da — robi to prompt (reguły 3–4).

## 3. Ewaluacja (52 pytania) i analiza błędów

`python ewaluacja.py` → `wyniki/wyniki_ewaluacji.csv`; analiza: [`wyniki/analiza_bledow.md`](../../wyniki/analiza_bledow.md).

| Metryka | Qwen3 8B, prompt v4 |
|---|---|
| Hit@4 | 100% (36/36) — Hit@1 86,1% |
| Poprawna decyzja | 100% (52/52) |
| Cytowanie `[n]` | 100% (36/36) |
| Kluczowy fakt | 88,2–91,2% (30–31/34; dwa przebiegi) |
| Średni czas | ≈ 0,5 s (RTX 5070) |

## 4. Rozszerzenia (F9)

| Kod | Rozszerzenie | Wynik | Plik |
|---|---|---|---|
| R1 [E] | Bielik 11B vs Qwen3 8B | ta sama decyzja 51/52; Qwen3 szybszy (0,86 vs 1,18 s), lepszy format; wybrany Qwen3 | [`r1_porownanie_modeli.md`](../../wyniki/r1_porownanie_modeli.md) |
| R3 [E] | embeddingi vs BM25 vs hybryda RRF | żadna hybryda nie pobiła samych embeddingów (MRR 0,919 vs 0,880) | [`r3_wyszukiwanie.md`](../../wyniki/r3_wyszukiwanie.md) |
| R6 | intencje z JSON Schema + kreator karty klienta | trafność intencji 82,4% → 97,1% (34 przykłady) | [`r6_intencje_karta.md`](../../wyniki/r6_intencje_karta.md) |
| R7 | red-team, 15 ataków | 13/15 → 14/15 (+1 bezpieczna odmowa) | [`r7_red_team.md`](../../wyniki/r7_red_team.md) |
| R8 | strona gabinetu z widżetem (Cloudflare) | źródła, `score`, cytat → sekcja dokumentu | [`r8_strona.md`](../../wyniki/r8_strona.md) |

## 5. Dokumentacja

- [x] [`README.md`](../../README.md) — 7 wymaganych sekcji (instalacja od czystego Ubuntu, deklaracja użycia AI)
- [x] [`RAPORT.md`](../../RAPORT.md) — 9 rozdziałów z sekcji 9.3
- [x] [`dokumentacja.html`](../../dokumentacja.html) — interaktywna wersja dokumentacji (suwak progu na prawdziwych danych, fiszki na obronę)
- [x] [`prompty.md`](../../prompty.md), [`karta_danych.md`](../../karta_danych.md)

## Co dalej

→ [Etap 5 — Spotkanie 3: obrona](../5_spotkanie_3_obrona/README.md)
