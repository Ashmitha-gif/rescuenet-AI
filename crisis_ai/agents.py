"""
This system demonstrates event-driven multi-agent AI interaction, dynamic negotiation, and explainable decision-making in crisis environments.
"""

import random
from config import AGENT_CONFIGS, DISASTER_MULTIPLIERS

class Agent:
    def __init__(self, name: str):
        cfg = AGENT_CONFIGS[name]
        self.name = name
        self.base_priority = cfg["priority"]
        self.priority = self.base_priority
        self.color = cfg["color"]
        self.light_color = cfg["light_color"]
        self.avatar = cfg["avatar"]
        self.persona = cfg["persona"]
        self.demand = 0.0
        self.allocated = 0.0
        self.urgency = 0.0
        self.satisfaction = 0.0
        self.confidence = 100.0
        self.demand_history = []
        self.allocated_history = []

    @property
    def unmet(self):
        return round(max(0.0, self.demand - self.allocated), 2)

    def compute_urgency(self):
        self.urgency = round(self.demand * self.priority, 2)

    def compute_satisfaction(self):
        self.satisfaction = round((self.allocated / self.demand) * 100, 1) if self.demand > 0 else 100.0

    def compute_confidence(self):
        ratio = self.allocated / self.demand if self.demand > 0 else 1.0
        self.confidence = round(min(ratio, 1.0) * 100, 1)


def initialize_agents() -> dict:
    return {name: Agent(name) for name in ["HospitalBot", "FireBot", "WaterBot"]}


def update_demands(agents: dict, disaster_level: str, step: int, event_spikes: dict = None):
    mult = DISASTER_MULTIPLIERS[disaster_level]
    base = {
        "HospitalBot": (35 + random.uniform(-3, 8)) * mult["hospital"],
        "FireBot":      (25 + random.uniform(-4, 6)) * mult["fire"],
        "WaterBot":     (20 + random.uniform(-5, 3)) * mult["water"],
    }
    for name, agent in agents.items():
        agent.demand = round(base[name], 2)
    if event_spikes:
        for target, spike in event_spikes.items():
            if target in agents:
                agents[target].demand = round(agents[target].demand + spike, 2)
    for agent in agents.values():
        agent.compute_urgency()


def apply_priority_override(agents: dict, event_target: str = None):
    for name, agent in agents.items():
        agent.priority = agent.base_priority
    if event_target and event_target in agents:
        agents[event_target].priority = 12
    for agent in agents.values():
        agent.compute_urgency()
