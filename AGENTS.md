# AGENTS.md — AEGIS Build Spec

This is the implementation spec for AEGIS (Agentic Engineering Services and
Intelligence Strategy). `README.md` is the pitch; this file is what an implementer
(human or agent) follows to build it. Non-negotiable: **no god files** — each concern
below gets its own module.

---

## 1. Goals

- Simulate a formal engineering review board: opening statements → cross-examination →
  rebuttal → risk summary → structured vote → final resolution.
- Dynamic orchestration via **CrewAI Flows** (`Flow[AEGISState]`, `@start()`, `@listen()`), enabling
  deterministic Python state management combined with autonomous agent deliberation.
- Dynamic **dissent-driven cross-examination**: pair opposing positions via explicit stance distance metrics
  to maximize adversarial scrutiny.
- Special-case Devil's Advocate in cross-examination to challenge the leading majority stance.
- Every argument is evidence-gated (claim → evidence → conclusion) with optional tool-grounded verification.
- Voting is typed, machine-tallied, and accounts for decision contestation/variance.
- Bench weighting is category-aware, not a single static config.
- Devil's Advocate participates in debate but is excluded from the vote.
- Output includes a reproducible confidence score, visual trade-off radar charts, risk heatmaps,
  written record (minutes + risk register), and interactive Streamlit UI with collapsible "debate thinking" transcript blocks.

## 2. Non-goals (v1)

- Persistent cross-session council memory — deferred to v2 (see §8).
- Fully dynamic (hierarchical/manager-orchestrated) turn-taking — v1 uses a CrewAI Flow
  with fixed step structure and dissent-driven pairing logic.
- All-to-all cross-examination — cost-prohibitive; v1 uses targeted $O(n)$ pairing.
- Custom React/Next.js production web app — v1 uses Streamlit for fast prototyping; React app deferred to v2 (see §10).

## 3. Module layout

```
aegis/
  agents/
    __init__.py
    speaker.py            # Agent def only
    bench.py               # Cost, Structural, Manufacturing, Maintenance,
                            # Sustainability, Risk, Devil's Advocate — Agent defs
  workflow/
    __init__.py
    flow.py                # AEGISFlow class (Flow[AEGISState], @start, @listen)
    state.py               # AEGISState (Pydantic model for thread-safe state proxy)
    rounds.py               # Task builders for each round, context-wired
    cross_exam.py            # Dissent-driven pairing & distance matrix (pure functions)
    crew.py                  # Crew assembly
  voting/
    __init__.py
    schema.py                # Pydantic vote model
    weights.py                # category -> per-role weight table
    tally.py                  # weighted tally + decision variance penalty + confidence score (pure functions)
  output/
    __init__.py
    minutes.py                # meeting minutes generator
    risk_register.py           # risk register extraction from Risk Officer + debate
    charts.py                 # Plotly trade-off radar chart & risk heatmap generator
  ui/
    __init__.py
    app.py                    # Streamlit entry point
    components/
      transcript.py           # Collapsible Markdown "thinking / debate" process component
      radar_chart.py          # Plotly spider chart component
      risk_matrix.py          # Risk heatmap grid component
      vote_cards.py           # Typed vote & rationale cards
  tools/
    __init__.py
    grounding.py              # Evidence checking & web/doc retrieval tools
  config/
    llm.py                     # single get_llm(), model swap via env var
    categories.py                # known proposal categories + validation
  main.py                       # CLI entry: proposal text + category -> resolution
  tests/
    test_tally.py
    test_cross_exam.py
    test_weights.py
```

Rule of thumb: if a file would need to import from three unrelated concerns
(agent personas + voting math + I/O), split it. `voting/tally.py` in particular must
stay pure functions with no CrewAI/LLM imports — it should be unit-testable without
ever calling a model.

## 4. Agent roster

Each entry below is `role / goal / backstory` — same shape as `parliament_council`.
Devil's Advocate is flagged `votes=False` and enforced in `voting/tally.py`, not just
by convention.

