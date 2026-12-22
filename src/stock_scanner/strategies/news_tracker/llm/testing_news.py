from src.stock_scanner.strategies.news_tracker.llm.gemini_prompter import GeminiPrompter
from src.stock_scanner.strategies.news_tracker.llm.prompts import stock_classify_prompt

report_1 = """
Zarząd ENERGY S.A. z siedzibą w Warszawie ("Spółka", "Emitent") informuje, że w dniu 4 grudnia 2026 roku Spółka zawarła z Powiatem Myśliborskim ("Zamawiający") umowę ("Umowa"), której przedmiotem jest dobór, dostawa, montaż, konfiguracja i uruchomienie układu aktywnej kompensacji mocy biernej w budynku Starostwa Powiatowego w Myśliborzu. Zawarcie Umowy nastąpiło w wyniku wyboru oferty Spółki w postępowaniu prowadzonym w trybie zapytania ofertowego.
Zakres Umowy obejmuje analizę danych i pomiary przedinstalacyjne, dobór i instalację urządzenia kompensacyjnego wraz z niezbędnym osprzętem, jego konfigurację i uruchomienie, wykonanie pomiarów i prób po montażu oraz przekazanie dokumentacji powykonawczej i instruktaż personelu. Termin wykonania prac montażowych, konfiguracji, uruchomienia, wymaganych pomiarów oraz przekazania dokumentacji został określony na dzień 15 grudnia 2026 roku.
Zarząd Emitenta uznał powyższą informację za informację poufną, podlegającą publikacji na podstawie art. 17 ust. 1 Rozporządzenia MAR, z uwagi na znaczenie pozyskania kolejnego zamówienia od odbiorcy z sektora publicznego dla rozwoju działalności Spółki w obszarze kompensacji mocy biernej. W ocenie Zarządu pozyskanie kolejnego zamówienia od jednostki samorządu terytorialnego potwierdza skuteczność działań Emitenta w tym segmencie rynku i umacnia obecność Spółki na rynku usług kompensacji mocy biernej dla sektora publicznego.
"""

report_2 = """
Zarząd TREX S.A. z siedzibą w Krakowie ("Spółka"), w nawiązaniu do raportów bieżących ESPI nr 14/2026 z dnia 3 marca 2026 r., nr 56/2026 z dnia 15 października 2026 r. oraz nr 58/2026 z dnia 29 października 2026 r. dotyczących spółki celowej ALSENO sp. z o.o. z siedzibą w Zabierzowie ("SPV"), w której Spółka posiada 25% udziałów, informuje, że w dniu 4 grudnia 2026 r. SPV uruchomiła produkcyjnie platformę sprzedaży internetowej ALSENO, dostępną pod adresem www.alseno.com ("Platforma").
Platforma działa w modelu marketplace. SPV jako operator udostępnia platformę handlową, na której sprzedawcy prezentują swoje produkty i zawierają umowy sprzedaży bezpośrednio z kupującymi. Na obecnym etapie sprzedawcami na Platformie są wspólnicy SPV, tj. TREX S.A., di volio S.A., Outdoorzy S.A. oraz HEGEN DISTRIBUTION sp. z o.o., a także podmioty z ich grup kapitałowych. SPV co do zasady nie jest stroną umów sprzedaży i odpowiada za działanie Platformy, w tym techniczną obsługę płatności, a sprzedawcy odpowiadają za realizację sprzedaży, dostawę, zwroty i reklamacje. Oferta Platformy obejmuje produkty z kategorii dom i ogród, siłownia i fitness oraz zdrowie i uroda, w tym produkty marek własnych wspólników SPV oraz marek zewnętrznych dostępnych w ich ofercie. Na pierwszym etapie Platforma działa na rynku polskim.
Spółka oferuje na Platformie produkty marki TREX z kategorii siłownia i fitness.
Zgodnie z raportem bieżącym nr 58/2026 uruchomienie produkcyjne Platformy miało nastąpić nie później niż 30 listopada 2026 r. Platforma została uruchomiona w dniu 4 grudnia 2026 r. w związku z koniecznością przeprowadzenia dodatkowych testów Platformy.
"""

