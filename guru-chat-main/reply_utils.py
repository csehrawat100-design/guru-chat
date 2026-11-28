"""Keeps replies conversational: trims a cut-off sentence and caps runaway length."""
import re

_SENTENCE_BREAK = re.compile(r"(?<=[।.?!])\s+")


def words(text: str) -> int:
    return len(text.split())


def tidy_reply(text: str, max_words: int, truncated: bool = False, slack: float = 1.25) -> str:
    """Return `text` cut at a sentence boundary so it fits ~max_words (a little slack allowed).

    truncated=True means the model stopped because it hit the token limit mid-sentence.
    """
    text = text.strip()
    if truncated:
        cut = max(text.rfind(c) for c in "।.?!")
        if cut > 0:
            text = text[: cut + 1]
    limit = int(max_words * slack)
    if words(text) <= limit:
        return text
    kept, total = [], 0
    for sentence in _SENTENCE_BREAK.split(text):
        w = words(sentence)
        if kept and total + w > limit:
            break
        kept.append(sentence)
        total += w
    return " ".join(kept)
