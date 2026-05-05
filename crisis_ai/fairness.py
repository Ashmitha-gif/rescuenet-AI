"""
This system demonstrates event-driven multi-agent AI interaction, dynamic negotiation, and explainable decision-making in crisis environments.
"""

def compute_fairness_index(agents):
    satisfactions = [a.satisfaction for a in agents.values()]
    n = len(satisfactions)
    mean = sum(satisfactions) / n if n > 0 else 1
    if mean == 0:
        return 0.0
    total_diff = sum(abs(s1 - s2) for s1 in satisfactions for s2 in satisfactions)
    gini = total_diff / (2 * n * n * mean)
    return round((1 - gini) * 100, 1)


def get_fairness_label(score):
    if score >= 85:
        return "Fair", "🟢", "#27AE60"
    elif score >= 65:
        return "Moderate Inequity", "🟡", "#F39C12"
    elif score >= 45:
        return "Unfair", "🟠", "#E67E22"
    else:
        return "Critically Unfair", "🔴", "#E74C3C"


def get_ethics_flag(agents, fairness_score):
    for name, agent in agents.items():
        if agent.satisfaction < 40:
            return f"⚠️ Ethics Alert: {name} is critically under-resourced at {agent.satisfaction}% satisfaction — risk of imminent service failure and potential triage ethics violation."
    if fairness_score < 50:
        return f"⚠️ Ethics Alert: System Fairness Index is {fairness_score}% — allocation distribution is critically inequitable across agents."
    return None
