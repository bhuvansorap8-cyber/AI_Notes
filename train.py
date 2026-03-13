"""
Train the AI outline generator.

Usage:
  python train.py

Uses training/data.json to fine-tune a small T5 model to generate
presentation outlines from text. Saves the trained model to models/outline_model/.

Requires: pip install transformers torch datasets accelerate
"""

import json
import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from training.outline_format import outline_to_string

DATA_PATH = os.path.join(os.path.dirname(__file__), "training", "data.json")
MODEL_SAVE_DIR = os.path.join(os.path.dirname(__file__), "models", "outline_model")


def load_training_data():
    """Load and return list of {input, outline} from training/data.json."""
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(f"Training data not found: {DATA_PATH}")
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def run_training():
    """Run full fine-tuning with Hugging Face T5."""
    try:
        from transformers import (
            T5ForConditionalGeneration,
            T5Tokenizer,
            Trainer,
            TrainingArguments,
            DataCollatorForSeq2Seq,
        )
        from datasets import Dataset
    except ImportError as e:
        print("Full training requires: pip install transformers torch datasets accelerate")
        print("Error:", e)
        return False

    print("Loading training data...")
    data = load_training_data()
    inputs = []
    targets = []
    for item in data:
        text = item["input"][:2000]  # limit length
        outline = item["outline"]
        inputs.append("generate outline: " + text)
        targets.append(outline_to_string(outline))
    print(f"Loaded {len(inputs)} examples.")

    print("Loading tokenizer and model (t5-small)...")
    model_name = "t5-small"
    tokenizer = T5Tokenizer.from_pretrained(model_name)
    model = T5ForConditionalGeneration.from_pretrained(model_name)

    max_input = 512
    max_target = 256

    def tokenize(ex):
        inps = tokenizer(
            ex["input"],
            max_length=max_input,
            truncation=True,
            padding="max_length",
            return_tensors="pt",
        )
        tgt = tokenizer(
            ex["target"],
            max_length=max_target,
            truncation=True,
            padding="max_length",
            return_tensors="pt",
        )
        tgt_ids = tgt["input_ids"].clone()
        tgt_ids[tgt_ids == tokenizer.pad_token_id] = -100
        return {
            "input_ids": inps["input_ids"].squeeze(0),
            "attention_mask": inps["attention_mask"].squeeze(0),
            "labels": tgt_ids.squeeze(0),
        }

    print("Tokenizing dataset...")
    dataset = Dataset.from_dict({"input": inputs, "target": targets})
    tokenized = dataset.map(
        tokenize,
        remove_columns=dataset.column_names,
        batched=False,
    )

    data_collator = DataCollatorForSeq2Seq(
        tokenizer, model=model, padding=True, return_tensors="pt"
    )

    os.makedirs(MODEL_SAVE_DIR, exist_ok=True)
    training_args = TrainingArguments(
        output_dir=os.path.join(os.path.dirname(__file__), "training_output"),
        num_train_epochs=3,
        per_device_train_batch_size=2,
        save_steps=50,
        save_total_limit=1,
        learning_rate=5e-5,
        logging_steps=10,
        remove_unused_columns=False,
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized,
        data_collator=data_collator,
    )
    print("Training...")
    trainer.train()
    print("Saving model to", MODEL_SAVE_DIR)
    trainer.save_model(MODEL_SAVE_DIR)
    tokenizer.save_pretrained(MODEL_SAVE_DIR)
    print("Training complete. Model saved at:", MODEL_SAVE_DIR)
    return True


def save_prompt_examples():
    """Save training examples as few-shot data when no transformers."""
    data = load_training_data()
    out_dir = os.path.join(os.path.dirname(__file__), "models")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "prompt_examples.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data[:3], f, indent=2)
    print("Saved prompt examples to", out_path)
    return True


def main():
    print("=" * 50)
    print("AI Presentation Generator - Training")
    print("=" * 50)
    load_training_data()
    print("Training data OK.")
    if run_training():
        print("AI model trained successfully.")
    else:
        save_prompt_examples()
        print("Installed model not available. Prompt examples saved.")
        print("To train a local model: pip install transformers torch datasets accelerate")
        print("Then run: python train.py again.")
    print("Done.")


if __name__ == "__main__":
    main()
