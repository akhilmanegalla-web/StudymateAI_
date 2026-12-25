"""
PDF Processing Module for AI StudyMate.

Uses PyMuPDF (imported as `fitz`) to read uploaded PDF bytes in memory,
extract text page by page, and preserve accurate 1-based page numbers.
"""

from typing import Any
import fitz  # PyMuPDF


class PDFProcessingError(Exception):
    """Raised when an uploaded PDF cannot be safely read or processed."""


def extract_text_from_pdf(pdf_bytes: bytes) -> list[dict[str, Any]]:
    """
    Extract text from every page of a PDF provided as raw bytes.

    Args:
        pdf_bytes: Raw binary content of the uploaded PDF file.

    Returns:
        A list of dictionaries preserving 1-based page numbers:
        [
            {"page_number": 1, "text": "Content from page 1"},
            {"page_number": 2, "text": "Content from page 2"},
        ]

    Raises:
        PDFProcessingError: If the file is empty, invalid, corrupted,
            password-protected, or not a valid PDF document.
    """
    if not pdf_bytes or not isinstance(pdf_bytes, (bytes, bytearray)):
        raise PDFProcessingError(
            "The uploaded file is empty or unreadable. Please upload a valid PDF document."
        )

    # Quick header check: standard PDFs begin with "%PDF-" (allow leading whitespace).
    if b"%PDF-" not in pdf_bytes[:1024]:
        raise PDFProcessingError(
            "This file does not appear to be a valid PDF document. "
            "Please upload an actual .pdf file."
        )

    document = None
    pages_data: list[dict[str, Any]] = []

    try:
        # Open the PDF directly in memory without saving temporary files to disk.
        document = fitz.open(stream=bytes(pdf_bytes), filetype="pdf")

        # Handle password-protected / encrypted PDFs clearly.
        if document.is_encrypted:
            raise PDFProcessingError(
                "This PDF is password-protected or encrypted. "
                "Please unlock the PDF and try uploading it again."
            )

        if document.page_count == 0:
            raise PDFProcessingError(
                "This PDF contains zero pages. Please upload a valid document with content."
            )

        # Iterate through each page and keep page numbers starting at 1.
        for index in range(document.page_count):
            page = document.load_page(index)
            extracted_text = page.get_text("text") or ""
            cleaned_text = extracted_text.strip()

            pages_data.append(
                {
                    "page_number": index + 1,
                    "text": cleaned_text,
                }
            )

    except PDFProcessingError:
        raise
    except (fitz.FileDataError, RuntimeError, ValueError) as exc:
        raise PDFProcessingError(
            "Could not open this PDF because it appears corrupted or invalid. "
            f"Details: {exc}"
        ) from exc
    except Exception as exc:
        raise PDFProcessingError(
            f"An unexpected error occurred while processing the PDF: {exc}"
        ) from exc
    finally:
        # Always release the PyMuPDF document handle to free memory.
        if document is not None:
            document.close()

    return pages_data


def process_pdf_bytes(pdf_bytes: bytes, filename: str = "document.pdf") -> dict[str, Any]:
    """
    Extract page-wise text and build a structured summary of the PDF extraction.

    Returns a dictionary containing:
        - filename: Uploaded file name
        - pages: List of {"page_number": int, "text": str}
        - total_pages: Total number of pages in the PDF
        - pages_with_text: Count of pages containing extractable text
        - empty_pages: List of 1-based page numbers with no text
        - total_characters: Total extracted character count
        - total_words: Total extracted word count
        - has_extractable_text: True if at least one page has text
        - needs_ocr: True if the PDF appears to be scanned/image-only
        - warning: Helpful explanation message when OCR is needed or pages are empty
    """
    pages = extract_text_from_pdf(pdf_bytes)
    total_pages = len(pages)

    empty_pages = [item["page_number"] for item in pages if not item["text"]]
    pages_with_text = total_pages - len(empty_pages)

    total_characters = sum(len(item["text"]) for item in pages)
    total_words = sum(len(item["text"].split()) for item in pages)

    has_extractable_text = pages_with_text > 0
    needs_ocr = not has_extractable_text

    warning_message = None
    if needs_ocr:
        warning_message = (
            "No extractable text was found in this PDF. It appears to contain "
            "scanned images or handwritten pages only. To read text from scanned "
            "documents, Optical Character Recognition (OCR) is required (for example, "
            "converting the PDF with an OCR tool before uploading)."
        )
    elif empty_pages:
        preview_pages = ", ".join(str(p) for p in empty_pages[:10])
        suffix = "..." if len(empty_pages) > 10 else ""
        warning_message = (
            f"{len(empty_pages)} of {total_pages} page(s) contained no extractable text "
            f"(Page(s): {preview_pages}{suffix}). These pages may be blank or image-based "
            "and would require OCR to extract text."
        )

    return {
        "filename": filename,
        "pages": pages,
        "total_pages": total_pages,
        "pages_with_text": pages_with_text,
        "empty_pages": empty_pages,
        "total_characters": total_characters,
        "total_words": total_words,
        "has_extractable_text": has_extractable_text,
        "needs_ocr": needs_ocr,
        "warning": warning_message,
    }