| id | role | votes | one-line goal |
|---|---|---|---|
| `speaker` | Speaker | No | Frame proposal, assign bench weights for this category, chair, write resolution |
| `cost` | Cost Engineer | Yes | CapEx/OpEx/ROI/lifecycle cost analysis |
| `structural` | Structural Engineer | Yes | Strength, fatigue, safety factor, robustness |
| `manufacturing` | Manufacturing Engineer | Yes | Fabrication complexity, scalability, production constraints |
| `maintenance` | Maintenance Engineer | Yes | Serviceability, repair cost, long-term support |
| `sustainability` | Sustainability Engineer | Yes | Environmental impact, resource use, footprint |
| `risk` | Risk Officer | Yes | Failure modes, technical/financial/operational risk |
| `devils_advocate` | Devil's Advocate | **No** | Challenge assumptions, expose weak consensus, prevent groupthink |

Every non-Speaker, non-Devil's-Advocate agent's task prompt must instruct: *"State
each argument as Claim → Evidence → Conclusion. If you don't have supporting
evidence for a claim, say so explicitly rather than asserting it as fact."* This is
what `tally.py`'s evidence-coverage term (§7) depends on — it's not optional prompt
flavor.

## 5. Round Structure & Flow Orchestration

AEGIS uses a **CrewAI Flow** subclassing `Flow[AEGISState]` using official decorators `@start()` and `@listen()` to manage round-by-round execution:

1. **Framing (`@start() def frame_proposal`)** — Speaker states the proposal, assigns bench weights for this
   proposal's category (via `voting/weights.py` lookup, Speaker can override with
   justification), opens the floor.
2. **Opening statements (`@listen(frame_proposal) def run_opening_statements`)** — each of the 6 voting engineers + Devil's Advocate gives
   an independent position and preliminary stance (`APPROVE`, `REJECT`, `CONDITIONAL`), evidence-gated.
3. **Cross-examination (`@listen(run_opening_statements) def run_cross_examination`)** — **Dissent-Driven Pairing** via `cross_exam.py`: stance divergence distance $d(a,b)$ is computed from Round 2 preliminary decisions to pair opposing agents.
4. **Rebuttal (`@listen(run_cross_examination) def run_rebuttal`)** — each agent responds only to the question(s) directed at them from round 3.
5. **Risk summary (`@listen(run_rebuttal) def summarize_risk`)** — Risk Officer synthesizes technical/financial/operational/manufacturing risk across everything raised so far.
6. **Vote (`@listen(summarize_risk) def execute_vote`)** — each of the 6 voting engineers emits a structured `Vote` object (§6). Devil's Advocate does not vote.
7. **Resolution (`@listen(execute_vote) def finalize_resolution`)** — Speaker calls `tally.py` on the structured votes, generates visual trade-off radar charts via `output/charts.py`, and writes the final recommendation using the computed tally, decision variance, and confidence score.

### 5.1 `AEGISState` & State Proxy Thread-Safety

CrewAI Flows manage state using a thread-safe Pydantic model (`aegis/workflow/state.py`):

```python
# aegis/workflow/state.py
from pydantic import BaseModel
from typing import Dict, List, Literal, Optional
from aegis.voting.schema import Vote

class AEGISState(BaseModel):
    proposal: str = ""
    category: str = "mechanical"
    weights: Dict[str, float] = {}
    opening_statements: Dict[str, str] = {}
    preliminary_stances: Dict[str, Literal["APPROVE", "REJECT", "CONDITIONAL"]] = {}
    cross_exam_pairs: List[tuple[str, str]] = []  # (challenger_id, target_id)
    rebuttals: Dict[str, str] = {}
    risk_summary: str = ""
    votes: List[Vote] = []
    tally: Dict[str, float] = {}
    confidence_score: float = 0.0
```

### 5.2 Stance Divergence Metric & Cross-Exam Pairing Algorithm

In `aegis/workflow/cross_exam.py`, pairings are computed deterministically from Round 2 preliminary stances:

1. **Distance Function $d(a, b)$**:
   - $d(\text{APPROVE}, \text{REJECT}) = 1.0$ (maximum opposition)
   - $d(\text{APPROVE/REJECT}, \text{CONDITIONAL}) = 0.5$
   - $d(X, X) = 0.0$ (identical stance)
2. **Voting Engineers Pairing**: 
   - Evaluates all **15 possible 3-pair disjoint partitions** for the $n=6$ voting engineers in $O(1)$ using `itertools.combinations`.
   - Selects the partition $P = \{(a_1, b_1), (a_2, b_2), (a_3, b_3)\}$ that maximizes $\sum_{(a,b) \in P} d(a, b)$.
   - Falls back to fixed round-robin $i \to (i+1) \pmod 6$ if all preliminary stances are identical ($d=0.0$).
