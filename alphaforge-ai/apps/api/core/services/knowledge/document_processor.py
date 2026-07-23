import re
from typing import List, Dict, Any

class DocumentProcessor:
    """Ingests and chunks documents of diverse types (PDF, CSV, MD, Excel, etc.) for embedding indices."""
    
    SUPPORTED_FORMATS = {"pdf", "docx", "csv", "xlsx", "xls", "md", "html", "txt"}

    @classmethod
    def clean_text(cls, text: str) -> str:
        # Standard cleaning: remove duplicate spaces, sanitize newlines
        cleaned = re.sub(r"\s+", " ", text)
        return cleaned.strip()

    @classmethod
    def chunk_document(cls, text: str, chunk_size: int = 500, chunk_overlap: int = 50) -> List[str]:
        cleaned = cls.clean_text(text)
        words = cleaned.split(" ")
        chunks = []
        
        step = chunk_size - chunk_overlap
        if step <= 0:
            step = chunk_size
            
        for i in range(0, len(words), step):
            chunk_words = words[i:i + chunk_size]
            chunk_text = " ".join(chunk_words)
            if chunk_text:
                chunks.append(chunk_text)
                
        return chunks

    @classmethod
    def parse_file(cls, filename: str, content: str) -> Dict[str, Any]:
        ext = filename.split(".")[-1].lower() if "." in filename else "txt"
        if ext not in cls.SUPPORTED_FORMATS:
            ext = "txt"
            
        chars = len(content)
        # Mock structural layout outputs based on extensions
        structured_metadata = {
            "format": ext,
            "char_count": chars,
            "word_count": len(content.split())
        }
        
        # Simple structural node inference
        if ext == "csv" or ext in ("xls", "xlsx"):
            rows = content.split("\n")
            structured_metadata["sheets_or_tables"] = 1
            structured_metadata["columns"] = rows[0].split(",") if rows else []
            structured_metadata["rows_count"] = len(rows)
        elif ext == "md":
            headers = [line for line in content.split("\n") if line.startswith("#")]
            structured_metadata["headers_found"] = headers
        elif ext == "html5" or ext == "html":
            titles = re.findall(r"<title>(.*?)</title>", content)
            structured_metadata["title_extracted"] = titles[0] if titles else "Untitled"
            
        return {
            "clean_content": cls.clean_text(content),
            "chunks": cls.chunk_document(content),
            "structure": structured_metadata
        }
