# RAG_Bot — Retrieval-augmented assistant over federal regulatory text

> Built on Microsoft's [Azure-Samples/azure-search-openai-demo](https://github.com/Azure-Samples/azure-search-openai-demo)
> template (MIT, © Azure Samples). The chat/ask application, Azure infrastructure, and
> evaluation harness come from that template. This repository's own work is the regulatory
> corpus and the pipeline that builds it — see [What this adds](#what-this-adds).

A RAG assistant that answers questions against the **electronic Code of Federal Regulations
(eCFR)**, so answers about consumer-finance compliance come back with citations into the
regulation text rather than from model memory.

## What this adds

The upstream template ships with a fictional sample corpus. The work here replaces that with
real federal regulation, and automates keeping it current:

- **An eCFR ingestion pipeline** (`app/backend/eCFR/ecfr_batch_pdf.py`) that pulls the latest
  point-in-time version of each regulation part from the official eCFR API
  (`ecfr.gov/api/versioner/v1`), renders it to PDF, and writes a metadata sidecar. It is
  configured for CFR **titles 12, 16, and 17**, driven by CSV part lists, with retry-backed
  HTTP sessions and multiprocessing for batch runs.
- **A built corpus of 394 regulation PDFs** (`ecfr_/`) covering the CFPB regulations in
  12 CFR Chapter X — Regulation B (Equal Credit Opportunity), C (Home Mortgage Disclosure),
  E (Electronic Fund Transfers), F (Debt Collection), M (Consumer Leasing), P (Privacy of
  Consumer Financial Information), V (Fair Credit Reporting), X (RESPA), Z (Truth in
  Lending), DD (Truth in Savings), and others. Each PDF is paired with a `.json` metadata
  file and stamped with its effective date.
- **Metadata generation** (`generate_metadata.py`, `enhanced_metadata_generator.py`) to
  attach structured attributes to documents ahead of indexing.
- **Pipeline orchestration** (`run_data_ingestion_pipeline.py`) that chains PDF generation
  and metadata generation into one run, with a cron wrapper (`run_pipeline_cron.sh`,
  `my_crontab`) for scheduled corpus refresh — regulations change, so the corpus is
  rebuilt rather than loaded once.
- **A model and embedding comparison sweep** (`evals/results/`) with recorded runs across
  eleven configurations, including `gpt-3.5-turbo`/ada-002, `gpt-4o-mini` with ada-002 and
  text-embedding-3-large, `o3-mini`, and several `gpt-5` variants.
- **Load testing** (`locustfile.py`).
- **An Azure DevOps pipeline** (`.azdo/pipelines/azure-dev.yml`) alongside the template's
  GitHub Actions.

## Architecture

```
eCFR API ──► ecfr_batch_pdf.py ──► PDF + JSON metadata ──► ingestion ──► Azure AI Search
(versioner)      (scheduled)              (ecfr_/)                          (index)
                                                                              │
  Browser ──► React + Fluent UI ──► Quart backend ──► retrieve ──► Azure OpenAI ──► answer
                                                       (hybrid +      (chat)      + citations
                                                    semantic ranker)
```

The backend implements two approaches from the template: **Ask** (single-shot retrieve then
read) and **Chat** (query rewriting from history, then retrieve then read). Retrieval runs
in hybrid mode — vector plus keyword — with Azure AI Search's semantic ranker on top.

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | React 18, TypeScript, Vite, Fluent UI, i18next, MSAL (`@azure/msal-react`) |
| Backend | Python, Quart + quart-cors, `openai` SDK, tiktoken, OpenTelemetry |
| Retrieval | Azure AI Search (`azure-search-documents`), hybrid + semantic ranking |
| Models | Azure OpenAI — chat and embedding deployments, configurable |
| Corpus | eCFR API → PDF + JSON metadata; `requests` with urllib3 `Retry`, WeasyPrint for rendering |
| Infrastructure | Azure Developer CLI (`azd`), Bicep (`infra/`), Azure Container Apps or App Service |
| CI/CD | Azure DevOps pipeline (`.azdo/`), GitHub Actions (`.github/`) |
| Quality | pytest, pre-commit, Locust load tests |

## Deploying

This follows the upstream template's `azd` workflow. Prerequisites: an Azure subscription
with access to Azure OpenAI, the Azure Developer CLI, Python, Node (CI uses Node 20), and
Git. See the upstream template's README for exact supported versions.

```bash
azd auth login
azd env new
azd up          # provisions infra from infra/ and deploys the app
```

`azd up` provisions Azure OpenAI, Azure AI Search, storage, and the app host, then deploys.
Deployment options — App Service vs Container Apps, private networking, low-cost and free-tier
variants — are documented in [`docs/`](docs/), which is inherited from the template:
[`deploy_lowcost.md`](docs/deploy_lowcost.md), [`azure_container_apps.md`](docs/azure_container_apps.md),
[`deploy_private.md`](docs/deploy_private.md), [`login_and_acl.md`](docs/login_and_acl.md).

Run locally against provisioned Azure resources — see [`docs/localdev.md`](docs/localdev.md):

```bash
cd app/backend && python -m quart --app main:app run --reload
```

### Rebuilding the corpus

```bash
python run_data_ingestion_pipeline.py            # eCFR PDFs, then metadata
```

## Evaluation

The evaluation harness is the template's (`evals/`, documented in
[`docs/evaluation.md`](docs/evaluation.md)). It runs a ground-truth question set against a
running endpoint and scores `gpt_groundedness`, `gpt_relevance`, `citations_matched`,
`any_citation`, answer length, and latency, writing a `summary.json` per run.

`evals/results/` holds recorded runs for eleven model and embedding configurations, which is
what the sweep above refers to — useful for comparing retrieval and generation quality per
configuration and per dollar.

**Important caveat:** `evals/ground_truth.jsonl` is still the upstream template's 50-question
sample set about a fictional health plan (Contoso/Northwind). It has **not** been rewritten
for the eCFR corpus, so the recorded scores measure the pipeline against sample data, not
against regulatory question answering. A regulation-specific ground-truth set is the
outstanding work before any of those numbers describe this corpus.

## Repository layout

```
├── app/
│   ├── backend/            Quart backend, retrieval approaches, prompts
│   │   └── eCFR/           eCFR API client and batch PDF generation
│   └── frontend/           React + Fluent UI client
├── ecfr_/                  Built corpus — 394 regulation PDFs + JSON metadata
├── evals/                  Evaluation harness, ground truth, recorded results
├── infra/                  Bicep templates for Azure provisioning
├── docs/                   Deployment, customization, ingestion, evaluation guides
├── .azdo/pipelines/        Azure DevOps pipeline
├── run_data_ingestion_pipeline.py   Orchestrates corpus build
├── generate_metadata.py, enhanced_metadata_generator.py
└── locustfile.py           Load test
```

## Known limitations

- `run_data_ingestion_pipeline.py` invokes `eCFR/ecfr_batch_pdf.py` relative to the repo
  root, but the script lives at `app/backend/eCFR/`. The path needs fixing before the
  orchestrator runs end to end; the underlying scripts work when called directly.
- `run_pipeline_cron.sh` contains hardcoded absolute paths from the machine it was written
  on and references a `run_pipeline.py` that is not in this repository.
- The frontend build hook in `azure.yaml` is commented out, so the frontend must be built
  before packaging.
- Several `data*` and `ecfr_*` directory variants are checked in from iterations of the
  corpus build and have not been pruned.
- The evaluation ground truth is the template's sample data, as described above.

## License

MIT, inherited from the upstream template. See [LICENSE](LICENSE).
