# AEGIS Changelog & Specification Evolution

This changelog documents the complete evolution of **AEGIS** (Agentic Engineering Services and Intelligence Strategy), detailing new features, the specific technical challenges/limitations of each version, and how subsequent iterations overcame them.

---

## 🟢 Version 1.0.0 — Initial Pitch & Sequential Spec
**Date:** August 13, 2026

### Features Introduced
* **Parliamentary Review Board Concept**: Speaker, 6 voting Domain Engineers (Cost, Structural, Manufacturing, Maintenance, Sustainability, Risk), and non-voting Devil's Advocate.
* **7-Round Sequential Debate**: Framing → Opening → Round-Robin Cross-Exam → Rebuttal → Risk Summary → Vote → Resolution.
* **Category Weighting**: Initial weight tables for `mechanical`, `software`, and `ai_infra`.
* **Basic Confidence Formula**: Agreement share + self-reported confidence + text keyword matching (`"Evidence:"`).

### ⚠️ Challenges & Limitations of v1.0.0
1. **Rigid Orchestration**: `Process.sequential` provided no clean mechanism to maintain thread-safe Python state or execute dynamic step branching.
2. **Wasteful Cross-Examination**: Static round-robin pairing ($i \to i+1$) forced agents to question allies rather than adversaries.
3. **Hallucination Risk**: Checking evidence via `"Evidence:"` text matching allowed LLMs to claim unverified figures without grounding tools.
4. **Unresolved Architectural Forks**: Left 3 open questions unresolved (how `CONDITIONAL` votes count, Speaker weight override logging, and session state handling).

---

## 🔵 Version 1.1.0 — Architecture & Quality Overhaul
**Date:** August 14, 2026 (Phase 1)

### 💡 How v1.1.0 Overcame v1.0.0 Challenges
* Replaced `Process.sequential` with **CrewAI Flows** (`AEGISFlow`) for stateful Python execution.
* Introduced **Dissent-Driven Cross-Exam** concept to pair opposing agents based on stance divergence.
* Added `tools/grounding.py` for web/doc evidence checking.
* Added `output/charts.py` for visual trade-off radar charts and risk heatmaps.
* Formalized **ADRs 1–3** (`CONDITIONAL` vote 0.5 split, Speaker override audit logging, Flow state persistence), closing all 3 open questions.

### ⚠️ Challenges & Limitations of v1.1.0
1. **Invalid CrewAI Decorator API**: Used placeholder `@flow` and `@step` decorators which do **not** exist in CrewAI's Flow API.
2. **Race Condition Risk**: Lacked an explicit thread-safe state model for parallel execution of Opening Statements.
3. **Underspecified Stance Divergence**: Named "dissent pairing" without a mathematical distance function or Devil's Advocate handling.
4. **Flawed Confidence Formula**: Measured variance of self-reported confidence `std_dev(v.confidence)`, failing to penalize 50/50 split decisions where agents were highly confident.

---

## 🟣 Version 1.2.0 — API Corrections & Mathematical Rigor
**Date:** August 14, 2026 (Phase 2)

### 💡 How v1.2.0 Overcame v1.1.0 Challenges
* **Official CrewAI Flow API**: Corrected decorators to official `@start()` and `@listen()` syntax on `Flow[AEGISState]`.
* **Thread-Safe State Proxy (`AEGISState`)**: Defined an explicit Pydantic state model (`aegis/workflow/state.py`) preventing race conditions during parallel listener runs.
* **Stance Distance Metric ($d(a,b)$)**: Defined explicit distance matrix:
  - $d(\text{APPROVE}, \text{REJECT}) = 1.0$
  - $d(\text{APPROVE/REJECT}, \text{CONDITIONAL}) = 0.5$
  - $d(X,X) = 0.0$
* **Devil's Advocate Special-Casing**: Excluded Devil's Advocate from matrix matching and assigned it directly to cross-examine the leading majority position holder.
* **Weighted Decision Variance Penalty (ADR-4)**: Replaced certainty `std_dev` with normalized **Weighted Decision Variance** ($4 \times \sigma^2_v$) over vote decisions ($1.0, 0.5, 0.0$), accurately penalizing contested split decisions.

### ⚠️ Challenges & Limitations of v1.2.0
1. **Ambiguous Pairing Implementation**: Spec said "maximize total pairwise distance" without specifying the exact algorithm for $n=6$, leaving implementers guessing between exact matching and greedy heuristics.
2. **Undefined Tie-Break Rule**: An exact 0.50 / 0.50 weighted vote split had no deterministic resolution path or fallback mechanism.

---

## 🟡 Version 1.3.0 — Algorithmic Precision & Tie-Break Resolution
**Date:** August 14, 2026 (Phase 3)

### 💡 How v1.3.0 Overcame v1.2.0 Challenges
* **Exact 15-Pair Brute Force Partition Algorithm**:
  - Specified exact $O(1)$ evaluation over all **15 disjoint 3-pair graph partitions** using `itertools.combinations` in `cross_exam.py` to maximize $\sum d(a_i, b_i)$ without external graph solvers (`networkx`).
* **Tie-Break Resolution & Conservative Safety Veto (ADR-5)**:
  - Added **ADR-5**: On an exact 0.50 / 0.50 tie:
    1. If **Risk Officer voted `REJECT`**, resolution defaults to **`CONDITIONAL`** with mandatory risk mitigation checklist (conservative safety veto).
    2. Otherwise, **Speaker exercises a tie-breaking casting vote**, requiring explicit justification logged in the meeting minutes.

### ⚠️ Challenges & Limitations of v1.3.0
1. **No User Interaction Specification**: System was purely CLI-focused with no interactive dashboard or UI component architecture.

---

## 🚀 Version 1.4.0 — User Interaction & UI Architecture (Current)
**Date:** August 14, 2026 (Phase 4)

### 💡 How v1.4.0 Overcame v1.3.0 Challenges
* **Streamlit UI Specification (`aegis/ui/app.py`)**: Defined v1 interactive dashboard with proposal configuration, weight sliders, Plotly radar chart, risk heatmap, and downloadable artifacts.
* **Collapsible Markdown "Debate Thinking" View (`ui/components/transcript.py`)**: Modeled after AI model "thinking" process UI blocks. Allows users to expand/collapse the full markdown transcript of agent deliberation across all 7 rounds.
* **Future React/Next.js Roadmap (v2)**: Specified v2 enterprise web app architecture using WebSockets / SSE for live streaming multi-agent deliberation.

---

## Summary Matrix of Version Evolution

| Version | Key Innovation | Challenges / Limitations Introduced | Resolution in Next Version |
| :--- | :--- | :--- | :--- |
| **v1.0.0** | Basic pitch, sequential debate | Rigid execution, fake text evidence, 3 open questions | Shifted to CrewAI Flows, grounding tools, ADRs 1–3 |
| **v1.1.0** | CrewAI Flows, dissent pairing concept | Invalid `@flow`/`@step` API, state race conditions, flawed `std_dev` confidence formula | Corrected to `@start()`/`@listen()`, `AEGISState`, $4\sigma^2_v$ decision variance |
| **v1.2.0** | API fixed, $d(a,b)$ metric, $4\sigma^2_v$ math | Ambiguous pairing algorithm, undefined 50/50 tie-break | Defined 15-pair brute force algorithm & ADR-5 tie-break |
| **v1.3.0** | Brute force partition, ADR-5 tie-break | No User Interaction / UI specification | Added §10 UI architecture (Streamlit + React roadmap) |
| **v1.4.0** | Streamlit UI + Collapsible Thinking + React Roadmap | *None — specification fully complete* | **Production Ready for Implementation** |
