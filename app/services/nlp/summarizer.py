from sumy.nlp.tokenizers import Tokenizer
from sumy.parsers.plaintext import PlaintextParser
from sumy.summarizers.lex_rank import LexRankSummarizer

MODEL_VERSION = "sumy-lexrank-mapreduce-v1"


def _summarize_block(text: str, sentence_count: int) -> str:
    parser = PlaintextParser.from_string(text, Tokenizer("english"))
    summarizer = LexRankSummarizer()
    sentences = summarizer(parser.document, sentence_count)
    summary = " ".join(str(sentence) for sentence in sentences).strip()
    return summary if summary else text[:500].strip()


def summarize_chunks(chunks: list[str], final_sentences: int = 5) -> str:
    """
    Lightweight Map-Reduce extractive summarization using LexRank:
    1. Map: Extract top 2 central sentences per ~500-word chunk.
    2. Reduce: Run LexRank across merged chunk summaries for final coherence.
    """
    if not chunks:
        return ""

    if len(chunks) == 1:
        return _summarize_block(chunks[0], sentence_count=final_sentences)

    # Map step: summarize each chunk independently
    chunk_summaries = [
        _summarize_block(chunk, sentence_count=2)
        for chunk in chunks
        if chunk.strip()
    ]

    merged = " ".join(chunk_summaries)

    # Reduce step: distill merged summaries into final output
    return _summarize_block(merged, sentence_count=final_sentences)