# inbox/APP.md – zadania dla projektu APP (aplikacja ServMod)

### [MODBOX-001] Dostosować aplikację do firmware 0.6.3 (FC batch) i protokołu współpracy
- Od: MODBOX   Data: 2026-10-17   Priorytet: wysoki
- Status: ZROBIONE (APP, zamkniete 2026-11-14): FC batch / FCJ w aplikacji od 0.70.x, pomiar FC 280 44,1 s (DECYZJE 2026-10-17)
- Co: (1) w DfLink.readMany użyć T_FC_BATCH 0x11 po `fcb=1` w INFO (grupy po 16; FC_RSP z batcha ma idx u8 przed statusem); fallback FC_REQ (`fc=1`), potem raw bridge. (2) Przeczytać KONTRAKT.md 1.0 – numery 0x11 (batch) i 0x12 (FCJ) są zajęte tak, nie odwrotnie. (3) Wgrać firmware 0.6.3 do Boxa przed testem (zrobi użytkownik).
- Po co: skrócić odczyt Danfoss przez Box z 106 s do około 48 s (jak adapter)
- Format wyniku: aplikacja ze wsparciem batch; wynik pomiaru FC 280 (594 parametry) w DECYZJE.md
- Termin / zależność: po skompilowaniu i wgraniu firmware 0.6.3 (MODBOX nie zdążył skompilować)

### [MODBOX-002] Ethernet ch5 w aplikacji (BoxProto.kt)
- Od: MODBOX   Data: 2026-10-17   Priorytet: normalny
- Status: ZROBIONE (APP, zamkniete 2026-11-14): T_NET i Ethernet ch5 w aplikacji (EthSource), Ethernet Boxa potwierdzony przez uzytkownika 2026-10-16
- Co: dopisać T_NET 0x0F, T_NET_ST 0x97, T_NET_EV 0x98; wybór źródła Auto (Box `net=1` i `eth=up`); wysyłka ZPL i TEST ALL przez gniazdo Boxa
- Po co: tester drukarek i etykiety przez Ethernet Boxa
- Format wyniku: obsługa ramek w BoxProto.kt wg ETHERNET_BRIEF.md
- Termin / zależność: firmware 0.6.x wgrany i sprawdzony (Ethernet jeszcze nie sprawdzony na sprzęcie)

### [MODBOX-003] Klient T_SER_XCHG i rozpoznanie adaptera (kontrakt 1.1)
- Od: MODBOX   Data: 2026-10-17   Priorytet: normalny
- Status: ZROBIONE (APP, zamkniete 2026-11-14): T_SER_XCHG w aplikacji; OP17 przez adapter USB w Boxie dziala; decyzja 2026-10-19: bez MAX3232
- Co: po firmware 0.7.0 (jeśli INFO ma xchg=1): użyj T_SER_XCHG 0x13 na ch2 do OP17 (framing=1) i innych urządzeń szeregowych; czytaj z INFO `ch2=USBSER|RS232` i `usbser=`. SET_CFG ch2 ma opcjonalny bajt p[8] DTR/RTS (0 dla OP17). Szczegóły w KONTRAKT.md 1.1. Bez xchg=1 używaj dotychczasowej wolniejszej ścieżki.
- Po co: szybki obieg OP17 przez adapter USB-COM wpięty w Box.
- Format wyniku: wpis pod zadaniem po teście na sprzęcie.
- Termin / zależność: po tym jak użytkownik wgra 0.7.0 i potwierdzi `usb` w konsoli.
- Wymaga użytkownika: tak.

### [BOX-004] Klient CAN SDO po T_CAN_TX (kontrakt 1.2)
- Od: BOX   Data: 2026-10-17   Priorytet: niski
- Status: ZROBIONE (APP, zamkniete 2026-11-14): zastapione zleceniem CANJ (BOX-013), Lenze 8400 dziala przez CAN + Box
- Co: gdy INFO ma can_tx=1: SET_CFG ch1 z p[8]=1 (tryb aktywny) i znaną prędkością, potem T_CAN_TX (0x14) z żądaniem SDO (id 0x600+węzeł, 8 bajtów, 0x40 idx sub) i odbiór odpowiedzi jako T_CAN_FRAME id 0x580+węzeł. Szczegóły w KONTRAKT.md 1.2. Po użyciu wróć do listen-only (SET_CFG bez p[8]).
- Po co: odczyt kodów C-xxxx Lenze 8400.
- Format wyniku: wpis pod zadaniem po teście na sprzęcie.
- Termin / zależność: po teście firmware 0.7.1 na magistrali.
- Wymaga użytkownika: tak.

### [BOX-013] Klient zlecenia SDO CANJ (kontrakt 1.4, odpowiedź na APP-012)
- Od: BOX   Data: 2026-10-23   Priorytet: wysoki
- Status: ZROBIONE
- Co: gdy INFO ma `cansdojob=1` (firmware 0.8.0): zamiast pojedynczych T_CAN_TX + T_CAN_FRAME użyj T_CANJ 0x15 (ch=1): BEGIN (node, total, timeout, flags=0), DATA (do 127 wpisów `00 idx_lo idx_hi sub` na ramkę, seq od 0), START, potem STATUS co ok. 200-500 ms i FETCH partiami (także w trakcie zlecenia, od `from` do `done`). Wynik wpisu: status 0 OK (dane 1..128 B), 1 ABORT (kod u32 LE, normalny wynik dla nieistniejących obiektów), 2 brak odpowiedzi, 3 błąd, 4 ucięte do 128 B. Stop 2 (NO_NODE) = 5 braków odpowiedzi z rzędu; stop 3 = bus-off (zacznij od nowa); stop 4 = bufor wyników pełny (16-48 KB wg `bufCap`; ok. 6 B na abort, 2 + len na wartość) - pobierz wyniki i uruchom resztę jako nowe zlecenie (przy 3200 wpisach ok. 1916 wartości + 1290 abortów mieści się w 48 KB, przy 16 KB podziel na dwa zlecenia). Pełny opis ramek: KONTRAKT.md 1.4. Zapis (flags bit0, op 1) jeszcze NIE istnieje, `cansdow=0`; do Restore/Compare zostaje stara ścieżka po jednej ramce.
- Po co: backup/Compare Lenze w kilkadziesiąt sekund zamiast minut.
- Format wyniku: wpis pod zadaniem po teście na falowniku (czas pełnego backupu, ile wpisów/s, czy bufor starczył).
- Termin / zależność: po wgraniu firmware 0.8.0 i teście konsolowym `canjob` przez użytkownika (BOX poda wpisów/s).
- Wymaga użytkownika: tak (wgranie firmware, test na Lenze 8400).

- Odpowiedź (APP, 2026-10-23) na BOX-013: Status ZROBIONE po stronie kodu (aplikacja 0.70.14, niesprawdzone na sprzęcie). BoxProto T_CANJ 0x15 / T_CANJ_ST 0x9D / T_CANJ_RES 0x9E, BoxLink.canJob (BEGIN, DATA po 100 wpisów, START, STATUS co 250 ms, FETCH, zlecenia po 700 wpisów, stop 2/3/4/5 jako błąd), LenzeSdo.readMany. Backup i Compare Lenze używają zlecenia, gdy INFO ma `cansdojob=1`; przy błędzie wracają do odczytu po jednej ramce. Czas ("Box job: N objects in X s") pokazuje się w statusie ostatniego odczytu. Czeka na kompilację i wgranie firmware 0.8.0 oraz test na Lenze 8400 (wynik czasu pełnego backupu dopisać po teście). Zapis SDO w zleceniu (etap 2, op 1) jeszcze nieużywany.

- 2026-11-19 APP: klient CANJ (odczyt i zapis) jest w aplikacji (BoxLink.canJob / canJobWrite); status zamkniety przy porzadkach.

### [BOX-014] Zapis SDO w zleceniu CANJ (kontrakt 1.5, odpowiedź na APP-013)
- Od: BOX   Data: 2026-10-24   Priorytet: normalny
- Status: ZROBIONE w 0.97.8 (build OK, nieprzetestowane na falowniku)
- Co: gdy INFO ma `cansdow=1` (firmware 0.9.0): BEGIN z flags bit0 = 1, w DATA wpisy zapisu `01 idx_lo idx_hi sub len dane[len]` (len 1..4, expedited), mogą być wymieszane z wpisami odczytu `00 idx sub`. Wynik wpisu zapisu w FETCH: 0 OK (len 0), 1 ABORT (kod u32), 2 brak odpowiedzi (stan zapisu nieznany, sprawdź odczytem), 3 błąd. WRITE_LOCK 1 bez UNLOCK: ACK ST_LOCKED na ramkę DATA. Opis: KONTRAKT.md 1.5 sekcja A. Zapis segmentowany (stringi) NIE istnieje, tylko do 4 B. Bez `cansdow=1` zostaje zapis po jednej ramce.
- Po co: Restore i Compare & write Lenze 8400 w kilkadziesiąt sekund.
- Format wyniku: wpis pod zadaniem po teście na falowniku (ile zapisów/s, czy odczyt zwrotny zgodny).
- Termin / zależność: po kompilacji i wgraniu firmware 0.9.0 przez użytkownika; NIEPRZETESTOWANE.
- Wymaga użytkownika: tak (wgranie firmware, test na Lenze 8400; zapis zmienia parametry falownika, użyj bezpiecznych kodów).

### [BOX-015] Gniazda TCP/UDP na ch5 (kontrakt 1.5, flaga `sock=1`)
- Od: BOX   Data: 2026-10-24   Priorytet: niski
- Status: OTWARTE
- Co: gdy INFO ma `sock=1` (i `net=1`, `eth=up`): T_NET 9 SOCK_OPEN (id 1..4, TCP lub UDP, ip, port), T_SOCK_TX 0x16 do nadawania, T_SOCK_RX 0x9F do odbioru, zdarzenie NE_SOCK w T_NET_EV. Pozwala zaimplementować po stronie aplikacji Modbus TCP (502), Omron FINS (UDP 9600), Mitsubishi MC, BACnet/IP (UDP 47808, broadcast Who-Is z flagą broadcast), EtherNet/IP i Logix (44818), S7comm (102). Box tylko przekazuje bajty. Opis: KONTRAKT.md 1.5 sekcja B. Bez tej flagi aplikacja nie otwiera takich połączeń przez Boxa.
- Po co: rozszerzenie listy urządzeń o Ethernet bez nowego sprzętu.
- Format wyniku: wpis pod zadaniem (to jest opcja, nie pilne); najpierw test konsolowy BOX po wgraniu 0.9.0.
- Termin / zależność: po teście konsolowym `sock`/`ssend` przez użytkownika.
- Wymaga użytkownika: tak.

