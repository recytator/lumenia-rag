# Etap 3 — Spotkanie 2: konsultacja postępów (lub obrona w terminie wcześniejszym)

**Do przyniesienia:** prototyp + wstępne wyniki. Obrona w terminie wcześniejszym jest możliwa tylko wtedy, gdy projekt spełnia **całą** listę kontrolną poniżej. Projekt ją spełnia — można wybrać wcześniejszy termin (materiały 24 h przed spotkaniem).

## Wstępne wyniki do pokazania na konsultacji

Pierwsza iteracja: Bielik 11B v2.3, prompt v1 → v3, k = 4, `PROG = 0,50`, 39–40 pytań.

| Metryka | Prompt v1 | Prompt v3 + walidacja w kodzie |
|---|---|---|
| Hit@4 | 100% | 100% |
| Poprawna decyzja odpowiedź/odmowa | 100% (39/39) | 100% (39/39) |
| Trafne cytowanie (oczekiwane źródło wśród `[n]`) | 77,8% | 88,9% |
| Czysta odmowa (dokładny komunikat) | 50% | 100% |
| Odesłanie do kosmetologa przy pytaniach o zdrowie | 1/3 | 3/3 |
| Odpowiedzi dłuższe niż 3 zdania | 1/27 | 3/27 |

Źródło: [`wyniki/porownanie_promptow.md`](../../wyniki/porownanie_promptow.md), dziennik zmian w [`prompty.md`](../../prompty.md).

**Najważniejsza obserwacja na konsultację:** skrypt `ewaluacja.py` dawał 100% przy v1, a ręczny przegląd wykazał, że asystent pisał „w ciąży możesz… jest bezpieczny”, dopisywał `[1]` do odmowy i cytował opis zabiegu zamiast cennika. Dlatego powstał [`analiza_dodatkowa.py`](../../analiza_dodatkowa.py) z dodatkowymi metrykami.

## Pytania do prowadzącego (przygotowane na konsultację)

1. Czy strona na Cloudflare Workers AI (tryb online) jest akceptowalna jako R8 zamiast Gradio/Streamlit, skoro ocenianą wersją jest lokalna (Ollama)?
2. Czy reguły w kodzie (np. odmowa przy pytaniu o dane pracownika) są w porządku, skoro powstały na podstawie pytania z zestawu testowego? (opisane jako ograniczenie)
3. Czy kreator karty klienta (R6) może liczyć się jako klasyfikacja intencji z kierowaniem pytań?

## Lista kontrolna przed obroną (wymagania z sekcji 5.3, 8, 9, 11)

| Wymaganie | Gdzie | Stan |
|---|---|---|
| F1–F4 (indeks, top-k, cytowanie, CLI) | `indeksuj.py`, `asystent.py`, `czat.py` | ✅ |
| F5 — `PROG` skalibrowany na danych, odmowa w kodzie | `kalibracja.py`, `wyniki/kalibracja.md`, `zapytaj()` | ✅ |
| F6 — ochrona przed wstrzykiwaniem (znaczniki + reguła 5), przetestowana | `oczysc_pytanie()`, `wyniki/r7_red_team.md` | ✅ |
| F7 — historia rozmowy (2 ostatnie wymiany) | `HISTORIA_WYMIAN = 2`, `zapytaj(historia=…)` | ✅ |
| F8 — zapis rozmów do pliku | `wyniki/rozmowy/*.jsonl` | ✅ |
| F9 — ≥ 3 rozszerzenia, w tym ≥ 1 eksperymentalne | R1 [E], R3 [E], R6, R7, R8 | ✅ |
| Zestaw testowy ≥ 30 pytań, ≥ 30% spoza bazy, ≥ 3 podchwytliwe | 52 pytania: 36 + 8 + 8 (30,8% spoza) | ✅ |
| Analiza każdego błędu z kategorią | `wyniki/analiza_bledow.md` | ✅ |
| `prompty.md` z ≥ 2 wersjami i wpływem na wyniki | v1–v4 + prompt intencji v1–v2 | ✅ |
| `temperature = 0`, `seed`, `requirements.txt` | `konfiguracja.py`, `requirements.txt` | ✅ |
| README z instalacją od czystego Ubuntu | `README.md` | ✅ |
| Raport (9 rozdziałów) | `RAPORT.md` | ✅ |
| Karta danych | `karta_danych.md` | ✅ |
| Brak kluczy API w repozytorium | binding `env.AI`, `.dev.vars` w `.gitignore` | ✅ |
| Prezentacja 8–10 slajdów + nagranie zapasowe demo | `prezentacja.pdf`; nagranie — **do zrobienia samodzielnie** | ⚠ |

## Co dalej

→ [Etap 4 — Tydzień 2: rozbudowa](../4_tydzien_2_rozbudowa/README.md)
