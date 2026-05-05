"""
This system demonstrates event-driven multi-agent AI interaction, dynamic negotiation, and explainable decision-making in crisis environments.
"""

import anthropic
import random
from config import ANTHROPIC_API_KEY, MODEL_NAME, AGENT_CONFIGS, BOT_FALLBACKS

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)


def generate_bot_message(speaker_name, conversation_history, situation_context, agent_stats):
    persona = AGENT_CONFIGS[speaker_name]["persona"]
    system_prompt = f"""{persona}

CURRENT OPERATIONAL CONTEXT:
{situation_context}

YOUR CURRENT QUANTITATIVE STATE:
- Power demand: {agent_stats[speaker_name]['demand']} MW
- Power allocated: {agent_stats[speaker_name]['allocated']} MW
- Satisfaction ratio: {agent_stats[speaker_name]['satisfaction']}%
- Urgency score: {agent_stats[speaker_name]['urgency']}

PEER AGENT STATES:
{chr(10).join([f"- {n}: demand={s['demand']} MW, allocated={s['allocated']} MW, satisfaction={s['satisfaction']}%" for n, s in agent_stats.items() if n != speaker_name])}

Respond as {speaker_name} in this multi-agent crisis negotiation. Be specific. Cite your numbers. Negotiate authentically in character. 2-4 sentences maximum. No bullet points."""

    messages = conversation_history.copy()
    messages.append({"role": "user", "content": f"It is {speaker_name}'s turn to speak. What does {speaker_name} say?"})

    try:
        response = client.messages.create(
            model=MODEL_NAME,
            max_tokens=200,
            system=system_prompt,
            messages=messages
        )
        reply = response.content[0].text.strip()
    except Exception:
        reply = random.choice(BOT_FALLBACKS[speaker_name])

    conversation_history.append({"role": "user", "content": f"It is {speaker_name}'s turn to speak. What does {speaker_name} say?"})
    conversation_history.append({"role": "assistant", "content": reply})
    return reply


def generate_full_conversation(agents, disaster_level, total_power, reduction_log, step, crisis_event=None):
    agent_stats = {
        name: {
            "demand": agent.demand,
            "allocated": agent.allocated,
            "satisfaction": agent.satisfaction,
            "urgency": agent.urgency
        }
        for name, agent in agents.items()
    }

    total_demand = sum(a.demand for a in agents.values())
    shortage = max(0, total_demand - total_power)

    situation_context = f"""Disaster Severity Level: {disaster_level}
Total Available Power: {total_power} MW
Aggregate Agent Demand: {round(total_demand, 1)} MW
Computed Power Shortage: {round(shortage, 1)} MW
Simulation Step Index: {step}
Active Crisis Event: {crisis_event if crisis_event else "None"}
Negotiation Concessions Applied This Cycle: {reduction_log if reduction_log else "None"}"""

    if crisis_event:
        situation_context += f"\n\nCRITICAL ALERT: A crisis event has just been triggered — {crisis_event}. All agents must acknowledge and respond to this event in their statements."

    conversation_history = []
    messages_out = []

    round1_context = situation_context + "\n\nROUND 1 — OPENING DECLARATIONS: State your current demand, justification, and initial negotiation position clearly and with domain-specific evidence."
    for bot in ["HospitalBot", "FireBot", "WaterBot"]:
        msg = generate_bot_message(bot, conversation_history, round1_context, agent_stats)
        messages_out.append((bot, msg, "Round 1"))

    round2_context = situation_context + "\n\nROUND 2 — ADVERSARIAL NEGOTIATION: You have heard your peer agents' statements. Respond directly to what they said. Negotiate, push back, propose concessions, or hold your ground. Reference specific numbers."
    for bot in ["FireBot", "WaterBot", "HospitalBot"]:
        msg = generate_bot_message(bot, conversation_history, round2_context, agent_stats)
        messages_out.append((bot, msg, "Round 2"))

    round3_context = situation_context + "\n\nROUND 3 — RESOLUTION STATEMENTS: Issue your final acceptance, conditional acceptance, or formal objection to the allocation outcome. State what you will do with the power you have received."
    for bot in ["WaterBot", "HospitalBot", "FireBot"]:
        msg = generate_bot_message(bot, conversation_history, round3_context, agent_stats)
        messages_out.append((bot, msg, "Round 3"))

    return messages_out


def generate_user_bot_reply(bot_name, user_message, agents, disaster_level):
    persona = AGENT_CONFIGS[bot_name]["persona"]
    agent = agents[bot_name]
    system_prompt = f"""{persona}
A judge or operator is directly addressing you. Respond in full character as {bot_name}.
Your current power demand is {agent.demand} MW. You were allocated {agent.allocated} MW.
Satisfaction ratio: {agent.satisfaction}%. Disaster level: {disaster_level}.
Be specific, authentic, and in character. Maximum 3 sentences."""
    try:
        response = client.messages.create(
            model=MODEL_NAME,
            max_tokens=150,
            system=system_prompt,
            messages=[{"role": "user", "content": user_message}]
        )
        return response.content[0].text.strip()
    except Exception:
        return random.choice(BOT_FALLBACKS[bot_name])
