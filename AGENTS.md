# Mindful NLP development guidance

## Scope and stack

- This repository serves MentalBERT text classification for Mindful. Use Python 3.12, Flask, CPU PyTorch, Transformers, Hugging Face Hub, and the scikit-learn label encoder. Use the pins in `requirements.txt` and an isolated `.venv`.
- Keep the service small. `app.py` owns the HTTP boundary, `model.py` owns inference, and `fetch_model.py` and `verify_model.py` handle local setup and verification. Follow the restoration order in [PLANS.md](PLANS.md).

## Model handling and security

- Fetch the trusted export from `Dhanesha/mindful-mentalbert` at a full commit SHA. Keep the safetensors weights, config, tokenizer, and fitted encoder together in the Hub cache. Deserialize the pickle only from that trusted export.
- Keep credentials, model files, cache contents, and real user text out of Git and logs. Use a read-only token at the local CLI prompt. Keep debug and broad CORS disabled, keep errors generic, and keep the endpoint private.
- Load the cached snapshot once per process through `MINDFUL_MODEL_DIR`. Keep inference local and on CPU. Preserve 512-token truncation, highest-score softmax selection, and fitted encoder order. Verify output width and exact labels whenever the model revision changes. Retraining is outside the restoration scope.

## Spring Boot contract

- Preserve `GET /health` with `{"status":"healthy"}` after startup and `POST /predict` with JSON containing a nonblank `text` string of up to 5,000 Unicode code points.
- Return a JSON string `prediction` and a finite JSON number `confidence` in `[0,1]` on success. Preserve exact label spelling and case for Java’s comma-separated `NLP_SERVICE_ALLOWED_PREDICTIONS`. Use the output of `verify_model.py` as the source for that allowlist.
- Preserve sanitized errors and the 64 KiB request limit. The local entry point listens on `127.0.0.1:5001` for the Java client's default `/predict` URL.

## Development workflow

- Run `python -m unittest -v` in the dedicated environment. Keep tests independent of Hub access by injecting a stub predictor for HTTP behavior.
- For model or dependency changes, run `verify_model.py` against the pinned snapshot with synthetic text and check both Flask routes locally. Record verified results and blockers in `PLANS.md`. Keep runnable setup and usage in `README.md`.
