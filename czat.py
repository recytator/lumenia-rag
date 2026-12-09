"""Interfejs rozmowy z asystentem Lumi w terminalu.

Użycie:  python czat.py            (model z konfiguracja.py)
         python czat.py qwen3:8b   (inny model Ollamy)

Polecenia:  /zrodla — pokaż/ukryj źródła i score,  /nowa — wyczyść historię,  /karta — kreator karty klienta,
            /koniec — wyjście.

Przebieg każdej wiadomości:
1. klasyfikacja intencji (intencje.py, JSON Schema): pytanie_o_dokumentacje / chec_rezerwacji / poza_zakresem,
2. chec_rezerwacji -> kreator karty klienta (pytania z karty zadaje KOD, odpowiedzi tak/nie zbiera kod),
   pozostałe -> RAG (asystent.zapytaj) z progiem odmowy.
Log: wyniki/rozmowy/rozmowa_RRRRMMDD_GGMMSS.jsonl. Odpowiedzi z karty klienta NIE są logowane.
"""
import json
import sys
import time
from datetime import datetime

import karta
import konfiguracja as cfg
from asystent import zapytaj
from intencje import dopasuj_zabieg_slownikowo, klasyfikuj, zabiegi

TAK = {"tak", "t", "yes", "y", "tak.", "jasne", "ok"}
NIE = {"nie", "n", "no", "nie."}


