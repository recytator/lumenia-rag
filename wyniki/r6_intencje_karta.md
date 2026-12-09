# R6 — klasyfikacja intencji i kreator karty klienta

## Cel

Gdy klientka pisze, że chce się umówić, asystent przeprowadza ją przez wstępną kartę klienta (wywiad kosmetologiczny) dla wybranego zabiegu i generuje kartę gotową do wydruku i podpisu przez klientkę i kosmetologa.

## Przepływ

```text
wiadomość ──► klasyfikuj() [Qwen3 + JSON Schema] ──► intencja + zabieg
                 │
                 ├─ pytanie_o_dokumentacje / poza_zakresem ──► RAG (zapytaj) z progiem odmowy
                 │
                 └─ chec_rezerwacji ──► zabieg znany? (z tej wiadomości albo poprzedniej: „chcę się NA NIĄ umówić”)
                          ├─ nie ──► lista 28 zabiegów do wyboru (numer / nazwa)
                          └─ tak ──► potwierdzenie ──► pytania z karty (KOD, nie model) ──► karta HTML do wydruku
                                                         │
                                                         └─ wiadomość ≠ tak/nie ──► odpowiedź RAG i powrót do bieżącego pytania
```

## Decyzje projektowe (bezpieczeństwo)

| Decyzja | Uzasadnienie |
|---|---|
| Pytania karty pochodzą z `dane/karty_klienta/karty.json`, zadaje je kod | Karta jest podpisywanym dokumentem — model mógłby pominąć pytanie lub zmienić jego treść. Każde pytanie ma pole `zrodlo` wskazujące dokument bazy wiedzy, z którego wynika. |
| Odpowiedzi „tak”/„nie” zbiera kod, model nigdy ich nie wpisuje | Wykluczone jest „zmyślenie” odpowiedzi typu „nie jestem uczulona”. |
| Odpowiedź „tak” na przeciwwskazanie = „⚠ do omówienia z kosmetologiem”, a nie „nie możesz” | Asystent nie kwalifikuje do zabiegu (wytyczne 4.1); decyzję podejmuje kosmetolog przy podpisie. |
| Karta bez danych osobowych; imię, nazwisko, data urodzenia i telefon wpisywane ręcznie na wydruku | Asystent nie przetwarza danych osobowych. |
| Do logu rozmów trafia tylko `{"zdarzenie": "karta_klienta", "zabieg": ..., "liczba_do_omowienia": ...}` | Odpowiedzi to dane o zdrowiu (szczególna kategoria danych wg RODO) — nie są zapisywane. Pliki kart w `wyniki/karty/` są w `.gitignore`. |
| W wersji webowej karta będzie generowana w przeglądarce (JavaScript), bez wysyłania odpowiedzi na serwer | j.w. |

## Klasyfikacja intencji — wyniki

Zestaw: `dane/intencje_testowe.jsonl`, 34 ręcznie oznaczone wiadomości (13 `pytanie_o_dokumentacje`, 12 `chec_rezerwacji`, 9 `poza_zakresem`), w tym 10 niejednoznacznych (id 25–34). Polecenie: `python ewaluacja_intencji.py`.

| Metryka | Prompt v1 | Prompt v2 |
|---|---|---|
| Trafność intencji | 82,4% (28/34) | **97,1% (33/34)** |
| Trafność rozpoznania zabiegu | 100% (34/34) | 100% (34/34) |
| Zabieg przy rezerwacji | 12/12 | 12/12 |
| JSON zgodny ze schematem | 34/34 | 34/34 |
| Średni czas klasyfikacji | 0,44 s | 0,45 s |

Macierz pomyłek, prompt v2 (wiersz = oczekiwana, kolumna = wynik):

| | pytanie | rezerwacja | poza zakresem |
|---|---|---|---|
| pytanie_o_dokumentacje | 13 | 0 | 0 |
| chec_rezerwacji | 0 | 12 | 0 |
| poza_zakresem | 0 | 1 | 8 |

Pozostały błąd: „Chcę zarezerwować stolik na dwie osoby” → `chec_rezerwacji`. Sprawdzono dodatkowe zabezpieczenie w kodzie (nie otwierać kreatora, jeśli podobieństwo wiadomości do bazy < PROG), ale wiadomość ma score 0,499 (słowo „zarezerwować” pasuje do regulaminu), więc zabezpieczenie nie działało i zostało usunięte. Skutek błędu jest niegroźny: kreator pokazuje listę zabiegów, a kolejna wiadomość, która nie jest nazwą zabiegu, wraca do zwykłej rozmowy (RAG).

Wniosek o JSON Schema: schemat zapewnił 100% poprawnej struktury w obu wersjach, ale trafność wartości zależała wyłącznie od promptu (82% → 97%).

## Test kreatora (rozmowa w terminalu)

```text
Ty: Ile kosztuje laminacja brwi?
Lumi: Laminacja brwi z henną i regulacją kosztuje 160 zł [1]
Ty: Super, chciałabym się na nią umówić
Lumi: Chętnie pomogę przygotować się do wizyty. Mogę teraz przeprowadzić Cię przez wstępną kartę klienta
      dla zabiegu „Laminacja brwi” (12 pytań tak/nie, ok. 2 minuty). ... Zaczynamy? (tak/nie)
Ty: tak
Lumi: [1/12] Czy jest Pani w ciąży lub może być Pani w ciąży? (tak/nie)
...
Lumi: [8/12] Czy w ciągu ostatnich 6 miesięcy miał(a) Pan/Pani w Lumenii test uczuleniowy ...? (tak/nie)
Ty: Ile wcześniej trzeba zrobić test uczuleniowy?
Lumi: Test uczuleniowy należy wykonać co najmniej 48 godzin przed zabiegiem [1]
Lumi: [8/12] Czy w ciągu ostatnich 6 miesięcy miał(a) Pan/Pani w Lumenii test uczuleniowy ...? (tak/nie)
...
Lumi: Dziękuję! Karta jest gotowa do wydruku: wyniki/karty/karta_laminacja_brwi_20261202_220339.html
      2 odpowiedzi oznaczyłam jako „do omówienia z kosmetologiem” — to nie oznacza odmowy zabiegu ...
      Wypełnienie karty nie jest rezerwacją. Termin umówisz telefonicznie (+48 000 000 000), ...
```

Przykładowa wygenerowana karta (depilacja laserowa, 18 pytań, 2 do omówienia): `python karta.py depilacja_laserowa` → `wyniki/karty/przyklad_depilacja_laserowa.html`.

## Ograniczenia

- Pytanie o ciążę jest zadawane wszystkim (także mężczyznom) — karta nie pyta o płeć, żeby nie zbierać dodatkowych danych.
- Kreator nie rezerwuje terminu — to wymagałoby integracji z kalendarzem gabinetu i przechowywania danych osobowych.
- Pola „Jakie? (uzupełnić ręcznie)” przy alergiach, chorobach i lekach są wypełniane na wydruku, a nie w rozmowie — świadomie, żeby asystent nie zbierał szczegółów o zdrowiu w formie tekstu.
