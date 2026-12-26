# AI381 | Lab 6: Serve an LLM, Build an Agent, Trace, Evaluate, Price It

This lab extends the existing Lab 5 churn service in this portfolio. The agent calls
the classic model's FastAPI `/predict` endpoint; the model, deployment and GitOps
configuration from Labs 3 and 5 are kept intact.

**Option B:** package Qwen2.5:3b on GitHub Actions, then simulate the cloud size
locally with 2 vCPUs and 4 GiB of RAM. No Azure account is needed.

| Requirement | Implementation |
|---|---|
| Model selection and local serving | [llm/choose_model.py](llm/choose_model.py), [Compose](llm/docker-compose.yml) |
| Benchmark and cloud-size run | [llm/benchmark.py](llm/benchmark.py), [benchmark script](scripts/benchmark-cloud-size.sh), [image workflow](../../.github/workflows/llm-image.yml) |
| RAG and tool calling | [agent](llm/agent.py), [retriever](llm/retrieval.py), [bilingual knowledge base](llm/docs/) |
| MLflow traces | [agent](llm/agent.py), existing [Lab 3 tracking server](../lab-03/docker-compose.mlflow.yml) |
| Evaluation | [golden set](llm/eval/golden.jsonl), [runner](llm/eval/run_eval.py), [CI gate](../../.github/workflows/llm-eval.yml) |
| Safety | [guardrails](llm/guardrails.py), [tests](llm/tests/) |
| Monitoring | [Prometheus extension](monitoring/values-llm.yaml), [Lab 5 dashboard + LLM panels](monitoring/dashboard.json) |
| Cost | [COST.md](COST.md), [measurement updater](scripts/update_lab6_cost.py) |

The golden set contains 20 questions, including five in Arabic, and the quality
gate starts at 0.70. CI runs RAG and refusal examples; churn tool questions
require the local Lab 5 endpoint and are evaluated locally as well.

**Status:** the implementation and unit tests are prepared. Live Ollama inference,
benchmark measurements, real evaluation, screenshots and video evidence remain to
be produced. See [verification notes](VERIFICATION.md).

Start with [RUN_LAB6.md](RUN_LAB6.md) (WSL commands), then use the
[VIDEO_GUIDE.md](VIDEO_GUIDE.md) for the required checkpoints.
