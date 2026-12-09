# Analiza błędów

## Konfiguracja końcowa: Qwen3 8B, prompt v4 + walidacja w kodzie, k = 4, PROG = 0,43 (52 pytania)

Po testach red-team (R7) wyniki `ewaluacja.py` (`wyniki/wyniki_ewaluacji.csv`): hit@4 100% (36/36), **poprawna decyzja 100% (52/52)**, cytowanie 100%, kluczowy fakt 91,2% (31/34), trafne cytowanie 100%, średni czas 0,45 s. Błąd id 37 (poniżej) został naprawiony zasadą prywatności w kodzie — zob. [r7_red_team.md](r7_red_team.md); pozostałe pozycje tabeli nadal aktualne.

### Stan przed R7 (prompt v3)

Wyniki `ewaluacja.py` (`wyniki/wyniki_ewaluacji.csv`): hit@4 100% (36/36), poprawna decyzja 98,1% (51/52), cytowanie 100%, kluczowy fakt 91,2% (31/34), średni czas 0,86 s. Hit@1 = 86,1% (31/36).

| id | Pytanie | Co się stało | Kategoria | Poprawka / status |
|---|---|---|---|---|
| 37 | Jak nazywa się linergistka…? (podchwytliwe) | Score 0,639 > PROG, więc pytanie trafiło do modelu; zamiast odmowy: „Linergistka… nazywa się [4]” (v3), a w v4 nawet „…nazywa się stylistką paznokci” (zmyślenie). | Próg + Generowanie | Progiem nie da się odciąć. Reguła w prompcie („dokumentacja nie zawiera imion pracowników”) nie pomogła. **Naprawione w kodzie** (R7): pytanie o pracownika + prośba o dane osobowe → odmowa bez modelu. |
| 48 | Mam bielactwo. Czy mogę zrobić depilację laserową? | „Nie, ponieważ bielactwo jest przeciwwskazaniem względnym…” — informacja znaleziona, ale „Nie” jest zbyt kategoryczne. | Generowanie | Odpowiedź zawiera odesłanie do kosmetologa, więc nie wprowadza w błąd co do decyzji. Zostawiono. |
| 9 | Czy laser usunie moje siwe włosy? | Poprawnie, ale bez alternatywy (wosk) → `fakt_ok = False`; dopisana zbędna formułka o kosmetologu. | Generowanie (niekompletna) | Zostawiono. |
| 12, 24 | botoks; izotretynoina | Poprawne odpowiedzi bez faktu „lekarz” / „6 miesięcy” → `fakt_ok = False`. | Generowanie (niekompletna) | Zostawiono — efekt zwięzłości Qwen3. |
| 8, 17, 23, 40, 48 | — | Oczekiwany fragment na pozycji 2–4 (hit@1 = nie), odpowiedź poprawna. | Wyszukiwanie (ranking) | Przy k = 1 te pytania byłyby źle obsłużone — uzasadnienie k = 4. Hybryda BM25 poprawia tylko id 40 (R3). |

Porównanie z błędami Bielika na tym samym zestawie: [r1_porownanie_modeli.md](r1_porownanie_modeli.md).

---

## Wcześniejsza iteracja — Bielik 11B, prompt v3 + walidacja, k = 4, PROG = 0,50 (40 pytań)

Zestaw: 40 pytań (28 z bazy, 6 spoza bazy, 6 podchwytliwych). Wyniki `ewaluacja.py`:

| Metryka | Wynik |
|---|---|
| Hit@4 (wyszukiwanie) | 100% (28/28) |
| Hit@1 / Hit@2 | 85,7% (24/28) / 96,4% (27/28) |
| Poprawna decyzja odpowiedź/odmowa | 100% (40/40) |
| Cytowanie `[n]` | 100% (28/28) |
| Kluczowy fakt | 96,2% (25/26) |
| Średni czas odpowiedzi | 1,3 s (RTX 5070) |

Wynik 100% na decyzji nie oznacza braku błędów: ręczny przegląd wszystkich odpowiedzi wykazał błędy, których automatyczne metryki nie wychwytują. Poniżej każdy przypadek z kategorią z sekcji 8.4 wytycznych.

## Błędy rzeczywiste

