from sumy.nlp.tokenizers import Tokenizer
from sumy.parsers.plaintext import PlaintextParser
from sumy.summarizers.lex_rank import LexRankSummarizer

import logging

logger = logging.getLogger(__name__)

def create_summary(text: str, sentences: int = 2) -> str:
    try:
        if not text or not text.strip():
            logger.warning("Nie można utworzyć streszczenia: tekst jest pusty.")
            return "invalid"

        if text == "invalid":
            logger.warning("Nie można utworzyć streszczenia: tekst jest invalid.")
            return "invalid"
            
        if sentences <= 0:
            logger.warning("Liczba zdań: %s. Wartość musi być większa od zera.", sentences)
            return "invalid"

        tokenizer = Tokenizer("polish")

        parser = PlaintextParser.from_string(text, tokenizer)

        summarizer = LexRankSummarizer()
        result = summarizer(parser.document, sentences)
        summary = " ".join(str(sentence) for sentence in result)

        return summary
    
    except LookupError:
        logger.exception("Nie znaleziono wymaganego zasobu NLTK podczas tworzenia streszczenia.")
        raise

    except Exception as exc:
        logger.exception(f"Nieoczekiwany błąd podczas tworzenia streszczenia: {exc}")
        raise