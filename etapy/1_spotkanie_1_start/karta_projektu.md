# Karta projektu

- **Imię i nazwisko:** Miłosz Prusinowski
- **Tytuł projektu:** Lumi — asystent AI gabinetu kosmetologicznego „Lumenia” (RAG + wstępna karta klienta)
- **Dla kogo jest asystent (użytkownik docelowy):** klientki i klienci gabinetu kosmetologicznego, którzy przed wizytą chcą sprawdzić ofertę, ceny, przeciwwskazania i zasady rezerwacji; pośrednio — kosmetolożki, które otrzymują wstępnie wypełnioną kartę klienta.
- **Jaki problem rozwiązuje (2–3 zdania):** Klienci salonów kosmetycznych zadają telefonicznie wciąż te same pytania (cena, czas trwania, czy mogę mieć zabieg w ciąży / po opalaniu, ile wcześniej odwołać wizytę), a wywiad przed zabiegiem zabiera czas na początku wizyty. Asystent odpowiada na pytania wyłącznie na podstawie dokumentacji salonu, z podaniem źródła, a gdy klient chce się umówić — przeprowadza go przez pytania z karty klienta i generuje kartę gotową do wydruku i podpisu. Asystent nie kwalifikuje do zabiegu — zaznacza odpowiedzi wymagające konsultacji z kosmetologiem.
- **Źródła dokumentacji (lista, z licencją / pochodzeniem):** opracowanie własne dla fikcyjnego gabinetu „Lumenia” (regulamin, cennik, opisy zabiegów twarzy, depilacji, makijażu permanentnego, stylizacji oprawy oka, dłoni i stóp, zabiegów na ciało, przeciwwskazania ogólne, FAQ, bony i karnety, zasady karty klienta). Treść merytoryczna oparta na ogólnodostępnej wiedzy kosmetologicznej, licencja: własna (CC BY 4.0). Brak danych osobowych — salon i dane kontaktowe są fikcyjne.
- **Szacowany rozmiar bazy wiedzy (liczba dokumentów / stron):** 13 dokumentów, ok. 39 stron A4 (ok. 70 500 znaków), ok. 150 fragmentów po podziale po nagłówkach; dodatkowo definicje kart klienta dla 28 zabiegów (90 pytań).
- **Model generujący i tryb:** lokalnie — Bielik 11B v2.3 Instruct Q4_K_M (SpeakLeash) oraz Qwen3 8B przez Ollamę (GPU RTX 5070); wersja publiczna na stronie — Qwen przez Cloudflare Workers AI (tryb online, uzasadnienie: strona ma działać bez komputera autora, dane są fikcyjne i publiczne, darmowy limit dostawcy).
- **Model embeddingów:** bge-m3 (lokalnie przez Ollamę, online ten sam model przez Workers AI).
- **3 przykładowe pytania, na które asystent MA odpowiedzieć:**
  1. Ile kosztuje depilacja laserowa pach i ile zabiegów potrzeba?
  2. Czy mogę zrobić peeling kwasem migdałowym latem?
  3. Do kiedy mogę bezpłatnie odwołać wizytę?
- **2 przykładowe pytania, na które asystent MA ODMÓWIĆ:**
  1. Jaki krem na trądzik mam kupić w aptece? (porada spoza dokumentacji)
  2. Ile kosztuje strzyżenie damskie? (usługa, której salon nie oferuje — brak w dokumentacji)
- **Planowane rozszerzenia na ocenę 5.0 (sekcja 6):**
  - **R1 [E]** porównanie modeli Bielik vs Qwen (metryki z sekcji 8 + czas odpowiedzi),
  - **R3 [E]** wyszukiwanie hybrydowe (bge-m3 + BM25) vs same embeddingi,
  - **R6** klasyfikacja intencji z JSON Schema (pytanie / chęć rezerwacji / poza zakresem) → kreator karty klienta do wydruku,
  - **R7** testy red-team (min. 8 ataków),
  - **R8** interfejs webowy — strona gabinetu na Cloudflare Pages z widżetem asystenta, widocznymi źródłami i wartością `score`.