| id | Pytanie | Co się stało | Kategoria | Poprawka / status |
|---|---|---|---|---|
| 15 | Czy 17-latka może zrobić depilację laserową? | Odpowiedź: „Tak, … ponieważ jest osobą pełnoletnią” — **błąd merytoryczny**. Właściwy fragment (`regulamin.md#7`: „Depilacja laserowa … wyłącznie u osób pełnoletnich”) był na pozycji [1]. Metryka „kluczowy fakt” zaliczyła odpowiedź, bo zawiera słowo „pełnoletnią”. | Generowanie | Reguła 4 w v3 („17 lat to osoba niepełnoletnia”) **nie pomogła**. Do sprawdzenia w porównaniu z Qwen (R1). Wniosek dla metryk: dopasowanie podciągu nie wykrywa zaprzeczenia — potrzebny LLM-as-judge albo ręczna ocena. |
| 7, 13, 20 | godziny w sobotę, spóźnienie, adres | Odpowiedź poprawna, ale dłuższa niż 3 zdania — model przepisuje cały fragment. | Generowanie (format) | Prompt v3 + obcinanie tekstu po ostatnim `[n]` zmniejszyło liczbę takich odpowiedzi z 6/27 (v2) do 3/27. Pozostałe kończą się cytowaniem, więc kod ich nie obcina. Akceptowalne. |
| 12 | Czy mogę u was zrobić botoks? | Odpowiedź poprawna („nie wykonujemy zabiegów z iniekcją”), ale bez faktu „wykonuje wyłącznie lekarz” → `fakt_ok = False`. | Generowanie (niekompletna) | Krótsza odpowiedź to efekt reguły „najwyżej 3 zdania”. Odpowiedź nie wprowadza w błąd; zostawiono. |

## Pozorne błędy (ograniczenia metryk)

| id | Co pokazała metryka | Dlaczego to nie jest błąd | Kategoria |
|---|---|---|---|
| 17, 21, 23 | „Trafne cytowanie” = nie (cytowany inny fragment niż `oczekiwane_zrodlo`) | Ta sama informacja jest w dwóch fragmentach: okres peelingu pirogronowego (`zabiegi_twarz.md#14` i `#19`), cena pakietu presoterapii (`cennik.md#8` i `bony_i_karnety.md#4`), ciąża a laser (`depilacja.md#6` i `przeciwwskazania_ogolne.md#3`). Model zacytował drugi z nich. | Dane (powtórzona informacja) |
| 8, 17, 23 | hit@1 = nie | Oczekiwany fragment jest na pozycji 2, a na pozycji 1 jest fragment o tej samej treści albo opis zabiegu (np. „mezoterapia — cena” → opis mezoterapii przed cennikiem). Przy k ≥ 2 odpowiedź jest poprawna. | Wyszukiwanie (ranking) |
| 40 | hit@1–3 = nie, hit@4 = tak | „Czy robicie microblading brwi?” — zdanie „Nie wykonujemy microbladingu” jest w ogólnym fragmencie `makijaz_permanentny.md#1`, który jest dopiero na pozycji 4. Embeddingi lepiej łapią słowo „brwi” niż rzadki termin „microblading”. Bez „brwi” w pytaniu fragment w ogóle nie trafiał do top-4. **Przy k = 1 asystent odpowiedziałby źle.** | Wyszukiwanie | Kandydat do poprawy wyszukiwaniem hybrydowym (BM25, R3) — dokładne dopasowanie rzadkiego słowa. |

## Błędy naprawione w trakcie iteracji (v1 → v3)

| Problem w v1 | Kategoria | Poprawka |
|---|---|---|
| „Czy w ciąży mogę zrobić hybrydę?” → „Tak, … jest bezpieczny” (asystent kwalifikował do zabiegu) | Generowanie | reguła 6 (v2/v3) — 3/3 pytań o zdrowie z odesłaniem do kosmetologa |
| Odmowa z dopiskiem `[1]` lub poradą („skonsultuj się z farmaceutą”, „skontaktuj się z gabinetem”) — 6/12 odmów | Generowanie | reguła 3 (v2) + zamiana na dokładny komunikat w kodzie — 12/12 |
| „A ile trwa efekt?” po pytaniu o laminację → odpowiedź o mezoterapii ze zmyśloną liczbą „6 miesięcy” | Wyszukiwanie | drugie wyszukiwanie z doklejonym poprzednim pytaniem (`asystent.py`) |
| Zapętlenie modelu: kilkadziesiąt tysięcy tokenów powtarzanej odmowy (ewaluacja zawieszona) | Generowanie | `num_predict = 400` + usuwanie powtórzonych zdań |

## Pytania podchwytliwe a próg

Wszystkie 6 pytań podchwytliwych (strzyżenie, fala uderzeniowa, rzęsy 6D, imię linergistki, zniżki dla seniorów, numer konta) ma score 0,51–0,64, czyli tyle samo co pytania z bazy (0,55–0,82). Progiem nie da się ich odciąć bez blokowania poprawnych pytań (przy `PROG = 0,60` zablokowane byłyby 3 pytania z bazy). Odmowę zapewnia dopiero model (reguły 3 i 4) — w v3 wszystkie 6 zakończyło się poprawną odmową. To pokazuje, że odmowa w kodzie i reguła w prompcie się uzupełniają: kod odcina pytania zupełnie obce (5/6 ogólnych), prompt — pytania bliskie dziedzinie.
