import os
import io
from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from PIL import Image

@dataclass
class DocumentUnit:
    source_name: str
    unit_type: str  # "slide", "pdf_page", "image"
    unit_number: int  # slide #, page #, or image index
    title: str
    text_content: str
    image: Optional[Image.Image] = None
    metadata: Optional[Dict[str, Any]] = None

    @property
    def identifier(self) -> str:
        if self.unit_type == "slide":
            return f"{self.source_name} [Slide {self.unit_number}]"
        elif self.unit_type == "pdf_page":
            return f"{self.source_name} [Page {self.unit_number}]"
        elif self.unit_type == "image":
            return f"{self.source_name} [Image {self.unit_number}]"
        return f"{self.source_name} [Item {self.unit_number}]"


def extract_from_pdf(file_bytes: bytes, filename: str) -> List[DocumentUnit]:
    """Extracts text page by page from a PDF file using pypdf."""
    from pypdf import PdfReader
    
    units = []
    reader = PdfReader(io.BytesIO(file_bytes))
    for idx, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        text = text.strip()
        first_line = text.split("\n")[0][:80] if text else f"Page {idx}"
        units.append(
            DocumentUnit(
                source_name=filename,
                unit_type="pdf_page",
                unit_number=idx,
                title=first_line,
                text_content=text,
                metadata={"total_pages": len(reader.pages)}
            )
        )
    return units


def extract_from_pptx(file_bytes: bytes, filename: str) -> List[DocumentUnit]:
    """Extracts slides and notes from a PowerPoint (.pptx) file."""
    from pptx import Presentation
    
    units = []
    prs = Presentation(io.BytesIO(file_bytes))
    for idx, slide in enumerate(prs.slides, start=1):
        slide_texts = []
        slide_title = f"Slide {idx}"
        
        # Check title if available
        if slide.shapes.title and slide.shapes.title.text:
            slide_title = slide.shapes.title.text.strip()

        # Extract text from all shapes
        for shape in slide.shapes:
            if shape.has_text_frame:
                for paragraph in shape.text_frame.paragraphs:
                    p_text = paragraph.text.strip()
                    if p_text:
                        slide_texts.append(p_text)
            elif shape.has_table:
                for row in shape.table.rows:
                    row_text = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                    if row_text:
                        slide_texts.append(" | ".join(row_text))

        # Check speaker notes
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
            notes = slide.notes_slide.notes_text_frame.text.strip()
            if notes:
                slide_texts.append(f"[Speaker Notes: {notes}]")

        full_content = "\n".join(slide_texts).strip()
        units.append(
            DocumentUnit(
                source_name=filename,
                unit_type="slide",
                unit_number=idx,
                title=slide_title,
                text_content=full_content,
                metadata={"total_slides": len(prs.slides)}
            )
        )
    return units


def extract_from_image(file_bytes: bytes, filename: str, index: int = 1) -> List[DocumentUnit]:
    """Loads an image (screenshot/diagram/slide picture) for multimodal processing."""
    image = Image.open(io.BytesIO(file_bytes))
    # Convert RGBA to RGB if needed
    if image.mode in ("RGBA", "P"):
        image = image.convert("RGB")
        
    return [
        DocumentUnit(
            source_name=filename,
            unit_type="image",
            unit_number=index,
            title=f"Screenshot / Diagram: {filename}",
            text_content=f"[Attached Image/Diagram: {filename}]",
            image=image,
            metadata={"format": image.format, "size": image.size}
        )
    ]


def extract_from_text(file_bytes: bytes, filename: str) -> List[DocumentUnit]:
    """Extracts text content from a plain text or markdown file."""
    text = file_bytes.decode("utf-8", errors="replace").strip()
    return [
        DocumentUnit(
            source_name=filename,
            unit_type="text_doc",
            unit_number=1,
            title=f"Document: {filename}",
            text_content=text,
            metadata={"size_chars": len(text)}
        )
    ]


def extract_from_docx(file_bytes: bytes, filename: str) -> List[DocumentUnit]:
    """Extracts text from a Microsoft Word .docx file."""
    import docx
    doc = docx.Document(io.BytesIO(file_bytes))
    full_text = "\n".join([p.text for p in doc.paragraphs if p.text.strip()]).strip()
    return [
        DocumentUnit(
            source_name=filename,
            unit_type="docx",
            unit_number=1,
            title=f"Word Document: {filename}",
            text_content=full_text,
            metadata={"paragraphs": len(doc.paragraphs)}
        )
    ]


def load_uploaded_file(uploaded_file) -> List[DocumentUnit]:
    """Routes an uploaded file (Streamlit UploadedFile or file-like object) to its parser."""
    filename = uploaded_file.name
    ext = os.path.splitext(filename)[1].lower()
    content = uploaded_file.getvalue()

    if ext == ".pdf":
        return extract_from_pdf(content, filename)
    elif ext in (".pptx", ".ppt"):
        if ext == ".ppt":
            try:
                return extract_from_pptx(content, filename)
            except Exception:
                raise ValueError("Older binary .ppt format detected. Please save/convert as .pptx or .pdf.")
        return extract_from_pptx(content, filename)
    elif ext in (".png", ".jpg", ".jpeg", ".webp"):
        return extract_from_image(content, filename)
    elif ext in (".txt", ".md"):
        return extract_from_text(content, filename)
    elif ext == ".docx":
        return extract_from_docx(content, filename)
    else:
        raise ValueError(f"Unsupported file format: {ext}. Please upload PDF, PPTX, DOCX, TXT, or PNG/JPG images.")
