from dataclasses import dataclass


@dataclass
class TextChunk:
    index:   int
    content: str
    tokens:  int   # rough estimate


def estimate_tokens(text: str) -> int:
    """Rough token estimate: ~4 chars per token."""
    return len(text) // 4


def smart_chunk(
    text:           str,
    max_tokens:     int = 3000,
    overlap_tokens: int = 200,
) -> list[TextChunk]:
    """
    Split text into overlapping chunks that fit within max_tokens.
    Tries to split on paragraph boundaries first, then sentences.
    Overlap preserves context across chunk boundaries.
    """
    max_chars     = max_tokens * 4
    overlap_chars = overlap_tokens * 4

    # Split on double newlines (paragraphs) first
    paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]

    chunks  = []
    current = ""
    index   = 0

    for para in paragraphs:
        # If adding this paragraph would exceed the limit, flush
        if len(current) + len(para) > max_chars and current:
            chunks.append(TextChunk(
                index   = index,
                content = current.strip(),
                tokens  = estimate_tokens(current),
            ))
            # Keep overlap from end of current chunk
            current = current[-overlap_chars:] + "\n\n" + para
            index  += 1
        else:
            current = current + "\n\n" + para if current else para

    # Flush remainder
    if current.strip():
        chunks.append(TextChunk(
            index   = index,
            content = current.strip(),
            tokens  = estimate_tokens(current),
        ))

    return chunks