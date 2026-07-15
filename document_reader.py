from pathlib import Path

from docx import Document
from pypdf import PdfReader


def read_uploaded_file(file_path):
    """
    Extract text from a PDF, DOCX, or TXT file.

    Gradio gives us the temporary filepath of the uploaded document.
    """

    if not file_path:
        return ""

    path = Path(file_path)
    extension = path.suffix.lower()

    if extension == ".pdf":
        reader = PdfReader(str(path))

        pages_text = []

        for page in reader.pages:
            page_text = page.extract_text() or ""
            pages_text.append(page_text)

        return "\n\n".join(pages_text)

    if extension == ".docx":
        document = Document(str(path))

        paragraphs = []

        for paragraph in document.paragraphs:
            if paragraph.text.strip():
                paragraphs.append(paragraph.text)

        return "\n\n".join(paragraphs)

    if extension == ".txt":
        return path.read_text(encoding="utf-8", errors="ignore")

    raise ValueError(
        "Unsupported file type. Please upload a PDF, DOCX, or TXT file."
    )