import math
import os
import pickle


MODEL_FILES = (
    "config.json",
    "model.safetensors",
    "mental_label_encoder.pkl",
    "tokenizer_config.json",
    "tokenizer.json",
    "special_tokens_map.json",
    "vocab.txt",
)


def ordered_labels(encoder, config):
    from sklearn.preprocessing import LabelEncoder

    if not isinstance(encoder, LabelEncoder):
        raise ValueError("Expected a fitted scikit-learn LabelEncoder")

    labels = tuple(encoder.inverse_transform(range(config.num_labels)))
    if len(encoder.classes_) != config.num_labels or len(set(labels)) != config.num_labels:
        raise ValueError("Encoder classes do not match model output count")
    if any(
        not isinstance(label, str)
        or not label
        or label != label.strip()
        or len(label.encode("utf-16-le")) // 2 > 100
        or ":" in label
        or "," in label
        or any(ord(char) < 32 or 127 <= ord(char) <= 159 for char in label)
        for label in labels
    ):
        raise ValueError("Encoder labels are incompatible with the Java allowlist")

    configured = tuple(config.id2label[index] for index in range(config.num_labels))
    generic = tuple(f"LABEL_{index}" for index in range(config.num_labels))
    if configured not in (generic, labels):
        raise ValueError("Model label ordering disagrees with the encoder")
    return labels


def load_predictor(model_dir):
    for filename in MODEL_FILES:
        artifact = model_dir / filename
        if not artifact.is_file() or not os.access(artifact, os.R_OK):
            raise FileNotFoundError(filename)

    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(model_dir, local_files_only=True)
    model, loading_info = AutoModelForSequenceClassification.from_pretrained(
        model_dir, local_files_only=True, use_safetensors=True, output_loading_info=True
    )
    if loading_info["missing_keys"] or loading_info["mismatched_keys"]:
        raise ValueError("Model checkpoint does not supply all inference weights")
    model.to("cpu")
    model.eval()

    # This pickle must come from the trusted project export.
    with (model_dir / "mental_label_encoder.pkl").open("rb") as file:
        encoder = pickle.load(file)
    labels = ordered_labels(encoder, model.config)

    def predict(text):
        inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True, max_length=512)
        with torch.inference_mode():
            logits = model(**inputs).logits
            if logits.shape != (1, len(labels)):
                raise ValueError("Model output does not match the label encoder")
            confidence, index = torch.softmax(logits, dim=1).max(dim=1)

        score = confidence.item()
        if not math.isfinite(score) or not 0 <= score <= 1:
            raise ValueError("Model returned an invalid score")
        return str(labels[index.item()]), score

    return predict, labels