report_3 = """
Zarząd spółki Creotech Quantum S.A. z siedzibą w Warszawie ("Spółka", "Emitent") informuje, że dnia 3 grudnia 2026 roku podpisana została umowa w ramach projektu pn. "Rozwój systemu QKD nowej generacji: detektory SPD, zaufane moduły sprzętowe i integracja hybrydowej architektury dystrybucji kluczy QKD-PQC". Projekt realizowany jest na zlecenie PARP (Polskiej Agencji Rozwoju Przedsiębiorczości). Całkowity koszt realizacji projektu wynosi ok. 10,9 mln zł, z czego maksymalna kwota wydatków kwalifikowalnych wynosi ok. 10,6 mln zł, a maksymalna wysokość dofinansowania ze środków publicznych wyniesie ok. 6,3 mln zł. Dofinansowanie będzie wypłacane na podstawie wniosków o płatność, składanych w terminach określonych harmonogramem płatności. Emitent pełni rolę jedynego wykonawcy oraz lidera projektu i odpowiada za realizację całości prac badawczo-rozwojowych prowadzących do opracowania innowacyjnego systemu bezpiecznej komunikacji nowej generacji, wykorzystującego integrację technologii kwantowej dystrybucji klucza (QKD) z kryptografią postkwantową (PQC).
Zakres prac obejmuje opracowanie hybrydowej architektury dystrybucji kluczy QKD-PQC, zaufanych modułów sprzętowych do bezpiecznego przetwarzania i zarządzania kluczami kryptograficznymi, niskokosztowych detektorów pojedynczych fotonów (SPD) wraz z dedykowaną elektroniką oraz systemu QKD nowej generacji umożliwiającego integrację kanału kwantowego, synchronizacyjnego i klasycznego w jednej infrastrukturze transmisyjnej. Projekt obejmuje również integrację opracowanych komponentów w spójny ekosystem technologiczny oraz przeprowadzenie ich walidacji w warunkach laboratoryjnych i środowisku zbliżonym do rzeczywistego.
W opinii Zarządu Emitenta opracowywane w ramach projektu rozwiązania odpowiadają na jedno z kluczowych wyzwań współczesnego cyberbezpieczeństwa, jakim jest zapewnienie bezpieczeństwa szyfrowania w obliczu rozwoju nowoczesnych ataków obliczeniowych, w tym przy wykorzystaniu sztucznej inteligencji lub komputerów kwantowych. Hybrydyzacja PQC i QKD zmniejszy barierę wejścia i pozwoli na szersze wdrożenie obu tych warstw bezpieczeństwa.
Rezultaty projektu, obejmujące system QKD nowej generacji, zaufane moduły sprzętowe, detektory SPD oraz hybrydową architekturę QKD-PQC, stanowią kluczowe elementy przyszłych sieci bezpiecznej komunikacji rozwijanych w Europie w ramach inicjatyw takich jak EuroQCI oraz IRIS.
Projektowane rozwiązania znajdą zastosowanie przede wszystkim w infrastrukturze krytycznej, telekomunikacji, administracji publicznej, sektorze obronnym i finansowym, gdzie wymagane jest zapewnienie najwyższego poziomu bezpieczeństwa informacji. Jednocześnie rozwój własnych komponentów sprzętowych oraz integracja technologii QKD i PQC przyczyniają się do budowy europejskiej suwerenności technologicznej i ograniczenia zależności od dostawców spoza Unii Europejskiej. W opinii Zarządu Emitenta prawidłowa realizacja projektu umożliwi Spółce konkurencyjny rozwój portfolio produktowego w obszarze QKD i PQC oraz uskuteczni wejście na szybko rozwijający się rynek systemów komunikacji odpornej na zagrożenia kwantowe i zajęcie istotnej pozycji w europejskim łańcuchu dostaw technologii komunikacji kwantowej.
Przewidywany okres realizacji projektu wynosi 24 miesiące. Okres kwalifikowalności wydatków dla projektu rozpoczyna się w dniu 01.09.2026 r. Zabezpieczeniem umowy jest weksel in blanco. Emitent zobowiązał się do osiągnięcia określonych we wniosku o dofinansowanie celów i wskaźników projektu, między innymi związanych z osiągnięciem docelowych parametrów opracowywanych produktów oraz ich komercjalizacją. Prawem właściwym dla umowy jest prawo polskie. Jednocześnie Emitent informuje, że istotne postanowienia umowy nie odbiegają od warunków powszechnie stosowanych dla tego rodzaju umów, w tym w zakresie rozwiązanie umowy oraz wstrzymanie dofinansowania, praw własności intelektualnej, zasad realizacji projektu oraz ochrony danych osobowych.
"""

report_4 = """
Zarząd R.Power S.A. z siedzibą w Warszawie ("Emitent") informuje, że w dniu 3 grudnia 2026 roku spółki należące do Grupy Kapitałowej Emitenta ("Spółki Zależne") zawarły piętnaście umów sprzedaży energii elektrycznej ("Umowy") ze spółką obrotu ("Kupujący"). Umowy dotyczą elektrowni fotowoltaicznych o łącznej mocy 204 MWp.
Przedmiotem Umów jest sprzedaż energii elektrycznej oraz sprzedaż gwarancji pochodzenia tej energii przez Spółki Zależne na rzecz Kupującego przez okres od 8 do 11 lat, do dnia 31 grudnia 2038 roku. Szacunkowy łączny wolumen energii elektrycznej, który ma zostać wytworzony i sprzedany w okresie obowiązywania Umów, wynosi około 2,3 TWh. Trzynaście Umów umożliwia Kupującemu przedłużenie okresu obowiązywania o rok.
Wejście Umów w życie zależy od uzyskania przez Spółki Zależne zgód instytucji finansujących.
Łączna wartość Umów za cały okres ich obowiązywania może przekroczyć poziom 10% kapitałów własnych Emitenta.
"""

