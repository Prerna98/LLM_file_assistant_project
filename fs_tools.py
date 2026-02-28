# fs_tools.py

import os
import io
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any

# Optional imports for document parsing
try:
    import PyPDF2
except ImportError:
    PyPDF2 = None

try:
    import docx
except ImportError:
    docx = None


# -----------------------------
# Helper: Extract file metadata
# -----------------------------
def _get_file_metadata(filepath: str) -> Dict[str, Any]:
    path = Path(filepath)
    stat = path.stat()
    return {
        "name": path.name,
        "path": str(path.resolve()),
        "size_bytes": stat.st_size,
        "modified_time": datetime.fromtimestamp(stat.st_mtime).isoformat(),
        "extension": path.suffix.lower()
    }


# -----------------------------
# Tool 1: Read File
# -----------------------------
def read_file(filepath: str) -> Dict[str, Any]:
    """
    Read PDF, TXT, DOCX files and return extracted text + metadata.
    """
    try:
        path = Path(filepath)

        if not path.exists():
            return {"success": False, "error": "File not found"}

        extension = path.suffix.lower()
        text_content = ""

        if extension == ".txt":
            text_content = path.read_text(encoding="utf-8", errors="ignore")

        elif extension == ".pdf":
            if PyPDF2 is None:
                return {"success": False, "error": "PyPDF2 not installed"}
            with open(path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    text_content += page.extract_text() or ""

        elif extension == ".docx":
            if docx is None:
                return {"success": False, "error": "python-docx not installed"}
            doc = docx.Document(path)
            text_content = "\n".join([para.text for para in doc.paragraphs])

        else:
            return {"success": False, "error": f"Unsupported file type: {extension}"}

        return {
            "success": True,
            "content": text_content,
            "metadata": _get_file_metadata(filepath)
        }

    except Exception as e:
        return {"success": False, "error": str(e)}


# -----------------------------
# Tool 2: List Files
# -----------------------------
def list_files(directory: str, extension: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    List files in a directory.
    Optionally filter by extension (.pdf, .txt, etc.)
    """
    try:
        path = Path(directory)

        if not path.exists():
            return []

        files = []
        for file in path.iterdir():
            if file.is_file():
                if extension:
                    if file.suffix.lower() != extension.lower():
                        continue
                files.append(_get_file_metadata(str(file)))

        return files

    except Exception:
        return []


# -----------------------------
# Tool 3: Write File
# -----------------------------
def write_file(filepath: str, content: str) -> Dict[str, Any]:
    """
    Write content to a file.
    Create directories if needed.
    """
    try:
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)

        path.write_text(content, encoding="utf-8")

        return {
            "success": True,
            "metadata": _get_file_metadata(filepath)
        }

    except Exception as e:
        return {"success": False, "error": str(e)}


# -----------------------------
# Tool 4: Search in File
# -----------------------------
def search_in_file(filepath: str, keyword: str) -> Dict[str, Any]:
    """
    Case-insensitive keyword search.
    Returns matches with surrounding context.
    """
    result = read_file(filepath)

    if not result.get("success"):
        return result

    content = result["content"]
    keyword_lower = keyword.lower()
    content_lower = content.lower()

    matches = []
    index = 0
    context_window = 40  # characters before & after

    while True:
        index = content_lower.find(keyword_lower, index)
        if index == -1:
            break

        start = max(0, index - context_window)
        end = min(len(content), index + len(keyword) + context_window)

        matches.append(content[start:end].strip())
        index += len(keyword)

    return {
        "success": True,
        "keyword": keyword,
        "match_count": len(matches),
        "matches": matches,
        "metadata": result["metadata"]
    }