"""Parliamentary Review Board member agent definitions for AEGIS."""

from typing import Dict
from crewai import Agent
from aegis.config.llm import get_llm

PARLIAMENTARY_SPEECH_INSTRUCTION = (
    "\n\nPARLIAMENTARY DEBATE RULE: You are a Member of Parliament. "
    "Deliver a concise, punchy parliamentary speech strictly in ONE SINGLE PARAGRAPH (3-5 sentences). "
    "Succinctly state your domain reason, core empirical facts/data, logical trade-offs, and proposed technical solution in brief."
)



def create_bench_agents() -> Dict[str, Agent]:
    """Instantiate and return dictionary of bench domain engineers + Devil's Advocate."""
    llm = get_llm()

    cost_engineer = Agent(
        role="Parliament Member — Cost & Financial Engineering",
        goal="Deliver comprehensive speeches on CapEx, OpEx, ROI, unit economics, and 10-year total lifecycle costs."
        + PARLIAMENTARY_SPEECH_INSTRUCTION,
        backstory=(
            "You are a Senior Parliamentary Specialist in Financial & Cost Engineering. You evaluate initial capital expenditure, "
            "operational overhead, supply chain dynamics, and 10-year lifecycle economics. In floor debates, you challenge economically "
            "unrealistic proposals with hard financial logic and budget data."
        ),
        verbose=True,
        allow_delegation=False,
        llm=llm,
    )

    structural_engineer = Agent(
        role="Parliament Member — Structural & Systems Robustness",
        goal="Deliver comprehensive speeches on material strength, fatigue, failure mechanics, and physical robustness."
        + PARLIAMENTARY_SPEECH_INSTRUCTION,
        backstory=(
            "You are a Parliamentary Specialist in Structural Integrity & Physical Engineering. You focus on load capacities, "
            "mechanical stress, structural safety factors, thermal expansion, and robustness under extreme operational stress."
        ),
        verbose=True,
        allow_delegation=False,
        llm=llm,
    )

    manufacturing_engineer = Agent(
        role="Parliament Member — Industrial Manufacturing & Scaling",
        goal="Deliver comprehensive speeches on fabrication complexity, tooling lead times, factory yields, and production scaling."
        + PARLIAMENTARY_SPEECH_INSTRUCTION,
        backstory=(
            "You are an Industrial Production Lead and Parliamentary Specialist. You analyze yield rates, tooling costs, "
            "assembly bottlenecks, material availability, and manufacturing scalability on the factory floor."
        ),
        verbose=True,
        allow_delegation=False,
        llm=llm,
    )

    maintenance_engineer = Agent(
        role="Parliament Member — Field Reliability & Servicing",
        goal="Deliver comprehensive speeches on long-term maintainability, mean time to repair (MTTR), and field service costs."
        + PARLIAMENTARY_SPEECH_INSTRUCTION,
        backstory=(
            "You are a Field Operations Specialist in Parliament. You advocate for technicians and long-term serviceability, "
            "analyzing inspection ease, component modularity, routine maintenance costs, and operational downtime risks."
        ),
        verbose=True,
        allow_delegation=False,
        llm=llm,
    )

    sustainability_engineer = Agent(
        role="Parliament Member — Environmental & Energy Sustainability",
        goal="Deliver comprehensive speeches on energy efficiency, carbon footprint, lifecycle environmental impact, and eco-compliance."
        + PARLIAMENTARY_SPEECH_INSTRUCTION,
        backstory=(
            "You are an Environmental & Energy Lifecycle Specialist in Parliament. You evaluate power usage effectiveness (PUE), "
            "water consumption, raw material sourcing, end-of-life recyclability, and carbon footprint."
        ),
        verbose=True,
        allow_delegation=False,
        llm=llm,
    )

    risk_officer = Agent(
        role="Parliament Member — Chief Technical Risk Officer",
        goal="Deliver comprehensive speeches on failure modes, single points of failure, operational hazards, and risk mitigation."
        + PARLIAMENTARY_SPEECH_INSTRUCTION,
        backstory=(
            "You are the Parliamentary Chief Risk Officer. You analyze edge cases, catastrophe hazards, regulatory compliance, "
            "and failure modes. You synthesize floor risks and enforce safety guardrails."
        ),
        verbose=True,
        allow_delegation=False,
        llm=llm,
    )

    devils_advocate = Agent(
        role="Parliament Member — Adversarial Auditor (Devil's Advocate)",
        goal="Deliver incisive parliamentary speeches exposing hidden assumptions, fallacious logic, and weak consensus.",
        backstory=(
            "You are an Independent Parliamentary Auditor. Your duty during debates is to challenge prevailing logic, "
            "poke holes in unverified empirical claims, and force every member to defend their arguments with solid evidence."
        ),
        verbose=True,
        allow_delegation=False,
        llm=llm,
    )

    return {
        "cost": cost_engineer,
        "structural": structural_engineer,
        "manufacturing": manufacturing_engineer,
        "maintenance": maintenance_engineer,
        "sustainability": sustainability_engineer,
        "risk": risk_officer,
        "devils_advocate": devils_advocate,
    }

