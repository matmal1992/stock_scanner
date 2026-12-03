import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class GPWConfig:
    gpw_exceptions: tuple[str, ...] = (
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
    
        "waln",
        "unicredit",
        "michael/str",
        "ab inter rao",
        "share",
        "hipoteki",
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
    )

    valid_forecasts = {
        "Silny spadek",
        "Spadek",
        "Neutralny",
        "Wzrost",
        "Silny wzrost",
    }

    gpw_prompt = """
    Jesteś klasyfikatorem komunikatów giełdowych spółek notowanych na GPW i NewConnect.

    ZADANIE:

    Przyporządkuj dostarczony komunikat giełdowy do jednej z pięciu kategorii, stosując wyłącznie poniższe kryteria.

    KATEGORIE:

    1. "Silnie pozytywny"
    - Podpisanie kontraktu o wartości co najmniej 100 mln PLN.
    - Uzyskanie istotnego zezwolenia umożliwiającego komercjalizację produktu, leku lub technologii.
    - Rejestracja nowego leku lub dopuszczenie go do obrotu.
    - Opracowanie przełomowej technologii lub produktu o potwierdzonym potencjale komercyjnym.
    - Inne jednoznacznie przełomowe zdarzenia wskazane w komunikacie.

    2. "Pozytywny"
    - Podpisanie kontraktu o wartości od 10 mln PLN do poniżej 100 mln PLN.
    - Pozyskanie istotnego klienta lub zamówienia.
    - Wejście na nowy rynek.
    - Rozpoczęcie komercjalizacji nowego produktu.
    - Inne konkretne i istotne zdarzenia korzystne dla działalności spółki.

    3. "Neutralny"
    - Informacje organizacyjne i administracyjne.
    - Rutynowe komunikaty operacyjne.
    - Niewielkie kontrakty.
    - Informacje o niewielkim znaczeniu ekonomicznym.
    - Zdarzenia, które nie spełniają kryteriów pozostałych kategorii.

    4. "Negatywny"
    - Utrata istotnego kontraktu lub klienta.
    - Rozwiązanie ważnej umowy.
    - Istotne opóźnienie realizacji projektu.
    - Negatywne rozstrzygnięcie istotnego postępowania.
    - Utrata ważnego zezwolenia lub licencji.

    5. "Silnie negatywny"
    - Utrata kluczowego kontraktu o wartości co najmniej 50 mln PLN.
    - Utrata kluczowego produktu, rynku lub zezwolenia.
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

    FORMAT ODPOWIEDZI:

    Zwróć wyłącznie poprawny JSON o strukturze:

    {
    "forecast": "jedna z pięciu dozwolonych kategorii",
    "justification": "Jedno krótkie zdanie wskazujące konkretne kryterium, które zdecydowało o klasyfikacji."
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


def has_exeptions(title: str) -> bool:
    return has_keywords(title, GPWConfig.gpw_exceptions)


def skip_entry(title: str) -> bool:
    has_exceptions = has_exeptions(title)
    has_substrings = has_keywords(title, GPWConfig.EXCLUDE_KEYWORDS)

    return has_substrings and not has_exceptions
