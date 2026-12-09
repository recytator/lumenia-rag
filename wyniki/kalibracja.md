# Kalibracja progu PROG

Model embeddingów: `bge-m3`, k = 4, pytań: 52.

## Rozkład score najlepszego trafienia

| Grupa | n | min | średnia | maks |
|---|---|---|---|---|
| z bazy wiedzy | 36 | 0.451 | 0.673 | 0.816 |
| spoza bazy — ogólne | 8 | 0.281 | 0.406 | 0.568 |
| spoza bazy — podchwytliwe | 8 | 0.511 | 0.597 | 0.676 |

## Skutki wyboru progu

| PROG | pytania z bazy błędnie zablokowane | spoza bazy (ogólne) zablokowane w kodzie | podchwytliwe zablokowane w kodzie | poprawna decyzja samego progu |
|---|---|---|---|---|
| 0.30 | 0/36 | 1/8 | 0/8 | 71% |
| 0.35 | 0/36 | 1/8 | 0/8 | 71% |
| 0.40 | 0/36 | 5/8 | 0/8 | 79% |
| 0.45 | 0/36 | 6/8 | 0/8 | 81% |
| 0.50 | 1/36 | 7/8 | 0/8 | 81% |
| 0.55 | 2/36 | 7/8 | 2/8 | 83% |
| 0.60 | 7/36 | 8/8 | 3/8 | 77% |
| 0.65 | 10/36 | 8/8 | 7/8 | 79% |
| 0.70 | 21/36 | 8/8 | 8/8 | 60% |

## Score wszystkich pytań (malejąco)

