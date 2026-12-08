from sumy.nlp.tokenizers import Tokenizer
from sumy.parsers.plaintext import PlaintextParser
from sumy.summarizers.lex_rank import LexRankSummarizer

tekst = """
Zarząd Farm Innovations S.A. (dalej: "Spółka", "Emitent") informuje, że w dniu 8 grudnia 2026 r. pomiędzy Spółką a Colonnade Insurance Société Anonyme (Oddział w Polsce) (dalej: "Colonnade") zawarta została umowa agencyjna, na podstawie której Emitent, na zasadzie wyłączności, będzie dystrybuował produkty ubezpieczeniowe tego ubezpieczyciela w zakresie psów i kotów.

Colonnade jest uznanym międzynarodowym ubezpieczycielem należącym do Fairfax Financial Holdings Limited z siedzibą w Toronto - wielkość grupy określa składka na poziomie 33,3 mld USD w 2025 r.

Jest to kolejny krok w realizacji strategii rozwoju Emitenta polegającej na budowaniu jego silnej pozycji na rynku ubezpieczeń dla zwierząt w Polsce.

Polisy będą sprzedawane poprsocietzez sieć sprzedawców, a także w ramach współpracy z DOGid (raport bieżący nr 5/2026) oraz poprzez serwis internetowy VetPolisa.pl (raport bieżący nr 8/2026).

Drugim filarem strategii rozwoju Spółki jest tworzenie i udostępnianie hodowcom zwierząt systemów identyfikacji i monitoringu opartych na mikrochipach, czujnikach oraz analizie danych, co poprawia zdrowie i dobrostan zwierząt oraz zwiększa efektywność zarządzania stadem. Spółka jest zatwierdzonym przez Agencję Restrukturyzacji i Modernizacji Rolnictwa dostawcą mikrochipów dla zwierząt hodowlanych, a aktualnie skupia się również na mikrochipach dla zwierząt domowych, mając zwłaszcza na uwadze powstający obowiązek wynikający z ustawy o Krajowym Rejestrze Oznakowanych Psów i Kotów, która 2 czerwca 2026 r. została podpisana przez Prezydenta. Zgodnie z ustawą, KROPiK zostanie wdrożony w okresie maksymalnie 2 lat.

Technologia Spółki ogranicza ryzyko ubezpieczeniowe, co jest jednym z czynników umożliwiających Emitentowi współpracę z ubezpieczycielami.

W ocenie Spółki umowa z Colonnade może mieć istotne przełożenie na jej przyszłe wyniki, jednak Emitent nie jest w stanie dokonać precyzyjnych szacunków finansowych. Według najlepszej wiedzy Spółki warunki zawartej umowy są rynkowe.
"""

def streszczenie(tekst: str, liczba_zdan: int = 2) -> str:
    tokenizer = Tokenizer("polish")

    parser = PlaintextParser.from_string(
        tekst,
        tokenizer
    )

    summarizer = LexRankSummarizer()
    wynik = summarizer(parser.document, liczba_zdan)

    return " ".join(str(zdanie) for zdanie in wynik)