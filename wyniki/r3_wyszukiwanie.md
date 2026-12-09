# R3 — wyszukiwanie: embeddingi vs BM25 vs hybryda

Pytania z bazy wiedzy: 36. Embeddingi: `bge-m3`. RRF k = 60.

| Metoda | hit@1 | hit@2 | hit@4 | MRR |
|---|---|---|---|---|
| embeddingi | 86.1% (31/36) | 94.4% | 100.0% (36/36) | 0.919 |
| BM25 (pełne słowa) | 50.0% (18/36) | 66.7% | 77.8% (28/36) | 0.629 |
| BM25 (prefiks 6 liter) | 61.1% (22/36) | 80.6% | 91.7% (33/36) | 0.747 |
| hybryda RRF 1:1 | 77.8% (28/36) | 91.7% | 91.7% (33/36) | 0.857 |
| hybryda RRF 1:0,5 | 80.6% (29/36) | 88.9% | 94.4% (34/36) | 0.874 |
| hybryda RRF 1:0,3 | 80.6% (29/36) | 88.9% | 100.0% (36/36) | 0.880 |
| hybryda liniowa α=0,8 | 75.0% (27/36) | 88.9% | 100.0% (36/36) | 0.856 |

## Pytania, w których pozycja oczekiwanego fragmentu się różni

| id | pytanie | embeddingi | BM25 (pełne słowa) | BM25 (prefiks 6 liter) | hybryda RRF 1:1 | hybryda RRF 1:0,5 | hybryda RRF 1:0,3 | hybryda liniowa α=0,8 |
|---|---|---|---|---|---|---|---|---|
| 1 | Ile kosztuje depilacja laserowa pach? | 1 | 4 | 2 | 1 | 1 | 1 | 1 |
| 7 | Do której godziny gabinet jest otwarty w sobotę? | 1 | 1 | 2 | 1 | 1 | 1 | 1 |
| 8 | Ile kosztuje mezoterapia mikroigłowa twarzy? | 2 | 2 | 3 | 2 | 2 | 2 | 2 |
| 9 | Czy laser usunie moje siwe włosy? | 1 | 3 | 3 | 1 | 1 | 1 | 3 |
| 10 | Ile kosztuje pedicure hybrydowy? | 1 | 2 | 2 | 1 | 1 | 1 | 1 |
| 13 | Co się stanie, jeśli spóźnię się na wizytę? | 1 | 7 | 1 | 1 | 1 | 1 | 1 |
| 14 | Ile kosztuje konsultacja przed makijażem permanentnym? | 1 | 1 | 3 | 1 | 1 | 1 | 1 |
| 15 | Czy 17-latka może zrobić depilację laserową? | 1 | 97 | 24 | 9 | 7 | 4 | 3 |
| 16 | Ile mam dni na reklamację manicure hybrydowego? | 1 | 1 | 2 | 2 | 1 | 1 | 2 |
| 17 | W jakich miesiącach wykonujecie peeling kwasem pirogronowym? | 2 | 3 | 4 | 2 | 2 | 2 | 2 |
| 21 | Ile kosztuje pakiet 10 zabiegów presoterapii? | 1 | 3 | 2 | 1 | 1 | 1 | 1 |
| 22 | Czy za dopigmentowanie makijażu permanentnego trzeba dodatkowo zapłacić? | 1 | 2 | 1 | 1 | 1 | 1 | 1 |
| 23 | Jestem w ciąży. Czy mogę zrobić depilację laserową? | 2 | 41 | 13 | 6 | 3 | 3 | 3 |
| 24 | Biorę izotretynoinę. Czy mogę zrobić mezoterapię mikroigłową? | 1 | 133 | 1 | 1 | 1 | 1 | 1 |
| 26 | Czy uzupełnicie mi rzęsy założone w innym salonie? | 1 | 2 | 1 | 1 | 1 | 1 | 1 |
| 40 | Czy robicie microblading brwi? | 4 | 14 | 1 | 2 | 3 | 3 | 1 |
| 41 | Jaką długość fali ma laser używany do depilacji? | 1 | 2 | 1 | 1 | 1 | 1 | 1 |
| 43 | Czy mogę przyjść na zabieg z psem? | 1 | 102 | 102 | 15 | 6 | 4 | 3 |
| 45 | Czy zakładacie klamry ortonyksyjne na wrastające paznokcie? | 1 | 42 | 1 | 1 | 1 | 1 | 1 |
| 46 | Ile kosztuje parafina na stopy? | 1 | 2 | 2 | 1 | 1 | 1 | 2 |
| 48 | Mam bielactwo. Czy mogę zrobić depilację laserową? | 3 | 10 | 2 | 2 | 2 | 2 | 2 |

## Wnioski

1. **Żaden wariant hybrydy nie jest lepszy od samych embeddingów** na tym zestawie. `bge-m3` osiąga hit@1 = 86,1% i hit@4 = 100%; najlepsza hybryda (ważone RRF 1:0,3) ma hit@4 = 100%, ale hit@1 = 80,6% i niższe MRR (0,880 vs 0,919).
2. **BM25 sam w sobie jest słaby** dla pytań klientów, bo słowa w pytaniu rzadko pokrywają się ze słowami w dokumentacji („z psem” vs „psów asystujących”, „17-latka” vs „pełnoletnich”, „jestem w ciąży” vs „ciąża”). Przy pytaniach o zdrowie BM25 spycha właściwy fragment nawet na pozycję 13–41.
3. **Fleksja języka polskiego ma duże znaczenie dla BM25:** obcięcie słów do 6 pierwszych liter (prosty stemming) podnosi hit@1 z 50,0% do 61,1%, a hit@4 z 77,8% do 91,7%.
4. **Gdzie hybryda pomaga:** rzadkie terminy, których embeddingi „nie czują”: „microblading” (pozycja 4 → 1 w BM25 i w hybrydzie liniowej), „bielactwo” (3 → 2). To dokładnie przypadek z analizy błędów (id 40), dla którego eksperyment został zaplanowany.
5. **Gdzie hybryda szkodzi:** pytania opisowe, w których BM25 trafia w fragmenty z tymi samymi słowami, ale o czymś innym (id 15, 23, 43). Równa waga obu rankingów (RRF 1:1) obniża hit@4 do 91,7%; zmniejszenie wagi BM25 do 0,3 usuwa tę stratę, ale nie daje zysku netto.
6. **Decyzja:** domyślnie `WYSZUKIWANIE = "embeddingi"`. Hybryda (ważone RRF, `RRF_WAGA_BM25 = 0,3`) jest dostępna przez `WYSZUKIWANIE=hybryda`. Uwaga metodologiczna: wagi dobrano na tym samym zestawie, na którym są mierzone (brak osobnego zbioru walidacyjnego), więc wynik najlepszego wariantu jest raczej optymistyczny.
7. Próg `PROG` jest liczony zawsze z podobieństwa cosinusowego (najlepszy fragment w całej bazie), niezależnie od metody rankingu — dlatego zmiana metody wyszukiwania nie wymaga ponownej kalibracji progu.
