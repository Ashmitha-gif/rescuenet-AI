"""
This system demonstrates event-driven multi-agent AI interaction, dynamic negotiation, and explainable decision-making in crisis environments.
"""

from config import CRISIS_EVENTS

def apply_crisis_event(event_name):
    if event_name not in CRISIS_EVENTS:
        return {}
    event = CRISIS_EVENTS[event_name]
    return {event["target"]: event["demand_spike"]}

def get_event_description(event_name):
    return CRISIS_EVENTS.get(event_name, {}).get("description", "")
