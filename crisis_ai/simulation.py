"""
This system demonstrates event-driven multi-agent AI interaction, dynamic negotiation, and explainable decision-making in crisis environments.
"""

def run_negotiation(agents: dict, total_power: float):
    total_demand = sum(a.demand for a in agents.values())
    reduction_log = {}
    if total_demand > total_power:
        wb = agents["WaterBot"]
        reduction = round(wb.demand * 0.20, 2)
        wb.demand = round(wb.demand - reduction, 2)
        reduction_log["WaterBot"] = f"Demand reduced by 20% ({reduction} MW) via monotonic concession protocol — shortage of {round(total_demand - total_power, 1)} MW detected"
        wb.compute_urgency()
        total_demand = sum(a.demand for a in agents.values())
        if total_demand > total_power:
            fb = agents["FireBot"]
            reduction2 = round(fb.demand * 0.10, 2)
            fb.demand = round(fb.demand - reduction2, 2)
            reduction_log["FireBot"] = f"Demand reduced by 10% ({reduction2} MW) — secondary concession to preserve hospital priority"
            fb.compute_urgency()
    sorted_agents = sorted(agents.values(), key=lambda a: a.urgency, reverse=True)
    return sorted_agents, reduction_log


def allocate_resources(sorted_agents: list, total_power: float) -> float:
    remaining = total_power
    for agent in sorted_agents:
        agent.allocated = round(min(agent.demand, remaining), 2)
        remaining = round(remaining - agent.allocated, 2)
        agent.compute_satisfaction()
        agent.compute_confidence()
        agent.demand_history.append(agent.demand)
        agent.allocated_history.append(agent.allocated)
    return remaining


def get_system_status(agents: dict, total_power: float):
    total_unmet = sum(a.unmet for a in agents.values())
    if total_unmet == 0:
        return "🟢 Stable", "All critical systems operating within allocated power capacity."
    elif total_unmet <= total_power * 0.15:
        return "🟡 Critical Load Managed", f"Minor shortfall of {round(total_unmet, 1)} MW resolved via negotiation protocol."
    else:
        return "🔴 System Overloaded", f"Severe power deficit of {round(total_unmet, 1)} MW. Immediate intervention required."


def detect_coalition(agents: dict):
    urgencies = sorted(agents.items(), key=lambda x: x[1].urgency, reverse=True)
    top1, top2, top3 = urgencies[0], urgencies[1], urgencies[2]
    ratio = top1[1].urgency / (top2[1].urgency + 0.001)
    if ratio < 1.4:
        return f"⚡ Coalition Detected: {top1[0]} and {top2[0]} exhibit convergent urgency scores — joint resource pressure is constraining {top3[0]} allocation."
    return None