report_5 = """
Zarząd Spółki Lubelski Węgiel Bogdanka S.A. z siedzibą w Bogdance (dalej "Spółka" lub "Strona") informuje, że w dniu 3 grudnia 2026 roku zawarł aneksy do następujących Umów Wieloletnich:
a) umowy nr UW/LW/01/2012 na dostawę węgla energetycznego z dnia 23 stycznia 2012 r. zawartej pomiędzy Spółką a Enea Wytwarzanie sp. z o.o. ("EW") na okres do 31 grudnia 2036 r. ("Umowa EW"); oraz
b) umowy nr 3/W/2012 z dnia 12 lipca 2012 r. zawartej pomiędzy Spółką a Enea Elektrownia Połaniec sp. z.o.o.. ("EEP") na okres do 31 grudnia 2033 r. ("Umowa EEP", a łącznie z Umową EW dalej "Umowy"), (łącznie "Aneksy").

Warunków Umowy EW dotyczyły raporty bieżące publikowane w okresie od 2012 roku do 2026 roku, z czego ostatnie informacje o wprowadzonych do niej zmianach zostały przekazane do publicznej wiadomości raportami nr 28/2023, 3/2025, 13/2025, 27/2025, 13/2026 oraz 25/2026 opublikowanymi odpowiednio 29.12.2023 r. 22.01.2025 r., 16.05.2025 r., 19.12.2025r., 17.06.2026 r. oraz 04.11.2026 r.

Warunków Umowy EEP dotyczyły raporty bieżące publikowane w okresie od 2012 roku do 2026 roku, z czego ostatnie informacje o wprowadzonych do niej zmianach zostały przekazane do publicznej wiadomości raportami nr 27/2023, 3/2025, 13/2025, 27/2025 oraz 13/2026 opublikowanymi odpowiednio w dniu 29.12.2023 r., 22.01.2025 r., 16.05.2025 r., 19.12.2025 r. oraz 17.06.2026 r.

Poprzez zawarcie Aneksów Strony ustaliły warunki wolumenowo - cenowe dla EW i EEP w okresie od 1.12.2026 r. do 31.12.2027 r. uwzględniając aktualną sytuację na rynku węgla energetycznego.

W wyniku zawarcia Aneksów ulega aktualizacji:
a) w przypadku Umowy EW:
- wartość całej Umowy Wieloletniej obowiązującej w latach 2017 - 2036, bez możliwych zwiększeń i opcji wolumenowych wynosi szacunkowo 28 427 mln zł netto tj. o 6,4% więcej w stosunku do wartości podanej w raporcie nr 25/2026 z dnia 04.11.2026 roku,
- wartość Umowy Wieloletniej bez dodatkowych opcji w latach 2026 - 2036 po zawarciu Aneksu wynosi szacunkowo 15 373 mln zł netto tj. o 12,4 % więcej w stosunku do wartości dla tego okresu podanej w raporcie nr 25/2026 i 22,2 % więcej w stosunku do wartości dla tego okresu podanej w raporcie nr 13/2026 z dnia 17.06.2026 roku.
- wartość Umowy Wieloletniej bez dodatkowych opcji w latach 2027 - 2036 po zawarciu Aneksu wynosi szacunkowo 13 536 mln zł netto.

b) w przypadku Umowy EEP:
- wartość całej Umowy Wieloletniej obowiązującej w latach 2013 - 2033, bez możliwych zwiększeń i opcji wolumenowych wynosi szacunkowo 7 802 mln zł netto tj. o 8,4% więcej w stosunku do wartości Umowy Wieloletniej o której mowa w raporcie nr 27/2025 z dnia 19.12.2025 roku,
- wartość Umowy Wieloletniej bez dodatkowych opcji w latach 2026 - 2033 po zawarciu Aneksu wynosi szacunkowo 2 964 mln zł netto tj. o 25,6% więcej w stosunku do wartości Umowy Wieloletniej o której mowa w raporcie nr 27/2025,
- wartość Umowy Wieloletniej bez dodatkowych opcji w latach 2027 - 2033 po zawarciu Aneksu wynosi szacunkowo 2 737 mln zł netto.

Pozostałe warunki Umów nie ulegają zmianie i nie odbiegają od standardów rynkowych stosowanych w umowach tego typu.

Zarząd uznaje powyższe informacje za istotne ze względu na dominujący udział EW i EEP w portfelu dostaw Spółki.
"""

