# Lab 5 — Monthly cloud cost estimate

**Scenario:** East US, USD, pay-as-you-go, 730 hours/month, Linux, December 2026.
The AKS free management tier is assumed (non-production, no uptime SLA). Two
Standard_D4as_v5 nodes (4 vCPU, 16 GiB each) meet the documented minimum for a
system node pool; B-series nodes are not supported as system nodes.

| Resource | Assumption / arithmetic | USD/month |
|---|---|---:|
| AKS management | Free tier | 0.00 |
| Compute | 2 × 730 h × $0.172/h | 251.12 |
| Managed OS disks | 2 × E10 128 GiB × $9.60 | 19.20 |
| Standard Load Balancer | 730 h × assumed $0.025/h, up to 5 rules | 18.25 |
| Standard public IP | 730 h × assumed $0.005/h | 3.65 |
| Monitoring/log ingestion | 10 GB × $2.30/GB (conservative, no free grant assumed) | 23.00 |
| **AKS estimate** | **Sum** | **315.22** |

These are planning assumptions, not an Azure quote; actual region/offer rates,
disk transactions, network transfer, load balancer processed bytes, extra metrics
storage/queries, taxes and other add-ons can increase cost. Grafana and Prometheus
are assumed to run on the two nodes; persistent metrics storage is not included.

## Azure Container Apps (Consumption, scale to zero)

Assume one 0.25 vCPU / 0.5 GiB replica active for a total of 20 hours/month,
100,000 requests, zero minimum replicas and at most 1 GB billable logs.

| Resource | Usage | Estimated USD/month |
|---|---|---:|
| vCPU | 72,000 s × 0.25 = 18,000 vCPU-s | 0.00 (within 180,000 monthly grant) |
| Memory | 72,000 s × 0.5 = 36,000 GiB-s | 0.00 (within 360,000 monthly grant) |
| Requests | 100,000 | 0.00 (within 2 million monthly grant) |
| Log monitoring | 1 GB × $2.30/GB (no grant assumed) | 2.30 |
| **Container Apps estimate** | **Sum** | **2.30** |

The estimate assumes the subscription's monthly grants have not already been used
by other applications. If usage exceeds the grants, active seconds and requests
are charged. Registry charges, egress, and additional metric retention are excluded.

AKS wins when continuous traffic, direct control of the cluster, GitOps and
custom networking/monitoring are required. Container Apps wins for intermittent
traffic where most of the month can be spent at zero replicas and there is less
operational work. Scale-to-zero is not equivalent to a two-replica always-on
service: the first request may have a cold start and can violate the 300 ms SLO.

## Reproduce / check pricing
- [Azure pricing calculator](https://azure.microsoft.com/en-us/pricing/calculator/): enter the above region, node SKU/count, hours, load balancer and log quantities, then compare with Container Apps Consumption. The interactive estimate still needs to be confirmed in the calculator; this file uses a transparent manual estimate based on published rates and explicitly marked assumptions.
- [AKS pricing](https://azure.microsoft.com/en-us/pricing/details/kubernetes-service/)
- [System pool sizing](https://learn.microsoft.com/en-us/azure/aks/use-system-pools)
- [D4as v5 published rate](https://www.economize.cloud/resources/azure/pricing/virtual-machine/d4asv5/)
- [Disk rates](https://www.zoorik.com/ebs-and-azure-disk-pricing)
- [Load Balancer pricing](https://azure.microsoft.com/en-us/pricing/details/load-balancer/)
- [Azure Monitor cost model](https://learn.microsoft.com/en-us/azure/azure-monitor/platform/usage-estimated-costs)
- [Log ingestion rate](https://beamreach.ai/docs/azure-bill-log-analytics-ingestion.html)
- [Container Apps consumption grants](https://azure.microsoft.com/en-us/pricing/details/container-apps/)
