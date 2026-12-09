# Etap 5 — Spotkanie 3: obrona (termin podstawowy)

**Materiały:** archiwum lub link do repozytorium najpóźniej **24 h przed obroną**.

## Przebieg (15 minut)

| Część | Czas | Materiał |
|---|---|---|
| Prezentacja | 7 min | [`prezentacja.pdf`](../../prezentacja.pdf) (10 slajdów; źródło [`prezentacja.html`](../../prezentacja.html) — w przeglądarce strzałki ←/→, `F` pełny ekran) |
| Demonstracja na żywo | 3 min | [scenariusz_demo.md](scenariusz_demo.md) |
| Pytania prowadzącego | 5 min | [OBRONA_pytania_i_odpowiedzi.md](OBRONA_pytania_i_odpowiedzi.md) — 8 pytań z wytycznych + ok. 40 dodatkowych, ściąga liczb; wersja interaktywna z fiszkami i quizem: [`dokumentacja.html`](../../dokumentacja.html) → „Obrona” |

## Plan wypowiedzi do slajdów (≈ 40 s na slajd)

| Slajd | Co powiedzieć |
|---|---|
| 1. Tytuł | Lumi — asystent gabinetu kosmetologicznego; Qwen3 8B lokalnie przez Ollamę, embeddingi bge-m3; wersja webowa na Cloudflare. |
| 2. Problem | Te same pytania przez telefon; odpowiedzi muszą być zgodne z cennikiem i regulaminem; asystent nie może kwalifikować do zabiegu. |
| 3. Dokumentacja | 13 dokumentów, 70,5 tys. znaków, 140 fragmentów; opracowanie własne fikcyjnego salonu; decyzje: opisowe nagłówki, cennik jako listy, ceny tylko w cenniku, celowe luki. |
| 4. Architektura | Dwie ścieżki: indeksowanie i zapytanie; odmowa w kodzie przed modelem; klasyfikacja intencji kieruje do kreatora karty. |
| 5. Prompt | 7 reguł; najważniejsza zmiana v2 → v3: formułka o kosmetologu doklejana wszędzie (7/24) → tylko przy zdrowiu (1/24). Wniosek: co sprawdzalne — w kodzie. |
| 6. Próg | Rozkład score; 0,43 = środek luki 0,416–0,451; podchwytliwe mają ten sam score co dobre pytania — progiem ich nie odetniesz. |
| 7. Wyniki | 52 pytania: hit@4 100%, decyzja 100%, cytowanie 100%, fakt 88–91%, 0,5 s. 100% nie znaczy „bez błędów” — ręczny przegląd. |
| 8. Rozszerzenia | R1: Qwen3 wybrany (format, rozumowanie na liczbach, szybkość); R3: hybryda nie pomogła; R6: 82 → 97%; R7: 14/15; R8: strona z cytatami. |
| 9. Błędy | Linergistka — próg nie, prompt nie, pomógł kod; 17-latka — pomogła zmiana modelu; ograniczenia metryk. |
| 10. Wnioski | Dane > model; kod > prompt dla rzeczy sprawdzalnych; dalej: zbiór walidacyjny, LLM-as-judge, reranking. |

## Lista kontrolna w dniu obrony

- [x] modele pobrane i sprawdzone (pobrane ponownie 2026-12-08 do `E:\ollama\models`, zmienna `OLLAMA_MODELS`; asystent sprawdzony)
- [ ] nagranie zapasowe demo
- [ ] deklaracja użycia AI w README sprawdzona i zgodna z prawdą
- [ ] prezentacja w PDF na pendrivie + w chmurze
- [ ] zmieszczenie się w 7 minutach (przećwicz ze stoperem)
