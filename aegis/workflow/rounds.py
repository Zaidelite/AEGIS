"""Task builders for each of the parliamentary debate rounds in AEGIS."""

from typing import Dict, List, Tuple
from crewai import Agent, Task


def build_framing_task(speaker_agent: Agent, proposal: str, category: str) -> Task:
    """Round 1: Speaker frames the proposal for parliamentary debate."""
    return Task(
        description=(
            f"Frame the following question for parliamentary debate:\n"
            f"QUESTION/PROPOSAL: {proposal}\n"
            f"CATEGORY: {category}\n\n"
            f"Provide a 2-paragraph introduction opening the parliamentary session, outlining key domain dimensions "
            f"and setting the stage for members to present their reasoned, logic-backed, and fact-driven speeches."
        ),
        expected_output="Parliamentary framing statement opening floor debate.",
        agent=speaker_agent,
    )


def build_opening_speech_tasks(
    bench_agents: Dict[str, Agent], proposal: str, category: str, framing_summary: str
) -> Dict[str, Task]:
    """Round 1 of Member Deliberation: Independent opening speeches per parliamentary member."""
    tasks = {}
    for agent_id, agent in bench_agents.items():
        role_title = agent.role
        desc = (
            f"As {role_title}, deliver your full opening speech to Parliament regarding: '{proposal}' ({category}).\n"
            f"Session Framing Context: {framing_summary}\n\n"
            f"Your speech MUST be structured as follows:\n"
            f"1. [REASON & DOMAIN PERSPECTIVE]: Explain your foundational stance and core reasoning from your domain.\n"
            f"2. [KEY FACTS & EMPIRICAL DATA]: Provide specific metrics, physical constraints, financial figures, or benchmark facts.\n"
            f"3. [LOGICAL DEDUCTION & TRADE-OFFS]: Deductive analysis showing cause, effect, and system trade-offs.\n"
            f"4. [PROPOSED SOLUTION & CONDITIONS]: Your formal recommendation and necessary engineering guardrails."
        )
        expected = "Comprehensive parliamentary opening speech with Reason, Facts, Logic, and Proposed Solution."

        tasks[agent_id] = Task(
            description=desc,
            expected_output=expected,
            agent=agent,
        )
    return tasks


def build_debate_round_1_tasks(
    bench_agents: Dict[str, Agent],
    pairs: List[Tuple[str, str]],
    opening_speeches: Dict[str, str],
) -> List[Task]:
    """Round 2 (Debate Round 1): Direct cross-examination targeting facts and logic in opposing speeches."""
    tasks = []
    for challenger_id, target_id in pairs:
        challenger = bench_agents[challenger_id]
        target_role = bench_agents[target_id].role
        target_speech = opening_speeches.get(target_id, "")

        task = Task(
            description=(
                f"As a Member of Parliament, review the opening speech delivered by {target_role}:\n"
                f"--- TARGET SPEECH ---\n{target_speech}\n---------------------\n\n"
                f"Deliver a targeted Debate Floor Speech challenging the key facts and logic in their argument. "
                f"Expose logical fallacies, unverified empirical claims, or overlooked domain trade-offs."
            ),
            expected_output=f"Fact & Logic Challenge speech directed at {target_role}.",
            agent=challenger,
        )
        tasks.append(task)
    return tasks


def build_debate_round_2_tasks(
    bench_agents: Dict[str, Agent],
    debate_round_1_transcript: str,
) -> Dict[str, Task]:
    """Round 3 (Debate Round 2): Rebuttals & evidence counter-proofs defending logic."""
    tasks = {}
    for agent_id, agent in bench_agents.items():
        if agent_id == "devils_advocate":
            continue
        tasks[agent_id] = Task(
            description=(
                f"Review the Floor Debate transcript from Debate Round 1:\n{debate_round_1_transcript}\n\n"
                f"Deliver your Rebuttal Speech. Directly answer challenges brought against your reasoning or facts. "
                f"Provide counter-proofs, deeper empirical evidence, or refine your logic to strengthen your position."
            ),
            expected_output="Parliamentary Rebuttal & Evidence Counter-Proof Speech.",
            agent=agent,
        )
    return tasks