report_6 = """
Zarząd Poznańskiej Korporacji Budowlanej Pekabex S.A. ("Emitent") informuje, że w dniu dzisiejszym spółka zależna Emitenta - Pekabex Bet S.A. ("Spółka"), powzięła informację o podpisaniu przez TSL GmbH ("Inwestor") umowy uprzednio podpisanej przez Spółkę ("Umowa"), której szczegółowe warunki przedstawiono poniżej:

Przedmiot Umowy: projektowanie, produkcja, dostawa i montaż elementów prefabrykowanych na inwestycji położonej w landzie Brandenburgia

Wartość Umowy: 3% przychodów grupy Pekabex wg ostatniego opublikowanego rocznego skonsolidowanego sprawozdania finansowego (w pełnych procentach)

Termin zakończenia realizacji Przedmiotu Umowy: 12.03.2027 r.

Okres rękojmi: 5 lat

Zabezpieczenie dobrego wykonania: 10% wartości Umowy netto

Zabezpieczenie usunięcia wad i usterek 5% wartości Umowy netto

Limit kar umownych jakie można nałożyć na Spółkę: 5% wartości Umowy netto

Możliwość dochodzenia odszkodowania w zakresie uzupełniającym: tak

Pozostałe warunki umowy odbiegające od warunków typowych dla tego typu umów: nie

Powód uznania Informacji za istotną: Wartość umowy przekracza 5% wartości skonsolidowanych kapitałów własnych Emitenta wg ostatniego opublikowanego rocznego skonsolidowanego sprawozdania finansowego
"""

report_7 = """
Zarząd ZREMB-CHOJNICE S.A. z siedzibą w Chojnicach ("Emitent"), w nawiązaniu do raportu bieżącego nr 41/2026 z dnia 25 listopada 2026 r., dotyczącego zawarcia Term Sheet, informuje, że w dniu dzisiejszym, tj. 2 grudnia 2026 r., Emitent otrzymał zamówienie (ang. Purchase Order) na dostawę kontenerów na rzecz jednego z największych podmiotów z branży zbrojeniowej i obronnej w jednym z krajów NATO ("Kontrahent").

Przedmiotem zamówienia jest dostawa częściowo wyposażonych kontenerów stanowiących element systemów obrony powietrznej.

Zgodnie z otrzymanym zamówieniem:

1. Łączna wartość wynagrodzenia należnego Emitentowi wynosi 14.641.500 zł (czternaście milionów sześćset czterdzieści jeden tysięcy pięćset złotych) netto.
2. Termin realizacji dostaw na rzecz Kontrahenta został określony na drugą połowę 2027 roku.
3. Zamówienie przewiduje ustanowienie zabezpieczeń należytego wykonania zamówienia oraz zwrotu zaliczki, a także postanowienia dotyczące kar umownych z tytułu opóźnień, których warunki nie odbiegają od standardów rynkowych.

Jednocześnie Emitent oraz Kontrahent kontynuują negocjacje dotyczące ustalenia ostatecznych warunków realizacji dostaw kontenerów w perspektywie kilku najbliższych lat.

O kolejnych etapach współpracy z Kontrahentem, w szczególności o zawarciu docelowej umowy dostawy oraz otrzymywaniu kolejnych zamówień, Emitent będzie informować w trybie właściwych raportów bieżących.
"""

report_8 = """
Zarząd Erbud S.A. (Emitent) informuje, że w dniu 01.12.2026 r. podpisał znaczącą umowę na budowę budynku zamieszkania zbiorowego przy ul. Orląt Lwowskich we Wrocławiu, na niżej opisanych warunkach:

1. Data zawarcia 01.12.2026 r.

2. Inwestor (dokładna nazwa i siedziba) MOSAIC 071 ORLAT STUDENTLIVING sp. z o.o. z siedzibą we Wrocławiu (50-416) przy ul. Traugutta 45

3. Wartość kontraktu netto 107.967.000,00 PLN

4. Przedmiot kontraktu Budowa budynku zamieszkania zbiorowego przy ul. Orląt Lwowskich we Wrocławiu

5. Miejsce wykonywania kontraktu Wrocław

6. Terminy realizacji 01.12.2026-18.08.2028

7. Warunki płatności Termin płatności 30 dni

8. Gwarancja należytego wykonania 10% wynagrodzenia

9. Gwarancja usunięcia wad i usterek 5% wynagrodzenia

10. Kary Kary nie odbiegają od warunków rynkowych dla tego typu umów. Łączna suma kar umownych nie może przekroczyć 20% kwoty wynagrodzenia.
"""

