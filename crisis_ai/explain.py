"""
This system demonstrates event-driven multi-agent AI interaction, dynamic negotiation, and explainable decision-making in crisis environments.
"""

def generate_explanation(agents, reduction_log, disaster_level, coalition_msg=None):
    explanations = {}
    for name, ag in agents.items():
        reasons = []
        if ag.priority > getattr(ag, 'base_priority', ag.priority):
            reasons.append(f"Priority dynamically elevated to {ag.priority}/12 due to active crisis event, leading to increased allocation weight.")
        else:
            reasons.append(f"Priority weight: {ag.priority}/10 — {'highest criticality, life-critical service' if ag.priority == 10 else 'high criticality, emergency operations' if ag.priority >= 9 else 'moderate criticality, infrastructure service'}.")
        if ag.allocated >= ag.demand:
            reasons.append(f"Full demand of {ag.demand} MW satisfied — sufficient supply remained after higher-priority allocations.")
        else:
            reasons.append(f"Demand of {ag.demand} MW partially met — shortfall of {ag.unmet} MW resulted from supply exhaustion after higher-priority allocations.")
        if name in reduction_log:
            reasons.append(f"Negotiation concession applied: {reduction_log[name]}")
        reasons.append(f"Disaster severity level '{disaster_level}' applied stochastic demand scaling multiplier to this agent's base demand.")
        if ag.satisfaction >= 90:
            sat_label = "Excellent — full operational capacity maintained"
        elif ag.satisfaction >= 70:
            sat_label = "Adequate — operations sustainable with minor degradation"
        elif ag.satisfaction >= 50:
            sat_label = "Marginal — significant operational risk, continuous monitoring required"
        else:
            sat_label = "Critical — imminent risk of service failure, immediate intervention warranted"
        reasons.append(f"Allocation satisfaction ratio: {ag.satisfaction}% — {sat_label}.")
        reasons.append(f"Decision confidence score: {ag.confidence}% — derived from the ratio of allocated power to stated demand.")
        explanations[name] = {
            "summary": f"{ag.avatar} {name} received {ag.allocated} MW of {ag.demand} MW demanded (satisfaction: {ag.satisfaction}%).",
            "reasons": reasons,
            "satisfaction": ag.satisfaction,
            "confidence": ag.confidence,
            "coalition_note": coalition_msg
        }
    return explanations
