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

## Docker Compose

From the NLP repository on Kubuntu, point Compose at the existing repository cache
directory. Mounting the directory that contains both `snapshots/` and `blobs/`
keeps Hugging Face's relative symlinks usable. Compose mounts it read-only and
selects the verified revision. Gunicorn runs one CPU worker without Hub credentials.

```bash
export MINDFUL_HF_MODEL_CACHE="${HF_HUB_CACHE:-${HF_HOME:-${XDG_CACHE_HOME:-$HOME/.cache}/huggingface}/hub}/models--Dhanesha--mindful-mentalbert"
export MINDFUL_UID="$(id -u)" MINDFUL_GID="$(id -g)"
docker network inspect mindful-network >/dev/null 2>&1 || docker network create mindful-network
docker compose config -q
docker compose up --build --wait --wait-timeout 90
```

Run from a non-root account with Docker access. Using your local UID and GID gives
the worker the same read access to the cache as your account. If startup names a
missing or unreadable file, check that the pinned snapshot and its blob targets
exist under the mounted cache directory. If port 5001 is occupied, stop the local
Flask process before starting Compose.

```bash
docker compose exec -T nlp python -c 'import os, torch; assert os.getuid() != 0 and torch.version.cuda is None'
docker inspect --format '{{range .Mounts}}{{println .Destination .RW}}{{end}}' "$(docker compose ps -q nlp)"
curl -fsS http://127.0.0.1:5001/health
curl -fsS http://127.0.0.1:5001/predict -H 'Content-Type: application/json' \
  --data '{"text":"I felt nervous before a presentation, then relaxed after it ended."}'
docker compose restart nlp
docker compose up --wait --wait-timeout 90
curl -fsS http://127.0.0.1:5001/health
curl -fsS http://127.0.0.1:5001/predict -H 'Content-Type: application/json' \
  --data '{"text":"I felt nervous before a presentation, then relaxed after it ended."}'
```

Expect `/models/mentalbert false` from the mount inspection and `Anxiety`
with numeric confidence from both prediction calls. To check the startup error,
run the service against an empty temporary directory. The command should exit
with code 3 and identify the missing `config.json`.

```bash
empty_model_cache="$(mktemp -d)"
MINDFUL_HF_MODEL_CACHE="$empty_model_cache" docker compose run --rm --no-deps nlp
rmdir "$empty_model_cache"
docker compose down
```

### Spring Boot integration

The NLP service joins the shared external `mindful-network` with the alias
`nlp`. Java in its own Compose project calls `http://nlp:5001/predict`.
Host Java calls `http://127.0.0.1:5001/predict` through the loopback port.
Use the exact allowlist shown above in either Java runtime.

From this repository, run `docker compose stop nlp` to stop inference,
`docker compose up -d --wait --wait-timeout 90 nlp` to start it again, or
`docker compose up -d --build --wait --wait-timeout 90 nlp` to rebuild it.
Use `docker compose restart nlp` for a restart and `docker compose down`
for project shutdown. The shared network and the separate backend project
survive NLP shutdown.

### Verified Kubuntu Docker run

The container built, started healthy, and restarted successfully. The worker ran
as UID 1000 with CPU-only PyTorch (`torch.version.cuda is None`). The model cache
was mounted read-only and port 5001 was published on loopback only.

`GET /health` returned HTTP 200. The synthetic prediction returned `Anxiety` with
confidence `0.9806992411613464`. The empty-cache check exited with code 3 and
identified `config.json`.

Gunicorn now starts with `--no-control-socket` to prevent the permission error at
`/.gunicorn` under the non-root UID. The flag was added after the verified run.