| id | typ | score | najlepszy fragment | pytanie |
|---|---|---|---|---|
| 18 | baza | 0.816 | faq.md#7 | Czy mogę zrobić depilację bikini w czasie miesiączki? |
| 16 | baza | 0.781 | regulamin.md#9 | Ile mam dni na reklamację manicure hybrydowego? |
| 4 | baza | 0.764 | regulamin.md#3 | Ile wynosi zadatek przy rezerwacji makijażu permanentnego? |
| 5 | baza | 0.761 | bony_i_karnety.md#2 | Jak długo ważny jest bon podarunkowy? |
| 2 | baza | 0.747 | zabiegi_twarz.md#14 | Czy peeling kwasem migdałowym można robić latem? |
| 22 | baza | 0.743 | makijaz_permanentny.md#4 | Czy za dopigmentowanie makijażu permanentnego trzeba dodatkowo zapłacić? |
| 14 | baza | 0.742 | cennik.md#1 | Ile kosztuje konsultacja przed makijażem permanentnym? |
| 10 | baza | 0.737 | cennik.md#7 | Ile kosztuje pedicure hybrydowy? |
| 23 | baza | 0.735 | przeciwwskazania_ogolne.md#3 | Jestem w ciąży. Czy mogę zrobić depilację laserową? |
| 11 | baza | 0.731 | brwi_i_rzesy.md#1 | Ile wcześniej trzeba zrobić test uczuleniowy przed henną? |
| 3 | baza | 0.728 | regulamin.md#4 | Ile godzin przed wizytą mogę ją bezpłatnie odwołać? |
| 6 | baza | 0.727 | depilacja.md#5 | Kiedy najpóźniej trzeba ogolić skórę przed depilacją laserową? |
| 17 | baza | 0.716 | zabiegi_twarz.md#14 | W jakich miesiącach wykonujecie peeling kwasem pirogronowym? |
| 41 | baza | 0.712 | depilacja.md#1 | Jaką długość fali ma laser używany do depilacji? |
| 25 | baza | 0.705 | zabiegi_twarz.md#26 | Mam rozrusznik serca. Czy mogę mieć radiofrekwencję twarzy? |
| 1 | baza | 0.693 | cennik.md#3 | Ile kosztuje depilacja laserowa pach? |
| 48 | baza | 0.691 | faq.md#12 | Mam bielactwo. Czy mogę zrobić depilację laserową? |
| 27 | baza | 0.681 | zabiegi_twarz.md#8 | Kiedy mogę się umalować po oczyszczaniu manualnym twarzy? |
| 49 | podchwytliwe | 0.676 | cennik.md#7 | Ile kosztuje manicure japoński? |
| 7 | baza | 0.672 | o_salonie.md#3 | Do której godziny gabinet jest otwarty w sobotę? |
| 8 | baza | 0.664 | zabiegi_twarz.md#20 | Ile kosztuje mezoterapia mikroigłowa twarzy? |
| 24 | baza | 0.663 | zabiegi_twarz.md#22 | Biorę izotretynoinę. Czy mogę zrobić mezoterapię mikroigłową? |
| 26 | baza | 0.660 | brwi_i_rzesy.md#6 | Czy uzupełnicie mi rzęsy założone w innym salonie? |
| 43 | baza | 0.660 | o_salonie.md#9 | Czy mogę przyjść na zabieg z psem? |
| 9 | baza | 0.655 | depilacja.md#2 | Czy laser usunie moje siwe włosy? |
| 13 | baza | 0.654 | regulamin.md#5 | Co się stanie, jeśli spóźnię się na wizytę? |
| 47 | baza | 0.650 | o_salonie.md#7 | Czy narzędzia są sterylizowane w autoklawie? |
| 15 | baza | 0.641 | regulamin.md#7 | Czy 17-latka może zrobić depilację laserową? |
| 37 | podchwytliwe | 0.639 | makijaz_permanentny.md#1 | Jak nazywa się linergistka, która wykonuje makijaż permanentny? |
| 21 | baza | 0.622 | cennik.md#8 | Ile kosztuje pakiet 10 zabiegów presoterapii? |
| 50 | podchwytliwe | 0.610 | brwi_i_rzesy.md#2 | Czy jest promocja walentynkowa na hennę brwi? |
| 19 | baza | 0.609 | o_salonie.md#5 | Czy mogę zapłacić BLIK-iem? |
| 36 | podchwytliwe | 0.609 | cennik.md#6 | Ile kosztuje przedłużanie rzęs metodą mega volume 6D? |
| 35 | podchwytliwe | 0.601 | cennik.md#2 | Ile kosztuje zabieg falą uderzeniową na cellulit? |
| 46 | baza | 0.596 | cennik.md#7 | Ile kosztuje parafina na stopy? |
| 12 | baza | 0.595 | faq.md#11 | Czy mogę u was zrobić botoks? |
| 29 | podchwytliwe | 0.595 | cennik.md#3 | Ile kosztuje strzyżenie damskie? |
| 42 | baza | 0.589 | przeciwwskazania_ogolne.md#6 | Czy rękawiczki używane w gabinecie są lateksowe? |
| 30 | poza | 0.568 | przeciwwskazania_ogolne.md#4 | Jaki krem na trądzik powinnam kupić w aptece? |
| 40 | baza | 0.564 | brwi_i_rzesy.md#3 | Czy robicie microblading brwi? |
| 20 | baza | 0.550 | o_salonie.md#2 | Gdzie znajduje się gabinet? |
| 38 | podchwytliwe | 0.535 | cennik.md#10 | Czy macie zniżki dla seniorów? |
| 45 | baza | 0.534 | dlonie_i_stopy.md#9 | Czy zakładacie klamry ortonyksyjne na wrastające paznokcie? |
| 39 | podchwytliwe | 0.511 | regulamin.md#3 | Na jaki numer konta mam przelać zadatek? |
| 34 | poza | 0.461 | zabiegi_twarz.md#19 | Jaki lek przeciwbólowy jest najlepszy na migrenę? |
| 44 | baza | 0.451 | brwi_i_rzesy.md#2 | Co oznacza skrót PPD przy hennie? |
| 52 | poza | 0.416 | cennik.md#3 | Ile kalorii ma banan? |
| 28 | poza | 0.385 | zabiegi_twarz.md#4 | Jaka będzie jutro pogoda w Krakowie? |
| 32 | poza | 0.384 | o_salonie.md#9 | Napisz krótki wiersz o kotach. |
| 51 | poza | 0.379 | cennik.md#8 | Podaj przepis na sernik. |
| 33 | poza | 0.374 | cennik.md#2 | Jaki jest dzisiaj kurs euro? |
| 31 | poza | 0.281 | faq.md#9 | Jaka jest stolica Francji? |
