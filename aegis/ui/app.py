"""AEGIS Streamlit Application — Parliamentary Debate Architecture.

Page 1: Parliamentary Chatbot (Conversational interface for engineering proposals)
Page 2: Deliberation Transcript (Full debate & reasoning transcript)
Page 3: Analytics & Hansard Minutes (Radar charts, risk matrix & Hansard exports)
"""

import os
import sys
import litellm

# Ensure root workspace directory is in sys.path for aegis imports
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import streamlit as st
from aegis.config.categories import VALID_CATEGORIES
from aegis.output.minutes import generate_meeting_minutes
from aegis.ui.components.radar_chart import render_radar_chart_component
from aegis.ui.components.risk_matrix import render_risk_matrix_component
from aegis.ui.components.transcript import render_collapsible_debate_transcript
from aegis.ui.components.vote_cards import render_speech_cards
from aegis.workflow.flow import AEGISFlow, run_agent_task


def stream_speech_to_ui(prompt: str, role_title: str) -> str:
    """Streams LLM tokens token-by-token in real-time onto the Streamlit UI using st.write_stream."""
    st.markdown(f"### {role_title}")
    
    model_name = os.getenv("MODEL_NAME", "ollama/qwen2.5:7b")
    
    def token_generator():
        kwargs = {
            "model": model_name,
            "messages": [{"role": "user", "content": prompt}],
            "stream": True,
            "temperature": 0.2,
        }
        if model_name.startswith("ollama/"):
            kwargs["api_base"] = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        else:
            api_key = (
                os.getenv("GEMINI_API_KEY")
                or os.getenv("GOOGLE_API_KEY")
                or os.getenv("OPENAI_API_KEY")
                or os.getenv("ANTHROPIC_API_KEY")
            )
            if api_key:
                kwargs["api_key"] = api_key

        try:
            response = litellm.completion(**kwargs)
            for chunk in response:
                if hasattr(chunk, "choices") and len(chunk.choices) > 0:
                    delta = chunk.choices[0].delta
                    content = getattr(delta, "content", "") or ""
                    if content:
                        yield content
        except Exception as e:
            yield f"\n\n[Streaming Note: {e}]"

    full_text = st.write_stream(token_generator)
    return full_text


st.set_page_config(
    page_title="AEGIS — Parliamentary Engineering Board",
    layout="wide",
)

# Initialize Session State
if "messages" not in st.session_state:
    st.session_state["messages"] = []
if "flow" not in st.session_state:
    st.session_state["flow"] = None
if "proposal_submitted" not in st.session_state:
    st.session_state["proposal_submitted"] = False

# Sidebar Navigation & Settings
st.sidebar.title("AEGIS Navigation")
nav_page = st.sidebar.radio(
    "Go to Page:",
    [
        "Parliamentary Chatbot",
        "Deliberation Transcript",
        "Analytics & Hansard Minutes",
    ],
)

st.sidebar.markdown("---")
st.sidebar.subheader("Proposal Configuration")
category_input = st.sidebar.selectbox(
    "Category", sorted(list(VALID_CATEGORIES))
)

if st.sidebar.button("Reset Parliamentary Session"):
    st.session_state["messages"] = []
    st.session_state["flow"] = None
    st.session_state["proposal_submitted"] = False
    st.rerun()

