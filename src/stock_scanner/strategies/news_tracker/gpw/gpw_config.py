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
        "Silnie negatywny",
        "Negatywny",
        "Neutralny",
        "Pozytywny",
        "Silnie pozytywny",
    }

    gpw_prompt = """
    WYKONAJ POLECENIE DOSŁOWNIE

    ZADANIE:

    Przeanalizuj treść raportu, którą załączam poniżej.
    Tekst w raporcie zawsze będzie dotyczył konkretnej spółki giełdowej, notowanej na GPW lub na New Connect.
    Przeanalizuj dostarczony raport i oceń jego potencjalne znaczenie ekonomiczne dla spółki, której ten raport dotyczy.

    KROK 1 — ANALIZA INFORMACJI

    Na podstawie wyłącznie informacji zawartych w komunikacie ustal:

    Ustal, jakie zdarzenie opisuje komunikat.
    Oceń, czy informacja jest korzystna, niekorzystna czy neutralna dla sytuacji ekonomicznej spółki.
    Czy informacja może mieć istotny wpływ na przyszłe wyniki finansowe, sytuację spółki lub jej wycenę?
    Jaki jest potencjalny mechanizm wpływu tej informacji na kurs akcji?
    Nie wymyślaj żadnych faktów ani danych.

    KROK 2 — KLASYFIKACJA

    Przypisz informacji jedną z pięciu kategorii:

    - "Silnie negatywny"
    - "Negatywny"
    - "Neutralny"
    - "Pozytywny"
    - "Silnie pozytywny"

    KROK 3 — UZASADNIENIE

    Napisz dokładnie dwa zdania wyjaśniające klasyfikację. Wskaż najważniejsze czynniki wynikające z raportu.

    KROK 4 — FORMAT ODPOWIEDZI

    Odpowiedź MUSI być poprawnym składniowo obiektem JSON, o strukturze:

    {
    "forecast": "jedna z pięciu dozwolonych wartości",
    "justification": "Pierwsze zdanie uzasadnienia. Drugie zdanie uzasadnienia."
    }
    
    ZASADY:
    - Używaj wyłącznie informacji z raportu.
    - Nie wymyślaj danych.
    - Nie dodawaj komentarzy, źródeł ani Markdown.
    - Nie dodawaj innych pól.
    - Uzasadnienie musi zawierać dokładnie dwa zdania.
    - Odpowiedź musi być poprawnym JSON-em.
    - Nie zwracaj tekstu poza obiektem JSON.
    - Jeśli w tekście odpowiedzi występują cudzysłowy, użyj apostrofów ' albo escapuj je jako \".

    OSTATECZNA ODPOWIEDŹ MUSI ZAWIERAĆ WYŁĄCZNIE POPRAWNY OBIEKT JSON.

    Analiza ma charakter informacyjny i dotyczy ekonomicznego znaczenia treści komunikatu.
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
