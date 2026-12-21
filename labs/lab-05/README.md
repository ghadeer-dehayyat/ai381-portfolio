# AI381 | Lab 5: Ship It to Kubernetes, and See It

This lab extends the working Lab 3 churn service in `labs/lab-03` rather than
replacing it with the Lab 5 starter. The starter Helm values are reused unchanged.
The model, training data, API and promotion artifacts remain in Lab 3.
All commands below run at the repository root unless stated otherwise.

## What is ready

| Deliverable | Location |
|---|---|
| Kustomize manifests + GitOps App | [deploy](../../deploy/) |
| CI → GHCR (short SHA) | [lab5-ci.yml](../../.github/workflows/lab5-ci.yml) |
| GHCR → Git tag → Argo CD | [gitops-bump.yml](../../.github/workflows/gitops-bump.yml) |
| Grafana dashboard, Prometheus SLO and Helm configuration | [monitoring](../../monitoring/) |
| k6 test | [loadtest/k6.js](../../loadtest/k6.js) |
| Evidently simulation and measured distances | [drift](../../drift/) |
| Monthly AKS vs ACA estimate | [COST.md](../../COST.md) |

**Status:** Configuration, dashboard and drift code prepared; local API tests
passed (9 tests) and Evidently ran. Kubernetes, GitOps, deployment, Grafana,
k6 and HPA must be exercised on the student's Minikube cluster. No live-cluster
results are asserted here.

## 0 — Platform and initial release

Use WSL Ubuntu with Docker Desktop running and WSL integration enabled. Check
`docker version`, `minikube version`, `kubectl version --client`, `helm version`,
and `gh auth status`. If needed, install tools following the instructor's page.

```bash
git clone https://github.com/ghadeer-dehayyat/ai381-portfolio.git
cd ai381-portfolio
git checkout main
git pull --ff-only
minikube start --driver=docker --cpus=4 --memory=6g --addons=metrics-server
kubectl get nodes
helm upgrade --install eg oci://docker.io/envoyproxy/gateway-helm --version v1.9.2 -n envoy-gateway-system --create-namespace --wait
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
helm upgrade --install monitoring prometheus-community/kube-prometheus-stack -n monitoring --create-namespace -f monitoring/values.yaml --wait --timeout 10m
kubectl create namespace argocd --dry-run=client -o yaml | kubectl apply -f -
kubectl apply -n argocd --server-side --force-conflicts -f https://raw.githubusercontent.com/argoproj/argo-cd/v3.5.4/manifests/install.yaml
kubectl -n argocd rollout status deploy/argocd-server --timeout=300s
kubectl get pods -A
```

In GitHub Actions verify the workflow named **ci** has published
`ghcr.io/ghadeer-dehayyat/ai381-portfolio:<7-char SHA>`, and **gitops-bump**
has committed that tag to main. If a merge did not trigger it, use Actions →
ci → Run workflow → main. Set the GHCR package visibility to Public in package
settings if not already public. Do not apply a placeholder `bootstrap-pending`
tag. If main is protected, configure a narrowly scoped fine-grained
`GITOPS_TOKEN` in the repository Actions secrets, with contents write access
and permission to push under the branch policy. Do not paste a token into the
repository, chat, screen recording or terminal command line. With unprotected
main the workflow can use its contents-write GitHub token.

## 1 — Manifests and healthy service

```bash
git pull --ff-only
grep 'newTag:' deploy/base/kustomization.yaml # real short SHA expected
kubectl kustomize deploy/base
kubectl apply -f deploy/platform/gatewayclass.yaml
kubectl apply -k deploy/base
kubectl -n churn rollout status deploy/churn-api --timeout=180s
kubectl -n churn get pods,svc,hpa,gateway,httproute
kubectl -n churn describe pod -l app=churn-api
```

In a separate terminal, `kubectl -n churn port-forward svc/churn-api 8080:80`.
Then `curl -fsS localhost:8080/health` and:

```bash
curl -fsS -X POST localhost:8080/predict -H 'Content-Type: application/json' -d @labs/lab-03/sample_request.json
curl -fsS localhost:8080/metrics | grep churn_prediction_probability
```

Readiness removes unready replicas from endpoints; liveness restarts unhealthy
containers; startup gives model loading time before the other probes run.
CPU requests matter to HPA utilization (60% of 100m = 60m per pod). Requests
reserve scheduler capacity, limits cap resource use. The namespace enforces
restricted Pod Security, containers run as UID 10001, root filesystem is
read-only, all capabilities are dropped, and /tmp is a writable emptyDir.

## 2 — GitOps

```bash
kubectl apply -f deploy/argocd/application.yaml
kubectl -n argocd get applications
kubectl -n argocd port-forward svc/argocd-server 8443:443
```

Open https://localhost:8443 (local self-signed certificate).
Get the initial admin password in a private terminal with
`kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath='{.data.password}' | base64 -d; echo`.
Wait for Synced / Healthy. Argo CD ignores only the HPA-managed replicas field
so it does not continuously reset scaling. Git is the source of truth for images.
For a new release, make a small change to `labs/lab-05/release.txt`, use a branch
and PR, merge only after checks pass, then observe ci → gitops-bump → Argo CD sync.

## 3 — Bad release, rollback via Git

Do this only after verifying a healthy local cluster and no pending release
workflow. Start from updated main; keep a copy of the good tag.

