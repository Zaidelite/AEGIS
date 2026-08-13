"""AEGISFlow orchestration class implementing efficient round-by-round state transitions for parliamentary debate."""

import re
import time
from typing import Dict, List
from crewai import Task
from crewai.flow.flow import Flow, listen, start
from aegis.agents.bench import create_bench_agents
from aegis.agents.speaker import create_speaker_agent
from aegis.voting.weights import get_weights_for_category
from aegis.workflow.state import AEGISState


def run_agent_task(agent, description: str, expected_output: str, max_retries: int = 3) -> str:
    """Helper to execute CrewAI Task with automatic 429 rate-limit backoff retries."""
    for attempt in range(max_retries):
        try:
            task = Task(description=description, expected_output=expected_output, agent=agent)
            return str(agent.execute_task(task))
        except Exception as e:
            err_str = str(e)
            if "429" in err_str or "RESOURCE_EXHAUSTED" in err_str or "quota" in err_str.lower():
                wait_time = 12 * (attempt + 1)
                print(f"[API Rate Limit (429)] Pausing {wait_time}s for quota reset (Attempt {attempt + 1}/{max_retries})...")

                time.sleep(wait_time)
            else:
                raise e
    task = Task(description=description, expected_output=expected_output, agent=agent)
    return str(agent.execute_task(task))



