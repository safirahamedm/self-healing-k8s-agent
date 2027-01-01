# Self-Healing Kubernetes Agent

A local project where an AI agent investigates Kubernetes failures and applies a fix **after human approval**.

## How it works

```mermaid
flowchart LR
  A[git push] --> B[GitHub Actions] --> C[GHCR image]
  B --> D[deployment.yaml] --> E[Argo CD] --> F[Kubernetes]
  F --> G[Prometheus] --> H[Alertmanager] --> I[Agent] --> J{Approve?}
  J -->|yes| K[Restart Pod or change Git]
```

## Tech stack
Python, FastAPI, Docker, Terraform, kind, Kubernetes, GitHub Actions, Argo CD, Helm, Prometheus, Alertmanager, Gemini API

## Failures handled

| Failure | Fix |
| --- | --- |
| App crash | Kubernetes restarts it; the agent can replace the Pod |
| Out of memory | Raises the limit once, from 256Mi to 512Mi, through Git |
| Bad image tag | Reverts the bad commit |

## Safety
- The agent runs only actions from a fixed list.
- Every change needs human approval.
- Lasting changes go through Git.
- Each run is written to a local log.

## Run it
1. `cd terraform`, then `terraform init` and `terraform apply`.
2. Install Argo CD, then `kubectl apply -f argocd/app.yaml`.
3. Install Prometheus with Helm using `monitoring/values.yaml`.
4. Port-forward Alertmanager to port 9093.
5. Set `GEMINI_API_KEY` and run `python agent/watch.py` from the project folder.

## Limitations
- Runs on a single-node local cluster.
- Handles one demo app.
- The AI can be wrong, so a person must review each fix.
- More memory does not fix a memory leak.
- Grafana dashboards are not included yet.