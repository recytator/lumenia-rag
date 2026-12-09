# Etap 1 — Spotkanie 1 (start): wybór tematu i karta projektu

**Termin:** najpóźniej 24 h po 1. spotkaniu. **Do oddania:** [karta_projektu.md](karta_projektu.md) (maks. 1 strona, zatwierdza prowadzący).

## Lista kontrolna

- [x] Temat z **wyraźnie określoną dziedziną** (gabinet kosmetologiczny: zabiegi, ceny, przeciwwskazania, zasady rezerwacji) — da się wskazać pytania spoza zakresu (pogoda, apteka, fryzjer).
- [x] Temat nie wymaga uprawnień zawodowych — asystent **cytuje** dokumentację, a o kwalifikacji do zabiegu decyduje kosmetolog (reguła 6 promptu).
- [x] Źródła dokumentacji z licencją: opracowanie własne dla **fikcyjnego** salonu, CC BY 4.0, bez danych osobowych.
- [x] Szacowany rozmiar bazy: 13 dokumentów, ok. 39 stron A4 (min. 5 dokumentów / 15 stron).
- [x] Model generujący + tryb: Bielik 11B / Qwen3 8B lokalnie (Ollama), wersja webowa — Qwen w Workers AI (online, z uzasadnieniem).
- [x] Model embeddingów: `bge-m3`.
- [x] 3 pytania, na które asystent MA odpowiedzieć, i 2, na które MA ODMÓWIĆ.
- [x] Planowane rozszerzenia: R1 [E], R3 [E], R6, R7, R8 (wymagane min. 3, w tym 1 eksperymentalne).

## Decyzje podjęte na tym etapie

| Decyzja | Dlaczego |
|---|---|
| Fikcyjny salon „Lumenia”, dokumentacja pisana samodzielnie | pełna kontrola nad licencją i danymi osobowymi (brak), można celowo zostawić „luki” do pytań podchwytliwych |
| Dwa tryby: lokalny (ocena) i publiczna strona (R8) | wytyczne zalecają wariant lokalny; strona pokazuje praktyczne zastosowanie |
| Kreator karty klienta (R6) — pytania zadaje kod, nie model | karta jest podpisywanym dokumentem; model nie może niczego dopisać ani pominąć |

## Co dalej

→ [Etap 2 — Tydzień 1: prototyp](../2_tydzien_1_prototyp/README.md)
