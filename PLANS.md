# Mindful NLP restoration

| Task | Status | Outcome or next step |
| --- | --- | --- |
| 7.1 — Discovery | Complete and approved | Spring Boot calls only the MentalBERT NLP service. The questionnaire demo and score-only predictor overlap and remain deferred. |
| 7.2 — Local NLP restoration | Complete | Kubuntu verification passed for Python 3.12, the pinned model snapshot, offline CPU inference, and both Flask routes. |
| 7.3 — Docker integration | Complete | Python 3.12 CPU image, single non-root Gunicorn worker, loopback-only Compose port, health check, and read-only pinned model cache. |
| 7.4 — Spring Boot and Flask integration testing | Pending | Configure the reachable prediction URL and verified label allowlist. Analyze a synthetic post through Spring Boot and check that the result is stored and retrievable. |

## Task 7.2 verification

- Python 3.12 worked on Kubuntu and all five automated tests passed.
- Private Hugging Face authentication and download succeeded for revision `fa7e14b505ca7f348fa8be254c9c7e8869489120`. The cached snapshot loaded offline and all 13 labels were verified.
- The `scikit-learn==1.6.1` pin matches the original label encoder and resolved the compatibility warning.
- Warm CPU inference over 10 runs measured 45.9 ms median and 52.4 ms maximum.
- Both routes returned HTTP 200 with Flask debug disabled. Synthetic prediction returned `Anxiety` with confidence `0.9806992411613464`.

See [README.md](README.md) for the setup commands and exact Java allowlist.

## Task 7.3 verification

- The image built and the container started healthy and restarted successfully on Kubuntu.
- The worker ran as non-root UID 1000 with CPU-only PyTorch (`torch.version.cuda is None`). The model cache was read-only and port 5001 was published on loopback only.
- Health returned HTTP 200. Synthetic prediction returned `Anxiety` with confidence `0.9806992411613464`.
- With an empty model cache, startup exited with code 3 and identified `config.json`.
- The manual run reported a Gunicorn permission error at `/.gunicorn`. The Dockerfile now disables the unused control socket with `--no-control-socket`. The updated image has yet to be rebuilt and checked.

See [README.md](README.md) for the Compose commands.
