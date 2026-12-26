# Verification performed in the preparation environment

These are **real tests of the original standalone preparation**, not results from the student's laptop or a full live LLM benchmark. This repository integration reuses the existing Lab 5 deployment, so duplicate starter churn code is not checked in.

- `python -m pytest llm/tests -q`: **27 passed**. Unit tests include a fake LLM, guardrails, retrieval and gate logic.
- `python -m src.train.train`: starter model trained on churn_v1.csv, test ROC-AUC **0.798**, F1 **0.495**.
- `python -m pytest -q`: **36 passed** (all project tests).
- `ruff check .`: **All checks passed**.
- Confirmed that each RAG golden question retrieves documents containing an expected key fact; this is not a measure of answer quality.
- HTTP integration check: started the trained FastAPI app and called it through the agent using the provided fake LLM client. For the example 5-month, 89.9-charge fiber customer, the actual API returned `churn_probability: 0.827`, model version `local`.
  This proves tool-to-API connectivity for the starter model, not that the real Qwen model chose the tool.

Still requires real execution on the user's machine and GitHub: Ollama inference, model download,
cloud-size image publication and benchmark, MLflow real-model token counts, real evaluation scores,
CI pass and failure, Grafana data and final evidence capture. Docker, Minikube and Ollama binaries
were unavailable in this preparation environment; GitHub CLI was not signed in.

Do not use the verification test as replacement for the required live video checkpoints.