```bash
git checkout main
git pull --ff-only
GOOD_TAG=$(awk '/newTag:/{print $2}' deploy/base/kustomization.yaml)
git checkout -b lab5-bad-release
sed -i 's/newTag:.*/newTag: this-tag-does-not-exist/' deploy/base/kustomization.yaml
git add deploy/base/kustomization.yaml
git commit -m "Bad release on purpose"
git push -u origin lab5-bad-release
gh pr create --base main --fill
```

Once the deploy-only PR checks pass, merge it. Show
`kubectl -n churn get pods -w`, the failed new pod, two healthy old replicas,
Argo CD degraded/progressing status, and a successful health request.
A kubectl service port-forward may terminate when its selected pod is removed;
restart it if necessary. `maxUnavailable: 0` protects old ready pods during
the rollout. A deploy-only change does not run the image publishing workflow.

Revert the exact bad-release merge commit through a new PR (if a squash merge
was used, omit `-m 1`):

```bash
git checkout main
git pull --ff-only
git log --oneline -5
git checkout -b lab5-rollback
git revert -m 1 BAD_MERGE_SHA  # replace BAD_MERGE_SHA with the actual merge SHA
git push -u origin lab5-rollback
gh pr create --base main --fill
```

Merge once checks are green and show `kubectl -n churn rollout status deploy/churn-api`
and Argo CD Healthy/Synced. Do not use `kubectl rollout undo`; automated self-heal
would reapply the bad Git state. Compare the recovered tag with the good tag.

## 4 — Grafana dashboard

```bash
kubectl -n monitoring port-forward svc/monitoring-grafana 3000:80
```

Open http://localhost:3000 (admin / password from monitoring/values.yaml for this
local lab only). Dashboards → New → Import → upload `monitoring/dashboard.json`
→ select the monitoring stack Prometheus datasource. The heatmap uses
Prometheus histogram-bucket format; cumulative buckets are converted to bucket
rates. Error rate is a 0–1 fraction displayed as percent; the zero-error fallback
prevents an empty panel when there are successes but no 5xx series.

```bash
for i in $(seq 1 100); do
  curl -fsS -X POST localhost:8080/predict -H 'Content-Type: application/json' -d @labs/lab-03/sample_request.json >/dev/null
done
```

## 5 — SLO, alert and balanced load

```bash
kubectl apply -f monitoring/slo-rules.yaml
kubectl -n monitoring port-forward svc/monitoring-kube-prometheus-prometheus 9090:9090
```

Open http://localhost:9090/alerts. The course SLO defines availability as the
fraction of /predict requests without a 5xx response (4xx counts as a client
rather than service failure). p95 should be below 0.3 seconds over the last 5
minutes. Alerts require a breach for 2 minutes; no traffic gives no useful SLO
sample. The inherited API middleware records completed responses; unhandled
exceptions may require additional instrumentation for production accuracy.

**Use the Gateway proxy for the HPA load test:** a port-forward directly to
svc/churn-api forwards to just one selected pod, not all replicas.

```bash
kubectl -n churn get gateway churn-gateway
kubectl -n churn get httproute churn-api
kubectl -n envoy-gateway-system get svc -l gateway.envoyproxy.io/owning-gateway-name=churn-gateway,gateway.envoyproxy.io/owning-gateway-namespace=churn
PROXY=$(kubectl -n envoy-gateway-system get svc -l gateway.envoyproxy.io/owning-gateway-name=churn-gateway,gateway.envoyproxy.io/owning-gateway-namespace=churn -o jsonpath='{.items[0].metadata.name}')
kubectl -n envoy-gateway-system port-forward "svc/$PROXY" 8081:80
```

In separate terminals: `kubectl -n churn get hpa -w` and
`kubectl -n churn get pods -w`. Verify `curl -fsS localhost:8081/health`, then
use local k6 (`k6 run -e URL=http://localhost:8081 loadtest/k6.js`) or Docker
Desktop as in the lab (if host networking fails, use local k6):
```bash
docker run --rm -i -e URL=http://host.docker.internal:8081 grafana/k6 run - < loadtest/k6.js
```
Record actual k6 thresholds, CPU utilization and HPA replicas. Scaling is not
guaranteed on every laptop; if the CPU remains below 60%, increase test pressure
gradually, watch CPU/latency and avoid changing the SLO to hide failures.

## 6 — Drift and cost

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r drift/requirements.txt
python drift/drift_report.py
```

Open the generated HTML locally (or download the CI artifact). See drift README
for measured results and COST.md for the transparent monthly estimate; verify
calculator assumptions before recording.

## Video checklist (5–8 minutes)

- 0:00–0:30 — e-learning profile (name and ID visible for 5 seconds), face,
  spoken name/ID/lab/date and `echo "AI381 STUDENT_ID $(date)"` (replace ID).
- 0:30–1:30 — namespace, probes, restrictions, resource requests/limits, healthy pods.
- 1:30–3:15 — CI image SHA, GitOps commit, Argo CD; broken tag and Git revert.
- 3:15–4:45 — four dashboard panels under load, HPA actual replicas and k6 output.
- 4:45–5:30 — two alerts and SLO; explain what a breach means.
- 5:30–6:30 — drift report, cost table, reflection in your own words.
- Save your own MP4 with the instructor's ID/name convention and submit it
  yourself in Teams along with repo.txt. Never show passwords or tokens.

## Reflection prompts
Why use Git instead of imperative rollout undo? Why does availability depend on
probes and rollout settings? Why use HPA rather than fixed extra replicas? What
cost/latency trade-off follows from scaling to zero? What evidence would justify
retraining when inputs drift? Answer from the results you observe.
