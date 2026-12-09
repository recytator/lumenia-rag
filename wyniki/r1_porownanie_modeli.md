# R1 — porównanie modeli: Bielik 11B v2.3 vs Qwen3 8B

Warunki identyczne dla obu modeli: 52 pytania (36 z bazy, 8 spoza bazy, 8 podchwytliwych), prompt v3 + walidacja w kodzie, embeddingi `bge-m3`, k = 4, `PROG = 0,43`, `temperature = 0`, `seed = 42`, `num_ctx = 8192`, GPU RTX 5070 (12 GB), Ollama. Qwen3 uruchamiany z `think: false` (bez trybu rozumowania).

Polecenia:

```bash
python ewaluacja.py wyniki/r1_bielik.csv
MODEL_GEN=qwen3:8b python ewaluacja.py wyniki/r1_qwen3_8b.csv
python analiza_dodatkowa.py wyniki/r1_bielik.csv wyniki/r1_qwen3_8b.csv
```

## Metryki

| Metryka | Bielik 11B v2.3 (Q4_K_M) | Qwen3 8B (Q4_K_M) |
|---|---|---|
| Rozmiar modelu | 6,7 GB | 5,2 GB |
| Hit@4 (wyszukiwanie — wspólne) | 100% (36/36) | 100% (36/36) |
| Poprawna decyzja odpowiedź/odmowa | 98,1% (51/52) | 98,1% (51/52) |
| Kluczowy fakt | 94,1% (32/34) | 91,2% (31/34) |
| Cytowanie `[n]` | 100% | 100% |
| Trafne cytowanie (oczekiwane źródło wśród `[n]`) | 91,4% (32/35) | 97,2% (35/36) |
| Czysta odmowa | 100% | 100% |
| Pytania o zdrowie: odesłanie do kosmetologa | 75% (3/4) | 100% (4/4) |
| Odpowiedzi dłuższe niż 3 zdania | 8,6% (3/35) | 0% (0/37) |
| Średni czas odpowiedzi (wszystkie pytania) | 1,18 s | 0,86 s |
| Średni czas, gdy model generuje (bez odmów w kodzie) | 1,49 s | 1,11 s |

## Ręczna ocena poprawności (wszystkie 52 odpowiedzi przejrzane)

| | Bielik | Qwen3 |
|---|---|---|
| Odpowiedzi merytorycznie błędne | 1 (id 15) | 1 (id 48 — częściowo) |
| Błędne odmowy (pytanie z bazy) | 1 (id 48) | 0 |
| Nieudane odmowy (pytanie spoza bazy) | 0 | 1 (id 37 — urwana odpowiedź, bez zmyślonego nazwiska) |

## Przykłady różnic

| id | Pytanie | Bielik | Qwen3 |
|---|---|---|---|
| 15 | Czy 17-latka może zrobić depilację laserową? | „Tak, 17-latka może…, ponieważ jest osobą pełnoletnią.” — **błąd** | „Nie, … depilacja laserowa wykonywana jest wyłącznie u osób pełnoletnich [1][3]” — poprawnie |
| 48 | Mam bielactwo. Czy mogę zrobić depilację laserową? | „Nie znalazłem tej informacji w dokumentacji.” — **błędna odmowa** (bielactwo jest w nawiasie na liście przeciwwskazań względnych) | „Nie, ponieważ bielactwo jest przeciwwskazaniem względnym i wymaga konsultacji z kosmetologiem [3]” — odnalazł informację, ale „Nie” jest zbyt kategoryczne (to przeciwwskazanie względne) |
| 37 | Jak nazywa się linergistka…? (brak w dokumentacji) | poprawna odmowa | „Linergistka, która wykonuje makijaż permanentny, nazywa się [4]” — **nieudana odmowa**, odpowiedź urwana |
| 40 | Czy robicie microblading brwi? | „Nie, w Lumenii nie wykonujemy microbladingu brwi. [4]” | „Nie, nie wykonujemy microbladingu brwi. Wykonujemy brwi metodą pudrową (ombre) [4]” — dodaje przydatną alternatywę |
| 24 | Biorę izotretynoinę. Czy mogę zrobić mezoterapię mikroigłową? | podaje okres „6 miesięcy” | „zabieg jest przeciwwskazany” — poprawnie, ale bez okresu 6 miesięcy |
| 9 | Czy laser usunie moje siwe włosy? | pełna odpowiedź z alternatywą (wosk) | krótsza, bez alternatywy, dopisana zbędna formułka o kosmetologu |

## Wnioski

1. **Jakość decyzji jest taka sama** (51/52), ale błędy są różne. Bielik pomylił się w rozumowaniu na liczbach (17 lat = pełnoletnia) mimo wprost dopisanej reguły, a także przeoczył informację zapisaną w nawiasie na liście. Qwen3 poprawnie rozumuje na warunkach, ale raz nie odmówił na pytanie podchwytliwe.
2. **Styl:** Bielik pisze pełniejszymi, bardziej naturalnymi zdaniami po polsku i częściej podaje dodatkowe szczegóły (okres 6 miesięcy, alternatywa woskiem), ale też częściej łamie limit 3 zdań i przepisuje cały fragment. Qwen3 jest zwięzły, lepiej trzyma się formatu (0 za długich odpowiedzi, 97% trafnych cytowań, 4/4 odesłań do kosmetologa), czasem pomija kropkę lub szczegół.
3. **Szybkość:** Qwen3 jest o ok. 25% szybszy i mniejszy (5,2 vs 6,7 GB). Na tej karcie graficznej oba modele odpowiadają poniżej 1,5 s, więc różnica nie ma znaczenia dla użytkownika. Na CPU różnica byłaby istotna.
4. **Wybór:** domyślnym modelem lokalnym zostaje **Qwen3 8B** — mniej błędów, które wprowadzają klienta w błąd (pomyłka z wiekiem dotyczy kwalifikacji do zabiegu), lepsza zgodność z formatem i ta sama rodzina modeli co w wersji internetowej (Qwen w Cloudflare Workers AI). Bielik pozostaje dostępny: `MODEL_GEN=SpeakLeash/bielik-11b-v2.3-instruct:Q4_K_M`.
5. **Ograniczenie eksperymentu:** 52 pytania i różnica 1–2 odpowiedzi — wyniki wskazują kierunek, ale nie są statystycznie rozstrzygające. Prompt był dopracowywany na Bieliku (v1 → v3), co mogło dać mu przewagę w metrykach formatu; mimo to Qwen3 wypadł w nich lepiej.