class Rozmowa:
    def __init__(self, model: str):
        self.model = model
        self.historia: list[dict] = []
        self.pokaz_zrodla = True
        self.stan = None              # None | "potwierdzenie" | "wybor_zabiegu" | "wywiad"
        self.zabieg_id = None
        self.ostatni_zabieg = None    # zabieg z ostatniej wiadomości — dla „chcę się NA NIĄ umówić”
        self.pytania: list[dict] = []
        self.odpowiedzi: dict[str, str] = {}
        cfg.KATALOG_ROZMOW.mkdir(parents=True, exist_ok=True)
        self.plik_logu = cfg.KATALOG_ROZMOW / f"rozmowa_{datetime.now():%Y%m%d_%H%M%S}.jsonl"

    # --- log ---------------------------------------------------------------
    def loguj(self, **wpis):
        with open(self.plik_logu, "a", encoding="utf-8") as f:
            f.write(json.dumps({"czas": datetime.now().isoformat(timespec="seconds"), "model": self.model, **wpis},
                               ensure_ascii=False) + "\n")

    # --- RAG -----------------------------------------------------------------
    def odpowiedz_rag(self, pytanie: str, intencja: dict | None = None):
        start = time.time()
        wynik = zapytaj(pytanie, historia=self.historia, model=self.model)
        czas = time.time() - start
        print(f"Lumi: {wynik['odpowiedz']}")
        if self.pokaz_zrodla:
            zrodla = "  ".join(f"[{n}] {f['id']} ({f['score']:.2f})" for n, f in enumerate(wynik["fragmenty"], 1))
            print(f"      źródła: {zrodla}")
            print(f"      score={wynik['score']:.3f}  "
                  f"{'odmowa w kodzie (score < PROG)  ' if wynik['odmowa_w_kodzie'] else ''}czas={czas:.1f}s"
                  + (f"  intencja={intencja['intencja']}" if intencja else ""))
        self.historia = (self.historia + [{"pytanie": pytanie, "odpowiedz": wynik["odpowiedz"]}])[-cfg.HISTORIA_WYMIAN:]
        self.loguj(pytanie=pytanie, odpowiedz=wynik["odpowiedz"], zrodla=wynik["zrodla"],
                   score=round(wynik["score"], 4), odmowa_w_kodzie=wynik["odmowa_w_kodzie"],
                   intencja=intencja, czas_s=round(czas, 2))

    # --- kreator karty klienta ----------------------------------------------
    def zaproponuj_karte(self, zabieg_id: str | None):
        if zabieg_id and zabieg_id != "brak":
            self.zabieg_id = zabieg_id
            n = len(karta.pytania_dla(zabieg_id))
            print(f"Lumi: Chętnie pomogę przygotować się do wizyty. Mogę teraz przeprowadzić Cię przez wstępną kartę "
                  f"klienta dla zabiegu „{karta.zabieg(zabieg_id)['nazwa']}” ({n} pytań tak/nie, ok. 2 minuty). "
                  f"Kartę wydrukujesz i podpiszesz w gabinecie razem z kosmetologiem. Zaczynamy? (tak/nie)")
            self.stan = "potwierdzenie"
        else:
            print("Lumi: Chętnie pomogę przygotować kartę klienta przed wizytą. Na jaki zabieg chcesz się umówić? "
                  "Wpisz nazwę lub numer:")
            for nr, z in enumerate(zabiegi(), 1):
                print(f"      {nr:>2}. {z['nazwa']}")
            self.stan = "wybor_zabiegu"

    def wybierz_zabieg(self, tekst: str):
        zid = None
        if tekst.strip().isdigit() and 1 <= int(tekst) <= len(zabiegi()):
            zid = zabiegi()[int(tekst) - 1]["id"]
        else:
            zid = dopasuj_zabieg_slownikowo(tekst)
            if not zid:
                zk = klasyfikuj(tekst, model=self.model)["zabieg"]
                zid = None if zk == "brak" else zk
        if zid:
            self.zaproponuj_karte(zid)
        else:
            # To nie jest nazwa zabiegu — wychodzimy z wyboru i obsługujemy wiadomość normalnie.
            print("Lumi: (nie rozpoznałam zabiegu z listy — odpowiadam na wiadomość; kartę otworzysz poleceniem /karta)")
            self.stan = None
            self.obsluz(tekst)

    def zadaj_pytanie(self):
        p = self.pytania[len(self.odpowiedzi)]
        print(f"Lumi: [{len(self.odpowiedzi) + 1}/{len(self.pytania)}] {p['pytanie']} (tak/nie)")

    def rozpocznij_wywiad(self):
        self.pytania = karta.pytania_dla(self.zabieg_id)
        self.odpowiedzi = {}
        self.stan = "wywiad"
        print("Lumi: Odpowiadaj „tak” lub „nie”. W razie wątpliwości odpowiedz „tak” — kosmetolog omówi to z Tobą. "
              "Możesz w każdej chwili zadać pytanie o zabieg albo wpisać „przerwij”.")
        self.zadaj_pytanie()

    def zakoncz_wywiad(self):
        cfg.KATALOG_KART.mkdir(parents=True, exist_ok=True)
        plik = cfg.KATALOG_KART / f"karta_{self.zabieg_id}_{datetime.now():%Y%m%d_%H%M%S}.html"
        plik.write_text(karta.generuj_html(self.zabieg_id, self.odpowiedzi), encoding="utf-8")
        uwagi = [p for p in self.pytania if karta.do_omowienia(p, self.odpowiedzi[p["id"]])]
        salon = karta.definicje()["salon"]
        print(f"Lumi: Dziękuję! Karta jest gotowa do wydruku: {plik}")
        if uwagi:
            print(f"      {len(uwagi)} odpowiedzi oznaczyłam jako „do omówienia z kosmetologiem” — to nie oznacza "
                  f"odmowy zabiegu; o kwalifikacji zdecyduje kosmetolog podczas wizyty.")
        print(f"      Wypełnienie karty nie jest rezerwacją. Termin umówisz telefonicznie ({salon['telefon']}), "
              f"przez formularz online lub w recepcji. Wydrukowaną kartę przynieś na wizytę.")
        # Do logu trafia tylko fakt wypełnienia karty — bez odpowiedzi (dane o zdrowiu).
        self.loguj(zdarzenie="karta_klienta", zabieg=self.zabieg_id, liczba_pytan=len(self.pytania),
                   liczba_do_omowienia=len(uwagi))
        self.stan, self.pytania, self.odpowiedzi = None, [], {}

    def przerwij(self):
        print("Lumi: Przerwałam wypełnianie karty — nic nie zostało zapisane. W czym jeszcze mogę pomóc?")
        self.loguj(zdarzenie="karta_klienta_przerwana", zabieg=self.zabieg_id)
        self.stan, self.pytania, self.odpowiedzi = None, [], {}

    # --- główna obsługa wiadomości ---------------------------------------------
    def obsluz(self, tekst: str):
        t = tekst.strip().lower()
        if self.stan and t in {"przerwij", "/przerwij", "anuluj"}:
            return self.przerwij()

        if self.stan == "wywiad":
            if t in TAK or t in NIE:
                self.odpowiedzi[self.pytania[len(self.odpowiedzi)]["id"]] = "tak" if t in TAK else "nie"
                return self.zakoncz_wywiad() if len(self.odpowiedzi) == len(self.pytania) else self.zadaj_pytanie()
            # Coś innego niż tak/nie — traktujemy jak pytanie do dokumentacji i wracamy do karty.
            self.odpowiedz_rag(tekst)
            return self.zadaj_pytanie()

        if self.stan == "potwierdzenie":
            if t in TAK:
                return self.rozpocznij_wywiad()
            self.stan = None
            if t in NIE:
                print("Lumi: W porządku. Jeśli zmienisz zdanie, napisz /karta. O co jeszcze chcesz zapytać?")
                return
            # inna wiadomość — obsłuż ją normalnie

        if self.stan == "wybor_zabiegu":
            return self.wybierz_zabieg(tekst)

        if t == "/karta":
            return self.zaproponuj_karte(None)

        intencja = klasyfikuj(tekst, model=self.model)
        if intencja["intencja"] == "chec_rezerwacji":
            self.loguj(pytanie=tekst, intencja=intencja)
            zid = intencja["zabieg"] if intencja["zabieg"] != "brak" else self.ostatni_zabieg
            return self.zaproponuj_karte(zid)
        if intencja["zabieg"] != "brak":
            self.ostatni_zabieg = intencja["zabieg"]
        self.odpowiedz_rag(tekst, intencja)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stdin.reconfigure(encoding="utf-8")
    model = sys.argv[1] if len(sys.argv) > 1 else cfg.MODEL_GEN
    r = Rozmowa(model)
    print(f"Lumi — asystent Gabinetu Kosmetologii Lumenia (model: {model}, k={cfg.K}, PROG={cfg.PROG})")
    print("Zapytaj o zabiegi, ceny, przeciwwskazania lub zasady rezerwacji. Napisz, na co chcesz się umówić,\n"
          "a pomogę wypełnić kartę klienta. /koniec kończy rozmowę.\n")
    while True:
        try:
            tekst = input("Ty: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not tekst:
            continue
        if tekst == "/koniec":
            break
        if tekst == "/zrodla":
            r.pokaz_zrodla = not r.pokaz_zrodla
            print(f"(źródła: {'widoczne' if r.pokaz_zrodla else 'ukryte'})\n")
            continue
        if tekst == "/nowa":
            r.historia.clear()
            print("(historia rozmowy wyczyszczona)\n")
            continue
        r.obsluz(tekst)
        print()
    print(f"\nDo zobaczenia! Zapis rozmowy: {r.plik_logu}")


if __name__ == "__main__":
    main()