def build_debate_round_3_tasks(
    bench_agents: Dict[str, Agent],
    debate_history: str,
) -> Dict[str, Task]:
    """Round 4 (Debate Round 3): Closing floor arguments & comparative synthesis."""
    tasks = {}
    for agent_id, agent in bench_agents.items():
        if agent_id == "devils_advocate":
            continue
        tasks[agent_id] = Task(
            description=(
                f"Review the full parliamentary debate history across Speeches, Challenges, and Rebuttals:\n\n{debate_history}\n\n"
                f"Deliver your final Closing Floor Speech. Summarize why your domain logic and empirical facts remain "
                f"most compelling, compare your solution against competing proposals, and state your final position."
            ),
            expected_output="Closing Floor Speech synthesizing debate arguments.",
            agent=agent,
        )
    return tasks


def build_risk_summary_task(
    risk_officer: Agent, full_debate_transcript: str
) -> Task:
    """Round 5: Risk Officer synthesis of debate risks and operational hazards."""
    return Task(
        description=(
            f"Review the complete parliamentary debate transcript across all 3 debate rounds:\n\n{full_debate_transcript}\n\n"
            f"Synthesize an overarching risk register: identify primary failure modes, operational hazards, financial risks, "
            f"and mandatory safety guardrails required regardless of final verdict."
        ),
        expected_output="Parliamentary Risk Synthesis and Failure Mode Assessment.",
        agent=risk_officer,
    )


def build_speaker_verdict_task(
    speaker_agent: Agent,
    proposal: str,
    category: str,
    opening_speeches: Dict[str, str],
    debate_round_1: Dict[str, str],
    debate_round_2: Dict[str, str],
    debate_round_3: Dict[str, str],
    risk_summary: str,
) -> Task:
    """Round 6: Speaker delivers final verdict based on Fact Comparisons, Logic Comparisons, and Debate Evaluation."""
    return Task(
        description=(
            f"You are the Presiding Speaker of the Engineering Parliament.\n"
            f"Question Under Review: '{proposal}' ({category})\n\n"
            f"MEMBER OPENING SPEECHES:\n{opening_speeches}\n\n"
            f"DEBATE ROUND 1 (FACT & LOGIC CHALLENGES):\n{debate_round_1}\n\n"
            f"DEBATE ROUND 2 (REBUTTALS & EVIDENCE):\n{debate_round_2}\n\n"
            f"DEBATE ROUND 3 (CLOSING FLOOR ARGUMENTS):\n{debate_round_3}\n\n"
            f"RISK SUMMARY:\n{risk_summary}\n\n"
            f"TASK:\n"
            f"Evaluate the floor debate as a presiding judge and write the official Parliamentary Verdict Document.\n"
            f"Your document MUST contain these explicit section headers:\n\n"
            f"### ⚖️ 1. Fact Comparisons\n"
            f"(Side-by-side comparison of empirical facts, metrics, and physical/economic numbers presented by all members.)\n\n"
            f"### 🧠 2. Logic & Trade-Off Comparisons\n"
            f"(Comparative analysis of structural validity, reasoning rigor, cause-and-effect logic, and system trade-offs.)\n\n"
            f"### ⚔️ 3. Debate Performance & Scrutiny Evaluation\n"
            f"(Assessment of which arguments successfully withstood adversarial cross-examination across the 3 debate rounds.)\n\n"
            f"### 🏛️ 4. Final Parliamentary Verdict & Action Plan\n"
            f"(Authoritative verdict stating which technical direction is approved, full reasoning, and mandatory implementation conditions.)"
        ),
        expected_output="Official Parliamentary Verdict Document with Fact Comparisons, Logic Comparisons, Debate Evaluation, and Verdict.",
        agent=speaker_agent,
    )

