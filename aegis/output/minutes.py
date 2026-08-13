"""Meeting minutes and Hansard official record generator for AEGIS Parliamentary Review Board."""

import json
from typing import Dict, Any


def generate_meeting_minutes(
    proposal: str,
    category: str,
    opening_speeches: Dict[str, str],
    debate_round_1: Dict[str, str],
    debate_round_2: Dict[str, str],
    debate_round_3: Dict[str, str],
    risk_summary: str,
    verdict: str,
) -> str:
    """Generate formatted Markdown official Hansard Parliamentary Meeting Minutes."""
    speeches_formatted = "\n\n".join(
        f"### Member: {aid.replace('_', ' ').title()}\n{speech}"
        for aid, speech in opening_speeches.items()
    )

    r1_formatted = "\n\n".join(
        f"**Floor Challenge ({pair})**:\n{speech}"
        for pair, speech in debate_round_1.items()
    ) or "No direct floor challenges recorded."

    r2_formatted = "\n\n".join(
        f"**Rebuttal ({aid.title()})**:\n{speech}"
        for aid, speech in debate_round_2.items()
    ) or "No rebuttals recorded."

    r3_formatted = "\n\n".join(
        f"**Closing Speech ({aid.title()})**:\n{speech}"
        for aid, speech in debate_round_3.items()
    ) or "No closing floor speeches recorded."

    return f"""# 🏛️ AEGIS Engineering Parliament — Official Hansard Meeting Minutes

**Question Under Review**: {proposal}  
**Parliamentary Category**: {category}  

---

## 🗣️ 1. Member Opening Speeches (Reason, Logic & Empirical Facts)
{speeches_formatted}

---

## ⚔️ 2. Parliamentary Debate Floor Logs (3 Debate Rounds)

### Round 1: Fact & Logic Challenges
{r1_formatted}

### Round 2: Rebuttals & Evidence Counter-Proofs
{r2_formatted}

### Round 3: Closing Floor Speeches & Floor Synthesis
{r3_formatted}

---

## ⚠️ 3. Risk Assessment & Operational Hazards
{risk_summary}

---

## 🏛️ 4. Presiding Speaker Verdict & Comparative Judgment
{verdict}
"""