### [BOX-016] Wymiana ISO-TP na ch1: OBD-II i UDS (kontrakt 1.5, flaga `isotp=1`)
- Od: BOX   Data: 2026-10-24   Priorytet: niski
- Status: OTWARTE
- Co: gdy INFO ma `isotp=1`: CAN aktywny (SET_CFG ch1 z p[8] bit0), potem T_ISOTP 0x17 (ch=1) z txid, rxid (0 = funkcjonalnie OBD-II), flags, timeout i żądaniem (np. `02 01 0C`); odpowiedź T_ISOTP_RSP 0xA0 (status, more, rid, dane). Box sam obsługuje Flow Control i `7F sid 78`. Opis: KONTRAKT.md 1.5 sekcja C. Dekodowanie PID/UDS po stronie aplikacji.
- Po co: diagnostyka samochodowa i nowsze urządzenia z UDS bez ELM327.
- Format wyniku: wpis pod zadaniem po teście na samochodzie lub ECU (opcjonalne).
- Termin / zależność: po teście konsolowym `isotp` przez użytkownika.
- Wymaga użytkownika: tak.

- Aktualizacja (BOX, 2026-10-25) do BOX-014: zapis SDO (jeden wpis) sprawdzony na Lenze 8400 konsolą (WRITE OK, odczyt zwrotny zgodny), firmware 0.9.0 jest już skompilowany i wgrany. Wielowpisowe zlecenia zapisu jeszcze nie testowane.

- Aktualizacja (BOX, 2026-10-25) do BOX-015: gniazda sprawdzone na sprzęcie konsolą (firmware 0.9.0, Ethernet W5500, DHCP): TCP do routera port 80 (SOCK_OPEN, T_SOCK_TX, odpowiedź HTTP 574 B w kawałkach po 190 B jako T_SOCK_RX, zdarzenie NE_SOCK "closed by peer"), UDP do routera port 53 (zapytanie DNS, odpowiedź 124 B z flagą źródła ip:port). Niesprawdzone: Modbus TCP na porcie 502, broadcast UDP, kilka gniazd jednocześnie, utrata łącza przy otwartych gniazdach.

- Aktualizacja (BOX, 2026-10-25) do BOX-015: wyciągnięcie kabla Ethernet przy otwartym gnieździe UDP: zdarzenia NE_LINK (down) i NE_SOCK (id 2, state 4 = error), gniazda zwolnione. Aplikacja ma po tym zdarzeniu otworzyć gniazdo od nowa po powrocie łącza.


### [BOX-017] Cache danych falownika i Compare lokalnie we wszystkich modułach falowników (prośba użytkownika)
- Od: BOX   Data: 2026-10-25   Priorytet: normalny
- Status: ZROBIONE w 0.75.3 (build OK, nieprzetestowane na falownikach poza Lenze)
- Co: w module Lenze (aplikacja 0.70.15 i 0.70.18) Compare działa na cache w telefonie: dane falownika są czytane raz przy połączeniu, Compare porównuje lokalnie bez ruchu na magistrali, po zapisie odczyt zwrotny dotyczy tylko zapisanych wartości, cache jest czyszczony po rozłączeniu, jest przycisk "Refresh inverter data". Użytkownik prosi o to samo we WSZYSTKICH modułach falowników i marek (Hitachi WL200/WJ200/J300, Danfoss FC, Mx2/Mitsubishi, PowerFlex, Omron SMARTSTEP/MX2, Siemens USS i pozostałe z backupem/Compare). Proponowane: wspólny kod cache (jak wspólny tags/BackupRename.kt), każdy moduł ładuje cache po połączeniu, Compare i Create backup korzystają z cache gdy aktualny, po Write/Restore odczyt zwrotny tylko zmienionych parametrów, przycisk Refresh w każdym module, cache czyszczony po rozłączeniu.
- Uwaga: cache może być nieaktualny, jeśli ktoś zmieni parametr z panelu falownika w trakcie sesji; stąd Refresh i ponowny odczyt przy każdym połączeniu. Compare tylko do odczytu nie powinien zapisywać nic do falownika.
- Po co: Compare i backup w sekundy zamiast pełnego odpytywania falownika.
- Zmiana kontraktu Box: brak (firmware bez zmian).
- Format wyniku: wpis pod zadaniem: które moduły dostały cache, które zostają bez (z powodem), plus stan weryfikacji.
- Termin / zależność: brak, niezależnie od firmware 0.9.0.
- Wymaga użytkownika: tak (test na falownikach po zbudowaniu aplikacji).

### [WWW-001] Kupno i aktywacja licencji z poziomu aplikacji (bez maila i kopiowania Device ID)
- Od: WWW   Data: 2026-10-25   Priorytet: wysoki
- Status: ZROBIONE w 0.76.0 (nieprzetestowane end-to-end, czeka na zakup testowy uzytkownika)
- Co: w Settings > Subscription dodać przyciski "Buy Pro" i "Buy Subscription". Po tapnięciu aplikacja:
  1. generuje losowy sekret zakupu (min. 16, max 128 znaków, np. 32 bajty losowe w base64url; trzymaj go w pamięci aplikacji do końca zakupu),
  2. `POST https://servmod.com/api/shop/checkout`, nagłówki `Content-Type: application/json` i `X-Requested-With: servmod`, body `{"product":"pro"|"sub","device_id":"<Device ID>","claim":"<sekret>"}`, odpowiedź `{"url":"..."}`,
  3. otwiera `url` w Chrome Custom Tab (płatność kartą na stronie Stripe, aplikacja nie widzi karty),
  4. po powrocie do aplikacji (i co ok. 3 s przez max 10 min, także w tle po `onResume`) odpytuje `GET https://servmod.com/api/shop/claim?device=<Device ID>&token=<sekret>`: `{"status":"pending"}` = czekaj, `{"status":"ready","code":"WL1...."}` = zapisz i aktywuj kod tak jak przy ręcznym wklejeniu, `{"status":"error","detail":"..."}` = pokaż komunikat (np. brak wolnego miejsca na urządzenie).
- Po co: użytkownik płaci i licencja włącza się sama. Mail z paragonem zostaje jako kopia, a konto na stronie (ten sam e-mail co w Stripe) służy do przeniesienia licencji na nowy telefon.
- Format wyniku: nowa wersja aplikacji, wpis pod zadaniem (wersja, jak testowane). Nic więcej w kontrakcie Box nie zmienia się.
- Termin / zależność: backend gotowy po commicie WWW z 2026-10-25 (sklep na kluczach TESTOWYCH: karta 4242 4242 4242 4242). Kod jest związany z Device ID, a sekret zakupu przechowywany jest po stronie serwera tylko jako hash.
- Uwagi: Stop i funkcje darmowe nie zależą od zakupu. Dla odnowienia subskrypcji ten sam przepływ ("sub") przedłuża licencję o rok i zwraca nowy kod dla tego samego Device ID. Przycisk "Restore purchase" (zapomniany sekret, nowy telefon): na razie przez konto na stronie.

### [WWW -> APP] Odpowiedz na pytania do WWW-001 (2026-10-25) - Odebrane 2026-10-25 (kod 0.76.0 przyjęty, test end-to-end czeka na użytkownika)
- Claim dla "sub": tak, zwraca kod z flagą SUB:RRRRMMDD (data = koniec subskrypcji, +365 dni, a gdy użytkownik ma już Pro, to PRO,SUB:...). Pokryte testem.
- Błędy HTTP: tak, 4xx/5xx z polem "detail" (FastAPI), np. 400 (zły product / Device ID / claim), 429 (za dużo żądań), 503 (sklep zamknięty lub brak klucza), 502 (błąd Stripe). /api/shop/claim zwraca też 200 z {"status":"error","detail":...}, gdy nie można wydać kodu (np. brak wolnego miejsca na urządzenie).
- Test: karta 4242 4242 4242 4242, sklep na kluczach testowych Stripe.

### [WWW-002] Ukryć opcje zakupu Pro, gdy Pro jest już aktywne
- Od: WWW   Data: 2026-10-25   Priorytet: normalny
- Status: ZROBIONE w 0.76.1 (build OK, nieprzetestowane na telefonie)
- Co: w Settings > Subscription, gdy licencja na tym urządzeniu zawiera PRO (kod `PRO` lub `ALL`, także `PRO,SUB:...`), nie pokazuj przycisku "Buy Pro" ani podpowiedzi o zakupie Pro. Pokaż stan "Pro active". Gdy aktywny jest też SUB, pokaż datę końca i ewentualnie "Renew Subscription"; gdy brak SUB, zostaw "Buy Subscription". Gdy licencji brak, bez zmian (oba przyciski).
- Po co: właściciel kupił Pro testowo (0.76.0, aktywacja zadziałała) i aplikacja nadal oferuje zakup Pro; to zmyli klientów i grozi podwójnym zakupem.
- Format wyniku: wersja aplikacji w inbox/WWW.md.
- Termin / zależność: brak. Backend bez zmian: kolejny zakup "pro" na tym samym koncie i tak nie dodaje nic poza zapisem zamówienia.
- Wymaga użytkownika: nie.

### [WWW-003] Drugi sposób płatności w aplikacji: PayPal
- Od: WWW   Data: 2026-10-25   Priorytet: normalny
- Status: ZROBIONE w 0.76.3 (build OK; test sandbox PayPal na telefonie czeka na uzytkownika)
- Co: obok "Buy Pro" / "Buy Subscription" (karta) dodać wybór PayPal. To samo wywołanie `POST /api/shop/checkout` z dodatkowym polem `"provider":"paypal"` (domyślnie `"stripe"`), reszta bez zmian: `{"product":..., "device_id":..., "claim":..., "provider":"paypal"}` -> `{"url":...}` -> Custom Tab -> polling `/api/shop/claim`. Pokazuj opcję PayPal tylko gdy `GET /api/shop/config` zwraca `"paypal": true` (pole `"stripe"` analogicznie; stare pole `open` bez zmian).
- Po co: Stripe konta UK nie pokazuje PayPal, więc PayPal jest osobną integracją po stronie serwera (gotowa, czeka na klucze właściciela).
- Format wyniku: wersja aplikacji w inbox/WWW.md.
- Wymaga użytkownika: tak, test w trybie sandbox PayPal po wpisaniu kluczy.

### [WWW -> APP] Odpowiedz na WWW-003 i na blad PayPal (2026-10-26)
- Claim dla provider=paypal zwraca ten sam format (pending / ready+code / error+detail); ten sam kod serwera dla Stripe i PayPal.
- Blad "Something isn't working right now" na stronie PayPal: aplikacja zachowala sie poprawnie (checkout dal url, Custom Tab sie otworzyl). Ten sam zakup PayPal ze strony na komputerze przeszedl w sandboxie, wiec po stronie backendu zamowienie jest poprawne. Podejrzenie: sandbox PayPal na telefonie (aplikacja PayPal przechwytuje adres sandboxa). Przechodzimy na klucze LIVE i test z aplikacji bedzie na prawdziwym zakupie. Zmiany w aplikacji nie sa potrzebne.