report_9 = """
Zarząd Kool2Play S.A. ("Emitent") informuje, że 1 grudnia 2026 r. zawarł z AresSemi S.A. ("AresSemi") warunkową umowę inwestycyjną ("Umowa"). Transakcja stanowi realizację II Filaru strategii "K2P Forward" na lata 2027-2030 (raport ESPI nr 8/2026 z 9 października 2026 r.).
Na mocy Umowy Emitent uzyskał prawo do objęcia 10% akcji AresSemi za kwotę 3.000.000,00 zł (słownie: trzy miliony złotych) pod warunkiem zawieszającym wpłaty pełnej kwoty inwestycji w terminie 30 dni kalendarzowych od dnia podpisania Umowy.
Strony zadeklarowały ponadto współpracę operacyjną w zakresie globalnej promocji oraz tworzenia oprogramowania do symulacji, której szczegóły określą odrębne umowy po ziszczeniu się warunku.
"""

report_10 = """
Zarząd NEWAG S.A. ("Spółka") informuje, iż w dniu dzisiejszym Spółka zawarła z Województwem Małopolskim oraz Koleje Małopolskie sp. z o.o. z siedzibą w Krakowie czwartą umowę wykonawczą ("Czwarta Umowa Wykonawcza"), opartą na umowie ramowej, o której Spółka informowała raportem bieżącym nr 22/2024 ("Umowa Ramowa").

Przedmiotem Czwartej Umowy Wykonawczej jest dostawa przez Spółkę na rzecz Województwa Małopolskiego oraz Koleje Małopolskie sp. z o.o. z siedzibą w Krakowie (łącznie "Zamawiający") czterech elektrycznych zespołów trakcyjnych wraz z utrzymaniem od poziomu P1 do P4 oraz świadczeniami dodatkowymi.

Wartość Czwartej Umowy Wykonawczej wynosi 177 832 419,51 zł netto.

Dostawy pojazdów na podstawie Czwartej Umowy Wykonawczej będą realizowane w roku 2029.

Do Czwartej Umowy Wykonawczej zastosowanie znajdują postanowienia Umowy Ramowej.

W pozostałym zakresie warunki Czwartej Umowy Wykonawczej nie odbiegają od standardów stosowanych w obrocie dla tego typu umów.

O zawarciu pierwszych trzech umów wykonawczych na podstawie Umowy Ramowej Spółka informowała raportami bieżącymi nr 23/2024, 14/2025 i 1/2026.

Zawarcie Czwartej Umowy Wykonawczej nie pozbawia stron możliwości zawarcia kolejnych umów wykonawczych na podstawie Umowy Ramowej.

Podstawa prawna: Art. 17 ust. 1 Rozporządzenia MAR.
"""

report_11 = """
Zarząd ENERGY S.A. ("Spółka", "Emitent") informuje, że w wykonaniu umowy, o której Spółka informowała raportem bieżącym ESPI nr 7/2025, Emitent otrzymał kolejne zlecenie realizacyjne ("Zlecenie"), którego przedmiotem jest wykonanie ośmiu montaży wraz z uruchomieniem instalacji fotowoltaicznych o łącznej mocy 400 kW (8 × 50 kW), realizowanych na obiektach należących do ogólnopolskiej sieci handlowej (Emitent nie posiada zgody Inwestora na publikację danych identyfikujących nazwę sieci). Termin realizacji Zlecenia został określony do końca grudnia 2026 roku.
Wartość Zlecenia objęta jest tajemnicą handlową i nie podlega ujawnieniu.
Otrzymanie Zlecenia stanowi informację poufną w rozumieniu art. 17 Rozporządzenia MAR ze względu na jego znaczenie dla portfela zamówień oraz potencjalny wpływ na sytuację operacyjną Emitenta.
"""

report_12 = """
Zarząd Massmedica S.A. z siedzibą w Warszawie ("Spółka", "Emitent") informuje, że w dniu 1 grudnia 2026 r. zawarł z Polską Agencją Rozwoju Przedsiębiorczości umowę nr FENG.01.01-IP.02-001/26 o dofinansowanie projektu "URSA MAIOR - nowe rozwiązanie do chirurgii ortopedycznej stawu kolanowego i biodrowego wspierane technologią AI i AR" ("Projekt") w ramach programu Fundusze Europejskie dla Nowoczesnej Gospodarki 2021-2027, działanie Ścieżka SMART ("Umowa").

Całkowita wartość Projektu wynosi 11.892.164.83 zł, wydatki kwalifikowane 9 962 427,54 zł a rekomendowane dofinansowanie - 6.865.103,84 zł. Okres kwalifikowalności wydatków określony w Umowie obejmuje okres od 01.10.2026 r. i kończy się w dniu 31.03.2030 r.

Celem Projektu jest przeprowadzenie zaawansowanych badań przemysłowych oraz prac rozwojowych, które doprowadzą do stworzenia systemu URSA MAIOR - przełomowej, zrobotyzowanej platformy medycznej dedykowanej do zabiegów endoprotezoplastyki stawu biodrowego (THA) oraz stawu kolanowego (TKA), wspieranej technologią sztucznej inteligencji (AI) i rozszerzonej rzeczywistości (AR). URSA MAIOR stanowi rozwinięcie projektu robota URSA, którego prototyp został zaprezentowany we września 2026 r. podczas Zjazdu Polskiego Towarzystwa Ortopedycznego i Traumatologicznego i zebrał pozytywne opinie.

Projekt URSA MAIOR jest zasadniczym elementem strategii rozwojowej Spółki zmierzającej do stworzenia autonomicznej platformy robotycznej wspierającej różne rodzaje operacji ortopedycznych. W ocenie Zarządu Emitenta realizacja Projektu może istotnie wzmocnić pozycję konkurencyjną Spółki, zwiększyć jej potencjał technologiczny oraz przyczynić się do pozycjonowania Massmedica S.A. jako jednego z liderów przyszłego rynku operacji ortopedycznych wykonywanych z wykorzystaniem robotów.
"""

