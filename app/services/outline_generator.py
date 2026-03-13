"""
Generate presentation outline from text.

Priority: (1) Trained model, (2) OpenAI, (3) Gemini, (4) Rule-based fallback.
"""

import os
import re
from typing import List, Optional, Literal

# Load .env so API keys are available
try:
    from dotenv import load_dotenv
    from pathlib import Path
    _root = Path(__file__).resolve().parent.parent.parent
    load_dotenv(_root / ".env")
except ImportError:
    pass

# Optional: trained model
_TRAINED_MODEL = None
_MODEL_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "models", "outline_model")


def _load_trained_model():
    global _TRAINED_MODEL
    if _TRAINED_MODEL is not None:
        return _TRAINED_MODEL
    model_dir = os.path.abspath(_MODEL_DIR)
    if not os.path.isdir(model_dir):
        return None
    try:
        from transformers import T5ForConditionalGeneration, T5Tokenizer
        _TRAINED_MODEL = {
            "model": T5ForConditionalGeneration.from_pretrained(model_dir),
            "tokenizer": T5Tokenizer.from_pretrained(model_dir),
        }
        return _TRAINED_MODEL
    except Exception:
        return None


def _parse_outline_string(s: str) -> List:
    """Parse model output 'SLIDE: Title | point1 | point2 || ...' to outline list."""
    outline = []
    for i, block in enumerate(re.split(r"\s*\|\|\s*", s), 1):
        block = block.strip()
        if not block or "SLIDE:" not in block.upper():
            continue
        idx = block.upper().index("SLIDE:")
        rest = block[idx + 6 :].strip()
        if " | " in rest:
            title, points_str = rest.split(" | ", 1)
            title = title.strip()
            points = [p.strip() for p in points_str.split(" | ") if p.strip()]
        else:
            title = rest or f"Note {i}"
            points = [rest] if rest else []
        outline.append({"slide": i, "title": title, "points": points})
    return outline if outline else []


def _generate_with_trained_model(text: str) -> Optional[List]:
    """Use fine-tuned T5 if available."""
    loaded = _load_trained_model()
    if not loaded:
        return None
    text_clean = text[:2000]
    tokenizer = loaded["tokenizer"]
    model = loaded["model"]
    inputs = tokenizer(
        "generate outline: " + text_clean,
        return_tensors="pt",
        max_length=512,
        truncation=True,
    )
    try:
        import torch
        device = next(model.parameters()).device
        inputs = {k: v.to(device) for k, v in inputs.items()}
    except ImportError:
        pass
    outputs = model.generate(
        **inputs,
        max_new_tokens=256,
        do_sample=False,
    )
    out_str = tokenizer.decode(outputs[0], skip_special_tokens=True)
    outline = _parse_outline_string(out_str)
    return outline if outline else None


def _generate_with_openai(text: str) -> Optional[List]:
    """Use OpenAI API if OPENAI_API_KEY is set."""
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return None
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        text_clean = text[:4000]
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {
                    "role": "system",
                    "content": "You are a presentation outline generator. Given text, output exactly 5 slides. For each slide output one line in this format: SLIDE: <title> | <point1> | <point2> ... Separate slides with || . Example: SLIDE: Introduction | First point. | Second point. || SLIDE: Next Topic | Main idea.",
                },
                {"role": "user", "content": text_clean},
            ],
            max_tokens=500,
        )
        out_str = (response.choices[0].message.content or "").strip()
        outline = _parse_outline_string(out_str)
        return outline if outline else None
    except Exception:
        return None


def _generate_with_gemini(text: str) -> Optional[List]:
    """Use Google Gemini API if GEMINI_API_KEY is set."""
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return None
    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")
        text_clean = text[:4000]
        prompt = (
            "Generate a 5-slide presentation outline from this text. "
            "For each slide output one line: SLIDE: <title> | <point1> | <point2> ... Separate slides with || . "
            "Only output the slide lines, nothing else.\n\n"
            + text_clean
        )
        response = model.generate_content(prompt)
        out_str = (response.text or "").strip()
        outline = _parse_outline_string(out_str)
        return outline if outline else None
    except Exception:
        return None


def _generate_rule_based(text: str) -> List:
    """Fallback: first 5 sentences become 5 slides."""
    sentences = [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()][:5]
    outline = []
    for i, sentence in enumerate(sentences):
        title = sentence[:50] + "..." if len(sentence) > 50 else (sentence or f"Note {i + 1}")
        outline.append(
            {
                "slide": i + 1,
                "title": title.strip() or f"Note {i + 1}",
                "points": [sentence],
            }
        )
    return outline


def _generate_student_explanation(text: str) -> List:
    """
    Generate a simple, student‑friendly explanation from text using LLMs if available,
    falling back to a basic rule‑based explanation.
    """
    # Try OpenAI first
    api_key = os.environ.get("OPENAI_API_KEY")
    if api_key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=api_key)
            text_clean = text[:4000]
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a friendly tutor for school and college students. "
                            "Explain the text in very simple English with short sentences, "
                            "bullet points, and small examples. Avoid difficult words. "
                            "Output should be a clear explanation only, no extra chit‑chat."
                        ),
                    },
                    {"role": "user", "content": text_clean},
                ],
                max_tokens=600,
            )
            content = (response.choices[0].message.content or "").strip()
            if content:
                return [
                    {
                        "slide": 1,
                        "title": "Simple Explanation",
                        "points": [content],
                    }
                ]
        except Exception:
            pass

    # Try Gemini next
    gemini_key = os.environ.get("GEMINI_API_KEY")
    if gemini_key:
        try:
            import google.generativeai as genai
            genai.configure(api_key=gemini_key)
            model = genai.GenerativeModel("gemini-1.5-flash")
            text_clean = text[:4000]
            prompt = (
                "You are a friendly tutor for school and college students.\n"
                "Explain the following text in very simple English with short sentences, "
                "bullet points and small examples. Avoid difficult words.\n\n"
                f"{text_clean}"
            )
            response = model.generate_content(prompt)
            content = (response.text or "").strip()
            if content:
                return [
                    {
                        "slide": 1,
                        "title": "Simple Explanation",
                        "points": [content],
                    }
                ]
        except Exception:
            pass

    # Fallback: rule‑based simplified explanation using first few sentences
    sentences = [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()][:5]
    if not sentences:
        sentences = ["No content provided."]
    explanation = " • ".join(sentences)
    return [
        {
            "slide": 1,
            "title": "Simple Explanation",
            "points": [explanation],
        }
    ]


def generate_outline(text: str, mode: Literal["notes", "student"] = "notes") -> List:
    """
    Generate presentation outline from input text.
    When mode='notes': uses trained model, then OpenAI, then Gemini, then rule-based.
    When mode='student': returns a simple, student‑friendly explanation.
    """
    if not (text or "").strip():
        return _generate_rule_based("No content provided.") if mode == "notes" else _generate_student_explanation(
            "No content provided."
        )

    if mode == "student":
        return _generate_student_explanation(text)

    outline = _generate_with_trained_model(text)
    if outline:
        return outline

    outline = _generate_with_openai(text)
    if outline:
        return outline

    outline = _generate_with_gemini(text)
    if outline:
        return outline

    return _generate_rule_based(text)