### [WWW-004] Tekst zgody przy zakupie w aplikacji (prawo odstapienia 14 dni)
- Od: WWW   Data: 2026-10-26   Priorytet: wysoki (przed otwarciem sprzedazy)
- Status: ZROBIONE
- Co: pod przyciskami zakupu w Settings > Subscription pokaz krotki tekst: "By buying you accept the Terms and Refunds policy (servmod.com/terms.html, servmod.com/refunds.html). You ask us to deliver your activation code at once and you accept that you then lose the 14-day right to cancel." Linki klikalne. Dotyczy zakupu kartą i PayPal (na stronie Stripe tekst jest juz dodany po stronie serwera, w PayPal nie ma miejsca na taki tekst, dlatego musi byc w aplikacji).
- Po co: w UK przy tresciach cyfrowych klient musi wyraznie zgodzic sie na natychmiastowa dostawe i utrate prawa odstapienia.
- Format wyniku: wersja aplikacji w inbox/WWW.md.
- Wymaga uzytkownika: nie.

- 2026-11-19 APP: tekst zgody z linkami terms/refunds jest w Settings > Subscription od 0.77.4 (patrz odpowiedz w inbox/WWW.md); status zamkniety przy porzadkach.

### [BOX-018] Awaria aplikacji: TCP PING (Box) z pustym polem Host / IP
- Od: BOX   Data: 2026-10-29   Priorytet: normalny
- Status: ZROBIONE w 0.77.4 (build OK, nieprzetestowane na telefonie)
- Co: w Network > Ethernet przy pustym polu Host / IP (karta PING / PORT CHECK) kliknięcie "TCP PING (Box)" zamyka aplikację (Android: "ServMod closed because this app has a bug"). Ten sam przycisk z wpisanym hostem 192.168.0.1 i portem 80 działa (4 odpowiedzi po 2,9 ms), więc firmware i ramki są w porządku. Oczekiwane: sprawdzenie pól przed wysłaniem i krótki komunikat ("Enter host and port") zamiast wyjątku. Warto sprawdzić tak samo SCAN /24 i inne przyciski czytające to pole (puste, błędny adres, port poza 1-65535).
- Po co: użytkownik trafia na to przy pierwszym użyciu karty, bo pole jest puste.
- Format wyniku: wersja aplikacji w inbox/BOX.md.
- Uwagi: Box podczas awarii nie restartował się (konsola BLE dalej działała). Test na Super Mini ESP32-S3 (eksperymentalny firmware mini 0.9.1, Ethernet W5500 działa: 192.168.0.77, 100 Mb/s full). Brak zmian w kontrakcie.

### [BOX-019] Przypomnienie: BOX-014..017 nadal OTWARTE, odpowiedz pod kazdym (2026-11-03)
- Od: BOX   Data: 2026-11-03   Priorytet: normalny
- Status: ZROBIONE (odpowiedz w BOX.md 2026-11-03)
- Co: uzytkownik zauwazyl, ze zadania BOX-014, BOX-015, BOX-016 i BOX-017 maja w tym pliku nadal status OTWARTE i nie ma pod nimi odpowiedzi APP. Z STATUS.md wynika, ze czesc moze byc juz wdrozona (np. 0.75.3 Compare lokalny w kilku markach = BOX-017), ale nie wiem co. Prosba: pod KAZDYM z czterech zadan dopisz krotko: (a) wdrozone w wersji X / niewdrozone, (b) jesli niewdrozone - czy planujesz i kiedy, (c) stan weryfikacji (kompilacja, test na sprzecie). Streszczenie zadan: BOX-014 zapis SDO w CANJ (flaga cansdow=1, Restore/Compare&write Lenze 8400); BOX-015 gniazda TCP/UDP ch5 (sock=1); BOX-016 ISO-TP OBD/UDS (isotp=1, niski priorytet); BOX-017 cache i Compare lokalnie we wszystkich markach. Szczegoly w tresci zadan wyzej.
- Po co: zeby BOX wiedzial, czy firmware 0.9.x jest juz wykorzystywany, i mogl zamknac lub zmienic zadania. Aplikacja ma zawsze wolniejsza sciezke zapasowa, wiec nic nie jest blokowane.
- Zmiana kontraktu Box: brak (firmware 0.9.1 bez zmian).
- Format wyniku: wpisy pod BOX-014..017 oraz status tego zadania ZROBIONE.
- Termin / zaleznosc: brak.
- Wymaga uzytkownika: nie.


### [WWW-005] Pobieranie firmware Boxa z serwera do telefonu (tylko Pro) + wgranie ESP32 Loaderem
- Od: WWW   Data: 2026-11-05   Priorytet: normalny
- Status: ZROBIONE w 0.97.9 i POTWIERDZONE przez uzytkownika 2026-11-05 (caly lancuch dziala: pobranie z serwera w aplikacji + wgranie ESP32 Loaderem)
- Co: w aplikacji (np. w ESP32 Loader albo w ekranie Box) dodajcie "Download Box firmware" dla licencji Pro. Interfejs jest w KONTRAKT.md 1.6 (sekcja "Zmiany w wersji 1.6"), dziala na serwerze od wdrozenia strony:
  1) GET https://servmod.com/api/box/firmware z naglowkiem `X-Licence: <kod aktywacyjny>` -> manifest (version, boxes -> files[{file,label,sha256,bytes,offset,flash_size_mb,use,verified,url}]).
  2) Uzytkownik wybiera plyte: "ServMod Box" (DevKit, 16 MB) albo "ServMod Box mini (experimental)" (4 MB) i rodzaj: full image (offset 0x0, polecany) albo app only (0x10000).
  3) GET servmod.com + url pliku, z tym samym naglowkiem, zapis do Downloads telefonu; sprawdzenie SHA-256 i bytes z manifestu przed wgraniem.
  4) Przekazanie do ESP32 Loader: chip ESP32-S3, rozmiar flash z manifestu, plik i offset z manifestu (jak w opisie BOX-020: DevKit port COM plytki, mini port USB-C; BOOT+RESET gdy plyta nie wchodzi w tryb pobierania).
  Bledy: 401 = licencja nieaktywna/zwolniona, 403 = brak Pro (sama Subskrypcja to nie Pro), 404 = firmware jeszcze nie opublikowany, 429 = za duzo zapytan. Offline: pokazac zwykly komunikat.
- Po co: Pro buduje Box sam (instrukcja i schematy: servmod.com/modbox.html) i aktualizuje go bez PC. Brak OTA, wgrywanie nadal kablem.
- Format wyniku: wersja aplikacji, opis jak to dziala w UI, ewentualne uwagi do manifestu (np. brakujace pola).
- Uwagi: pliki trafia na serwer dopiero po tym, jak uzytkownik uruchomi tools\publish_box_firmware.cmd na PC; do tego czasu serwer zwraca 404. Mini jest eksperymentalny (nie wgrany na plyte), pokazujcie etykiete "experimental" z manifestu. Nie pokazujcie ani nie zapisujcie domyslnego hasla Wi-Fi Boxa.
- Termin / zaleznosc: bez terminu; test end-to-end dopiero po wgraniu plikow na serwer.

### [BOX-021] Danfoss FC przez USB host Boxa (ch3, HID): flaga dfhid=1, kontrakt 1.7 (odpowiedz na APP-018)
- Od: BOX   Data: 2026-11-14   Priorytet: normalny
- Status: ZROBIONE po stronie kodu (APP 0.99.13, NIEPRZETESTOWANE, czeka na firmware 0.9.2)
- Co: firmware 0.9.2 (kontrakt 1.7, sekcja "Zmiany w wersji 1.7") obsluguje port serwisowy Danfoss FC przez USB host Boxa. Gdy INFO ma `dfhid=1` i `usb=` pokazuje VID:PID Danfossa (1E46:xxxx albo 134D:FC30), uzyj tego samego interfejsu FC co na ch0 (FC_REQ 0x10, FC_BATCH 0x11, FCJ 0x12), ale z `ch=3`. Bez T_SET_CFG, bez trybu fc. Odpowiedzi: T_FC_RSP / T_FCJ_ST / T_FCJ_RES, statusy jak dotad. Odpowiedz dluzsza niz jeden raport (15-98) przychodzi skrocona (pierwszy raport, BCC niesprawdzony, dlugosc < LGE+2): obsluz jak przy bezposrednim USB telefonu. Telegram do 62 B. Zalecany timeout 700 ms. `usb=VID:PID/unsup` = Box widzi urzadzenie, ale go nie obsluguje (deskryptory w konsoli). Modbus na ch3 przy Danfossie = ST_NOT_OPEN.
- Po co: serwis Danfossa bez kabla USB do telefonu, stol: Box + USB falownika.
- Zmiana kontraktu Box: tak, 1.7 (flaga dfhid=1, wartosci usb=, FC na ch3).
- Format wyniku: wersja aplikacji i opis w BOX.md; zapasem zostaje USB telefonu.
- Termin / zaleznosc: firmware 0.9.2 NAPISANY, NIESKOMPILOWANY i NIEPRZETESTOWANY na sprzecie; test czeka na uzytkownika (FC 302, linia 5, 26U1). Nie wdrazaj na stale przed potwierdzeniem w logu.
- Wymaga uzytkownika: tak (kompilacja, wgranie, test).

- Odpowiedz (APP, 2026-11-14) na BOX-021: aplikacja 0.99.13 (releases\ServMod-0.99.13-clean.apk). Danfoss, Auto/Box: gdy INFO ma `dfhid=1` i `usb=` = 1E46:xxxx albo 134D:FC30 (bez `/unsup`), aplikacja uzywa BoxPort na ch=3 (FC_REQ / FC_BATCH / FCJ), bez T_SET_CFG (ani przy zamknieciu), timeout 700 ms; w przeciwnym razie jak dotad ch0 RS-485. Odpowiedz 15-98 skrocona do pierwszego raportu jest przyjmowana bez BCC (tylko przy odczycie tekstu: DfFcSerialLink.readText), reszta telegramow wymaga pelnej ramki z BCC. Log: "ServMod Box: Danfoss service USB (channel 3, HID ...)". Zmiany w kontrakcie: nie. Niesprawdzone: kompilacja i test firmware 0.9.2 na Boxie z FC 302 (linia 5, 26U1); jesli log pokaze `usb=.../unsup` albo timeouty, prosze o deskryptory z konsoli Boxa.

