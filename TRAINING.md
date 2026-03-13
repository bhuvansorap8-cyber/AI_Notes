# Training the AI Presentation Generator

## What “training” does

- **Without extra packages**: Running `python train.py` checks training data and saves prompt examples to `models/prompt_examples.json` (for possible future use).
- **With full packages**: If you install the training dependencies, `train.py` **fine-tunes a small T5 model** on `training/data.json` and saves it to `models/outline_model/`. The backend then uses this model first when generating outlines.

## 1. Training data

Edit or add examples in **`training/data.json`**. Each entry has:

- `input`: source text (e.g. from a document or topic).
- `outline`: list of slides, each with `slide`, `title`, and `points` (list of strings).

Adding more diverse examples here improves the trained model.

## 2. Run training

### Option A: Quick run (no model training)

```bash
python train.py
```

This validates the data and saves prompt examples. No GPU or heavy installs needed.

### Option B: Full training (fine-tune T5)

```bash
pip install -r requirements-train.txt
python train.py
```

This will:

1. Load `training/data.json`.
2. Fine-tune **t5-small** to generate outlines from text.
3. Save the model under **`models/outline_model/`**.

After that, the backend uses this model first when generating outlines (before trying OpenAI/Gemini or the rule-based fallback).

## 3. Outline generation order

When you generate an outline, the backend uses this order:

1. **Trained model** – if `models/outline_model/` exists (from Option B).
2. **OpenAI** – if `OPENAI_API_KEY` is set in `.env`.
3. **Gemini** – if `GEMINI_API_KEY` is set in `.env`.
4. **Rule-based** – first 5 sentences → 5 slides (no API or model needed).

So you can “train the AI” either by running full training (Option B) or by using API keys (see `.env.example`).