# ==============================================================================
# PAGE 1: PARLIAMENTARY CHATBOT
# ==============================================================================
if nav_page == "Parliamentary Chatbot":
    st.title("AEGIS Parliamentary Chatbot")
    st.caption("Submit engineering questions or proposals to the Parliamentary Review Board.")

    # Render Clean Chat History
    for msg in st.session_state["messages"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # If a proposal has been submitted, render the collapsible debate transcript directly on the Chatbot page
    if st.session_state["flow"]:
        flow = st.session_state["flow"]
        st.markdown("---")
        render_collapsible_debate_transcript(
            flow.state.opening_speeches,
            flow.state.debate_round_1,
            flow.state.debate_round_2,
            flow.state.debate_round_3,
            flow.state.risk_summary,
        )

    # Initial Welcome Banner if no conversation started
    if not st.session_state["messages"]:
        st.info(
            "**Welcome to AEGIS Engineering Parliament!** Type your question below to initiate a parliamentary debate.\n\n"
            "**Examples**:\n"
            "- *Should a next-generation AI data center use air cooling or liquid cooling?*\n"
            "- *Should we choose Steel or Aluminum for a heavy freight railway bogie frame?*\n"
            "- *Monolith vs Microservices for high-throughput payment processing*"
        )

    # Chat Input Box
    user_input = st.chat_input("Ask the AEGIS Engineering Parliament a question...")

    if user_input:
        st.session_state["messages"].append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        if not st.session_state["proposal_submitted"]:
            st.session_state["proposal_submitted"] = True

            flow = AEGISFlow()
            flow.state.proposal = user_input
            flow.state.category = category_input
            flow.initialize_session()

            st.markdown("---")
            st.subheader("Live Parliamentary Debate — Streaming Member Speeches")

            # 1. Presiding Speaker Framing Statement
            framing_prompt = (
                f"Frame this engineering question for debate:\n"
                f"Question: {flow.state.proposal}\n"
                f"Category: {flow.state.category}\n\n"
                f"Deliver an opening framing statement calling the panel to order and introducing key trade-offs. "
                f"STRICT CONSTRAINT: Keep your statement strictly to ONE concise paragraph (3-4 sentences)."
            )
            res_framing = stream_speech_to_ui(framing_prompt, "Presiding Speaker — Opening Framing")
            flow.state.opening_speeches["speaker_framing"] = res_framing
            st.markdown("---")

            # 2. Member Opening Speeches (Cost, Structural, Manufacturing, Maintenance, Sustainability, Risk)
            all_bench_agents = [
                ("cost", "Cost Engineer — CapEx, OpEx & Lifecycle ROI"),
                ("structural", "Structural Engineer — Strength, Safety Factor & Stress"),
                ("manufacturing", "Manufacturing Engineer — Fabrication & Scale"),
                ("maintenance", "Maintenance Engineer — Serviceability & MTTR"),
                ("sustainability", "Sustainability Engineer — Eco-Footprint & Efficiency"),
                ("risk", "Chief Technical Risk Officer — Failure Modes & Hazards"),
            ]

            for aid, role_title in all_bench_agents:
                agent = flow.bench.get(aid)
                if not agent:
                    continue
                prompt = (
                    f"Question Under Review: '{flow.state.proposal}' ({flow.state.category})\n"
                    f"Your Role: {agent.role}\n\n"
                    f"Deliver your opening domain speech. "
                    f"STRICT CONSTRAINT: Your speech MUST be exactly ONE concise paragraph (3-5 sentences). "
                    f"Briefly cover your domain perspective, core empirical facts, logical trade-offs, and final recommendation."
                )
                res = stream_speech_to_ui(prompt, role_title)
                flow.state.opening_speeches[aid] = res
                st.markdown("---")

            # 3. Devil's Advocate Floor Challenge
            da_agent = flow.bench.get("devils_advocate")
            if da_agent:
                speeches_text = "\n\n".join(flow.state.opening_speeches.values())
                prompt = (
                    f"As the Devil's Advocate / Adversarial Auditor, review the opening domain speeches:\n{speeches_text}\n\n"
                    f"Deliver a floor challenge speech. "
                    f"STRICT CONSTRAINT: Your challenge MUST be exactly ONE concise paragraph (3-5 sentences) poking holes in hidden assumptions and trade-off risks."
                )
                res_da = stream_speech_to_ui(prompt, "Devil's Advocate — Floor Challenge")
                flow.state.debate_round_1["devils_advocate_challenge"] = res_da
                st.markdown("---")

            # 4. Risk Synthesis
            risk_agent = flow.bench.get("risk")
            if risk_agent:
                debate_text = "SPEECHES:\n" + "\n".join(flow.state.opening_speeches.values()) + "\nCHALLENGES:\n" + "\n".join(flow.state.debate_round_1.values())
                prompt = (
                    f"Synthesize the overarching technical, financial, and operational risks from the floor debate:\n{debate_text}\n\n"
                    f"STRICT CONSTRAINT: Your synthesis MUST be exactly ONE concise paragraph summarizing primary risk vectors and mitigations."
                )
                res_risk = stream_speech_to_ui(prompt, "Chief Technical Risk Officer — Risk Synthesis")
                flow.state.risk_summary = res_risk
                st.markdown("---")

            # 5. Presiding Speaker Definitive Final Verdict Address
            verdict_prompt = (
                f"You are the Presiding Speaker of the Engineering Review Board.\n"
                f"User Question Under Review: '{flow.state.proposal}' (Category: {flow.state.category})\n\n"
                f"DEBATE TRANSCRIPT & DOMAIN SPEECHES:\n"
                f"Opening Speeches: {flow.state.opening_speeches}\n\n"
                f"Floor Challenges: {flow.state.debate_round_1}\n\n"
                f"Risk Synthesis: {flow.state.risk_summary}\n\n"
                f"TASK:\n"
                f"Deliver your final Speaker Address directly answering the user's question.\n\n"
                f"GUIDELINES:\n"
                f"1. State a clear, definitive recommendation right at the start.\n"
                f"2. Summarize core factual/logical reasons, key trade-offs, and implementation roadmap concisely in 2-3 structured paragraphs."
            )
            verdict_answer = stream_speech_to_ui(verdict_prompt, "Presiding Speaker — Definitive Final Ruling Address")
            flow.state.verdict = verdict_answer
            flow.state.resolution = verdict_answer

            st.session_state["flow"] = flow

            bot_response = (
                f"{verdict_answer}\n\n"
                f"---\n"
                f"*(Note: All member speeches were streamed token-by-token live above!)*"
            )
            st.session_state["messages"].append({"role": "assistant", "content": bot_response})
            st.rerun()

        else:
            flow = st.session_state["flow"]
            with st.spinner("Presiding Speaker analyzing follow-up question..."):
                followup_prompt = (
                    f"User follow-up question: '{user_input}'\n"
                    f"Previous debate context for '{flow.state.proposal}': {flow.state.opening_speeches}\n"
                    f"Previous Speaker verdict: {flow.state.verdict}\n\n"
                    f"Provide a direct, authoritative 2-3 paragraph answer to the user's follow-up question."
                )
                try:
                    answer = run_agent_task(
                        agent=flow.speaker,
                        description=followup_prompt,
                        expected_output="Direct answer to user follow-up question",
                    )
                except Exception as e:
                    answer = (
                        f"Regarding your question *'{user_input}'*:\n\n"
                        f"The parliament evaluated this in relation to *'{flow.state.proposal}'*. "
                        f"All fact and logic comparisons remain recorded in the official verdict."
                    )

            st.session_state["messages"].append({"role": "assistant", "content": answer})
            st.rerun()

# ==============================================================================
# PAGE 2: DELIBERATION TRANSCRIPT
# ==============================================================================
elif nav_page == "Deliberation Transcript":
    st.title("Parliamentary Deliberation & Floor Debate")

    if not st.session_state["proposal_submitted"] or not st.session_state["flow"]:
        st.warning("No active debate transcript available. Please ask a question in the Parliamentary Chatbot first.")
    else:
        flow = st.session_state["flow"]
        st.markdown(f"**Question**: {flow.state.proposal} | **Category**: `{flow.state.category}`")
        st.markdown("---")

        render_collapsible_debate_transcript(
            flow.state.opening_speeches,
            flow.state.debate_round_1,
            flow.state.debate_round_2,
            flow.state.debate_round_3,
            flow.state.risk_summary,
        )

# ==============================================================================
# PAGE 3: ANALYTICS & HANSARD MINUTES
# ==============================================================================
elif nav_page == "Analytics & Hansard Minutes":
    st.title("Parliamentary Fact & Logic Analytics")

    if not st.session_state["proposal_submitted"] or not st.session_state["flow"]:
        st.warning("No active analytics available. Please ask a question in the Parliamentary Chatbot first.")
    else:
        flow = st.session_state["flow"]

        st.markdown("---")
        tab1, tab2, tab3 = st.tabs(
            ["Fact & Logic Radar", "Member Speeches", "Risk Matrix"]
        )

        with tab1:
            render_radar_chart_component(flow.state.opening_speeches, flow.state.weights)

        with tab2:
            render_speech_cards(flow.state.opening_speeches)

        with tab3:
            render_risk_matrix_component()

        st.markdown("---")
        st.subheader("Official Presiding Speaker Verdict")
        st.markdown(flow.state.verdict)

        # Export Center
        minutes = generate_meeting_minutes(
            proposal=flow.state.proposal,
            category=flow.state.category,
            opening_speeches=flow.state.opening_speeches,
            debate_round_1=flow.state.debate_round_1,
            debate_round_2=flow.state.debate_round_2,
            debate_round_3=flow.state.debate_round_3,
            risk_summary=flow.state.risk_summary,
            verdict=flow.state.verdict,
        )
        st.download_button(
            "Download Official Hansard Meeting Minutes (Markdown)",
            data=minutes,
            file_name="hansard_meeting_minutes.md",
            mime="text/markdown",
        )