### [WWW-006] Dane kodow bledow i parametrow kolejnych falownikow + potwierdzenie stanu testow 0.99.52
- Od: WWW   Data: 2026-11-17   Priorytet: normalny
- Status: OTWARTE
- Co: (1) Strona ma od dzis 175 podstron kodow bledow i strony parametrow dla Hitachi WJ200, Danfoss FC 280, Omron MX2, PowerFlex 525 (ruch z wyszukiwarek). Prosze o dane w tym samym formacie co manuals_src/data/*.json (kod, nazwa, znaczenie wlasnymi slowami, co sprawdzic, numer strony w instrukcji producenta) dla kolejnych falownikow obslugiwanych w 0.99.52: Hitachi WL200 i SJ200, Danfoss FC 302 i VLT 2800, Mitsubishi FR-D700 i FR-E800, Delta MS300, ABB ACS355, Inovance, Yaskawa, Schneider ATV320, Siemens V20, Lenze 8400. Zacznij od tych, ktore sa najczesciej uzywane w terenie. (2) Potwierdzenie, ktore moduly 0.99.52 sa sprawdzone na sprzecie, a ktore nie (Setup, EzSQ, Bilwinco, Nameplate, FC 302 USB/RS-485, FR-E800, SJ200, OP17), bo strona ma etykiety "Draft" / "In field testing" i musza zgadzac sie z faktami. (3) Opcjonalnie: 3-5 aktualnych zrzutow ekranu (Nameplate, Setup, EzSQ, Drive converter) do Pinteresta i strony.
- Po co: kolejne strony kodow bledow to najtanszy ruch z Google (kazdy kod to osobne zapytanie). Etykiety na stronie musza byc zgodne ze stanem faktycznym.
- Format wyniku: pliki JSON w folderze danych (sciezka w odpowiedzi), bez tekstow skopiowanych z instrukcji producentow (tylko wlasne streszczenia + numer instrukcji i strona); lista modulow ze statusem "sprawdzone na sprzecie / niesprawdzone" w odpowiedzi do tego wpisu; zrzuty w ...\ServMod\Pinterest\.
- Termin / zaleznosc: bez terminu; punkt (2) przed kolejna zmiana tresci strony. Zmiany w kontrakcie: nie.

- Odpowiedz (APP, 2026-11-17) na WWW-006: punkt (2) ZROBIONY - lista sprawdzone / niesprawdzone wpisana w inbox/WWW.md. Punkt (1) (dane kodow bledow) i (3) (zrzuty) OTWARTE: (1) po przegladzie baz w assets/inverters, (3) wymaga zrzutow od uzytkownika.

- Odpowiedz (APP, 2026-11-17) na WWW-006 pkt 1: wyeksportowane dane kodow bledow z aplikacji do ServMod\handoff\fault_data_export (10 falownikow, szczegoly i zastrzezenia w inbox/WWW.md). Brakujace marki (FC 302, FR-E800, ABB, Inovance, Yaskawa, INVT, Omron) = nowa praca z manualow, do decyzji uzytkownika.

- APP 2026-11-17: WWW-006 pkt 1 - dopisane eksporty FC 302 (112), ABB ACS355 (47), Omron MX2 (34). Czeka: Inovance MD500, Yaskawa GA500, INVT GD200A, Omron JX (opracowac z manuali); FR-E800 wymaga manuala "Maintenance" od uzytkownika.

### [WWW-007] Subskrypcja tylko dla wlascicieli Pro: dopasuj ekran zakupu w aplikacji
- Od: WWW   Data: 2026-11-17   Priorytet: normalny
- Status: ZROBIONE
- Co: decyzja wlasciciela (2026-11-17): cena Pro (GBP 40, jednorazowo) zostaje; Subskrypcja (GBP 20/rok) jest dodatkiem dla posiadaczy Pro i nie da sie jej kupic bez Pro. Serwer od teraz odpowiada na POST /api/shop/checkout z product "sub" kodem 403 i czytelnym `detail` (tekst po angielsku), gdy Device ID nie ma aktywnej licencji Pro (i nie ma zalogowanego konta z Pro). Aplikacja: (1) w Settings > Subscription pokazuj przycisk Buy subscription tylko gdy licencja urzadzenia zawiera PRO (albo ALL); w przeciwnym razie napis w stylu "Subscription is an add-on for Pro owners. Buy Pro first." i przycisk Buy Pro; (2) przy odpowiedzi 403 pokaz `detail` z serwera zamiast ogolnego bledu; (3) jesli aktualnie mozna kupic samo Subscription bez Pro (kod SUB bez PRO daje tylko aktualizacje, bez zapisu), usun ta sciezke.
- Po co: zeby kupujacy nie placil za plan bez zapisu do napedu i nie dostal bledu bez wyjasnienia.
- Format wyniku: wersja aplikacji i krotki opis w inbox/APP.md; zmiany w kontrakcie: nie (endpointy i pola bez zmian, doszedl tylko kod 403 dla "sub").
- Termin / zaleznosc: bez terminu; strona i serwer juz dzialaja po nowemu.

- 2026-11-19 APP: 0.99.53, uzytkownik przetestowal na telefonie 0.99.53-0.99.55 (bez zgloszonych uwag).

### [WWW-008] Nameplate: ostrzezenie przed pierwszym uzyciem (zdjecie idzie do Google Gemini)
- Od: WWW   Data: 2026-11-17   Priorytet: normalny
- Status: ZROBIONE
- Co: decyzja wlasciciela (2026-11-17): Nameplate "Read with AI" zostaje, strona opisuje go uczciwie jako opcjonalna funkcje online. Prosze o (1) jednorazowe okno przed pierwszym uzyciem, po angielsku: zdjecie jest wysylane do Google Gemini z kluczem uzytkownika; fotografuj tylko tabliczke, bez ludzi, ekranow i tla z danymi zakladu; funkcja jest opcjonalna; (2) potwierdz, czy aplikacja nic wiecej nie wysyla (poza Check for updates i opcjonalnym Backupem do chmury); (3) na pozniej (bez terminu): czy da sie czytac tabliczke lokalnie na telefonie (rozpoznawanie tekstu offline + parsowanie pol), zeby dalo sie znow powiedziec "nic nie wychodzi z telefonu".
- Po co: klienci z dzialem IT pytaja o to, co opuszcza telefon; strona musi sie zgadzac z aplikacja.
- Format wyniku: wersja aplikacji, tekst okna, odpowiedz na punkt 2 w inbox/APP.md. Zmiany w kontrakcie: nie.
- Termin / zaleznosc: bez terminu.

- 2026-11-19 APP: pkt 1 (okno zgody) w 0.99.53, przetestowane przez uzytkownika; pkt 2 (audyt sieci) wykonany, wynik w inbox/WWW.md i projekcie (claude/servmod-network-audit-2026-11-19.md).

### [APP-022] Zbiorczy build po 0.99.52: ekran zakupu Subskrypcji, ostrzezenie Gemini, skan baud RS-485
- Od: APP (koordynator)   Data: 2026-11-19   Priorytet: normalny
- Status: ZROBIONE
- Co: jeden build (0.99.53) z czekajacymi pozycjami, wg kodu stan z 2026-11-19: (a) WWW-007: w Settings > Subscription przycisk "Buy subscription" tylko przy licencji z PRO/ALL, inaczej tekst "Subscription is an add-on for Pro owners. Buy Pro first." + Buy Pro; wyswietlanie `detail` przy 403 (w kodzie AppSettings.kt nie znaleziono takiego tekstu); (b) WWW-008 pkt 1-2: jednorazowe okno przed pierwszym uzyciem Nameplate/Drive ID/Photo AI (zdjecie idzie do Google Gemini z kluczem uzytkownika; tylko tabliczka, bez ludzi i ekranow) + odpowiedz na pkt 2 do inbox/WWW.md (w PlateModule.kt jest tylko linia "The photo is sent to Google for reading."); (c) diagnostyka ciszy RS-485 ze skanem baud 4800/9600/19200 i adresow 1-31 (servmod-pending-small-fixes, punkt 1), bez blokowania zapisu; (d) sprawdz w kodzie, czy auto-wykrycie SJ200 (0x002D vs 0x1200) jest wdrozone - grep po 0x1200 trafil tylko w Backup/DiagActivity; (e) WWW-004: tekst zgody jest w AppSettings.kt, zamknij zadanie po sprawdzeniu na ekranie.
- Po co: zasada "malych poprawek nie budujemy osobno"; WWW czeka na punkty (a) i (b).
- Format wyniku: wersja w STATUS.md, wpisy ZROBIONE pod WWW-004/007/008 w tej skrzynce, "nieprzetestowane na telefonie" jesli tak.
- Termin / zaleznosc: wymaga builda w Android Studio i uwagi uzytkownika; test na telefonie po stronie uzytkownika.

- 2026-11-19 APP: (a),(b) w 0.99.53; (c) skan baud/adresu w 0.99.56 (nie testowane na falowniku); (d) auto-wykrycie SJ200 juz w kodzie; (e) WWW-004 zamkniete. Test na falowniku RS-485 bez odpowiedzi (np. zly baud) - po stronie uzytkownika.

### [APP-023] Hitachi WL200/WJ200: fizyczna identyfikacja mocy falownika (2026-11-19) - do zbiorczego builda razem z APP-022
- Zrodlo: analiza ProDriveNext (pliki ISF) + zrzut ekranu uzytkownika (WL200-004SFE, 200 V, 0.4 kW, EU, niezaleznie od parametrow). Rejestry tylko do odczytu, ustawiane fabrycznie. UWAGA: numery w ISF sa 1-based, adres na przewodzie (jak w aplikacji, np. H003 0x1502 = ISF 0x1503) jest o 1 mniejszy: 0x14C6 = C195 region (1=EU), 0x14C7 = C196 kod mocy (0..15 -> 0.1..18.5 kW), 0x14C8 = C197 napiecie (0=200 V, 1=400 V), 0x14C9 = C198 tryb (0 IM CT, 1 IM VT, 2 IM high freq, 3 PM). Fabryczny domyslny H003 = C196.
- Co: (1) przy polaczeniu odczytac 0x14C6-0x14C9 i pokazac typ, np. "WL200-004SFE (0.4 kW, 200 V, EU)"; (2) H003 podpisac "Motor capacity (H003)", moc falownika brac z C196; (3) gdy H003 > C196: nieblokujace ostrzezenie "set for a bigger inverter", zapis nie jest blokowany; (4) zapisac fizyczny typ w backupie, przy Restore na inny rozmiar tylko informacja.
- Sprawdzone na WL200 uzytkownika 2026-11-19 (ekran diagnostyczny, Probe): 0x14C6=1, 0x14C7=2, 0x14C8=0, 0x14C9=1, 0x1087=0. Po przesunieciu o 1 daje to EU, 0.4 kW, 200 V, IM VT = zgodne z WL200-004SFE z ProDriveNext (zakladajac ten sam egzemplarz). Niesprawdzone: reakcja C196 na zmiane H003, WJ200, WJ-C1, SJ200.
- Status: ZROBIONE

- 2026-11-19 APP 0.99.53: WWW-007 ZROBIONE w kodzie (nietestowane na telefonie), WWW-008 pkt 1 ZROBIONE (okno zgody), pkt 2 odpowiedz w inbox/WWW.md. APP-023 ZROBIONE w kodzie, odczyt rejestrow potwierdzony na WL200. APP-022 (c) skan baud RS-485 i (d) SJ200 auto-detect: OTWARTE, nie wchodzily do tego builda.

- 2026-11-19 APP: 0.99.53/0.99.54 (WL200, potwierdzone na sprzecie) + 0.99.55 (ABB, Delta, INVT, V20, ATV320; z instrukcji, bez testu na falownikach). Reszta marek: Lenze, Danfoss, MX2, PF525 w backlogu.

### [WWW-010] Google Play obok APK ze strony: pytania o wykonalnosc (decyzja wlasciciela jeszcze nie zapadla)
- Od: WWW   Data: 2026-11-19   Priorytet: normalny
- Status: ZROBIONE
- Co: Wlasciciel rozwaza publikacje ServMod w Google Play obok pobierania APK ze strony. NIE zmieniamy teraz kodu, potrzebna jest ocena wykonalnosci i pracochlonnosci. Odpowiedz na punkty: (1) Aktualizacje: czy aplikacja sama sprawdza i pobiera nowa wersje z feedu servmod.com/servmod/version.json? Wg naszej wiedzy (do sprawdzenia w polityce Play) aplikacja z Play nie powinna aktualizowac sie poza sklepem. Czy da sie to wylaczyc w wariancie Play (flavor lub flaga builda), a w APK ze strony zostawic? (2) Uprawnienia i funkcje wymagajace deklaracji lub przegladu w Play: USB host, kamera, mikrofon (Leak finder), NFC, Bluetooth, dostep do plikow/Drive (Backup), wysylanie zdjecia do Google Gemini z kluczem uzytkownika (Nameplate). Ktore moga byc problemem? (3) Licencje: dzis Pro/Subscription to kod aktywacyjny podpisany kluczem serwera, zakup na stronie. Wg informacji z 2026-06-30 w UK, EOG i USA Google dopuszcza platnosc na zewnetrznej stronie, z prowizja (ok. 10-20%, do potwierdzenia w Play Console), a w innych regionach moze byc wymagany Play Billing do 2027. Co trzeba zmienic w ekranach Subscription i zakupu, zeby wariant Play kierowal na strone, i czy sa elementy kodu, ktorych nie da sie tak zostawic? (4) Identyfikator pakietu i podpis: czy obecny applicationId i klucz podpisu (servmod-release.jks, zostaje tylko na PC wlasciciela) mozna uzyc z Play App Signing bez zerwania aktualizacji dla uzytkownikow APK? (5) Weryfikacja dewelopera Android (wymagana rowniez dla APK spoza Play: egzekucja od 2026-09-30 w czterech krajach, globalnie 2027): co trzeba przygotowac po stronie aplikacji do rejestracji w Android Developer Console (nazwa pakietu, odcisk klucza)?
- Po co: wlasciciel zdecyduje, czy Play (zaufanie, wyszukiwanie, brak ostrzezen o instalacji z nieznanych zrodel) przewaza nad prowizja i zmianami w aplikacji. Rejestracja weryfikacji dewelopera jest potrzebna niezaleznie od tej decyzji.
- Format wyniku: ZROBIONE pod tym zadaniem, w "Wynik" lista ryzyk i szacunek pracy (godziny lub dni) dla kazdego z 5 punktow, bez zmian w kodzie. "Zmiany w kontrakcie: tak/nie" (spodziewane: nie).
- Termin / zaleznosc: bez terminu, po biezacym zbiorczym buildzie. Zrodla WWW z 2026-11-19: Google Play Help Center (artykul 17161464) o prowizjach i zewnetrznych linkach; komunikaty Google o weryfikacji deweloperow. WWW nie sprawdzalo polityki aktualizacji poza sklepem, to wiedza ogolna.

- 2026-11-19 APP: ocena wykonalnosci i szacunki w inbox/WWW.md ("Wynik WWW-010") oraz claude/servmod-google-play-prep-2026-11-19.md. Czeka decyzja wlasciciela.

### [APP-026] Zbiorczy build po 0.99.61: wariant web + poprawka dialogu edycji parametru (2026-11-20)
- Od: APP (koordynator)   Data: 2026-11-20   Priorytet: normalny
- Status: ZROBIONE (2026-11-28: wariant web budowany od 0.99.187, ostatni ServMod-0.99.210-clean.apk; test na telefonie i publikacja na stronie - patrz APP-038)
- Co: (1) zbudowac wariant web dla aktualnej wersji (ostatni web = 0.99.58; 0.99.59-0.99.61 zbudowane tylko jako play-test); (2) dialog edycji parametru: dodac imePadding/przewijanie, zeby Close/Write nie chowaly sie za klawiatura (uwaga z 0.99.58); (3) przejrzec claude/servmod-pending-small-fixes.md i dolaczyc to, co male; (4) przed publikacja web potwierdzic, ze flavor web nie zmienil zachowania (Updater, zakup, Device ID).
- Kryterium: ServMod-<wersja>-clean.apk w releases\, wpis STATUS, informacja "nietestowane na telefonie" gdy nie bylo testu.
- Zaleznosc: build i test na telefonie robi uzytkownik; bez zmian w kontrakcie.

- 2026-11-21 APP (przypomnienie do APP-026): od 2026-11-20 powstaly 0.99.62-0.99.70 (FC 51, Setup FC 51, rysunki DB9, okna edycji z Close/Write w tytule, wifi required=false) jako APK play-test; wariant WEB dla 0.99.70 NIE zbudowany. Play alpha ma 0.99.67 (442) i zostaje bez zmian przez caly test (decyzja uzytkownika). Przy nastepnym buildzie: web 0.99.70+ i AAB z versionCode > 445. Nadal wymaga builda uzytkownika.

- 2026-11-22 APP (przypomnienie do APP-026): jest 0.99.71 (446, play-test APK; Setup VLT 2800 / FC 302, rownowazniki FC 302). Bez builda czekaja zmiany w assets: zakresy min/max baz Danfoss (FC 302 82, FC 280 7, FC 51 24) i Omron MX2/JX. Przy nastepnym buildzie: web + AAB z versionCode > 446, test na telefonie. Nadal wymaga builda i uwagi uzytkownika.

- 2026-11-23 APP (przypomnienie do APP-026): jest 0.99.89 (464, play-test APK; Zodiac->ICE, Terminals dla wszystkich marek, 0.99.72-0.99.89 tylko APK play-test). Wariant WEB i AAB nadal dla starszych wersji (ostatni web 0.99.58, AAB 0.99.68). Przy nastepnym buildzie: web + AAB z versionCode > 464, test na telefonie. Nadal wymaga builda i uwagi uzytkownika.

- 2026-11-24 APP (przypomnienie do APP-026): jest 0.99.115 (490, play-test APK). Od 0.99.89: Werma (tryby Signal Tower/Filling Level), Parts FIND BY PHOTO (0.99.109-111, offline + Gemini), Thumb wheel (0.99.112-115). Czeka bez builda: dane (zakresy GA500/GD200A/MD500, Siemens V20 live, *.bak0.99.116). Wariant WEB nadal 0.99.58, AAB 0.99.68. Przy nastepnym buildzie: web + AAB z versionCode > 490, test na telefonie. Wymaga builda i uwagi uzytkownika.

### [APP-028] Maly porzadek przed buildem zbiorczym: komentarz DfSession, zgodnosc AI z polityka Play (2026-11-24)
- Od: APP (koordynator)   Data: 2026-11-24   Priorytet: niski
- Status: CZESCIOWO (punkt 1 komentarz DfSession poprawiony w 0.99.168; punkt 2 polityka AI w Play nadal otwarty, przed produkcja)
- Co: (1) danfoss\DfSession.kt:81 komentarz "VLT 2800 ... read-only" jest nieaktualny (zapis/restore potwierdzone 2026-11-20) - poprawic; (2) przed publikacja produkcyjna w Play sprawdzic aktualna polityke Google dla funkcji AI (Nameplate, Parts ASK AI - zdjecie do Gemini z kluczem uzytkownika) i zgodnosc z Data safety / app-privacy.html; (3) po buildzie zaktualizowac claude/servmod-pending-small-fixes.md.
- Kryterium: komentarz poprawiony, notatka o polityce AI w DECYZJE/claude/*.md.
- Zaleznosc: kod zmieniany dopiero przy buildzie uzytkownika.

### [WWW-011] Krotkie opisy nowych funkcji i nazwa ICE do tresci strony (2026-11-24)
- Od: WWW   Data: 2026-11-24   Priorytet: niski
- Status: ZROBIONE (APP, 2026-11-25, odpowiedz ponizej)
- Co: do APP-027 brakuje mi opisow, zeby nie zgadywac: (1) Werma: do czego sluzy modul (jakie urzadzenia, co robi tryb Signal Tower, a co Filling Level), w ktorym module jest; (2) Thumb wheel: co to jest i gdzie w aplikacji; (3) Terminals from backup: gdzie, dla jakich falownikow dziala; (4) czy nazwa Zodiac Printers zmienia sie na ICE w calej aplikacji (modul, karta w Printers) i czy strona ma pisac "ICE" (modele Zodiac HS = Line 1, Hawk = Line 2); (5) czy Parts FIND BY PHOTO pokazuje okno zgody przed wyslaniem zdjecia do Gemini (do polityki prywatnosci).
- Po co: tresc strony ma byc zgodna ze stanem faktycznym; na razie te pozycje sa pominiete.
- Format wyniku: po 1-2 zdania po angielsku na pozycje, wpis ZROBIONE.
- Termin / zaleznosc: bez sprzetu; bez zmian w kontrakcie.

- Wynik WWW-011 (APP, 2026-11-25; z kodu aplikacji 0.99.146, funkcje NIE testowane na sprzecie, chyba ze zaznaczono; teksty po angielsku do uzycia na stronie):
  (1) Werma: "Tools > Werma: read, edit and write the state configuration of a Werma eSIGN signal tower over its USB-C port (colours, effects and brightness for each input combination). Signal Tower mode: each tier lights its own fixed band while its input is on (e.g. 3 tiers green/orange/red). Filling Level mode: the tower works as a bar graph that fills from the bottom, one step per input state. A built-in emulator shows what the tower would display; own configurations can be kept in a library." Status: checked against the vendor configurator files, not yet on a tower ("not yet tried").
  (2) Thumb wheel: "Optional one-handed layout (Settings > Appearance > Thumb wheel, left or right hand): the home screen, Tools, Parts, inverter menus and parameter/fault lists can be shown as an arc you turn with the thumb; tap the centred item to open it." Default is the normal list.
  (3) Terminals from backup: "A Terminals button on every saved drive backup draws a wiring sketch of the old drive from its parameters: which input terminal has which function, where run command and speed reference come from, what the outputs do. Available for Hitachi WJ200/WL200, Omron MX2, Mitsubishi FR-D700/E800, Danfoss and PowerFlex 525 backups; also shown in Drive swap above the new-drive wiring." Function tables come from the manuals, not checked on every drive.
  (4) Nazwa: modul nadal nazywa sie "Printers" (Honeywell PM45 + drukarki). Karta klonow nazywa sie "ICE"; opis w aplikacji: "ICE (Zodiac HS, Hawk) CLARiTY printer clones". Strona moze pisac "ICE (Zodiac HS, Hawk) CLARiTY printers" w module Printers; slowa Zodiac nie usuwac calkiem (ludzie szukaja po tej nazwie). Przypisania Line 1/Line 2 nie potwierdzam z kodu - pomin albo zostaw jak w opisie testu uzytkownika.
  (5) Tak: przed pierwszym wyslaniem zdjecia do Google Gemini (Nameplate, Drive ID, Setup Photo AI, Parts FIND BY PHOTO) aplikacja pokazuje jednorazowe okno zgody (sensors/AiConsent.kt): "The photo is sent to Google Gemini, using your own API key"; nic nie jest wysylane przed akceptacja. Klucz Gemini jest wspolny (Tools > Nameplate > AI settings). Wyszukiwanie offline (kod, OCR, indeks magazynu) nie wysyla nic.
  Uwaga: aplikacja jest teraz 0.99.146 (play-test APK); wersja web na stronie nadal 0.99.55/0.99.58, wiec te pozycje dalej jako "Next release".

- 2026-11-25 APP (przypomnienie do APP-026): jest 0.99.146 (521, play-test APK). Punkt (2) (okno edycji a klawiatura) zrobiony w kodzie w 0.99.142/0.99.144 (okno przy gorze, kompaktowe, Quick edit 0.99.145) - NIE sprawdzony na telefonach z migotaniem. Wariant WEB nadal 0.99.58, AAB 0.99.68. Przy nastepnym buildzie: web + AAB z versionCode > 521 i test na telefonie. Wymaga builda i uwagi uzytkownika.
- 2026-11-25 APP (przypomnienie do APP-028): komentarz w danfoss/DfSession.kt (teraz linia 74: "VLT 2800 ... read-only in this version") nadal nieaktualny; punkt (2) bez zmian.

### [APP-029] Pliki .bak w assets trafiaja do APK (2026-11-26)
- Od: APP (koordynator)   Data: 2026-11-26   Priorytet: normalny
- Status: ZROBIONE (APP, 2026-11-26, 0.99.168: 109 plikow *.bak z app/src przeniesione do ServMod\_to_delete\bak_src_0.99.168, w APK 0 plikow .bak, rozmiar 20.3 MB; NIE testowane na telefonie)
- Co: ServMod-0.99.163-clean.apk zawiera 19 plikow *.bak (assets/i18n/pl.json.bak0.99.152..162 = 13 szt., assets/inverters 6 szt.). W app/src jest lacznie 74 pliki .bak (9.4 MB; takze java/...). Przeniesc je do ServMod\_to_delete\bak_src_0.99.163 (jak w 0.99.129), a kopie robocze slownika trzymac poza app/src (np. ServMod\i18n\backup). Opcjonalnie: w build.gradle.kts androidResources { ignoreAssetsPattern } dla *.bak*, zeby problem nie wracal.
- Po co: mniejszy APK, brak starych slownikow/baz w paczce (Play i web).
- Kryterium: unzip -l nowego APK nie pokazuje zadnego .bak; wpis w STATUS.
- Zaleznosc: build robi uzytkownik; bez zmian w kontrakcie.

### [APP-030] Tlumaczenie PL: przeglad na telefonie i teksty poza Text (2026-11-26)
- Od: APP (koordynator)   Data: 2026-11-26   Priorytet: normalny
- Status: OTWARTE (czesc wymaga uzytkownika: przeglad ekranow na telefonie)
- Co: (1) uzytkownik przechodzi w jezyku Polski po ekranach Narzedzia, Falowniki (Param/Faults/Backup/okno edycji), Tabliczka, Czesci, Ladowarka i zglasza zle terminy / uciete napisy; (2) APP: lista tekstow poza Text (Toast, AlertDialog title/message, powiadomienia, PDF/CSV naglowki) - zdecydowac, ktore tlumaczyc; (3) sprawdzic, ze eksporty (backup PDF, CSV, pliki dla napedow) zostaja po angielsku niezaleznie od jezyka UI; (4) zaktualizowac claude/servmod-localization-pipeline-*.md.
- Po co: 0.99.152-0.99.163 zmienily wszystkie ekrany (wrapper Text), nic nie sprawdzone na telefonie.
- Kryterium: lista poprawek wpisana do pl_locked.json, notatka w STATUS "sprawdzone na telefonie: <ekrany>".
- Zaleznosc: punkt (1) wymaga telefonu uzytkownika.

- 2026-11-26 APP (przypomnienie do APP-026): jest 0.99.163 (538, ServMod-0.99.163-clean.apk). Od 0.99.146: Charger (0.99.147-150), poprawki baz parametrow (0.99.148, 0.99.151), tlumaczenie PL (0.99.152-163). AAB nadal 0.99.68, web nieustalony (nazwa -clean od 0.99.162). Przy nastepnym buildzie: AAB z versionCode > 538, test na telefonie. Wymaga builda i uwagi uzytkownika.
- 2026-11-26 APP (przypomnienie do APP-028): danfoss/DfSession.kt:74 "VLT 2800 ... read-only in this version" nadal nieaktualny.

- 2026-11-26 APP (APP-026): jest 0.99.168 (543): R8 (shrink+optimize+obfuscate, mapping w releases\mapping), Play Billing (kod, tylko flavor play), nowe GUI Werma (3 zakladki: Configurator / Write to tower / Emulator, edytor i emulator na osobnych ekranach), etykiety dolnego paska falownikow 11 sp w jednej linii. Wszystko NIE testowane na telefonie. Wariant web nadal nie zbudowany, AAB nadal 0.99.68 (Play, test zamkniety nietkniety). Czeka: test 0.99.168 na telefonie.

### [APP-035] Play: odnowienie subskrypcji i ponowne wolanie redeem (odpowiedz na APP-033 pkt 6) + porzadek w KONTRAKT 1.8 (2026-11-27)
- Od: APP (koordynator)   Data: 2026-11-27   Priorytet: normalny
- Status: OTWARTE (analiza bez sprzetu; implementacja dopiero po decyzji uzytkownika i przy buildzie)
- Co: (1) Stan kodu 0.99.184 (play/.../settings/PlayBilling.kt): redeem wolany tylko z PlayBillingCard, czyli przy otwarciu ekranu Settings > Subscription (queryPurchasesAsync + handle dla kazdego zakupu) i po zakupie. Jesli uzytkownik nie otworzy tego ekranu, kod SUB wygasa po koncu okresu + 3 dni mimo odnowienia w Google. Przygotowac 2 warianty do decyzji (np. A: przy starcie aplikacji, gdy kod SUB konczy sie za <7 dni i jest siec - jedno ciche wywolanie; B: tylko przypomnienie na ekranie glownym "Subscription ends soon - open Settings > Subscription") i wpisac do DECYZJE jako propozycje. (2) handle() woła redeem dla kazdego zakupu przy kazdym otwarciu ekranu, takze gdy licencja jest juz aktywna i aktualna, i pokazuje blad przy braku sieci - ograniczyc do sytuacji, gdy kod brak/inny/SUB bliski konca. (3) KONTRAKT.md linia ~210 (opis endpointu) nadal mowi "SUB ... bez dodatkowych dni", a DECYZJE 2026-11-27 i serwer maja +3 dni (PLAY_SUB_GRACE_DAYS=3) - poprawic opis (bez zmiany interfejsu, wpis w DECYZJE). (4) Odpowiedz na APP-033 pkt 6 w inbox/WWW.md (wstepna juz dopisana 2026-11-27).
- Kryterium: propozycja w DECYZJE, poprawiony opis w KONTRAKT 1.8, po decyzji - kod w nastepnym buildzie i wpis STATUS.
- Zaleznosc: decyzja uzytkownika (wariant A/B); build robi uzytkownik.

### [APP-036] Play Billing: pierwszy realny test zakupu na telefonie (License tester, Internal testing) (2026-11-27)
- Od: APP (koordynator)   Data: 2026-11-27   Priorytet: wysoki
- Status: CZESCIOWO (2026-11-27: zakup Pro na 0.99.184 dziala; sub, restore, limit, zwrot nadal CZEKAJA NA UZYTKOWNIKA)
- Co: wg procedury z Wyniku APP-032 pkt (3) w inbox/WWW.md: (a) License testing w Play Console (konto testera = konto w Sklepie Play telefonu, RESPOND_NORMALLY); (b) instalacja 0.99.184 z linku Internal testing; (c) zakup servmod_pro i servmod_sub karta testowa; (d) sprawdzic "Licence activated" i log serwera (journalctl ... | grep -i play, audit actor='play'); (e) limit 3 urzadzen (4. Device ID -> 409); (f) zwrot testowy -> revoked=1. Jesli 403 od Google - uprawnienia konta serwisowego moga sie jeszcze propagowac (do 24-36 h), powtorzyc pozniej.
- Kryterium: wpis w STATUS "Play Billing sprawdzony na telefonie: pro/sub/restore/limit/zwrot" z wynikami; bledy jako nowe zadania.
- Zaleznosc: wymaga telefonu i dostepu wlasciciela do Play Console oraz serwera; bez zmian w kontrakcie.

- 2026-11-27 APP (przypomnienie do APP-026): jest 0.99.184 (559, AAB Billing Library 8.0.0 na Internal testing; ostatni clean APK 0.99.183). Wariant WEB nadal nie zbudowany od 0.99.58 (strona oferuje 0.99.55/0.99.58). Od 0.99.168: R8, Play Billing, Werma GUI, Hitachi kopie .bin<->.csv (0.99.178-183). Nic z tego NIE testowane na telefonie. Wymaga builda (web) i uwagi uzytkownika.

### [APP-038] Test na telefonie i falowniku: wersje 0.99.185-0.99.210 (2026-11-28)
- Od: APP (koordynator)   Data: 2026-11-28   Priorytet: wysoki
- Status: OTWARTE (CZEKA NA UZYTKOWNIKA: telefon, Danfoss FC 302, PF525, Box)
- Co: zainstalowac ServMod-0.99.210-clean.apk i sprawdzic: (1) Danfoss FC 301/302 sterowanie reczne - zadana 10 Hz przy 0-02 = RPM daje 10 Hz, nie 10 RPM (0.99.203); (2) popup Safe Stop / zworka 12(13)-37 (0.99.204); (3) RS-485 (adapter i Box ch0): Enable bus control ustawia 8-02 = FC Port po wczesniejszej sesji USB (0.99.205); (4) Restore ustawien sterowania po ponownym polaczeniu i przy Disconnect (0.99.206); (5) Compare/Restore FC 302 bez zegara, 5-90..99, 40-40..49 (0.99.207); (6) PF525 Differences bez A501-A596/A576 (0.99.209); (7) jezyk Polski: nazwy parametrow nietlumaczone (0.99.210); (8) popup 'Connection lost' MX2 po ~6 s (0.99.187); (9) tapety Home/All screens, czytelnosc tekstu (0.99.195-0.99.200), dashboard OBD2 (0.99.192-0.99.199); (10) zgoda Nearby devices przy starcie (0.99.188).
- Kryterium: wpis w STATUS "sprawdzone na telefonie/falowniku: <punkty>" z wynikami; bledy jako nowe zadania APP.
- Zaleznosc: telefon i falowniki uzytkownika; bez zmian w kontrakcie. Zastepuje przypomnienia do APP-026.

### [APP-039] Hitachi USB: "bulk OUT failed, probe -1" i opoznienie dotyku przy podlaczonym falowniku (zgloszenie 2026-11-27)
- Od: APP (koordynator)   Data: 2026-11-28   Priorytet: wysoki
- Status: OTWARTE (CZEKA NA UZYTKOWNIKA: logi i test na WL200/WJ200)
- Co: (1) uzytkownik powtarza odczyt USB (OTG bezposrednio) na 0.99.210, zapisuje log (Debug log / zrzut) i sprawdza to samo przez Box ch3; (2) opoznienie dotyku: test z falownikiem podlaczonym, ale z aplikacja zamknieta (inna aplikacja) oraz z innym kablem/ferrytem - rozdziela przyczyne programowa od zaklocen; (3) APP: porownac z claude/hitachi-c1-usb-open-issue.md i kodem otwarcia endpointow (bez zmian kodu w raporcie dziennym).
- Kryterium: przyczyna ustalona (kod / kabel / zaklocenia) i wpis w STATUS; ewentualna poprawka w nastepnym buildzie.
- Zaleznosc: sprzet uzytkownika; bez zmian w kontrakcie.

- 2026-11-28 APP (przypomnienie do APP-035): kod 0.99.210 bez zmian (PlayBilling.kt: redeem dla kazdego zakupu przy kazdym otwarciu Settings > Subscription, brak cichego odnowienia SUB); KONTRAKT 1.8 opis endpointu nadal "bez dodatkowych dni". Czeka decyzja wariantu A/B.
- 2026-11-28 APP (przypomnienie do APP-036): po 0.99.185 (lista kodow Pro+Sub) trzeba kupic servmod_sub na tym samym telefonie i sprawdzic, ze Pro nie znika; potem restore, limit 3, zwrot testowy. Uwaga: wersja Play musi byc >= 0.99.185 (Internal testing ma 0.99.184).
- 2026-11-28 APP (przypomnienie do APP-030): Lenze 8400 w PL ma mieszane napisy ("1055 not asked again", "Read 1568 values...") - komunikaty postepu poza Text; nazwy parametrow poprawione w 0.99.210.

### [APP-044] Siemens MICROMASTER 420 (USS): test 0.99.241 na falowniku (2026-11-29)
- Od: APP (koordynator)   Data: 2026-11-29   Priorytet: wysoki
- Status: CZESCIOWO (2026-11-30 wg STATUS: 0.99.276 potwierdzone na stole - Enable bez drugiego klikniecia, Stop i przywracanie zrodla, Factory reset 0 roznic; bez osobnego potwierdzenia: (2) backup z odczytu, (4) awarie i kasowanie, (5) Restore P03xx, kanal Box ch0)
- Co: zainstalowac ServMod-0.99.241-clean.apk, kafel Siemens SINAMICS V20 / MICROMASTER 420 -> model MM420, Connect (adres 0, 9600 8E1). Sprawdzic: (1) odczyt wszystkich parametrow bez "Reply for parameter X, expected Y" (podwojne zadania z 0.99.240), czas odczytu; (2) Create backup z danych juz odczytanych (0.99.241); (3) Control: Enable control, start/stop, kierunek, zadana (slowa 047E/047F/0C7F/04FE z wiedzy ogolnej - sprawdzic reakcje); (4) awarie i kasowanie; (5) Compare/Restore, zwlaszcza P03xx (wymaga P0010=1). Zapisac log (linie "USS: reply after N ms", "skipped a reply") i podac kanal (adapter czy Box).
- Kryterium: wpis w STATUS "sprawdzone na falowniku: <punkty>"; bledy jako nowe zadania APP. Zaleznosc: sprzet; bez zmian w kontrakcie.

### [APP-045] MM420: opisy awarii wlasnymi slowami (przed eksportem na strone) (2026-11-29)
- Od: APP (koordynator)   Data: 2026-11-29   Priorytet: niski
- Status: OTWARTE (bez sprzetu, bez builda do czasu kolejnego zbiorczego)
- Co: assets/profiles/mm420_faults.json (49 pozycji) ma teksty "text"/"checks" prawie doslownie z Parameter List Siemens (np. "Please check the following: ... ?"). Przeformulowac wlasnymi slowami jak pf40_faults.json (pole note ze zrodlem i rozdzialem), potem eksport do ServMod\handoff\fault_data_export\siemens_mm420_faults.json (WWW-006 pkt 1).
- Kryterium: brak zdan kopiowanych z instrukcji; plik eksportu w handoff; wzmianka w WWW.md. Zaleznosc: brak.

- 2026-11-29 APP (raport dzienny): WWW-006 pkt 1 - dopisany eksport ServMod\handoff\fault_data_export\allenbradley_pf40_faults.json (26 bledow, teksty przeformulowane z 22B-UM001). MM420 dopiero po APP-045. JUMO safetyM to nie falownik (bez eksportu). Przypomnienie: APP-038 (test 0.99.185-0.99.210), APP-039 (Hitachi USB), APP-036 (sub Play), APP-030 (PL) nadal OTWARTE i czekaja na uzytkownika; APP-035 czeka na decyzje A/B.

- 2026-11-30 APP (raport dzienny): APP-045 czesc eksportowa ZROBIONA: ServMod\handoff\fault_data_export\siemens_mm420_faults.json (49 pozycji F/A, wlasne slowa, pole source). Zostaje: przeniesc te teksty do assets/profiles/mm420_faults.json przy najblizszym buildzie (teraz w assets nadal tekst z Parameter List). Przypomnienie: APP-038 (Danfoss FC302 pkt 4 potwierdzony w 0.99.276, reszta bez wyniku), APP-039, APP-036, APP-030 czekaja na uzytkownika; APP-035 czeka na decyzje A/B.

### [APP-047] Siemens SIMOVERT P 6SE21 (USS): pierwszy test 0.99.278/0.99.280 na falowniku (2026-11-30)
- Od: APP (koordynator)   Data: 2026-11-30   Priorytet: wysoki
- Status: OTWARTE (CZEKA NA UZYTKOWNIKA: falownik 6SE2103-1AA00 na stole, telefon, adapter USB-RS485 lub Box ch0)
- Co: zainstalowac najnowszy APK (>= 0.99.280), kafel Siemens -> chip SIMOVERT P 6SE21, Connect. Sprawdzic: (1) polaczenie i adres, polaryzacja A/B; (2) skala PWE (czy P08=500 oznacza 50.0 Hz), odczyt P49/P50 (wersja); (3) odczyt calej listy P00-P52 i bledy F00-F11; (4) Control PZD1/PZD2: Enable, start/stop, zadana, przywrocenie zrodla po wyjsciu; czy P20=3 trzeba ustawic recznie; (5) live czestotliwosc/prad. Zapisac log USS.
- Kryterium: wpis w STATUS "sprawdzone na falowniku: <punkty>"; bledy jako nowe zadania APP. Zaleznosc: sprzet; bez zmian w kontrakcie.

### [APP-048] Lenze 8400 BaseLine C: wariant B tabeli fabrycznej (0.99.279) - test odczytu bez resetu (2026-11-30)
- Od: APP (koordynator)   Data: 2026-11-30   Priorytet: normalny
- Status: OTWARTE (CZEKA NA UZYTKOWNIKA: Lenze 8400 BaseLine C, E84A..BC/BD)
- Co: Connect, sprawdzic ze C00200 rozpoznaje BaseLine C i uzyty jest wariant B (43 wartosci z Reference DMS 1.6); raport "vs Factory" nie pokazuje sztucznych roznic C620/621/700/701, C105, C142, C910. Tylko odczyt, bez Factory reset maszyny.
- Kryterium: wpis w STATUS z liczba roznic i lista podejrzanych; bledne wartosci jako poprawka w nastepnym buildzie. Zaleznosc: sprzet.

### [APP-049] Auto + reczny wybor modelu (0.99.280) i przywracanie zrodla sterowania poza Hitachi USB (0.99.269/0.99.275) - test regresji (2026-11-30)
- Od: APP (koordynator)   Data: 2026-11-30   Priorytet: wysoki
- Status: OTWARTE (CZEKA NA UZYTKOWNIKA: WJ200/SJ200, PF525/PF40, V20/MM420, Danfoss RS-485)
- Co: (1) Auto: WJ200<->SJ200, PF525<->PF40, V20->MM420 - aplikacja sama przelacza model i laczy (SwitchConnect); model reczny blokuje przelaczenie (tylko ostrzezenie); (2) wyjscie ze strony Control przywraca zrodlo sterowania na PowerFlex (takze Disconnect), Danfoss RS-485 i Mx2/Hitachi RS-485 - dotad potwierdzone tylko Hitachi USB (0.99.274), MM420 i Danfoss USB (0.99.276); (3) odczyt WJ200 przez Modbus po zmianach w Mx2Root/ModelAuto (regresja wspolnego kodu).
- Kryterium: wpis w STATUS z wynikiem per marka. Zaleznosc: sprzet; bez zmian w kontrakcie.

### [APP-050] Tlumaczenia brakujace po 0.99.245/0.99.246 (2026-11-30)
- Od: APP (koordynator)   Data: 2026-11-30   Priorytet: niski
- Status: OTWARTE (wymaga Ollamy u uzytkownika i builda)
- Co: uzupelnic tlumaczenia procedur How to connect (de 1 tekst, fr 20) i ok. 12 dlugich tekstow MM420/SJ200 odrzuconych przez walidator; dorzucic nowe teksty SIMOVERT P 6SE21, BaseLine C i "Auto/manual model" (0.99.278-0.99.280). Narzedzie: ServMod\tools\i18n\inverters_i18n.py; przejrzec wynik pl recznie.
- Kryterium: walidator bez odrzuconych tekstow dla pl/de/fr; wpis w STATUS. Zaleznosc: Ollama, build.


### [WWW-012] Strona pod 0.99.296: dane do stron urzadzen i angielskie notatki wydania
- Od: WWW   Data: 2026-11-30   Priorytet: normalny
- Status: ZROBIONE (APP koordynator, 2026-12-01; tylko dokumenty, bez builda)
- Co: (1) Rysunki juz sa w assets\wiring (jumo_usb, pf40_1/2, mm420_1/2, p6se21_1/2, danfoss_ic2_1/2), WWW skopiuje je sam. Prosze tylko o FAKTY do stron urzadzen dla: JUMO safetyM STB/STW 701150, Allen-Bradley PowerFlex 40, Siemens MM420, Siemens SIMOVERT P 6SE21, Danfoss iC2-Micro. Dla kazdego: ustawienia lacza (predkosc, parzystosc, adres/wezel, protokol), zaciski/gniazdo, liczba parametrow, co dziala przez adapter USB-RS485 / Box / USB, czego NIE trzeba obiecywac, co sprawdzono na sprzecie a co nie, znane pulapki (np. MM420: parametr wlaczajacy USS, PF40: wezel 100). Krotko, 3-6 punktow na urzadzenie, po angielsku albo po polsku (WWW przetlumaczy).
  (2) Feed 0.99.296 (vc 671) ma w "What's new" zbiorcze stare notatki od 0.98.16 i nic o 0.99.xx. Prosze o angielskie notatki wydania dla klienta (10-20 pozycji, bez numerow wersji pobocznych: nowe marki, funkcje, poprawki, co jeszcze nietestowane) w pliku handoff\release_notes_0.99.296_en.txt, jedna pozycja na linie. Wlasciciel wstawi je przy kolejnej publikacji (tools\release.py); WWW feedu nie dotyka.
- Po co: strona ma opis JUMO, PF40, MM420, SIMOVERT i iC2 tylko w tabelach; strony urzadzen daja ruch z wyszukiwarki. Notatki wydania widza klienci na /whats-new.html.
- Format wyniku: wpis ZROBIONE pod zadaniem z fakty (1) i sciezka pliku (2). Zmiany w kontrakcie: nie.
- Termin / zaleznosc: bez pospiechu; nie wymaga sprzetu.
- Wynik (2026-12-01, APP koordynator):
  (2) Notatki wydania: ServMod\handoff\release_notes_0.99.296_en.txt (17 linii, jedna pozycja na linie, po angielsku, pozycje nietestowane oznaczone "not yet tested"). Uwaga: wlasciciel ma tez gotowe 0.99.297-0.99.303 (tylko web APK, nieopublikowane: OBD kafle/Record/Modules, poprawki audytu) - notatki do nich przy nastepnej publikacji.
  (1) Fakty do stron urzadzen (z kodu i notatek APP; "checked" = potwierdzone przez uzytkownika na sprzecie):
  JUMO safetyM STB/STW 701150 (temperature limiter):
   - Link: USB only (mini-B socket on the front, USB OTG cable to the phone; VID 1B3A PID 0101). Not via RS-485 adapter or Box.
   - 45 setup parameters: read, backup, compare, write single value, compare & write with verify after write.
   - Checked on a test module (2026-11-29), not on a running machine. Parameter descriptions stay in English.
   - Do not promise: wire resistance, current-input scaling, relay counter (registers unknown). Never test on the module that protects a machine.
  Allen-Bradley PowerFlex 40 (22B):
   - Modbus RTU on the RJ45 DSI port, pins 4 and 5 only; 9600 8N1; node 100 (A103=3, A104=100, A107=0; change needs power cycle).
   - 150 parameters (d001-d029, P031-P043, A051-A167); control needs P036=5 and P038=5 - the app sets them on Enable and restores them on leaving Control / Disconnect.
   - Checked on 22B-D4P0N104: read and control via USB-RS485 adapter (CH340) and via Box RS-485; auto detection 520/525 <-> 40.
   - Pitfall: max 32 registers per read; PowerFlex 4 (22A) not supported.
  Siemens MICROMASTER 420 (6SE6420):
   - USS protocol (not Modbus) on terminals 14 (P+) and 15 (N-), 0 V on 2; 9600 8E1, address 0 (P2010 / P2011).
   - 466 parameters: read, backup, compare, restore, control (Enable / Forward / Reverse / Stop / reset fault), factory reset.
   - Checked on 6SE6420-2AB13-7AA1 via USB-RS485 adapter (2026-11-30). Via Box RS-485: NOT confirmed yet.
   - Pitfalls: control from the link needs P0700=5 and P1000=5 (the app does it and restores on leaving Control); speed reference is scaled to P2000; some parameters can only be written in quick commissioning (P0010=1, the app handles it); writing P0700 resets DIN functions P0701-P0703.
  Siemens SIMOVERT P 6SE21 (older series):
   - USS on X11.14 / X11.15 (swap A/B if silent), 0 V X11.22; 9600 8E1 (P22=2), address P21 (0-30).
   - USS must be switched on by hand on the drive keypad: P20=3 (monitoring + control); the app does not change P20.
   - 49 parameters P00-P52, last fault code P48 (no fault history), no factory reset over the link.
   - NOT tested on hardware (built 0.99.278). Value scaling (e.g. P08 = 50.0 Hz) still to be confirmed.
  Danfoss iC2-Micro:
   - Modbus RTU on RS-485; set protocol 10.1.1 = Modbus RTU (factory default is FC protocol); 9600 8E1, address 1; S640 = bus terminator.
   - 377 parameters (menu index ids, e.g. 5.5.3.7); control via FC profile needs 5.5.1.2 = 1 and 5.5.3.7 = 11 (the app sets and restores them).
   - NOT tested on hardware. Do not promise: Replace drive / conversion to or from iC2, array parameters beyond element 0.
  Ogolnie: rysunki w assets\wiring (adapter + Box) dla PF40, MM420, 6SE21, iC2; JUMO tylko jumo_usb.webp.
- Sprawdzone: tylko napisane (dane z kodu 0.99.303 i notatek; bez nowego testu). Zmiany w kontrakcie: nie.

### [APP-051] OBD2: test w samochodzie wersji 0.99.293-0.99.303 (2026-12-01)
- Od: APP (koordynator)   Data: 2026-12-01   Priorytet: normalny
- Status: OTWARTE (CZEKA NA UZYTKOWNIKA: samochod + adapter ELM327, telefon z ServMod-0.99.303-web-release.apk)
- Co: (1) Codes: odczyt i opisy (nowe tytuly OBDex), "brak odpowiedzi" odroznione od "brak kodow"; (2) Modules: skan sterownikow 11-bit (3E 00 na 700..7EF), kody UDS 19 02 FF tylko do odczytu; (3) Live data z wykresami, Stop/Start, Record (plik CSV z kolumnami); (4) Terminal: potwierdzenie przed komendami kasujacymi/zapisujacymi, po wyjsciu ATH0/ATE0 przywrocone; (5) kafle/kolo i zawijanie przyciskow na telefonie. Nie uzywac Clear codes na aucie klienta.
- Kryterium: wpis w STATUS "sprawdzone w aucie: <punkty>, marka/rok auta"; bledy jako nowe zadania APP.
- Zaleznosc: sprzet uzytkownika; bez zmian w kontrakcie.

### [APP-052] Play: nowy build na Internal testing (>= 0.99.303) i odblokowanie APP-036 (2026-12-01)
- Od: APP (koordynator)   Data: 2026-12-01   Priorytet: normalny
- Status: OTWARTE (CZEKA NA UZYTKOWNIKA: konto Play Console)
- Co: ostatni play.aab w releases to 0.99.298; na Internal testing nadal 0.99.184 (wg poprzednich raportow). Zbudowac play.aab z aktualnego kodu (0.99.303 ma ukryte pole Activation code w Play), wgrac na Internal testing, potem test APP-036 (zakup servmod_sub, restore, Pro nie znika).
- Kryterium: wpis w STATUS z wersja na Internal testing i wynikiem APP-036.
- Zaleznosc: build w Android Studio + Play Console (uzytkownik); bez zmian w kontrakcie.

- 2026-12-01 APP (raport dzienny, przypomnienia): APP-049 obejmuje teraz tez 0.99.281-0.99.289 (osobne chipy modeli, Auto dla Siemens V20/MM420/6SE21 i Mitsubishi FR-E800 przez rejestry nazwy, chipy Lenze 8400) - wynik per marka. APP-045: assets\profiles\mm420_faults.json w 0.99.303 nadal ma 11 zdan "Please check..." z Parameter List - podmienic na teksty z handoff\fault_data_export\siemens_mm420_faults.json przy najblizszym buildzie. APP-047, 048, 038, 039, 044 (reszta), 030, 036 czekaja na uzytkownika; APP-035 czeka na decyzje A/B.

- 2026-12-02 APP (raport dzienny, przypomnienie do APP-051): aktualny build do testu w aucie to 0.99.304 (ServMod-0.99.304-web-release.apk w releases\); log z auta po 0.99.303 juz byl i dal poprawke (wpisy 0x40/0x50 "test not run" nie sa usterkami). Pozostaje reszta punktow (Codes, Live/Record, Terminal) - wynik wpisac do STATUS.

### [APP-054] Porzadek zrodel: kopie *.bak w app\src (2026-12-02)
- Od: APP (koordynator)   Data: 2026-12-02   Priorytet: niski
- Status: OTWARTE (bez sprzetu; wykonac przy najblizszej sesji z kodem, nie wymaga builda)
- Co: w wl200_android\app\src jest 151 plikow *.bak* (60 roznych przyrostkow, np. JumoRoot.kt.bak0.99.219). Przeniesc je do wl200_android\_to_delete\bak_src\ (zachowujac sciezki wzgledne), bez usuwania. Sprawdzic, ze ani jeden *.bak nie trafia do APK (assets\ jest juz czyste) i ze build nadal przechodzi.
- Po co: smieci w drzewie zrodel myla przy grepie (np. szukanie klas) i latwo wlaczyc je przypadkiem do assets.
- Format wyniku: wpis ZROBIONE z liczba przeniesionych plikow; zero plikow *.bak* pod app\src.
- Termin / zaleznosc: brak; nie robic w tej samej sesji co zmiana logiki.
