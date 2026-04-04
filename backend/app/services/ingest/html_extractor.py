import re


def clean_html(html: str, max_chars: int = 60000) -> str:
    """
    Strip HTML tags and normalise whitespace.
    Returns plain text suitable for LLM context.
    """
    # Remove script and style blocks entirely
    html = re.sub(r'<(script|style)[^>]*>.*?</(script|style)>', '', html, flags=re.DOTALL | re.IGNORECASE)
    # Remove all remaining tags
    text = re.sub(r'<[^>]+>', ' ', html)
    # Collapse whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    return text[:max_chars]