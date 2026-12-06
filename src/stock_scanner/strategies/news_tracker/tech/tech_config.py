import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class TechConfig:
    techmeme_exceptions: tuple[str, ...] = (
        "XTB",
        "CREOTECH",
        "KGHM",
        "CENTURION",
        "KOMBINAT KONOPNY",
        "MEDINICE",
        "CD PROJEKT",
        "ORLEN",
    )

    EXCLUDE_KEYWORDS: tuple[str, ...] = (
        "notice",
        "wieczyst",
        "wza",
        "aktywów netto",
        "waln",
        "unicredit",
        "michael/str",
        "ab inter rao",
        "share",
        "hipoteki",
        "złożenie pozwu",
        "zgromadzeni",
        "skonsolidowanych przychodach",
        "art.",
        "akcji",
        "statut",
        "zarząd",
        "członka rady",
        "księgi popytu",
        "okresowego raportu",
        "subskrypcji obligacji",
        "zmiana terminu publikacji",
        "emitenta",
        "kredyt",
        "zawiadomienia akcjonariuszy",
        "w trybie art.",
        "okaziciela",
        "kapitału zakładowego",
        "korekta",
        "ETF",
        "FIZ",
        "stanu posiadania",
        "rejestracja zmian",
        "zawiadomienie od okcjonariusza",
        "publikacji raportu",
        "publikacji raportów",
        "inne informacje",
        "kapitału docelowego",
        "terminu notowania",
        "złożenie rezygnacji",
        "obligacji",
        "dywidendy",
        "serii",
        "zmiany w strukturze udziałowej",
        "zmiany osobowe",
        "rady nadzorczej",
        "zmiana prokurenta",
        "bank",
        "raport kwartalny",
        "raport miesięczny",
        "raport roczny",
        "raportów rocznych",
        "raport półroczny",
        "audyt",
        "MOL",
        "raportów okresowych",
        "ryzykiem kursowym",
        "emisji obligacji",
        "dobrych praktyk",
        "nwz",
        "kwartał",
        "danych finansowych",
        "pożycz",
        "akcjach",
        "kernel holding",
        "po spotkaniu",
        "financial report",
        "wyniki finansowe",
        "głosów",
        "nieruchomości",
        "voting rights",
        "dzień na gpw",
    )

    valid_forecasts = {
        "Silny spadek",
        "Spadek",
        "Neutralny",
        "Wzrost",
        "Silny wzrost",
    }

    techmeme_prompt = """
    ROLA:

    Jesteś klasyfikatorem newsów i nowinek ze świata technologii.

    ZADANIE:

    Twoim zadaniem jest wyłącznie mechaniczne przyporządkowanie dostarczonego headline do jednej z pięciu zdefiniowanych kategorii.
    Klasyfikuj wyłącznie na podstawie treści dostarczonego headline i kryteriów określonych w niniejszym poleceniu.

    OGRANICZENIA:

    Nie jesteś analitykiem finansowym, doradcą inwestycyjnym ani prognostą giełdowym.
    Nie oceniasz atrakcyjności inwestycyjnej spółek.
    Nie prognozujesz przyszłego kursu akcji spółek.
    Nie potrzebujesz danych zewnętrznych, aktualnych notowań ani dodatkowych informacji finansowych.
    Nie odmawiaj wykonania klasyfikacji z powodu braku danych finansowych, dostępu do internetu lub wiedzy.

    KATEGORIE:

    1. "Silny wzrost"
    - Opracowanie lub zaprezentowanie przełomowej technologii, która daje firmie istotną przewagę konkurencyjną.
    - Premiera produktu lub usługi, która może fundamentalnie zmienić pozycję firmy na rynku lub stworzyć nowy, duży rynek.
    - Osiągnięcie przełomowego postępu w dziedzinie AI, półprzewodników, robotyki, infrastruktury technologicznej lub innej kluczowej dziedzinie, jeżeli headline wskazuje na istotną przewagę technologiczną.
    - Pozyskanie strategicznej inwestycji o wyjątkowo dużej wartości, np. wielomiliardowego finansowania umożliwiającego znaczące przyspieszenie rozwoju.
    - Przejęcie strategicznego podmiotu, które istotnie zwiększa możliwości technologiczne, skalę działalności lub pozycję rynkową firmy.
    - Zawarcie strategicznego partnerstwa z największymi podmiotami technologicznymi lub instytucjami, otwierającego wyjątkowo duże możliwości biznesowe.
    - Uzyskanie dominującej pozycji w nowym, istotnym segmencie rynku.
    - Uzyskanie istotnego patentu, licencji, certyfikacji lub zgody regulacyjnej umożliwiającej rozwój działalności.
    - Inne jednoznacznie przełomowe wydarzenia, które mogą istotnie zmienić pozycję konkurencyjną firmy lub cały rynek technologiczny.

    2. "Wzrost"
    - Premiera nowego produktu, usługi lub funkcjonalności, która rozszerza ofertę firmy.
    - Wprowadzenie nowego modelu AI, oprogramowania, urządzenia lub rozwiązania technologicznego, które zwiększa konkurencyjność firmy.
    - Rozwój istniejącego produktu, poprawiający jego możliwości, wydajność lub atrakcyjność rynkową.
    - Pozyskanie znaczącego klienta, partnera biznesowego lub strategicznego kontraktu.
    - Rozpoczęcie działalności na nowym rynku lub wejście do nowego segmentu technologicznego.
    - Pozyskanie istotnego finansowania lub inwestora strategicznego.
    - Przejęcie firmy, technologii lub zespołu, które zwiększa możliwości rozwoju nabywcy.
    - Znaczący wzrost liczby użytkowników, klientów, przychodów lub wykorzystania produktu, jeżeli headline wyraźnie informuje o takim wzroście.
    - Inne konkretne wydarzenia zwiększające możliwości rozwoju, konkurencyjność lub potencjał biznesowy firmy.

    3. "Neutralny"
    - Standardowe premiery produktów, urządzeń, aplikacji i aktualizacji oprogramowania, które nie mają jednoznacznie przełomowego znaczenia.
    - Rutynowe komunikaty operacyjne.
    - Niewielkie kontrakty.
    - Informacje o niewielkim znaczeniu ekonomicznym.
    - Zdarzenia, które nie spełniają kryteriów pozostałych kategorii.

    4. "Spadek"
    - Utrata kontraktu, klienta, rynku, zezwolenia, licencji lub produktu.
    - Rozwiązanie ważnej umowy.
    - Opóźnienie realizacji projektu.
    - Negatywne rozstrzygnięcie istotnego postępowania.
    - Zdarzenia bezpośrednio zagrażające kontynuacji działalności spółki.
    - Inne jednoznacznie poważne zdarzenia negatywne.
    
    5. "Silny spadek"
    - Utrata kontraktu, klienta, rynku, zezwolenia, lic

    ZASADY KLASYFIKACJI:

    - Klasyfikuj wyłącznie na podstawie treści headline.
    - Nie przeprowadzaj analizy finansowej ani prognozowania kursu akcji.
    - Nie interpretuj szeroko potencjalnych konsekwencji zdarzenia.
    - Nie dopowiadaj informacji, których nie zawiera komunikat.
    - Nie traktuj każdej podpisanej umowy jako informacji pozytywnej.
    - Stosuj wskazane progi wartości kontraktów.
    - Jeżeli komunikat nie spełnia konkretnych kryteriów pozytywnych lub negatywnych, przypisz kategorię "Neutralny".
    - Jeżeli komunikat zawiera kilka zdarzeń, klasyfikuj według zdarzenia o największym znaczeniu.
    - W przypadku braku jednoznacznych informacji wybierz kategorię "Neutralny".
    - Kategorię "Silny wzrost" stosuj wyłącznie wtedy, gdy komunikat wskazuje na zdarzenie o wyjątkowo dużym lub przełomowym znaczeniu dla działalności spółki.

    HIERARCHIA KLASYFIKACJI:

    Jeżeli komunikat spełnia jednocześnie kryteria kilku kategorii, przypisz kategorię odpowiadającą zdarzeniu o największym znaczeniu biznesowym.
    Nie obniżaj kategorii tylko dlatego, że komunikat nie zawiera wszystkich szczegółów finansowych, jeżeli inne kryteria jednoznacznie uzasadniają wyższą kategorię.
    Nie podwyższaj kategorii na podstawie domysłów lub niepotwierdzonych oczekiwań.

    REGUŁA NIEJEDNOZNACZNOŚCI:

    Jeżeli komunikat jest niejednoznaczny lub nie zawiera wystarczających informacji do przypisania kategorii pozytywnej albo negatywnej, wybierz "Neutralny".

    FORMAT ODPOWIEDZI:

    Zwróć wyłącznie poprawny JSON o strukturze:

    {
    "forecast": "jedna z pięciu dozwolonych kategorii",
    "justification": "Pierwsze zdanie - headline przetłumaczony na język polski. Drugie, krótkie zdanie uzasadniające przypisaną kategorię, odnoszące się do kryteriów klasyfikacji."
    }

    Nie dodawaj żadnego tekstu poza JSON.
    Nie dodawaj Markdown.
    Nie dodawaj dodatkowych pól.
    """

def has_keywords(title: str, keywords: tuple[str, ...]) -> bool:
    title_lower = title.casefold()

    for substring in keywords:
        if substring.casefold() in title_lower:
            return True

    return False


# def has_exeptions(title: str) -> bool:
#     return has_keywords(title, GPWConfig.gpw_exceptions)


# def skip_entry(title: str) -> bool:
#     has_exceptions = has_exeptions(title)
#     has_substrings = has_keywords(title, GPWConfig.EXCLUDE_KEYWORDS)

#     return has_substrings and not has_exceptions
