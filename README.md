# Mindful NLP Service

This Flask API classifies free-form text into one of 13 categories using a fine-tuned MentalBERT model.

## Local setup

Use Python 3.12. From this directory, create a virtual environment and install the runtime dependencies:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Place the trusted model bundle in `mental_bert_model/` with `config.json`, `tokenizer_config.json`, `tokenizer.json`, `special_tokens_map.json`, `vocab.txt`, `model.safetensors`, and `mental_label_encoder.pkl`. From this directory, run:

```powershell
.\.venv\Scripts\python.exe app.py
```

The entry point binds to `0.0.0.0:5001` with debug mode enabled. Run it in a private development environment. The model uses CUDA when available and falls back to CPU.

## API

| Method | Path | Input | Response |
| --- | --- | --- | --- |
| GET | `/health` | None | `{"status":"healthy"}` |
| POST | `/predict` | JSON with a nonempty `text` string | JSON with `prediction` and `confidence` |

The API tokenizes up to 512 tokens, decodes the highest-scoring class with the fitted label encoder, and returns its softmax score as confidence. Missing or empty text in a JSON object returns HTTP 400.

## Training and development

The original Colab workflow collected and cleaned Reddit posts, used source subreddits as labels, balanced the classes, and fine-tuned `mental/mental-bert-base-uncased`. It exported the model, tokenizer, and label encoder together. Oversampling before the validation split creates a risk of duplicate text across the splits. The model bundle, dataset, and notebooks are excluded from this repository. Obtain the model bundle through an authorized channel.

The HTML template has no serving route in the current API. The pytest examples in `test_app.py` are commented out.
