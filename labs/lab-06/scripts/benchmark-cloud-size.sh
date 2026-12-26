#!/usr/bin/env bash
# Option B only: use the exact immutable tag printed by the GitHub Actions image workflow.
set -euo pipefail
IMAGE="${1:?Usage: bash scripts/benchmark-cloud-size.sh ghcr.io/OWNER/REPO-llm:SHORT_SHA}"
mkdir -p reports
docker pull "$IMAGE"
# Do not count image download. Cold start runs from container creation to first actual answer.
start=$(date +%s)
docker run -d --name ai381-llm --cpus 2 --memory 4g --restart unless-stopped -p 8003:11434 "$IMAGE"
for i in $(seq 1 60); do
  if curl -fsS localhost:8003/v1/models > /dev/null 2>&1; then break; fi
  sleep 2
done
curl -fsS localhost:8003/v1/models
echo
curl -fsS --max-time 600 localhost:8003/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"model":"qwen2.5:3b","messages":[{"role":"user","content":"Say hello."}],"max_tokens":16}' \
  | tee reports/cloud_first_answer.json
echo
python -c 'import json; d=json.load(open("reports/cloud_first_answer.json")); assert d["choices"][0]["message"]["content"].strip(), "No model answer received"'
elapsed=$(( $(date +%s) - start ))
printf '%s\n' "$elapsed" | tee reports/cloud_cold_start_seconds.txt
docker inspect --format 'CPUs={{.HostConfig.NanoCpus}} Memory={{.HostConfig.Memory}} Image={{.Config.Image}}' ai381-llm
python -m llm.benchmark --base-url http://localhost:8003/v1 --model qwen2.5:3b \
  --cost-per-hour 0.216 --out reports/benchmark_cloud.json | tee reports/benchmark_cloud.txt
echo "Capture checkpoint 2. Remove the container with: docker rm -f ai381-llm"
