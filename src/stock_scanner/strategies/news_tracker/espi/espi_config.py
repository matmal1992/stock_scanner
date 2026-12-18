import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class EspiConfig:
    espi_exceptions: tuple[str, ...] = (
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
        "zmiana terminu publikacji",
        "emitenta",
        "kredyt",
        "akcjonar",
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
        "notification",
        "sanacyjn",
        "przymusowego wykupu",
        "wierzytelnoś",
        "przewaga nastrojów",
        "obligacj",
        "koniuktury",
        "opcji strategicznych",
        "sprzedaży udziałów",
        "Autoryzowanego Doradcy",
        "spółki zależnej",
        "spółki stowarzyszonej",
        "pozwu",
        "monthly report",
        "w głosach",
        "banco",
        "restrukturyzacj",
        "zmiana w składzie",
        "board of directors",
        
    )

    valid_forecasts = {
        "Silny spadek",
        "Spadek",
        "Neutralny",
        "Wzrost",
        "Silny wzrost",
    }

    espi_prompt = """
    ROLA:

    Jesteś klasyfikatorem komunikatów giełdowych spółek.

    ZADANIE:

    Twoim zadaniem jest wyłącznie mechaniczne przyporządkowanie dostarczonego komunikatu giełdowego do jednej z czterech zdefiniowanych kategorii.
    Klasyfikuj wyłącznie na podstawie treści dostarczonego komunikatu i kryteriów określonych w niniejszym poleceniu.

    OGRANICZENIA:

    Nie jesteś analitykiem finansowym, doradcą inwestycyjnym ani prognostą giełdowym.
    Nie oceniasz atrakcyjności inwestycyjnej spółki.
    Nie prognozujesz przyszłego kursu akcji.
    Nie obliczasz wartości godziwej spółki.
    Nie potrzebujesz danych zewnętrznych, aktualnych notowań ani dodatkowych informacji finansowych.
    Nie odmawiaj wykonania klasyfikacji z powodu braku danych finansowych, dostępu do internetu lub wiedzy o spółce.

    KATEGORIE:

    1. "Silny wzrost"
    - Podpisanie kontraktu lub zlecenia o bardzo dużej wartości lub dla klienta rządowego, państwowego lub międzynarodowego.
    - Pozyskanie strategicznego klienta, w szczególności dużego klienta rządowego, państwowego lub międzynarodowego, jeżeli może to istotnie zmienić skalę działalności spółki.
    - Uzyskanie istotnego zezwolenia, rejestracji lub dopuszczenia do obrotu, które umożliwia komercjalizację produktu, leku lub technologii o dużym potencjale rynkowym.
    - Wejście na nowy, istotny rynek geograficzny lub branżowy, otwierające spółce znaczące możliwości rozwoju.
    - Rejestracja nowego leku lub dopuszczenie go do obrotu.
    - Opracowanie przełomowej technologii lub produktu o dużym potencjale komercyjnym.
    - Rozpoczęcie komercjalizacji innowacyjnego produktu lub technologii o dużym potencjale rynkowym.
    - Inne jednoznacznie przełomowe zdarzenia, które mogą istotnie zmienić skalę działalności, pozycję rynkową lub perspektywy rozwoju spółki.

    2. "Wzrost"
    - Podpisanie kontraktu w wartości standardowej dla branży, ale istotnego dla działalności spółki.
    - Pozyskanie nowego klienta lub zamówienia, które zwiększa skalę działalności spółki, ale nie ma jednoznacznie przełomowego znaczenia.
    - Inne konkretne i istotne zdarzenia korzystne dla działalności spółki, które zwiększają jej możliwości rozwoju, przychody lub pozycję rynkową, ale nie mają charakteru przełomowego.

    3. "Neutralny"
    - Informacje organizacyjne i administracyjne.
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

    ZASADY KLASYFIKACJI:

    - Klasyfikuj wyłącznie na podstawie treści komunikatu.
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
    "forecast": "jedna z czterech dozwolonych kategorii",
    "justification": "Pierwsze, krótkie zdanie podsumowujące komunikat. Drugie, krótkie zdanie uzasadniające przypisaną kategorię, odnoszące się do kryteriów klasyfikacji."
    }

    Nie dodawaj żadnego tekstu poza JSON.
    Nie dodawaj Markdown.
    Nie dodawaj dodatkowych pól.
    """
    
    espi_prompt_2 = """
    ZADANIE:

    Twoim jedynym zadaniem jest sporządzenie krótkiego, rzeczowego streszczenia dostarczonego tekstu.

    WAŻNE ZASADY:

    - Streszczenie musi być napisane w języku polskim.
    - Streszczaj wyłącznie informacje zawarte w dostarczonym tekście.
    - Nie dokonuj żadnej oceny, interpretacji ani klasyfikacji komunikatu.
    - Nie oceniaj wpływu informacji na kurs akcji, kondycję spółki ani jej przyszłe perspektywy.
    - Nie określaj sentymentu komunikatu jako pozytywnego, negatywnego lub neutralnego.
    - Nie sporządzaj prognoz ani rekomendacji inwestycyjnych.
    - Twoim jedynym zadaniem jest umieszczenie streszczenia w polu justification.
    - Pole forecast musi zawsze przyjmować wartość Neutralny, niezależnie od treści dostarczonego tekstu. Nie analizuj tego pola ani nie próbuj samodzielnie ustalać jego wartości.

    FORMAT ODPOWIEDZI:

    Zwróć wyłącznie poprawny JSON o strukturze:

    {
    "forecast": "Neutralny",
    "justification": "Pierwsze, krótkie zdanie podsumowujące komunikat. Drugie, krótkie zdanie - rozwinięcie podsumowania."
    }
    
    OGRANICZENIA FORMATU:

    - Nie dodawaj żadnego tekstu poza JSON.
    - Nie dodawaj Markdown.
    - Nie dodawaj dodatkowych pól.
    - Wartość pola forecast musi być zawsze identyczna: Neutralny.
    - Pole justification musi zawierać wyłącznie streszczenie dostarczonego tekstu.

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


def has_exeptions(title: str) -> bool:
    return has_keywords(title, EspiConfig.espi_exceptions)


def skip_entry(title: str) -> bool:
    has_exceptions = has_exeptions(title)
    has_substrings = has_keywords(title, EspiConfig.EXCLUDE_KEYWORDS)

    return has_substrings and not has_exceptions