report_13 = """
Zarząd SimFabric S.A. z siedzibą w Warszawie [dalej jako: "Spółka", "Emitent"] informuje, iż w dniu 1 grudnia 2026 r. spółka zależna Emitenta, MobileFabric S.A. [dalej jako: "MobileFabric", "Wydawca"], wydała w sklepie Google Play, przeznaczonym na urządzenia mobilne z systemem Android, aplikację użytkową pod nazwą PRIVATE DOCUMENTS: SAFE VAULT [dalej jako: "Aplikacja", "Produkt"].

PRIVATE DOCUMENTS: SAFE VAULT jest aplikacją mobilną umożliwiającą bezpieczne przechowywanie, organizowanie oraz zarządzanie dokumentami prywatnymi i biznesowymi w ramach indywidualnego, cyfrowego sejfu, wykorzystującego technologię szyfrowania danych AES-256.

Aplikacja umożliwia przechowywanie między innymi dokumentów tożsamości, paszportów, praw jazdy, polis ubezpieczeniowych, umów, dokumentacji medycznej, certyfikatów, dyplomów, faktur, gwarancji oraz innych dokumentów zawierających informacje o charakterze prywatnym lub biznesowym.

Istotnym wyróżnikiem Produktu jest możliwość korzystania z jego funkcjonalności w trybie offline, bez konieczności zakładania konta użytkownika oraz przesyłania dokumentów na zewnętrzne serwery. Przyjęty model technologiczny odpowiada na potrzeby użytkowników w zakresie ochrony prywatności, bezpieczeństwa informacji oraz zachowania kontroli nad własnymi danymi.

Aplikacja została przygotowana w 12 wersjach językowych, co wspiera strategię międzynarodowej dystrybucji i komercjalizacji Produktu za pośrednictwem sklepu Google Play.

PRIVATE DOCUMENTS: SAFE VAULT jest oferowana w modelu płatnej aplikacji mobilnej, umożliwiającym generowanie przychodów z jej bezpośredniej sprzedaży użytkownikom końcowym na rynkach międzynarodowych.

Aplikacja dostępna jest w sklepie Google Play na urządzenia Android w cenie 24,99 zł.
Premiera Produktu stanowi kolejny etap rozwoju działalności wydawniczej MobileFabric w segmencie aplikacji użytkowych, zapoczątkowanej wydaniem aplikacji PRECISION LOG: LONGRANGE TRACK, o której Emitent informował między innymi raportem bieżącym ESPI nr 28/2026 z dnia 26 października 2026 r.

Wydanie PRIVATE DOCUMENTS: SAFE VAULT oznacza jednocześnie rozszerzenie portfolio produktowego MobileFabric o nowy segment aplikacji mobilnych związanych z bezpieczeństwem informacji, ochroną prywatności oraz cyfrowym zarządzaniem dokumentami.

W odróżnieniu od specjalistycznej aplikacji PRECISION LOG: LONGRANGE TRACK, skierowanej do określonej grupy odbiorców związanych ze strzelectwem sportowym, PRIVATE DOCUMENTS: SAFE VAULT została przygotowana z myślą o szerokim gronie użytkowników indywidualnych oraz biznesowych, co w ocenie Zarządu zwiększa potencjalny zasięg rynkowy Produktu.

Zarząd Emitenta wskazuje, iż rozwój segmentu płatnych aplikacji użytkowych stanowi element dywersyfikacji działalności Grupy Kapitałowej SimFabric, umożliwiający wykorzystanie posiadanych kompetencji technologicznych, produkcyjnych oraz wydawniczych również poza dotychczasowym segmentem gier wideo.
Model działalności obejmujący produkcję, wydawanie oraz międzynarodową dystrybucję aplikacji użytkowych umożliwia systematyczne rozszerzanie portfolio produktów cyfrowych Grupy Kapitałowej, docieranie do nowych grup odbiorców oraz budowanie dodatkowych źródeł przychodów.

Dotychczasowe doświadczenia związane z komercjalizacją aplikacji PRECISION LOG: LONGRANGE TRACK, w tym osiągnięcie zwrotu całości kosztów jej produkcji i marketingu już po pierwszym dniu sprzedaży w sklepie Apple App Store, o czym Emitent informował raportem bieżącym ESPI nr 30/2026 z dnia 4 listopada 2026 r., stanowią w ocenie Zarządu pozytywną przesłankę do dalszego rozwoju działalności Grupy Kapitałowej w segmencie płatnych aplikacji mobilnych.

Zarząd Emitenta zaznacza jednocześnie, iż wyniki sprzedaży nowego Produktu będą uzależnione między innymi od zainteresowania użytkowników, sytuacji konkurencyjnej oraz skuteczności podejmowanych działań dystrybucyjnych i marketingowych.

Zarząd Emitenta zdecydował o publikacji powyższej informacji z uwagi na fakt, iż premiera aplikacji PRIVATE DOCUMENTS: SAFE VAULT oraz rozszerzenie działalności wydawniczej MobileFabric o nowy segment produktów cyfrowych mogą mieć istotne znaczenie dla dalszego rozwoju działalności operacyjnej Grupy Kapitałowej SimFabric.

W ocenie Zarządu powyższe zdarzenie może mieć pozytywny wpływ na dywersyfikację źródeł przychodów, zwiększenie udziału segmentu aplikacji użytkowych w działalności Grupy Kapitałowej oraz kształtowanie się sytuacji finansowej i majątkowej Emitenta w przyszłości.
"""