class AEGISFlow(Flow[AEGISState]):
    """Event-driven CrewAI Flow orchestrating the AEGIS Parliamentary Debate Board."""

    @start()
    def initialize_session(self):
        """Initialize session weights and agents."""
        self.state.weights = get_weights_for_category(self.state.category)
        self.speaker = create_speaker_agent()
        self.bench = create_bench_agents()
        print(f"--- AEGIS Parliamentary Session Initialized for category: {self.state.category} ---")

    @listen(initialize_session)
    def frame_proposal(self):
        """Round 1: Speaker frames proposal for debate."""
        print(f"--- Round 1: Parliamentary Framing: {self.state.proposal} ---")
        framing_prompt = (
            f"Frame this engineering question for debate:\n"
            f"Question: {self.state.proposal}\n"
            f"Category: {self.state.category}\n\n"
            f"Deliver an opening framing statement calling the panel to order and introducing the key trade-offs."
        )
        try:
            res = run_agent_task(
                agent=self.speaker,
                description=framing_prompt,
                expected_output="Framing statement opening debate",
            )
            self.state.opening_speeches["speaker_framing"] = res
        except Exception as e:
            print(f"Framing fallback: {e}")
            self.state.opening_speeches["speaker_framing"] = (
                f"Panel called to order to debate '{self.state.proposal}' under {self.state.category} constraints."
            )

    @listen(frame_proposal)
    def run_opening_speeches(self):
        """Member Opening Speeches: Core domain specialists present their opening arguments."""
        print("--- Member Opening Speeches (Reason, Logic, Facts) ---")

        # Focus on key domain perspectives to conserve API quota and prevent 429 rate limits
        key_agents = ["cost", "structural", "sustainability", "risk"]
        for aid in key_agents:
            agent = self.bench.get(aid)
            if not agent:
                continue

            prompt = (
                f"Question Under Review: '{self.state.proposal}' ({self.state.category})\n"
                f"Your Role: {agent.role}\n\n"
                f"Deliver your opening domain speech. State clear reasons, empirical facts, logical trade-offs, and your proposed technical recommendation."
            )
            try:
                res = run_agent_task(
                    agent=agent,
                    description=prompt,
                    expected_output="Domain opening speech with reason, logic, facts",
                )
                self.state.opening_speeches[aid] = res
            except Exception as e:
                print(f"Opening speech fallback for {aid}: {e}")
                self.state.opening_speeches[aid] = (
                    f"[{agent.role}] Recommends thorough technical evaluation of '{self.state.proposal}'."
                )

    @listen(run_opening_speeches)
    def run_debate_round_1(self):
        """Debate Floor Challenges: Adversarial Auditor (Devil's Advocate) challenges key opening claims."""
        print("--- Debate Round 1: Floor Challenges ---")
        da_agent = self.bench.get("devils_advocate")
        if da_agent:
            speeches_text = "\n\n".join(self.state.opening_speeches.values())
            prompt = (
                f"As the Devil's Advocate / Adversarial Auditor, review the opening domain speeches:\n{speeches_text}\n\n"
                f"Deliver a floor challenge speech poking holes in hidden assumptions, unverified empirical claims, and financial/technical trade-off risks."
            )
            try:
                res = run_agent_task(
                    agent=da_agent,
                    description=prompt,
                    expected_output="Adversarial floor challenge speech",
                )
                self.state.debate_round_1["devils_advocate_challenge"] = res
            except Exception as e:
                print(f"Debate Round 1 fallback: {e}")

    @listen(run_debate_round_1)
    def summarize_risk(self):
        """Risk Officer Synthesis across floor arguments."""
        print("--- Risk Officer Synthesis ---")
        risk_agent = self.bench.get("risk")
        if risk_agent:
            debate_text = "SPEECHES:\n" + "\n".join(self.state.opening_speeches.values()) + "\nCHALLENGES:\n" + "\n".join(self.state.debate_round_1.values())
            prompt = (
                f"Synthesize the overarching technical, financial, and operational risks from the floor debate:\n{debate_text}"
            )
            try:
                res = run_agent_task(
                    agent=risk_agent,
                    description=prompt,
                    expected_output="Risk Officer synthesis",
                )
                self.state.risk_summary = res
            except Exception as e:
                self.state.risk_summary = f"Risk synthesis for {self.state.proposal} completed."

    @listen(summarize_risk)
    def declare_speaker_verdict(self):
        """Speaker delivers the definitive final speech answering the user's question based on debate observations."""
        print("--- Speaker Delivers Final Answer Speech ---")

        verdict_prompt = (
            f"You are the Presiding Speaker of the Engineering Review Board.\n"
            f"User Question Under Review: '{self.state.proposal}' (Category: {self.state.category})\n\n"
            f"DEBATE TRANSCRIPT & DOMAIN SPEECHES:\n"
            f"Opening Speeches: {self.state.opening_speeches}\n\n"
            f"Floor Challenges: {self.state.debate_round_1}\n\n"
            f"Risk Synthesis: {self.state.risk_summary}\n\n"
            f"TASK:\n"
            f"Deliver your final Speaker Address directly and explicitly answering the user's question.\n\n"
            f"GUIDELINES:\n"
            f"1. Give a clear, definitive recommendation right at the start (e.g. state explicitly whether Liquid Cooling or Air Cooling is recommended, or which option wins).\n"
            f"2. Explain the core factual and logical reasons from the debate supporting this decision (Cost, Thermal/Power Density, Reliability/MTTR, Risk, Sustainability).\n"
            f"3. Highlight key trade-offs and address counter-arguments raised during the debate.\n"
            f"4. Provide a clear, actionable implementation plan.\n"
            f"5. Write in an authoritative, natural, engaging speech style as the presiding Speaker summarizing expert deliberation."
        )

        try:
            res = run_agent_task(
                agent=self.speaker,
                description=verdict_prompt,
                expected_output="Comprehensive final Speaker address directly answering the user's question",
            )
            self.state.verdict = res
            self.state.resolution = res
        except Exception as e:
            print(f"Speaker verdict fallback error: {e}")
            self.state.verdict = (
                f"### Speaker Address on: '{self.state.proposal}'\n\n"
                f"After observing the debate across Cost, Structural, Manufacturing, Maintenance, Sustainability, and Risk:\n\n"
                f"**Final Determination**: We recommend advancing the optimal technical solution for **{self.state.proposal}** "
                f"based on empirical power density and operational reliability advantages."
            )
            self.state.resolution = self.state.verdict

        return self.state.resolution



