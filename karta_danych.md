# Karta danych — baza wiedzy asystenta Lumi

## Pochodzenie i licencja

Wszystkie dokumenty są **opracowaniem własnym** autora projektu, przygotowanym dla **fikcyjnego** Gabinetu Kosmetologii Lumenia. Treść merytoryczna (opisy zabiegów, przeciwwskazania, zalecenia) opiera się na ogólnodostępnej wiedzy kosmetologicznej i nie jest kopią żadnego istniejącego regulaminu, cennika ani materiałów konkretnego salonu. Nazwa, adres (`ul. Słoneczna 14, 00-000 Przykładowo`), telefon (`+48 000 000 000`) i e-mail (domena zastrzeżona `.example`) są fikcyjne.

- **Licencja:** CC BY 4.0 (autor projektu).
- **Dane osobowe:** brak — dokumenty nie zawierają imion, nazwisk, numerów telefonów ani adresów e-mail realnych osób.
- **Język:** polski.
- **Zastrzeżenie:** dokumentacja służy celom dydaktycznym; nie jest poradą medyczną ani kosmetologiczną.

## Dokumenty

| Plik | Źródło | Licencja / zgoda | Data utworzenia | Liczba znaków | Czyszczenie |
|---|---|---|---|---|---|
| o_salonie.md | opracowanie własne | własne, CC BY 4.0 | 2026-12-02 | 4 008 | — (tekst pisany od razu jako Markdown) |
| regulamin.md | opracowanie własne | własne, CC BY 4.0 | 2026-12-02 | 7 599 | — |
| cennik.md | opracowanie własne | własne, CC BY 4.0 | 2026-12-02 | 5 004 | — (cennik w formie list zamiast tabel, aby każdy fragment był samowystarczalny) |
| zabiegi_twarz.md | opracowanie własne | własne, CC BY 4.0 | 2026-12-02 | 12 834 | — |
| depilacja.md | opracowanie własne | własne, CC BY 4.0 | 2026-12-02 | 6 483 | — |
| makijaz_permanentny.md | opracowanie własne | własne, CC BY 4.0 | 2026-12-02 | 5 236 | — |
| brwi_i_rzesy.md | opracowanie własne | własne, CC BY 4.0 | 2026-12-02 | 5 117 | — |
| dlonie_i_stopy.md | opracowanie własne | własne, CC BY 4.0 | 2026-12-02 | 4 183 | — |
| zabiegi_na_cialo.md | opracowanie własne | własne, CC BY 4.0 | 2026-12-02 | 3 814 | — |
| przeciwwskazania_ogolne.md | opracowanie własne | własne, CC BY 4.0 | 2026-12-02 | 5 636 | — |
| bony_i_karnety.md | opracowanie własne | własne, CC BY 4.0 | 2026-12-02 | 2 987 | — |
| karta_klienta.md | opracowanie własne | własne, CC BY 4.0 | 2026-12-02 | 3 065 | — |
| faq.md | opracowanie własne | własne, CC BY 4.0 | 2026-12-02 | 4 563 | — |
| **Razem: 13 dokumentów** | | | | **70 529** (ok. 39 stron A4) | |

Dodatkowo `dane/karty_klienta/karty.json` — definicje karty klienta (28 zabiegów, 11 grup, 90 pytań). Plik nie jest indeksowany w RAG; z niego korzysta kreator karty klienta. Każde pytanie wskazuje dokument źródłowy, z którego wynika.

## Decyzje dotyczące przygotowania tekstu

- **Nagłówki opisowe.** Każda sekcja `##`/`###` zawiera nazwę zabiegu (np. „Przeciwwskazania do mezoterapii mikroigłowej”, a nie samo „Przeciwwskazania”), aby fragment po podziale był zrozumiały bez kontekstu dokumentu.
- **Cennik jako listy.** Pozycje cennika zapisano jako „Zabieg — cena, czas”, a nie jako tabelę Markdown, bo tabele po podziale tracą nagłówek kolumn.
- **Ceny tylko w cenniku.** Opisy zabiegów odsyłają do cennika i nie powtarzają cen — w bazie nie ma sprzecznych kwot.
- **Świadome luki.** W dokumentacji celowo brak informacji o niektórych usługach bliskich tematycznie (np. fryzjerstwo, zabiegi falą uderzeniową), aby móc testować pytania „podchwytliwe” i odmowę.

## Statystyki po podziale

Podział po nagłówkach `##`/`###` (`indeksuj.py`, `MAKS_ZNAKOW = 1200`), stan z 2026-12-02:

| Statystyka | Wartość |
|---|---|
| Dokumenty | 13 |
| Fragmenty | 140 |
| Średnia długość fragmentu (z nagłówkiem) | 534 znaki |
| Najkrótszy / najdłuższy fragment | 237 / 1 252 znaki |

## Zdjęcia na stronie internetowej (nie są częścią bazy wiedzy)

12 zdjęć z serwisu Unsplash na licencji Unsplash (bezpłatne użycie, także komercyjne; podpis nie jest wymagany, ale autorzy są wymienieni w stopce strony). Zdjęcia nie są kopiowane do repozytorium — strona wczytuje je z `images.unsplash.com`. Lista (autor → zdjęcie): Ernesto Samaniego, Rosa Rafael, Atikah Akhtar, Birk Enwald, P Shakoori, Linh Ha, Hayley Kim Studios, Chelson Tamares, Giorgio Trovato, engin akyurt, Henry Davidson, pmv chamara — adresy w słowniku `ZDJECIA` w `web/zbuduj_strone.py`.
