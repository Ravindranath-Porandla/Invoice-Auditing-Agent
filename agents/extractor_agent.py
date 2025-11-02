"""
Extractor Agent
---------------
Extracts text and metadata from invoice files.
Supports: PDF, DOCX, PNG, JPG, JPEG.
No LLM usage — purely deterministic.
"""

import os
import pdfplumber
import pytesseract
from PIL import Image
from docx import Document
from langdetect import detect, DetectorFactory
from typing import Dict, Any
import json

# Ensure consistent language detection
DetectorFactory.seed = 0


class InvoiceExtractorAgent:
    """Extracts structured information and text content from invoices."""

    SUPPORTED_EXTENSIONS = [".pdf", ".docx", ".png", ".jpg", ".jpeg"]

    def __init__(self):
        if not pytesseract.get_tesseract_version():
            raise EnvironmentError("❌ Tesseract OCR not found. Install and add to PATH.")
        print("[Extractor] ✅ Ready to extract invoices.")

    def extract_from_pdf(self, file_path: str) -> str:
        text = ""
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                if (page_text := page.extract_text()):
                    text += page_text + "\n"
        return text.strip()

    def extract_from_docx(self, file_path: str) -> str:
        doc = Document(file_path)
        return "\n".join([p.text for p in doc.paragraphs]).strip()

    def extract_from_image(self, file_path: str) -> str:
        img = Image.open(file_path)
        return pytesseract.image_to_string(img, lang="eng").strip()

    def detect_language(self, text: str) -> str:
        """Detects the main language of text."""
        if not text.strip():
            return "unknown"
        try:
            return detect(text)
        except Exception:
            return "unknown"

    def get_file_info(self, file_path: str, text: str) -> Dict[str, Any]:
        ext = os.path.splitext(file_path)[1].lower()
        return {
            "file_name": os.path.basename(file_path),
            "file_type": ext.replace(".", ""),
            "language": self.detect_language(text),
            "word_count": len(text.split()),
            "char_count": len(text),
        }

    def extract_invoice(self, file_path: str) -> Dict[str, Any]:
        """Main extraction routine."""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        ext = os.path.splitext(file_path)[1].lower()
        if ext not in self.SUPPORTED_EXTENSIONS:
            raise ValueError(f"Unsupported file type: {ext}")

        print(f"[Extractor] 🔍 Extracting text from {file_path}...")

        if ext == ".pdf":
            text = self.extract_from_pdf(file_path)
        elif ext == ".docx":
            text = self.extract_from_docx(file_path)
        else:
            text = self.extract_from_image(file_path)

        if not text:
            raise ValueError("⚠️ No text extracted from the document.")

        data = {
            "metadata": self.get_file_info(file_path, text),
            "extracted_text": text,
        }

        return data


# 🧪 TESTING
if __name__ == "__main__":
    extractor = InvoiceExtractorAgent()

    test_files = [
        "data/incoming/sample_invoice.pdf",
        "data/incoming/sample_invoice.docx",
        "data/incoming/sample_invoice.png"
    ]

    for file_path in test_files:
        if not os.path.exists(file_path):
            print(f"⚠️ Skipping missing file: {file_path}")
            continue
        result = extractor.extract_invoice(file_path)
        print("\n✅ Extraction Result:")
        print(json.dumps(result, indent=2, ensure_ascii=False))
