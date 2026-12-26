# Lab 6: LLM serving — Option B (local cloud-size simulation)

The cloud-size container uses the image built in GitHub Actions, Qwen2.5:3b on CPU, limited to
2 vCPUs and 4 GiB RAM. The laptop model is selected by `llm.choose_model`.
Pricing assumption from the official lab instructions: **USD 0.216/hour** for Azure Container
Apps at the specified size while active. The Azure public pricing page explains active
per-second billing and free grants, but does not expose regional numerical rates in the
retrieved page; check the calculator before quoting this as a current regional rate.
No cloud resource is rented in Option B.

<!-- LAB6_MEASUREMENTS_START -->
**Measurement status:** Pending actual benchmarks on the student's laptop. No results have been invented.

| Where / model | Concurrency | TTFT median (s) | TTFT worst (s) | Aggregate generated tokens/s | USD per 1M generated tokens |
|---|---:|---:|---:|---:|---:|
| Laptop / auto-selected | 1 | pending | pending | pending | electricity not measured |
| Laptop / auto-selected | 4 | pending | pending | pending | electricity not measured |
| Cloud-size / qwen2.5:3b | 1 | pending | pending | pending | pending |
| Cloud-size / qwen2.5:3b | 4 | pending | pending | pending | pending |

Cold start to first actual answer: pending. Run the benchmarks and then
`python scripts/update_lab6_cost.py --device CPU` (or `--device GPU`).
<!-- LAB6_MEASUREMENTS_END -->

**Calculation:** USD per million generated tokens = hourly rate / (aggregate generated
tokens per second × 3600) × 1,000,000. With $0.216/hour this simplifies to 60 / tokens/s.
This is an output-token throughput estimate, excluding separate monitoring, networking,
request charges and electricity; the prompt processing time is included in the benchmark.

**Hosted API comparison:** GPT-6 Luna standard text pricing: $0.10 per million uncached
input tokens and $0.50 per million output tokens (published price; 26 Dec 2026).
For example, 1M input + 1M output tokens would cost $0.60 at these standard rates.
Hosted API may cost less for infrequent traffic because it bills tokens rather than
reserved compute; self-hosting may be justified by data locality, offline use or sustained
load. Compare the same workload, prompt/output ratio and quality before deciding.

Azure Container Apps can scale to zero without usage charges for the stopped replica;
cold startup and loading the model delay the first response. Limited CPU throughput and
queued requests can raise TTFT under concurrency. The laptop run is a resource-limited
simulation, not a measured Azure deployment.

Sources:
- Lab 6 handout supplied with the starter (hourly price assumption).
- [Azure Container Apps pricing](https://azure.microsoft.com/en-us/pricing/details/container-apps/)
- [OpenAI GPT-6 Luna pricing](https://developers.openai.com/api/docs/models/gpt-6-luna)
