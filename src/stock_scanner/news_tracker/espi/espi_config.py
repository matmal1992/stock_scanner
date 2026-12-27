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
        "gmina",
        "miasto",
    )

    valid_forecasts = {
        "Silny spadek",
        "Spadek",
        "Neutralny",
        "Wzrost",
        "Silny wzrost",
    }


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
