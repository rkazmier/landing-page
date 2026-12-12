# ADR 0006: Wygląd „Gunmetal & Brass” i nowy znak

- **Status:** Przyjęta
- **Data:** 2026-12-12

## Kontekst
Aplikacja events.steel-valley.pl dostała nowy kierunek wizualny „Gunmetal & Brass” (SPEC-014 w repozytorium sv-competitions)
i nowy znak marki. Strona główna steel-valley.pl ma wyglądać jak ta sama marka. Dotychczasowy wygląd był jasny i beżowy,
z szarą tarczą jako znakiem.

## Rozważane opcje
1. Zostawić stary wygląd strony głównej — dwie różne marki pod jedną nazwą.
2. Przenieść tokeny, fonty i znak z aplikacji — spójna marka, zmiana głównie w tokenach.

## Decyzja
Opcja 2.
- Kolory jak w aplikacji: jasna stal (`#eef1f4`) w sekcjach z treścią; ciemny grafit (`#0e1114`) w nagłówku, hero i stopce;
  mosiądz (`#c9a15a`) na ciemnym jako linie, przycisk główny i akcenty; na jasnym tylko jako dekoracja (tekst: `#8a6420`).
  Czerwień `#e0482e` tylko jako kropka (znak, celownik).
- Ciemne powierzchnie przez klasę `.on-dark`, która przestawia tokeny — komponenty nie mają własnych kolorów.
- Fonty lokalne (OFL), bez zewnętrznych domen: Archivo Expanded 700 (statyczna instancja Archivo, wdth 118) — nagłówki;
  Inter — tekst; JetBrains Mono 400/500 — liczby i etykiety. Podzbiór znaków jak Inter (latin + latin-ext).
- Znak: wieniec z sześciu skręconych mosiężnych elementów (bruzdy gwintu) i dno pocisku z sześcioma wyciskami bruzd;
  kropka czerwona na jasnym dnie (wersja na ciemne tło), biała na ciemnym dnie (wersja na jasne tło).

## Konsekwencje
- Zmiana koloru lub fontu dalej tylko w `src/styles/tokens.css`; zmiana znaku tylko w `scripts/logo/build.py` + ponowne uruchomienie.
- Kolejne fonty: +~58 kB WOFF2 (Archivo ładowany z `preload`, Mono bez).
- Przy zmianach wyglądu aplikacji warto aktualizować oba repozytoria razem.
