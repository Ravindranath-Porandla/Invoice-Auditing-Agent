
import os, sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from utils.llm_loader import get_cohere_llm
"""
Translation Agent (Improved)
----------------------------
Receives extracted invoice JSON data, detects language, translates non-English
text to English using Cohere, and returns structured JSON output with translation
confidence and fallback handling.
"""

import json
import re
from typing import Dict, Any, Union
from langdetect import detect


class TranslationAgent:
    """
    Translation & Refinement Agent.
    - Detects if invoice text is English.
    - If not English → translates using Cohere.
    - If already English → refines text.
    - Always outputs clean structured JSON.
    """

    def __init__(self):
        self.persona = {
            "name": "InvoiceTranslator",
            "role": "Multilingual Invoice Translation & Refinement Agent",
            "objective": (
                "Translate or refine invoice data into fluent English while preserving "
                "all details like company name, line items, and amounts."
            ),
            "language_task": (
                "Detect language automatically. If already English, refine the text. "
                "If not, translate it accurately into English."
            ),
        }

        # Initialize Cohere LLM
        self.llm = get_cohere_llm()
        print(f"[TranslationAgent] ✅ Initialized ({self.persona['name']})")

    # ---------------------------------------------------------------------- #
    # 🔍 Detect Language
    # ---------------------------------------------------------------------- #
    def detect_language(self, text: str) -> str:
        """Detect text language using langdetect with graceful fallback."""
        try:
            return detect(text)
        except Exception:
            return "unknown"

    # ---------------------------------------------------------------------- #
    # 🧠 Translation Core
    # ---------------------------------------------------------------------- #
    def translate(self, input_json: Union[str, Dict[str, Any]]) -> Dict[str, Any]:
        """
        Main translation and refinement function.
        Input  → JSON (string or dict)
        Output → dict with translated/refined data and confidence
        """
        try:
            # Normalize input
            if isinstance(input_json, str):
                data = json.loads(input_json)
            else:
                data = input_json

            text = data.get("extracted_text", "").strip()
            metadata = data.get("metadata", {})

            if not text:
                return {
                    "metadata": metadata,
                    "translated_text": "",
                    "translation_confidence": 0.0,
                    "note": "No text found for translation.",
                }

            # Detect language (prefer metadata, fallback to auto-detect)
            lang = metadata.get("language") or self.detect_language(text)
            metadata["language"] = lang

            if lang.lower().startswith("en"):
                print("[TranslationAgent] 🏁 Detected English — refining text only.")
                return {
                    "metadata": metadata,
                    "translated_text": self.refine_text(text),
                    "translation_confidence": 1.0,
                    "note": "Refined English text; no translation needed."
                }

            # ------------------------------------------------------------------ #
            # LLM Translation Prompt
            # ------------------------------------------------------------------ #
            system_prompt = f"""
You are an expert multilingual invoice translation agent.
ROLE: {self.persona['role']}
OBJECTIVE: {self.persona['objective']}
TASK: {self.persona['language_task']}

Follow these strict rules:
1. Translate only the invoice text content into English.
2. Preserve all numeric, company, address, and line item information.
3. Do NOT invent or drop details.
4. Return valid JSON ONLY in this format:

{{
  "metadata": {json.dumps(metadata, ensure_ascii=False)},
  "translated_text": "<English translation of the text>",
  "translation_confidence": <float between 0 and 1>
}}

Now translate this text:
{text}
"""

            response = self.llm.invoke(system_prompt)
            raw_output = response.content.strip()

            # ------------------------------------------------------------------ #
            # 🧩 Extract JSON robustly
            # ------------------------------------------------------------------ #
            json_match = re.search(r"\{.*\}", raw_output, re.DOTALL)
            if json_match:
                raw_json = json_match.group()
                result = json.loads(raw_json)
                result["translation_confidence"] = float(result.get("translation_confidence", 0.95))
                return result

            # Fallback: return with note
            return {
                "metadata": metadata,
                "translated_text": text,
                "translation_confidence": 0.0,
                "note": "LLM output did not contain valid JSON; returning original text."
            }

        except Exception as e:
            return {
                "metadata": {},
                "translated_text": "",
                "translation_confidence": 0.0,
                "error": str(e)
            }

    # ---------------------------------------------------------------------- #
    # ✨ Refinement (simple cleanup)
    # ---------------------------------------------------------------------- #
    def refine_text(self, text: str) -> str:
        """Basic refinement for English text (remove duplicates, spacing)."""
        cleaned = re.sub(r"\n{2,}", "\n", text)
        cleaned = re.sub(r"\s{2,}", " ", cleaned)
        return cleaned.strip()


# ---------------------------------------------------------------------- #
# 🧪 Standalone Test
# ---------------------------------------------------------------------- #
if __name__ == "__main__":
    sample_input = {
        "metadata": {
            "file_name": "invoice_fr.png",
            "file_type": "png",
            "language": "fr",
            "word_count": 98,
            "char_count": 685
        },
        "extracted_text": "Facture\nVotre Société\n123 Rue Exemple\nParis, France\n75001\nMontant Total: €1,200.00\nMerci pour votre confiance."
    }

    agent = TranslationAgent()
    result = agent.translate(sample_input)

    print("\n🧾 TRANSLATION OUTPUT:\n", json.dumps(result, indent=2, ensure_ascii=False))
