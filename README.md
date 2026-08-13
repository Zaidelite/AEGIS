# AEGIS — Agentic Engineering Services and Intelligence Strategy

AEGIS is a parliamentary multi-agent decision framework built on **CrewAI Flows** that simulates a formal engineering review board. Specialized AI agents debate complex technical proposals, cross-examine each other through dissent-driven pairing, evaluate multi-domain trade-offs, and deliver a unified final ruling with live word-by-word streaming.

---

## Overview

Most AI assistants collapse complex engineering trade-offs (e.g. *Air Cooling vs. Liquid Cooling*, *Steel vs. Aluminum*, *Monolith vs. Microservices*) into a single text summary. Real-world engineering decisions go through review boards where cost, structural, manufacturing, maintenance, sustainability, and risk perspectives are debated on the floor before sign-off.

AEGIS simulates this process: adversarial by design, evidence-gated, and fully auditable.

```
                        Proposal
                           │
                           ▼
                     Speaker Agent
               (@start() frame_proposal)
                           │
                           ▼
        ┌──────────────────────────────────────┐
        │       Engineering Review Board       │
        │  Cost · Structural · Manufacturing · │
        │  Maintenance · Sustainability · Risk │
        │         + Devil's Advocate           │
        └──────────────────────────────────────┘
                           │
    Opening Speeches ➔ Floor Challenges ➔ Risk Synthesis
                           │
                           ▼
                 Presiding Speaker Ruling
```

---

## Key Features

- **Live Real-Time Token Streaming**: Real-time word-by-word streaming in the Streamlit UI powered by `st.write_stream` and LiteLLM.
- **100% Local Execution**: Runs locally using Ollama (`qwen2.5:7b`), eliminating API keys, cost, and rate limits.
- **Structured Domain Speeches**: Every member presents a 1-paragraph speech covering domain reasoning, empirical facts, trade-offs, and technical recommendations.
- **Dissent-Driven Floor Challenges**: Devil's Advocate auditor stress-tests assumptions and hidden risks.
- **Definitive Presiding Speaker Verdict**: The presiding Speaker evaluates all member speeches and delivers an authoritative, actionable final answer.
- **Interactive Streamlit Dashboard**: Includes conversational chatbot, debate transcript view, Plotly radar charts, and downloadable Hansard meeting minutes.

---

## Engineering Review Board

| Agent | Focus |
|---|---|
| **Presiding Speaker** | Chairs the review board, frames proposals, evaluates debate floor, delivers final ruling |
| **Cost Engineer** | CapEx, OpEx, ROI, unit economics, 10-year total lifecycle cost |
| **Structural Engineer** | Material strength, stress analysis, fatigue, physical safety factors |
| **Manufacturing Engineer** | Fabrication complexity, tooling lead times, production scaling |
| **Maintenance Engineer** | Serviceability, component MTTR (Mean Time to Repair), long-term support |
| **Sustainability Engineer** | Power Usage Effectiveness (PUE), carbon footprint, eco-compliance |
| **Risk Officer** | Failure modes, single points of failure, operational hazard mitigation |
| **Devil's Advocate** | Adversarial auditor challenging unverified claims and trade-off risks |

---

## Quick Start

### 1. Prerequisites & Installation

Ensure Python 3.10+ and Ollama are installed on your system.

```bash
# Clone the repository
git clone https://github.com/your-username/AEGIS.git
cd AEGIS

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Local Model (Ollama)

AEGIS is pre-configured to run locally with `qwen2.5:7b`:

```bash
# Pull local model via Ollama
ollama pull qwen2.5:7b
```

*(Optional: Set API keys in `.env` if using Gemini/OpenAI/Anthropic)*

### 3. Launch Web Application

```bash
streamlit run aegis/ui/app.py
```

### 4. Run CLI Interface

```bash
python aegis/main.py --proposal "Should a next-generation AI data center use air cooling or liquid cooling?" --category ai_infra
```

---

## Testing & Verification

Run the automated test suite:

```bash
pytest aegis/tests
```

---

## Project Structure

```
aegis/
  agents/
    speaker.py          # Presiding Speaker definition
    bench.py            # Domain specialist bench definitions
  workflow/
    flow.py             # Event-driven AEGISFlow (CrewAI Flow)
    state.py            # Pydantic state schema
    cross_exam.py       # Dissent distance pairing matrix
  voting/
    weights.py          # Category-aware weight tables
    tally.py            # Tally and confidence scoring logic
  output/
    minutes.py          # Official Hansard meeting minutes generator
    charts.py           # Plotly trade-off radar & risk heatmap generators
  ui/
    app.py              # Streamlit application entry point
    components/         # Reusable Streamlit UI components
  config/
    llm.py              # Single point LLM instantiation
    categories.py       # Proposal categories and validation
  main.py               # CLI entry point
```

---

## License

MIT License.