3. **Devil's Advocate Special Case**: Devil's Advocate is non-directional and excluded from the 6-engineer pairwise stance matrix. It is explicitly assigned to cross-examine the **leading majority position holder** (the highest-weighted voting engineer supporting the leading preliminary stance).

## 6. Vote schema

```python
# voting/schema.py
from pydantic import BaseModel
from typing import Literal

class Vote(BaseModel):
    agent_id: str
    decision: Literal["APPROVE", "REJECT", "CONDITIONAL"]
    confidence: float          # 0.0-1.0, agent's own certainty
    rationale: str              # 1-3 sentences, must reference evidence raised in debate
    conditions: list[str] = []  # required if decision == CONDITIONAL
```

Bind this as `output_pydantic=Vote` on each voting agent's Task so CrewAI enforces
structure at parse time instead of regexing free text.

## 7. Weighting, Tallying & Confidence Score

```python
# voting/weights.py
CATEGORY_WEIGHTS = {
    "mechanical": {
        "structural": 0.25, "risk": 0.20, "manufacturing": 0.20,
        "cost": 0.15, "maintenance": 0.10, "sustainability": 0.10,
    },
    "software": {
        "risk": 0.25, "cost": 0.20, "maintenance": 0.20,
        "manufacturing": 0.15,  # reads as "implementation complexity" here
        "structural": 0.10,     # reads as "architectural robustness"
        "sustainability": 0.10,
    },
    "ai_infra": {
        "risk": 0.30, "cost": 0.25, "maintenance": 0.15,
        "manufacturing": 0.10, "structural": 0.10, "sustainability": 0.10,
    },
}
```

Weights per category must sum to 1.0 — assert this in `weights.py`, fail loudly if a
new category is added without normalizing.

### Tallying `CONDITIONAL` Votes
In `voting/tally.py`, `CONDITIONAL` votes contribute **0.5 APPROVE / 0.5 REJECT** to the
weighted share calculation. If the winning decision is `CONDITIONAL` or `APPROVE` with
conditional votes present, all `conditions` lists are aggregated into a mandatory
**Action Plan Checklist** in the final resolution document.

### Decision Disagreement & Confidence Score Formula
Confidence score is computed deterministically in `voting/tally.py`:

```python
# voting/tally.py
from typing import List, Dict
from aegis.voting.schema import Vote

VOTE_VALUES = {"APPROVE": 1.0, "CONDITIONAL": 0.5, "REJECT": 0.0}

def weighted_tally(votes: List[Vote], weights: Dict[str, float]) -> Dict[str, float]:
    approve_share = sum(weights[v.agent_id] * (1.0 if v.decision == "APPROVE" else (0.5 if v.decision == "CONDITIONAL" else 0.0)) for v in votes)
    reject_share = sum(weights[v.agent_id] * (1.0 if v.decision == "REJECT" else (0.5 if v.decision == "CONDITIONAL" else 0.0)) for v in votes)
    return {"APPROVE": approve_share, "REJECT": reject_share}

def decision_disagreement(votes: List[Vote], weights: Dict[str, float]) -> float:
    """Calculates normalized decision variance among voting engineers (0.0 = unanimous, 1.0 = 50/50 split)."""
    weighted_mean = sum(weights[v.agent_id] * VOTE_VALUES[v.decision] for v in votes)
    variance = sum(weights[v.agent_id] * ((VOTE_VALUES[v.decision] - weighted_mean) ** 2) for v in votes)
    return min(1.0, max(0.0, 4.0 * variance))

def confidence_score(
    votes: List[Vote],
    weights: Dict[str, float],
    evidence_coverage: float
) -> float:
    tally = weighted_tally(votes, weights)
    agreement = max(tally.values())  # winning share, 0.0 - 1.0
    avg_self_confidence = sum(weights[v.agent_id] * v.confidence for v in votes)
    disagreement_penalty = decision_disagreement(votes, weights)
    
    raw_score = 100 * (
        0.45 * agreement +
        0.25 * avg_self_confidence +
        0.20 * evidence_coverage -
        0.10 * disagreement_penalty
    )
    return round(max(0.0, min(100.0, raw_score)))
```

