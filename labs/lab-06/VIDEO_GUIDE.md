# Lab 6 video guide — 6:30 دقائق

**قبل التسجيل:** جهزي التابات والنوافذ، افتحي كل النتائج الحقيقية، وخلي الـterminal font 14pt أو أكبر.
استبدلي الأقواس بقيمك التي قستيها. لا تقرئي الأرقام إن لم تظهر عندك. خلي وجهك وصوتك ظاهرين
بالطريقة المطلوبة في التعليمات. اذكري checkpoint label واتركي كل نتيجة 5 ثوانٍ على الأقل.

| الوقت | Checkpoint | ماذا تعرضين؟ |
|---|---|---|
| 0:00–0:30 | 0 Identity | e-learning profile: الاسم والرقم 5 ثوانٍ، وجهك و`echo "AI381 STUDENT_ID $(date)"` |
| 0:30–1:15 | 1 Local serving | choose_model، endpoint 8001، benchmark concurrency 1/4 |
| 1:15–2:15 | 2 Cloud-size | GitHub Actions llm-image، اسم GHCR، docker inspect، endpoint 8003 وCOST |
| 2:15–3:30 | 3 Agent + tracing | Agent JSON، tool_calls /predict، MLflow trace والـtokens |
| 3:30–4:35 | 4 Evaluation | golden.jsonl، scores en/ar، CI pass والفشل عند threshold أعلى |
| 4:35–5:35 | 5 Guardrails + monitoring | pytest والرفض، Grafana tokens/s وp95، COST |
| 5:35–6:30 | 6 Reflection | تفسير لماذا وtrade-offs ومحدودية المشروع |

## Script — English, concise

### 0 — Identity
“Hello, my name is [name], my student ID is [ID]. This is AI381 Lab 6, recorded on
[date].” Show the profile and run the identity command.

### 1 — Serving
“I served [model] using Ollama on [CPU/GPU]. The gateway exposes an OpenAI-compatible
API on port 8001 and collects Prometheus metrics. I benchmarked concurrency one and
four. TTFT measures the wait before the first token; aggregate tokens per second
measures the throughput of the whole server. My measured results are [numbers].”

### 2 — Image and cost
“I chose Option B because it runs the same container image and resource limits without
an Azure account. GitHub Actions builds and publishes the Qwen2.5:3b image to GHCR.
This container is running with two vCPUs and four GiB of memory on port 8003.
The measured cold start is [seconds]. The hourly price assumption is $0.216, and
the cost per million generated tokens is [your result]. At higher concurrency,
[describe the observed throughput/queueing/TTFT difference].”

“I integrated the Lab 6 starter files into my existing Lab 5 stack, without replacing my churn model.”

### 3 — RAG and tracing
“The agent first checks the user input, then retrieves relevant bilingual documents
using character n-gram TF-IDF with cosine similarity. For this customer question,
the LLM calls predict_churn, which sends an HTTP request to my classic model’s FastAPI
service. The result is [probability and model version]. MLflow records the agent,
retrieval, model calls and tool spans. Here are the prompt and completion token counts:
[actual values]. The churn probability comes from the ML service, not from the LLM.”

### 4 — Evaluation
“My golden set contains twenty questions, including five in Arabic, with RAG, tool
and refusal cases. Exact-match looks for expected facts; the LLM judge assesses answer
quality on a one-to-five rubric. The gate requires both scores to reach 0.70.
My exact score is [value] and judge score is [value]. This stricter test PR [actual
red check] shows the evaluation gate blocks a change that falls below the threshold.”

Mention if CI skipped tool cases because it cannot access your local service.
If Arabic differs, explain the observed difference, not a guessed result.

### 5 — Guardrails and monitoring
“The input guardrails reject long requests and personal data before model inference.
The injection guardrail also checks my three additional patterns, two English and one
Arabic. Here is the response and its reason. The Grafana panels show generated tokens
per second and p95 request latency. I used the actual benchmark to update COST.md.”

### 6 — Reflection
“Measuring quality, latency and tokens helps us detect regressions rather than trusting
fluent answers. A smaller model is cheaper to operate but may give worse Arabic answers
or miss a tool call. My observed trade-off was [specific measured result or real failure].
Scaling to zero saves compute cost while idle, but a cold start delays the first answer.
Regex guardrails are fast, but paraphrased injection may bypass them. A hosted API
can be cheaper at low or irregular traffic, while local serving keeps data local.
For production I would add stronger evaluation, better tool validation, and monitor
latency and quality continuously.”

## Things to know for discussion

- RAG gives context from documents; tool calling gives live, structured results from another service.
- LLM gateway is a proxy; Ollama serves model inference; FastAPI serves the traditional churn model.
- TTFT is time to first generated token; total tokens/s is total generated tokens divided by wall time.
- p95 latency means roughly 95% of observed requests complete within that latency (not an average).
- Exact match is deliberately simple and can over-score incorrect answers containing the right keyword;
  LLM judge can also be biased or inconsistent, so use both plus manual assessment.
- 0.70 is an initial threshold; validate against baseline before calling it production-ready.
- CI intentionally skips tool cases since the local model service is not accessible from the runner.
- Guardrails are input defenses, not proof of full security.

## Submission checklist
- [ ] e-learning profile name/ID, face, own voice, terminal identity command.
- [ ] All checkpoints clearly labelled; every result visible for 5+ seconds.
- [ ] Video 5–8 minutes, MP4 720p, filename follows instructions.
- [ ] GitHub repository opens for grader; real benchmark and evaluation evidence committed.
- [ ] Teams upload video and repo.txt, then Turn in.
