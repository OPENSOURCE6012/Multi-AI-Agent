# ✈️ Flight Impact AI Agent

> A multi-agent AI system for real-time flight emissions analysis — built with Google ADK, MCP Toolbox, BigQuery, and Gemini 2.5 Flash on Cloud Run.

[![Google Cloud](https://img.shields.io/badge/Google_Cloud-Cloud_Run-4285F4?logo=googlecloud&logoColor=white)](https://cloud.google.com/run)
[![ADK](https://img.shields.io/badge/Google-ADK-34A853?logo=google&logoColor=white)](https://google.github.io/adk-docs/)
[![Gemini](https://img.shields.io/badge/Gemini-2.5_Flash-8E44AD?logo=google&logoColor=white)](https://deepmind.google/technologies/gemini/)
[![BigQuery](https://img.shields.io/badge/BigQuery-Public_Data-1565C0?logo=googlebigquery&logoColor=white)](https://cloud.google.com/bigquery)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## 🌍 What Is This?

Aviation contributes ~2.5% of global CO₂ emissions, yet travelers have no easy way to compare the environmental impact of their flight choices across airlines, routes, or cabin classes.

The **Flight Impact AI Agent** bridges this gap. Ask it anything in plain English:

- *"Search flights from JFK to LHR"*
- *"Which airline has the lowest emissions globally?"*
- *"Is business class really that much worse than economy?"*
- *"Compare carriers from DEL to DXB by CO₂"*

It queries millions of real flight records from Google's **Travel Impact Model** dataset and returns data-driven, actionable eco-travel recommendations — instantly.

**Live Demo:** [https://flights-agent-807379743631.us-central1.run.app](https://flights-agent-807379743631.us-central1.run.app)

---

## 🏗️ Architecture

```
User (Natural Language Query)
        ↓
ADK Web UI  ─────────────────────────────────────────────────
        ↓                Cloud Run: flights-agent
flight_impact_assistant  (Primary Coordinator — Gemini 2.5 Flash)
        ↓
  ┌─────────────────┬────────────────────────┬──────────────────┐
  ↓                 ↓                         ↓
flight_search_  emissions_analyst_      green_travel_
agent           agent                   agent
  ↓                 ↓                         ↓
search_flights  get_carrier_emissions   greenest_carriers
                compare_carriers_       compare_carriers_
                on_route                on_route
                top_polluting_routes
                cabin_class_comparison
        ↓
MCP Toolbox  ────────────────────────────────────────────────
        ↓                Cloud Run: flights-toolbox
BigQuery ────────────────────────────────────────────────────
bigquery-public-data.travel_impact_model.flights_impact_data
```

---

## 🤖 Multi-Agent System

| Agent | Role | Tools |
|---|---|---|
| `flight_impact_assistant` | Primary coordinator — routes queries to specialist sub-agents | — |
| `flight_search_agent` | Searches flights by origin & destination | `search_flights` |
| `emissions_analyst_agent` | Analyzes CO₂ by carrier, route, cabin class | `get_carrier_emissions`, `compare_carriers_on_route`, `top_polluting_routes`, `cabin_class_comparison` |
| `green_travel_agent` | Recommends eco-friendly airlines & travel choices | `greenest_carriers`, `compare_carriers_on_route` |

---

## 🛠️ Tools (MCP Toolbox)

All tools execute parameterized BigQuery SQL against the Travel Impact Model dataset.

| Tool | Description | Parameters |
|---|---|---|
| `search_flights` | Search flights by route | `origin`, `destination` (IATA codes) |
| `compare_carriers_on_route` | Compare all carriers on same route by CO₂ | `origin`, `destination` |
| `get_carrier_emissions` | Get avg emissions per cabin class for an airline | `carrier` |
| `top_polluting_routes` | Top 20 most polluting routes globally | none |
| `greenest_carriers` | Top 20 airlines by lowest CO₂ emissions | none |
| `cabin_class_comparison` | Compare economy vs business vs first class emissions | `origin`, `destination`, `carrier` |

---

## 📊 Dataset

**Source:** `bigquery-public-data.travel_impact_model.flights_impact_data`

| Column | Type | Description |
|---|---|---|
| `carrier` | STRING | Airline IATA code (e.g. AA, BA, EK) |
| `flight_number` | STRING | Flight number |
| `departure_date` | DATE | Date of flight |
| `origin` | STRING | Origin airport IATA code |
| `destination` | STRING | Destination airport IATA code |
| `economy_emissions_grams_per_pax` | INTEGER | Economy class CO₂ in grams |
| `premium_economy_emissions_grams_per_pax` | INTEGER | Premium economy CO₂ in grams |
| `business_emissions_grams_per_pax` | INTEGER | Business class CO₂ in grams |
| `first_emissions_grams_per_pax` | INTEGER | First class CO₂ in grams |

---

## 🚀 Tech Stack

| Technology | Purpose |
|---|---|
| [Google ADK](https://google.github.io/adk-docs/) | Multi-agent orchestration framework |
| [Gemini 2.5 Flash](https://deepmind.google/technologies/gemini/) | LLM via Vertex AI (no API key needed) |
| [MCP Toolbox](https://github.com/googleapis/genai-toolbox) | SQL tool execution layer |
| [BigQuery](https://cloud.google.com/bigquery) | Serverless data warehouse |
| [Cloud Run](https://cloud.google.com/run) | Serverless container hosting |
| [Vertex AI](https://cloud.google.com/vertex-ai) | Service account auth — zero API key |
| Python 3.11 | Agent runtime |
| Docker | Containerization |

---

## 📁 Project Structure

```
.
├── my-agents/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── .gcloudignore
│   └── multi_agent_app/
│       ├── __init__.py
│       └── agent.py          # Primary + 3 sub-agents
│
└── mcp-toolbox/
    ├── Dockerfile
    ├── toolbox               # MCP Toolbox binary
    └── tools.yaml            # 6 BigQuery-SQL tool definitions
```

---

## ⚙️ Setup & Deployment

### Prerequisites

- Google Cloud project with billing enabled
- `gcloud` CLI installed and authenticated
- Cloud Run API, BigQuery API, Vertex AI API enabled

### 1. Clone the repository

```bash
git clone https://github.com/your-username/flight-impact-ai-agent.git
cd flight-impact-ai-agent
```

### 2. Deploy MCP Toolbox

```bash
cd mcp-toolbox

# Download the toolbox binary
curl -L https://storage.googleapis.com/genai-toolbox/v0.6.0/linux/amd64/toolbox -o toolbox
chmod +x toolbox

# Deploy to Cloud Run
gcloud run deploy flights-toolbox \
  --source . \
  --region us-central1 \
  --project YOUR_PROJECT_ID \
  --allow-unauthenticated
```

### 3. Get the Toolbox URL

```bash
TOOLBOX_URL=$(gcloud run services describe flights-toolbox \
  --region=us-central1 \
  --project=YOUR_PROJECT_ID \
  --format='value(status.url)')
echo "Toolbox URL: $TOOLBOX_URL"
```

### 4. Verify Toolbox is working

```bash
curl ${TOOLBOX_URL}/api/toolset/flights_tools
```

You should see all 6 tools listed in the response.

### 5. Deploy the Agent

```bash
cd ../my-agents

gcloud run deploy flights-agent \
  --source . \
  --region us-central1 \
  --project YOUR_PROJECT_ID \
  --allow-unauthenticated \
  --set-env-vars TOOLBOX_URL=${TOOLBOX_URL},\
GOOGLE_CLOUD_PROJECT=YOUR_PROJECT_ID,\
GOOGLE_CLOUD_LOCATION=us-central1,\
GOOGLE_GENAI_USE_VERTEXAI=true
```

### 6. Open the ADK Web UI

Visit the deployed agent URL and start querying:

```
https://flights-agent-XXXXXXXXX-uc.a.run.app/dev-ui
```

---

## 💬 Sample Queries

```
Search flights from JFK to LHR
Which airline has the lowest CO₂ emissions globally?
Compare carriers from DEL to DXB by emissions
Show me the top 20 most polluting routes
Is flying business class that much worse than economy on BA?
Find me the greenest way to fly from BOM to SIN
Get emissions data for carrier EK
```

---

## 🐛 Troubleshooting

| Error | Cause | Fix |
|---|---|---|
| `TOOLBOX_URL is required but not set` | Env var missing or wrong key name | Use `os.environ.get("TOOLBOX_URL")` not the URL as key |
| `toolset does not exist` | `tools.yaml` not in build context | Verify `ls mcp-toolbox/` shows `Dockerfile`, `toolbox`, `tools.yaml` |
| `MCP version mismatch` | Binary and Python client version mismatch | Match `toolbox` binary version with `toolbox-core` pip version |
| `function "origin" not defined` | Old parameter syntax | Use `{{.origin}}` not `{{origin}}` in `tools.yaml` |
| `Build failed — 165MB upload` | `.venv` folder included in build | Add `.gcloudignore` to exclude `.venv` |
| `No invocations found` | Agent crashing on startup | Check Cloud Run logs — usually a tool loading failure |

---

## 🔑 Key Lessons Learned

- **Always deploy Toolbox before the Agent** — the agent loads tools at startup
- **`{{.param}}` not `{{param}}`** — newer MCP Toolbox versions require the dot prefix
- **Vertex AI auth > API keys** — use service account auth for Cloud Run deployments
- **Add `.gcloudignore`** — exclude `.venv` to keep build uploads under 10MB
- **Verify with `curl` first** — test `toolset/flights_tools` before redeploying the agent
- **Version pinning matters** — toolbox binary and `toolbox-core` pip package must match

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgements

- [Google Cloud Travel Impact Model](https://github.com/google/travel-impact-model) for the public flight emissions dataset
- [Google Agent Development Kit (ADK)](https://google.github.io/adk-docs/) for the multi-agent framework
- [Gen AI Academy APAC Edition](https://rsvp.withgoogle.com/events/gen-ai-academy) — built as part of the hackathon

---

<div align="center">
  <strong>Built with ❤️ on Google Cloud Platform</strong><br/>
  <sub>Flight Impact AI Agent · Gen AI Academy APAC Edition · 2026</sub>
</div>