`evidence_coverage` = fraction of arguments across the whole debate transcript that
included explicit evidence statements or verified tool outputs (`tools/grounding.py`).

## 8. Deferred to v2

- **Persistent council memory**: per-agent scoped memory (each engineer remembers
  *their own* past positions across sessions), keyed by proposal category using separate
  vector namespaces per `agent_id`.
- **LLM-judged evidence coverage**: replace marker/tool heuristics with a cheap classifier
  pass over each argument.
- **Production React/Next.js Web Application**: Dedicated frontend with WebSockets / SSE for live streaming (see §10).

## 9. Architectural Decision Records (ADRs)

- **ADR-1: `CONDITIONAL` Vote Resolution** — Counted as a 0.5/0.5 split in weighted share,
  with all specified conditions compiled into a mandatory Action Plan in meeting minutes.
- **ADR-2: Speaker Weight Overrides** — Speaker may override category default weights, provided
  that an explicit justification is logged in the meeting minutes for auditability.
- **ADR-3: CrewAI Flow API & State Persistence** — Built on `Flow[AEGISState]` using official
  `@start()` and `@listen()` decorators with Pydantic thread-safe state proxy management.
- **ADR-4: Decision Disagreement Penalty** — Replaced self-reported confidence std_dev with
  normalized weighted decision variance ($4 \times \sigma^2_v$) to accurately penalize split decisions.
- **ADR-5: Tie-Break Resolution & Conservative Safety Veto** — If `weighted_tally` results in an exact
  0.50/0.50 split:
  1. If the **Risk Officer voted `REJECT`**, resolution defaults to **`CONDITIONAL`** with mandatory risk mitigation checklist (conservative safety default).
  2. Otherwise, the **Speaker exercises a tie-breaking casting vote**, requiring explicit justification logged in the meeting minutes.

## 10. User Interaction & UI Architecture

AEGIS provides a two-tier interface strategy: **Streamlit UI (v1)** for immediate interactive use and **React/Next.js (v2 Future Prospect)** for enterprise deployment.

### 10.1 Streamlit Dashboard Architecture (`aegis/ui/app.py`)

1. **Input Sidebar & Configuration**:
   - Proposal text input area.
   - Category selector (`mechanical`, `software`, `ai_infra`).
   - Interactive weight sliders allowing optional human/Speaker customization before launching the Flow.
2. **Collapsible "Debate Thinking / Deliberation" View (`ui/components/transcript.py`)**:
   - Inspired by AI model "thinking" process UI blocks.
   - Rendered using collapsible Streamlit expanders (`st.expander("💭 View Council Deliberation & Debate Transcript", expanded=False)`).
   - Contains Markdown-rendered sub-blocks for each debate round:
     - **Round 1 & 2**: Opening Statements per agent.
     - **Round 3**: Dissent-driven Cross-Exam Q&A pairs.
     - **Round 4 & 5**: Rebuttals & Risk Officer Synthesis.
   - Users can expand this view to inspect raw agent reasoning, evidence claims, and cross-exam exchanges, or keep it collapsed to focus on top-level results.
3. **High-Level Resolution & Visual Dashboard**:
   - **Executive Summary Card**: Final recommendation badge (`APPROVE`, `REJECT`, `CONDITIONAL`), Vote Tally, and Confidence Score gauge.
   - **Interactive Trade-Off Radar Chart**: Plotly spider chart comparing normalized ratings across Cost, Structural, Manufacturing, Maintenance, Sustainability, and Risk.
   - **Typed Vote Breakdown Table**: Cards displaying per-agent decision, self-confidence, rationale, and mandatory condition checklists.
   - **Risk Heatmap Matrix**: Likelihood vs. Severity grid.
   - **Export Center**: One-click download for `meeting_minutes.md` and `risk_register.json`.

### 10.2 Future Prospect: Production React/Next.js Web Application (v2)

For enterprise scaling in v2, AEGIS will provide a standalone modern React / Next.js web application (`aegis-web`):
- **Server-Sent Events (SSE) / WebSockets**: Real-time token and round streaming as agents debate.
- **Interactive Collapsible Thinking Drawer**: Slide-over panel displaying real-time markdown streaming of agent deliberation with syntax highlighting and claim-evidence badge overlays.
- **Council Session History & Compare Mode**: Multi-session persistent dashboard to compare decision trade-offs across multiple design proposals side-by-side.
