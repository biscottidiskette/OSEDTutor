import fitz  # pymupdf
from dataclasses import dataclass


@dataclass
class PDFChunk:
    heading:   str
    content:   str
    page_start: int
    page_end:  int


def extract_text_by_page(pdf_bytes: bytes) -> list[dict]:
    """Extract raw text per page from PDF bytes."""
    doc    = fitz.open(stream=pdf_bytes, filetype="pdf")
    pages  = []
    for i, page in enumerate(doc):
        pages.append({
            "page":  i + 1,
            "text":  page.get_text(),
        })
    doc.close()
    return pages


def chunk_by_headings(
    pdf_bytes: bytes,
    headings:  list[str],
) -> list[PDFChunk]:
    """
    Split PDF text into chunks bounded by known heading strings.
    Headings are matched case-insensitively against page text.
    Returns one chunk per heading found, in order.
    """
    pages  = extract_text_by_page(pdf_bytes)
    chunks = []

    # Find the page where each heading first appears
    heading_pages = {}
    for h in headings:
        for p in pages:
            if h.lower() in p["text"].lower():
                if h not in heading_pages:
                    heading_pages[h] = p["page"]

    # Sort headings by page number
    ordered = sorted(heading_pages.items(), key=lambda x: x[1])

    for i, (heading, start_page) in enumerate(ordered):
        end_page = ordered[i + 1][1] - 1 if i + 1 < len(ordered) else len(pages)

        content = "\n".join(
            p["text"] for p in pages
            if start_page <= p["page"] <= end_page
        )

        chunks.append(PDFChunk(
            heading    = heading,
            content    = content.strip(),
            page_start = start_page,
            page_end   = end_page,
        ))

    return chunks


def extract_all_text(pdf_bytes: bytes, max_chars: int = 80000) -> str:
    """
    Extract all text from a PDF, up to max_chars.
    Used for book PDFs before smart chunking.
    """
    pages  = extract_text_by_page(pdf_bytes)
    full   = "\n".join(p["text"] for p in pages)
    return full[:max_chars]