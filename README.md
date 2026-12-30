<div align="center">

# MLOps & LLMOps Portfolio

### Ghadeer Aldehayyat

**Artificial Intelligence student at Jordan University of Science and Technology (JUST)**

AI Engineering · Backend Development · MLOps

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white)
![Kubernetes](https://img.shields.io/badge/Kubernetes-326CE5?style=flat-square&logo=kubernetes&logoColor=white)
![MLflow](https://img.shields.io/badge/MLflow-0194E2?style=flat-square&logo=mlflow&logoColor=white)
![Argo CD](https://img.shields.io/badge/Argo_CD-EF7B4D?style=flat-square&logo=argo&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-222222?style=flat-square&logo=ollama&logoColor=white)

</div>

## Overview

This portfolio documents my AI381 Machine Learning Operations coursework. I
worked across the machine learning lifecycle, from training and evaluating a
customer churn model to serving it through a REST API, automating container
delivery, deploying it on Kubernetes, and extending it with an LLM-powered agent.

I am particularly interested in building AI applications that combine machine
learning, backend engineering, and reliable deployment.

## Highlights

| Area | Measured result |
|---|---:|
| Churn model selection | ROC-AUC **0.7982**, F1 **0.4948** |
| Model inference latency (Lab 3) | **2.32 ms p95** |
| Kubernetes API load test (Lab 5) | **54,579 requests**, **0% failed** |
| API load-test latency | **36.8 ms p95** |
| Local LLM generation (Lab 6) | **82.3 tokens/s** at concurrency 1 |

These are course experiment results, not production service guarantees. The
model metrics come from the repository's [model selection report](labs/lab-03/MODEL_SELECTION.md).
The load and LLM benchmarks were measured in my local lab environment and transcribed from the terminal outputs. The raw laptop benchmark report is not included in the current repository snapshot.

## Architecture

```mermaid
flowchart LR
    D[Churn dataset] --> T[Train and evaluate models]
    T --> M[MLflow tracking]
    T --> G{Promotion gate}
    G -->|Approved model| A[FastAPI service]
    A --> C[Docker image]
    C --> R[GHCR]
    R --> K[Kubernetes via Argo CD]
    K --> O[Prometheus and Grafana]
    Q[User question] --> L[LLM agent]
    KB[Bilingual knowledge base] --> L
    L -->|Prediction tool| K
    L --> E[Tracing and evaluation]
```

GitHub Actions automates testing, image builds and checks. The Kubernetes
manifests and GitOps workflows are version-controlled.

## Portfolio milestones

| Milestone | Work and evidence |
|---|---|
| [Lab 2: Container and CI](labs/lab-02/README.md) | FastAPI, Pydantic validation, pytest, multi-stage Docker, GitHub Actions, Trivy and GHCR |
| [Lab 3: Tracking and promotion](labs/lab-03/README.md) | MLflow experiment tracking, candidate comparison, champion selection and quality gates |
| [Lab 5: Kubernetes and observability](labs/lab-05/README.md) | Minikube, Kustomize, Envoy Gateway, Argo CD, HPA configuration, monitoring, load testing and rollback |
| [Lab 6: LLMOps](labs/lab-06/README.md) | Ollama serving, bilingual RAG, tool calling, tracing, golden-set evaluation and guardrails |

## Lab 3: Model selection

Three candidates were evaluated using a shared churn prediction task.

| Candidate | ROC-AUC | F1 | p95 inference latency | Size |
|---|---:|---:|---:|---:|
| **Logistic Regression (champion)** | 0.7982 | 0.4948 | 2.32 ms | 3.55 KB |
| Random Forest | 0.7589 | 0.4536 | 8.33 ms | 3,160.13 KB |
| Gradient Boosting | 0.7476 | 0.4167 | 2.22 ms | 141.68 KB |

Logistic Regression was selected for its combination of predictive quality,
latency and compact model size. The promotion gate requires a minimum absolute
F1 improvement of 0.01 and a p95 inference latency within 25 ms.

[Full model selection and limitations](labs/lab-03/MODEL_SELECTION.md)

## Lab 5: Kubernetes and reliability

The churn API was deployed locally on Minikube with two replicas, health probes,
Kustomize manifests and Argo CD. I also exercised a deliberately broken image
release and restored the working release through Git.

**Local k6 load test, December 21, 2026**

| Metric | Observed result |
|---|---:|
| Test duration | 3 minutes |
| Configured peak virtual users | 60 |
| HTTP requests | 54,579 |
| Requests per second | 303.21 |
| Request failure rate | 0.00% |
| p95 response latency | 36.8 ms (target < 300 ms) |

The test met both configured thresholds. These results represent one local
test run, so further testing would be needed before a production deployment.

[Deployment guide](labs/lab-05/README.md) ·
[Load test script](loadtest/k6.js) ·
[Cloud cost scenario](COST.md)

## Lab 6: LLM serving and RAG agent

The existing churn service was extended with a local language model that can
retrieve information from a bilingual telecom knowledge base and call
the prediction API as a tool.

- Served Qwen3 4B Instruct locally with Ollama using an RTX 5070 GPU.
- Tested retrieval and prediction tool calling with the existing churn service.
- Added MLflow tracing, a 20-question evaluation set (including Arabic),
  guardrails, CI evaluation and monitoring configuration.

**Local GPU benchmark, December 26, 2026**

| Concurrent requests | Median TTFT | Worst TTFT | Aggregate generated tokens/s |
|---:|---:|---:|---:|
| 1 | 0.02 s | 0.02 s | 82.3 |
| 4 | 0.04 s | 21.89 s | 27.8 |

TTFT is time to first token. The observed results show the trade-off between
concurrency, generation throughput and worst-case response latency on this
hardware.

The smaller Qwen2.5 3B container was also published to GHCR for a local
cloud-size simulation (2 vCPUs and 4 GiB RAM). A full successful CPU benchmark
is not reported here: the observed run encountered a model-loading timeout.
This simulation is not a deployed Azure service.

[LLMOps implementation](labs/lab-06/README.md) ·
[Execution guide](labs/lab-06/RUN_LAB6.md) ·
[Verification notes](labs/lab-06/VERIFICATION.md) ·
[Cost model](labs/lab-06/COST.md)

## Technology stack

| Area | Technologies |
|---|---|
| Programming and ML | Python, scikit-learn |
| Backend and model serving | FastAPI, Pydantic, Joblib |
| Experiment tracking and evaluation | MLflow, pytest, golden-set evaluation |
| CI/CD and container delivery | GitHub Actions, Docker, Trivy, GHCR |
| Deployment | Kubernetes, Minikube, Kustomize, Argo CD, Envoy Gateway |
| Observability and reliability | Prometheus, Grafana, k6, Evidently |
| LLMOps | Ollama, Qwen, retrieval-augmented generation, tool calling |

## Explore the repository

Start with the [Lab 2 API guide](labs/lab-02/README.md) to run the containerized
service, the [Lab 3 guide](labs/lab-03/README.md) for experiment tracking,
or the [Lab 5 deployment guide](labs/lab-05/README.md) for Kubernetes.
For LLM serving and agent evaluation, follow the
[Lab 6 execution guide](labs/lab-06/RUN_LAB6.md).

**Related team project:** [Heart Disease Prediction — End-to-End MLOps](https://github.com/ghadeer-dehayyat/mlops-project),
where my contributions included Kubernetes, GitOps and deployment documentation.

---

<sub>AI381 · Machine Learning Operations · Jordan University of Science and Technology · Fall 2026/27</sub>
