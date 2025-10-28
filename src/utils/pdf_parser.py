from pdfminer.high_level import extract_text

def parse_pdf_text(path: str) -> str:
    try:
        text = extract_text(path)
        return text
    except Exception:
        return ''
