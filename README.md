# Mindful — NLP Service

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?style=flat-square&logo=flask&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-EE4C2C?style=flat-square&logo=pytorch&logoColor=white)
![Hugging Face](https://img.shields.io/badge/Hugging_Face-FFD21E?style=flat-square&logo=huggingface&logoColor=black)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white)

## Overview

Mindful NLP Service is an independent natural language processing inference service developed for the Mindful mental wellbeing platform.

The service uses a fine-tuned MentalBERT transformer model to classify text into mental health-related categories.

Built with Python, Flask, PyTorch, and Hugging Face Transformers, the service exposes an HTTP inference API consumed by the Mindful Spring Boot backend.

Predictions are informational model classifications and are not clinical diagnoses.

## Core Features

- MentalBERT-based text classification
- Transformer-based text tokenization
- Multi-class prediction
- Prediction confidence scores
- REST-based inference API
- Input validation
- Model initialization during service startup
- Health-check endpoint
- CPU-based inference
- Version-pinned model loading
- Offline inference using locally available model artifacts
- Containerized service execution
- Automated API and inference-contract testing

## System Architecture

```mermaid
flowchart LR
    User["Mindful Frontend"]
    Backend["Spring Boot Backend"]
    API["Flask Inference API"]
    Tokenizer["Tokenizer"]
    Model["MentalBERT"]
    Result["Classification Result"]
    DB[("MySQL")]

    User --> Backend
    Backend --> API
    API --> Tokenizer
    Tokenizer --> Model
    Model --> Result
    Result --> Backend
    Backend --> DB
    Backend --> User
```

Authentication, content ownership validation, and persistent result management are handled by the Spring Boot backend.

The NLP service focuses on model inference and prediction response generation.

## Model Information

| Property | Description |
|---|---|
| Model | Fine-tuned MentalBERT |
| Architecture | Transformer-based text classifier |
| Framework | PyTorch |
| Model integration | Hugging Face Transformers |
| Task | Multi-class text classification |
| Inference device | CPU |
| Input | Text |
| Output | Predicted category and confidence score |
| Maximum tokenizer sequence | 512 tokens |

### Classification Categories

The model supports the following classification labels:

- ADHD
- Addiction
- Anxiety
- Bipolar
- Depression
- EatingDisorder
- Loneliness
- Normal
- OCD
- PTSD
- Schizophrenia
- Stress
- Suicidal

These labels represent the model's classification outputs and must not be interpreted as confirmed mental health conditions.

## Technology Stack

| Category | Technology |
|---|---|
| Language | Python 3.12 |
| API framework | Flask |
| Deep learning | PyTorch |
| NLP framework | Hugging Face Transformers |
| Model serialization | Safetensors |
| Application server | Gunicorn |
| Containerization | Docker, Docker Compose |
| Task automation | Go Task |

## Inference API

### Health Check

```http
GET /health
```

Used to verify service availability and model readiness.

### Text Prediction

```http
POST /predict
Content-Type: application/json
```

Example request:

```json
{
  "text": "I felt nervous before a presentation, then relaxed after it ended."
}
```

The service returns the predicted classification label and a model confidence score generated through actual inference.

Confidence scores describe model output and do not represent the probability of a clinical diagnosis.

### Input Validation

- Requests must contain valid text input.
- Empty and invalid input is rejected.
- Input length is restricted.
- Model failures are handled through HTTP error responses.
- The backend validates returned predictions before storing results.

## Engineering Highlights

- **Service isolation:** Machine learning inference operates independently from the core application backend.
- **Reproducible model loading:** A pinned Hugging Face model revision maintains consistent inference artifacts.
- **Dependency management:** Explicit Python package requirements.
- **Container security:** Non-root application execution and read-only model cache mounting.
- **Offline inference:** Locally cached model artifacts eliminate the need for external prediction requests during runtime.
- **Health monitoring:** Dedicated readiness endpoint for container health checks.
- **Privacy:** Persistent analysis results and access control are managed by the main backend.

## Getting Started

### Prerequisites

- Git
- Python 3.12
- Docker Engine
- Docker Compose
- Go Task
- Authorized access to the required MentalBERT model artifacts

### Clone the Repository

```bash
git clone https://github.com/dhane1210/mindful-nlp-service.git

cd mindful-nlp-service
```

### Environment Configuration

```bash
cp .env.example .env
```

Configure the local model cache using the environment template.

The Docker configuration uses the following variable to locate the Hugging Face model cache:

```text
MINDFUL_HF_MODEL_CACHE
```

Set this variable to the appropriate local model cache directory containing the required model snapshot.

Model weights and private access tokens are not included in the repository. Access to the model artifacts is required for actual inference.

### Running with Docker

```bash
task build
task up
task status
```

Default standalone service address:

```text
http://127.0.0.1:5001
```

### Verify Service Health

```bash
curl http://127.0.0.1:5001/health
```

### Test Inference

```bash
curl -X POST http://127.0.0.1:5001/predict \
  -H "Content-Type: application/json" \
  -d '{"text":"I felt nervous before a presentation."}'
```

## Task Commands

| Command | Description |
|---|---|
| `task build` | Build the inference service image |
| `task up` | Start the service |
| `task down` | Stop the service |
| `task restart` | Restart the service |
| `task logs` | Display container logs |
| `task status` | Display container status |
| `task test` | Run automated tests |

## Testing

Run the automated test suite:

```bash
task test
```

Tests verify inference request validation, response contracts, and error handling using controlled model fixtures.

Actual model inference requires the corresponding trained model artifacts.

## Responsible Use

This service is an educational machine learning component for mental health-related text classification.

Its predictions must not be used as a substitute for professional medical advice, clinical assessment, or diagnosis. Model outputs can be incorrect and may be affected by dataset limitations and bias.

## Related Repositories

| Repository | Description |
|---|---|
| [Mindful Backend](https://github.com/dhane1210/mindful-backend) | Spring Boot integration and persistent analysis results |
| [Mindful Frontend](https://github.com/dhane1210/mindful-frontend) | React and TypeScript application |
| [Mindful Realtime](https://github.com/dhane1210/mindful-realtime) | Real-time messaging and WebRTC signaling |

## Author

**Dhanesha Manorathne**

[GitHub](https://github.com/dhane1210)