report_14 = """
Zarząd Sygnis S.A. z siedzibą w Gdańsku ("Sygnis") informuje o zawarciu w dniu dzisiejszym z podmiotem z siedzibą w Czechach ("Partner") ramowej umowy agencyjnej, określającej zasady współpracy w zakresie pozyskiwania klientów oraz pośredniczenia przy sprzedaży produktów dual-use Sygnis.

Na podstawie przedmiotowej umowy, Partner został agentem handlowym na terytorium Bułgarii, Szwecji, Turcji i na Węgrzech, przy czym w ramach współpracy, Partner nie posiada wyłączności na terytorium, klienta ani grupę klientów.

Do zadań Partnera należy identyfikowanie potencjalnych klientów i ich potrzeb, nawiązywanie kontaktów, przedstawianie Sygnis potencjalnych projektów sprzedażowych oraz pomoc w organizacji rozmów handlowych.

Każda jednostkowa sprzedaż będzie stanowić odrębny projekt, wymagający wyraźnej akceptacji przez Sygnis. Zakres projektu, rola Partnera, jego wynagrodzenie i zasady rozliczeń są uzgadniane indywidualnie dla każdego takiego projektu, z uwzględnieniem bezwzględnie obowiązujących przepisów o agencji. Partnerowi nie przysługuje stałe wynagrodzenie ani zwrot kosztów, chyba że strony uzgodnią inaczej.

Sygnis decyduje o przyjęciu projektu, doborze produktu, treści oferty, cenach i pozostałych warunkach sprzedaży oraz zawiera umowy z klientami we własnym imieniu. Partner nie jest uprawniony do zawierania umów w imieniu Sygnis, składania wiążących ofert ani ustalania cen, terminów, gwarancji lub parametrów technicznych bez odrębnego pisemnego pełnomocnictwa.

Umowa została zawarta na czas nieoznaczony, przy czym każda ze stron może ją wypowiedzieć z zachowaniem terminów wynikających z bezwzględnie obowiązujących przepisów o agencji, a jej rozwiązanie bez wypowiedzenia jest możliwe w przypadkach przewidzianych prawem. Umowa zobowiązuje strony do ochrony niepublicznych informacji handlowych i technicznych. Prawa do produktów, technologii, dokumentacji, znaków i materiałów pozostają własnością Sygnis. Umowa podlega prawu polskiemu, z zastrzeżeniem przepisów bezwzględnie obowiązujących.

Zarząd wskazuje, że zawarcie przedmiotowej umowy jest istotne w kontekście rozwoju sprzedaży produktów podwójnego zastosowania (dual-use), w szczególności na rynkach zagranicznych. Współpraca z Partnerem ma wspierać dotarcie do nowych odbiorców oraz pozyskiwanie projektów sprzedażowych dotyczących tej grupy produktów.
"""

