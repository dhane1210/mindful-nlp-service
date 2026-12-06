# Mindful NLP Service

This Flask API classifies free-form text with the project's fine-tuned MentalBERT model.

## Setup

Create a dedicated Python 3.12 environment from this directory. These commands use Bash.

```bash
python3.12 -m venv .venv
```

If Python 3.12 is unavailable on Kubuntu, use [uv](https://docs.astral.sh/uv/getting-started/installation/) to create the environment in your user account:

```bash
curl -fsSL https://astral.sh/uv/install.sh | sh
"$HOME/.local/bin/uv" python install 3.12
"$HOME/.local/bin/uv" venv --seed --python 3.12 .venv
```

Activate either environment and install the pinned dependencies:

```bash
source .venv/bin/activate
python --version
python -m pip install 'torch==2.7.1' --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements.txt
python -m unittest -v
```

For the initial fetch, run `huggingface-cli login` and enter a read-only token with access to
`Dhanesha/mindful-mentalbert` at the prompt. Decline adding it to Git credentials. Copy the
full commit SHA for the trusted model export from the repository's commit history.
Paste the verified revision at the prompt below to reproduce the Task 7.2 run.

`fa7e14b505ca7f348fa8be254c9c7e8869489120`

```bash
read -r -p "Trusted model commit SHA: " MODEL_REVISION
MINDFUL_MODEL_DIR="$(python fetch_model.py "${MODEL_REVISION:?Set MODEL_REVISION to the full commit SHA}")" &&
export MINDFUL_MODEL_DIR
```

The fetch prints the revision-specific snapshot path from the default Hugging Face cache.
For later sessions, set `MINDFUL_MODEL_DIR` directly to that same directory. The app loads
locally and needs no Hub credential or network access after fetching. Keep the cached
files outside Git and only load the label encoder pickle from the trusted project export.

```bash
HF_HUB_OFFLINE=1 python verify_model.py
HF_HUB_OFFLINE=1 python app.py
```

The verification command prints the fitted labels in output-index order, the Java
allowlist, a synthetic prediction, and warm CPU timing. Generic model label names
such as `LABEL_0` leave semantic decoding to the fitted encoder from the same export.

With Flask running, use a second terminal to check both routes:

```bash
curl -fsS http://127.0.0.1:5001/health
curl -fsS http://127.0.0.1:5001/predict \
  -H 'Content-Type: application/json' \
  --data '{"text":"I felt nervous before a presentation, then relaxed after it ended."}'
```

## API

The local entry point listens at `127.0.0.1:5001`. Startup loads the model once on CPU.

| Method | Path | Input | Response |
| --- | --- | --- | --- |
| GET | `/health` | None | `{"status":"healthy"}` |
| POST | `/predict` | JSON containing a nonblank `text` string up to 5,000 characters | JSON with string `prediction` and numeric `confidence` |

Prediction truncates tokenized input at 512 tokens and returns the top class and its
softmax score. Invalid input returns HTTP 400, bodies over 64 KiB return HTTP 413,
and inference failures return a generic HTTP 500.

## Verified Kubuntu run

Python 3.12 ran all five automated tests successfully. The private model downloaded
successfully and loaded from the cache in offline mode. The `scikit-learn==1.6.1` pin
matches the original label encoder and resolved its compatibility warning.

With debug disabled, both Flask routes returned HTTP 200. The synthetic prediction
returned `Anxiety` with confidence `0.9806992411613464`. Ten warm CPU inference runs
measured 45.9 ms median and 52.4 ms maximum.

Set the Java environment variable to the 13 verified labels:

```bash
export NLP_SERVICE_ALLOWED_PREDICTIONS=ADHD,Addiction,Anxiety,Bipolar,Depression,EatingDisorder,Loneliness,Normal,OCD,PTSD,Schizophrenia,Stress,Suicidal
```
