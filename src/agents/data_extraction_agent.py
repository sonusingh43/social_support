import uuid, os
from src.utils.pdf_parser import parse_pdf_text
from src.utils.ocr import ocr_image
from src.utils.excel_parser import parse_excel
from src.services.embeddings import index_document_chunks

class DataExtractionAgent:
    def __init__(self):
        pass

    def run(self, application_id: str, file_paths: list, form: dict):
        all_chunks = []
        summary = {"documents": []}
        for p in file_paths:
            lower = p.lower()
            if lower.endswith('.pdf'):
                txt = parse_pdf_text(p)
                paras = [t.strip() for t in txt.split('\n\n') if t.strip()]
                for i, para in enumerate(paras):
                    chunk_id = f"{application_id}_{uuid.uuid4().hex[:8]}"
                    all_chunks.append({"chunk_id": chunk_id, "text": para, "source": os.path.basename(p), "page": i+1, "meta": {"type":"pdf"}})
                summary["documents"].append({"file": os.path.basename(p), "type": "pdf", "chars": len(txt)})
            elif lower.endswith(('.png','.jpg','.jpeg')):
                txt = ocr_image(p)
                chunk_id = f"{application_id}_{uuid.uuid4().hex[:8]}"
                all_chunks.append({"chunk_id": chunk_id, "text": txt, "source": os.path.basename(p), "meta": {"type":"image"}})
                summary["documents"].append({"file": os.path.basename(p), "type":"image", "chars": len(txt)})
            elif lower.endswith(('.csv','.xls','.xlsx')):
                rows = parse_excel(p)
                for i, r in enumerate(rows):
                    line = " | ".join([f"{k}: {v}" for k,v in r.items()])
                    chunk_id = f"{application_id}_{uuid.uuid4().hex[:8]}"
                    all_chunks.append({"chunk_id": chunk_id, "text": line, "source": os.path.basename(p), "page": i+1, "meta": {"type":"table"}})
                summary["documents"].append({"file": os.path.basename(p), "type":"table", "rows": len(rows)})
            else:
                # fallback read
                try:
                    with open(p, 'r', encoding='utf-8') as fh:
                        txt = fh.read()
                except:
                    txt = ''
                chunk_id = f"{application_id}_{uuid.uuid4().hex[:8]}"
                all_chunks.append({"chunk_id": chunk_id, "text": txt, "source": os.path.basename(p), "meta": {"type":"text"}})
                summary["documents"].append({"file": os.path.basename(p), "type":"text", "chars": len(txt)})

        if all_chunks:
            index_document_chunks(application_id, all_chunks)

        # minimal mapping attempt
        mapped = {"income": None, "family_size": None}
        return {"raw_chunks_count": len(all_chunks), "mapped": mapped, "summary": summary}