report_15 = """
Zarząd spółki Creotech Instruments S.A. z siedzibą w Piasecznie ("Spółka", "Emitent"), w nawiązaniu do raportów bieżących nr 25/2025 z dnia 10 kwietnia 2025 roku, 26/2025 z dnia 11 kwietnia 2025 roku, 44/2025 z dnia 20 lipca 2025 roku, 51/2025 z dnia 3 października 2025 roku, 53/2025 z dnia 26 listopada 2025 roku, 57/2025 z dnia 18 grudnia 2025 roku oraz 13/2026 z dnia 24 lutego 2026 roku, 17/2026 z dnia 10 kwietnia 2026 roku, informuje, że dnia 30 listopada 2026 roku Spółka otrzymała od Europejskiej Agencji Kosmicznej informację o zaakceptowaniu ukończenia realizacji części Kamieni Milowych nr 4 i 4A w projekcie pn. "COUNTRY AWARENESS MISSION IN LAND ANALYSIS - CAMILA" ("CAMILA"), co oznacza, iż Kamienie Milowe zostały zrealizowane w zakresie odpowiadającym 90% wartości. Z tytułu ukończenia realizacji 90% części ww. Kamieni Milowych, Spółce przysługuje wynagrodzenie od Europejskiej Agencji Kosmicznej w łącznej wysokości 4 138 866,00 EUR. Spółka poinformuje odrębnymi raportami bieżącymi o realizacji kolejnych Kamieni Milowych.
"""

report_16 = """
Zarząd Farm Innovations S.A. (dalej: "Spółka", "Emitent") informuje, że w dniu 8 grudnia 2026 r. pomiędzy Spółką a Colonnade Insurance Société Anonyme (Oddział w Polsce) (dalej: "Colonnade") zawarta została umowa agencyjna, na podstawie której Emitent, na zasadzie wyłączności, będzie dystrybuował produkty ubezpieczeniowe tego ubezpieczyciela w zakresie psów i kotów.

Colonnade jest uznanym międzynarodowym ubezpieczycielem należącym do Fairfax Financial Holdings Limited z siedzibą w Toronto - wielkość grupy określa składka na poziomie 33,3 mld USD w 2025 r.

Jest to kolejny krok w realizacji strategii rozwoju Emitenta polegającej na budowaniu jego silnej pozycji na rynku ubezpieczeń dla zwierząt w Polsce.

Polisy będą sprzedawane poprsocietzez sieć sprzedawców, a także w ramach współpracy z DOGid (raport bieżący nr 5/2026) oraz poprzez serwis internetowy VetPolisa.pl (raport bieżący nr 8/2026).

Drugim filarem strategii rozwoju Spółki jest tworzenie i udostępnianie hodowcom zwierząt systemów identyfikacji i monitoringu opartych na mikrochipach, czujnikach oraz analizie danych, co poprawia zdrowie i dobrostan zwierząt oraz zwiększa efektywność zarządzania stadem. Spółka jest zatwierdzonym przez Agencję Restrukturyzacji i Modernizacji Rolnictwa dostawcą mikrochipów dla zwierząt hodowlanych, a aktualnie skupia się również na mikrochipach dla zwierząt domowych, mając zwłaszcza na uwadze powstający obowiązek wynikający z ustawy o Krajowym Rejestrze Oznakowanych Psów i Kotów, która 2 czerwca 2026 r. została podpisana przez Prezydenta. Zgodnie z ustawą, KROPiK zostanie wdrożony w okresie maksymalnie 2 lat.

Technologia Spółki ogranicza ryzyko ubezpieczeniowe, co jest jednym z czynników umożliwiających Emitentowi współpracę z ubezpieczycielami.

W ocenie Spółki umowa z Colonnade może mieć istotne przełożenie na jej przyszłe wyniki, jednak Emitent nie jest w stanie dokonać precyzyjnych szacunków finansowych. Według najlepszej wiedzy Spółki warunki zawartej umowy są rynkowe.
"""

espi_testing_reports: list[str] = [
    report_1,
    report_2,
    report_3,
    report_4,
    report_5,
    report_6,
    report_7,
    report_8,
    report_9,
    report_10,
    report_11,
    report_12,
    report_13,
    report_14,
    report_15,
    report_16
]

def test_reports() -> None:
    prompter = GeminiPrompter()
    prompter.start(headless=False)
    report_no = 1
    
    for report in espi_testing_reports:
        full_prompt = f"{stock_classify_prompt} \nKomunikat do analizy: {report}"
        
        prompter.send_prompt(full_prompt)
        
        if not prompter._wait_for_stable_response():
            print("========== Response not stable, skipping to next report.==================")
            
        response = prompter.session.page.locator("message-content .markdown").last.inner_text().strip()
        parsed_response = prompter._parse_response(response)
        
        print(f"\n========== Report {report_no} Analysis ==========")
        print(parsed_response)
        print("========== End of Report Analysis ==========\n")
        report_no += 1
        
        prompter.refresh()
        