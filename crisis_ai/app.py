"""
This system demonstrates event-driven multi-agent AI interaction, dynamic negotiation, and explainable decision-making in crisis environments.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime

from agents import initialize_agents, update_demands, apply_priority_override
from simulation import run_negotiation, allocate_resources, get_system_status, detect_coalition
from communication import generate_full_conversation, generate_user_bot_reply
from explain import generate_explanation
from fairness import compute_fairness_index, get_fairness_label, get_ethics_flag
from events import apply_crisis_event, get_event_description
from config import AGENT_CONFIGS, CRISIS_EVENTS, ANTHROPIC_API_KEY

st.set_page_config(
    page_title="Crisis AI — Multi-Agent Resource Command",
    page_icon="🚨",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
* { box-sizing: border-box; }

.masthead {
    background: linear-gradient(135deg, #0D1117 0%, #161B22 100%);
    border: 1px solid #30363D;
    border-radius: 12px;
    padding: 20px 28px;
    margin-bottom: 20px;
    text-align: center;
}
.masthead h1 {
    color: #E74C3C;
    font-size: 28px;
    font-weight: 700;
    margin: 0 0 6px 0;
    letter-spacing: 1px;
}
.masthead p {
    color: #8B949E;
    font-size: 14px;
    margin: 0;
}

.chat-outer {
    background: #0D1117;
    border: 1px solid #30363D;
    border-radius: 12px;
    padding: 16px;
}
.chat-header {
    color: #2ECC71;
    font-weight: 700;
    font-size: 14px;
    margin-bottom: 12px;
    display: flex;
    align-items: center;
    gap: 8px;
}
.live-dot {
    width: 8px;
    height: 8px;
    background: #2ECC71;
    border-radius: 50%;
    display: inline-block;
    animation: blink 1.2s infinite;
}
@keyframes blink { 0%,100%{opacity:1} 50%{opacity:0.15} }

.chat-scroll {
    height: 600px;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: 14px;
    padding-right: 4px;
}
.chat-scroll::-webkit-scrollbar { width: 4px; }
.chat-scroll::-webkit-scrollbar-track { background: #0D1117; }
.chat-scroll::-webkit-scrollbar-thumb { background: #30363D; border-radius: 4px; }

.msg-row-right { display: flex; flex-direction: column; align-items: flex-end; }
.msg-row-left  { display: flex; flex-direction: column; align-items: flex-start; }

.agent-label {
    font-size: 12px;
    font-weight: 700;
    margin-bottom: 4px;
    letter-spacing: 0.5px;
}

.bubble {
    max-width: 85%;
    padding: 12px 18px;
    border-radius: 18px;
    font-size: 15px;
    line-height: 1.55;
    color: #FFFFFF;
    position: relative;
    word-wrap: break-word;
}
.bubble-hospital { background: #C0392B; border-radius: 18px 18px 4px 18px; }
.bubble-fire     { background: #D35400; border-radius: 18px 18px 18px 4px; }
.bubble-water    { background: #1F618D; border-radius: 18px 18px 18px 4px; }

.msg-meta {
    font-size: 11px;
    color: #6E7681;
    margin-top: 4px;
    display: flex;
    gap: 8px;
}
.round-badge {
    font-size: 10px;
    background: #21262D;
    color: #8B949E;
    border-radius: 6px;
    padding: 2px 6px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.4px;
}

.agent-card {
    background: #161B22;
    border: 1px solid #30363D;
    border-radius: 10px;
    padding: 14px 16px;
    margin-bottom: 12px;
}
.agent-card-title {
    font-size: 16px;
    font-weight: 700;
    margin-bottom: 10px;
}
.metric-row {
    display: flex;
    gap: 8px;
    margin-bottom: 10px;
}
.metric-mini {
    flex: 1;
    background: #0D1117;
    border-radius: 6px;
    padding: 7px 10px;
    text-align: center;
}
.metric-mini-label { font-size: 11px; color: #6E7681; margin-bottom: 2px; }
.metric-mini-val   { font-size: 16px; font-weight: 700; color: #E6EDF3; }

.progress-wrap { margin: 8px 0; }
.progress-label { font-size: 12px; color: #8B949E; margin-bottom: 4px; }
.progress-bar-bg { background: #21262D; border-radius: 6px; height: 10px; overflow: hidden; }
.progress-bar-fill { height: 10px; border-radius: 6px; transition: width 0.5s; }

.status-badge {
    display: inline-block;
    font-size: 12px;
    font-weight: 600;
    padding: 3px 10px;
    border-radius: 12px;
    margin-top: 6px;
}

.kpi-card {
    background: #161B22;
    border: 1px solid #30363D;
    border-radius: 10px;
    padding: 16px;
    text-align: center;
}
.kpi-label { font-size: 12px; color: #6E7681; margin-bottom: 6px; font-weight: 600; letter-spacing: 0.4px; text-transform: uppercase; }
.kpi-value { font-size: 32px; font-weight: 700; color: #E6EDF3; }

.explain-card {
    background: #161B22;
    border-left: 4px solid;
    border-radius: 0 8px 8px 0;
    padding: 14px 16px;
    margin-bottom: 10px;
}
.explain-summary { font-size: 15px; font-weight: 600; color: #E6EDF3; margin-bottom: 10px; }
.explain-reason  { font-size: 13.5px; color: #8B949E; margin-bottom: 5px; padding-left: 10px; border-left: 2px solid #30363D; }

.ethics-alert {
    background: #3D1A1A;
    border: 1px solid #E74C3C;
    border-radius: 8px;
    padding: 12px 16px;
    color: #E74C3C;
    font-size: 14px;
    font-weight: 600;
    margin-top: 12px;
}
.coalition-box {
    background: #1A2744;
    border: 1px solid #2980B9;
    border-radius: 8px;
    padding: 10px 14px;
    color: #85C1E9;
    font-size: 13.5px;
    margin-top: 10px;
}
.crisis-banner {
    background: #3D1A1A;
    border: 1px solid #E74C3C;
    border-radius: 8px;
    padding: 12px 16px;
    color: #E74C3C;
    font-size: 14px;
    font-weight: 700;
    margin-bottom: 14px;
    text-align: center;
    animation: flashborder 1s infinite;
}
@keyframes flashborder { 0%,100%{border-color:#E74C3C} 50%{border-color:#922B21} }

.setup-card {
    background: #161B22;
    border: 1px solid #30363D;
    border-radius: 12px;
    padding: 40px;
    max-width: 600px;
    margin: 40px auto;
}
.setup-card h2 { color: #E74C3C; font-size: 24px; margin-bottom: 16px; text-align: center; }
.setup-card p { color: #8B949E; font-size: 15px; line-height: 1.6; text-align: center; margin-bottom: 30px; }

.section-title {
    font-size: 15px;
    font-weight: 700;
    color: #8B949E;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    margin: 24px 0 16px 0;
    padding-bottom: 8px;
    border-bottom: 1px solid #21262D;
}
</style>
""", unsafe_allow_html=True)

if "page"         not in st.session_state: st.session_state.page = "setup"
if "agents"       not in st.session_state: st.session_state.agents = initialize_agents()
if "step"         not in st.session_state: st.session_state.step = 0
if "chat_log"     not in st.session_state: st.session_state.chat_log = []
if "history"      not in st.session_state: st.session_state.history = []
if "explanations" not in st.session_state: st.session_state.explanations = {}
if "fairness"     not in st.session_state: st.session_state.fairness = 100.0
if "ethics_flag"  not in st.session_state: st.session_state.ethics_flag = None
if "coalition"    not in st.session_state: st.session_state.coalition = None
if "status"       not in st.session_state: st.session_state.status = ("🟢 Stable", "")
if "reduction_log" not in st.session_state: st.session_state.reduction_log = {}

if ANTHROPIC_API_KEY == "YOUR_API_KEY_HERE":
    st.warning("⚠️ Anthropic API key not set in config.py — falling back to template responses.")

st.markdown("""
<div class="masthead">
  <h1>🚨 CRISIS RESOURCE ALLOCATION — AI COMMAND CENTRE</h1>
  <p>Multi-Agent System · LLM-Driven Negotiation · Explainable AI · Priority Adaptation</p>
</div>
""", unsafe_allow_html=True)

if st.session_state.page == "setup":
    st.markdown('<div class="setup-card">', unsafe_allow_html=True)
    st.markdown('<h2>Initialise Crisis Simulation</h2>', unsafe_allow_html=True)
    st.markdown('<p>Configure the initial parameters of the disaster scenario to begin the multi-agent AI negotiation.</p>', unsafe_allow_html=True)
    
    st.session_state.total_power = st.slider("Total Available Power (MW)", 50, 500, 200, 5)
    st.session_state.disaster_level = st.selectbox("Disaster Severity Level", ["Low", "Medium", "High"], index=1)
    
    event_options = ["— None —"] + list(CRISIS_EVENTS.keys())
    st.session_state.active_event = st.selectbox("Select Active Crisis Event", event_options)
    
    st.markdown('<br>', unsafe_allow_html=True)
    if st.button("ENTER SIMULATION", use_container_width=True, type="primary"):
        st.session_state.page = "dashboard"
        st.rerun()
        
    st.markdown('</div>', unsafe_allow_html=True)

elif st.session_state.page == "dashboard":
    with st.sidebar:
        st.markdown("### ⚙️ Simulation Controls")
        st.caption("Update parameters for the next step")
        st.session_state.total_power = st.slider("Total Available Power (MW)", 50, 500, st.session_state.total_power, 5)
        st.session_state.disaster_level = st.selectbox("Disaster Severity Level", ["Low", "Medium", "High"], index=["Low", "Medium", "High"].index(st.session_state.disaster_level))
        
        event_options = ["— None —"] + list(CRISIS_EVENTS.keys())
        st.session_state.active_event = st.selectbox("Active Crisis Event", event_options, index=event_options.index(st.session_state.active_event))
        
        st.divider()
        run_clicked = st.button("▶ Run Next Step", use_container_width=True, type="primary")
        st.caption(f"Simulation Step: {st.session_state.step}")
        if st.button("Restart Simulation", use_container_width=True):
            st.session_state.clear()
            st.rerun()

    if run_clicked:
        event_spikes = {}
        event_target = None
        if st.session_state.active_event != "— None —":
            event_spikes = apply_crisis_event(st.session_state.active_event)
            if event_spikes:
                event_target = list(event_spikes.keys())[0]

        with st.status("Running Simulation Step...", expanded=True) as status:
            st.write("📈 Updating dynamic demand models...")
            update_demands(st.session_state.agents, st.session_state.disaster_level, st.session_state.step, event_spikes)
            
            st.write("⚡ Applying priority overrides based on crisis events...")
            apply_priority_override(st.session_state.agents, event_target)
            
            st.write("🤖 AI agents are negotiating...")
            sorted_agents, reduction_log = run_negotiation(st.session_state.agents, st.session_state.total_power)
            
            st.write("📊 Final allocation decision in progress...")
            remaining = allocate_resources(sorted_agents, st.session_state.total_power)
            coalition_msg = detect_coalition(st.session_state.agents)

            conversation = generate_full_conversation(
                st.session_state.agents, st.session_state.disaster_level, st.session_state.total_power,
                reduction_log, st.session_state.step, st.session_state.active_event if st.session_state.active_event != "— None —" else None
            )

            timestamp_base = datetime.now()
            for i, (bot_name, message, round_label) in enumerate(conversation):
                from datetime import timedelta
                ts = (timestamp_base + timedelta(seconds=i*3)).strftime("%H:%M:%S")
                st.session_state.chat_log.append((bot_name, message, ts, round_label))

            st.session_state.explanations = generate_explanation(
                st.session_state.agents, reduction_log, st.session_state.disaster_level, coalition_msg
            )
            st.session_state.fairness = compute_fairness_index(st.session_state.agents)
            st.session_state.ethics_flag = get_ethics_flag(st.session_state.agents, st.session_state.fairness)
            st.session_state.coalition = coalition_msg
            st.session_state.status = get_system_status(st.session_state.agents, st.session_state.total_power)
            st.session_state.reduction_log = reduction_log

            st.session_state.history.append({
                "step": st.session_state.step,
                "HospitalBot_demand": st.session_state.agents["HospitalBot"].demand,
                "HospitalBot_alloc":  st.session_state.agents["HospitalBot"].allocated,
                "FireBot_demand":     st.session_state.agents["FireBot"].demand,
                "FireBot_alloc":      st.session_state.agents["FireBot"].allocated,
                "WaterBot_demand":    st.session_state.agents["WaterBot"].demand,
                "WaterBot_alloc":     st.session_state.agents["WaterBot"].allocated,
                "fairness":           st.session_state.fairness,
            })

            st.session_state.step += 1
            status.update(label="Simulation Step Complete", state="complete", expanded=False)

    if st.session_state.active_event != "— None —":
        desc = get_event_description(st.session_state.active_event)
        st.markdown(f'<div class="crisis-banner">🚨 ACTIVE: {st.session_state.active_event}<br><small>{desc}</small><br>⚡ Priority dynamically adjusted due to crisis event</div>', unsafe_allow_html=True)

    agents = st.session_state.agents
    total_demand = round(sum(a.demand for a in agents.values()), 1)
    shortage = round(max(0, total_demand - st.session_state.total_power), 1)
    status_label, status_msg = st.session_state.status

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f'<div class="kpi-card"><div class="kpi-label">Total Power (MW)</div><div class="kpi-value">{st.session_state.total_power}</div></div>', unsafe_allow_html=True)
    with col2:
        demand_color = "#E74C3C" if total_demand > st.session_state.total_power else "#2ECC71"
        st.markdown(f'<div class="kpi-card"><div class="kpi-label">Total Demand (MW)</div><div class="kpi-value" style="color:{demand_color}">{total_demand}</div></div>', unsafe_allow_html=True)
    with col3:
        shortage_color = "#E74C3C" if shortage > 0 else "#2ECC71"
        st.markdown(f'<div class="kpi-card"><div class="kpi-label">Power Shortage (MW)</div><div class="kpi-value" style="color:{shortage_color}">{shortage}</div></div>', unsafe_allow_html=True)
    with col4:
        st.markdown(f'<div class="kpi-card"><div class="kpi-label">System Status</div><div class="kpi-value" style="font-size:18px;padding-top:10px;">{status_label}</div></div>', unsafe_allow_html=True)

    st.markdown('<div class="section-title">🎙️ Ask Any AI Agent</div>', unsafe_allow_html=True)
    bot_col1, bot_col2, bot_col3 = st.columns([1, 4, 1])
    with bot_col1:
        selected_bot = st.selectbox("Select Agent", ["HospitalBot", "FireBot", "WaterBot"], label_visibility="collapsed")
    with bot_col2:
        user_query = st.text_input("Ask a question", placeholder="e.g., Why do you need power?", label_visibility="collapsed")
    with bot_col3:
        ask_btn = st.button("Send", use_container_width=True)
        
    if ask_btn and user_query.strip():
        with st.spinner(f"Waiting for {selected_bot} to respond..."):
            reply = generate_user_bot_reply(selected_bot, user_query, agents, st.session_state.disaster_level)
            timestamp = datetime.now().strftime("%H:%M:%S")
            st.session_state.chat_log.append(("User", user_query, timestamp, "Q&A"))
            st.session_state.chat_log.append((selected_bot, reply, timestamp, "Q&A"))

    tab1, tab2, tab3 = st.tabs(["💬 LIVE AI CHAT", "📊 ANALYTICS", "🧠 EXPLAINABILITY"])

    with tab1:
        col_chat1, col_chat2 = st.columns([1, 2])
        with col_chat1:
            st.markdown('<div class="section-title">Agent Operational Status</div>', unsafe_allow_html=True)
            for name, agent in agents.items():
                sat = agent.satisfaction
                bar_color = "#27AE60" if sat >= 80 else "#F39C12" if sat >= 50 else "#E74C3C"
                conf_color = "#27AE60" if agent.confidence >= 80 else "#F39C12" if agent.confidence >= 50 else "#E74C3C"
                st.markdown(f"""
                <div class="agent-card">
                  <div class="agent-card-title" style="color:{agent.color}">{agent.avatar} {name}</div>
                  <div class="metric-row">
                    <div class="metric-mini"><div class="metric-mini-label">Demand</div><div class="metric-mini-val">{agent.demand}</div></div>
                    <div class="metric-mini"><div class="metric-mini-label">Allocated</div><div class="metric-mini-val" style="color:{agent.color}">{agent.allocated}</div></div>
                    <div class="metric-mini"><div class="metric-mini-label">Unmet</div><div class="metric-mini-val" style="color:{'#E74C3C' if agent.unmet > 0 else '#2ECC71'}">{agent.unmet}</div></div>
                  </div>
                  <div class="progress-wrap">
                    <div class="progress-label">Satisfaction — {sat}%</div>
                    <div class="progress-bar-bg"><div class="progress-bar-fill" style="width:{sat}%;background:{bar_color}"></div></div>
                  </div>
                  <div style="display:flex;gap:8px;margin-top:8px;flex-wrap:wrap;">
                    <span class="status-badge" style="background:#21262D;color:#8B949E">Priority {agent.priority}/12</span>
                    <span class="status-badge" style="background:#21262D;color:#8B949E">Urgency {agent.urgency}</span>
                  </div>
                </div>
                """, unsafe_allow_html=True)

        with col_chat2:
            st.markdown('<div class="section-title">Live AI Negotiation Feed</div>', unsafe_allow_html=True)
            
            bubble_map = {
                "HospitalBot": ("bubble-hospital", "msg-row-right"),
                "FireBot":     ("bubble-fire",     "msg-row-left"),
                "WaterBot":    ("bubble-water",    "msg-row-left"),
                "User":        ("bubble-water",    "msg-row-right")
            }
            
            messages_html = ""
            for bot_name, message, ts, round_label in st.session_state.chat_log[-40:]:
                if bot_name == "User":
                    avatar = "👤"
                    color = "#2ECC71"
                    bubble_class = "bubble"
                    row_class = "msg-row-right"
                    bg_color = "background: #34495E; border-radius: 18px 18px 4px 18px;"
                else:
                    bubble_class, row_class = bubble_map.get(bot_name, ("bubble-water", "msg-row-left"))
                    avatar = AGENT_CONFIGS[bot_name]["avatar"]
                    color  = AGENT_CONFIGS[bot_name]["color"]
                    bg_color = ""
                    
                style_attr = f'style="{bg_color}"' if bg_color else ""
                
                messages_html += f"""
                <div class="{row_class}">
                  <div class="agent-label" style="color:{color}">{avatar} {bot_name}</div>
                  <div class="bubble {bubble_class}" {style_attr}>{message}
                    <div class="msg-meta">
                      <span class="round-badge">{round_label}</span>
                      <span>{ts}</span>
                    </div>
                  </div>
                </div>"""
            
            st.markdown(f"""
            <div class="chat-outer">
              <div class="chat-header"><span class="live-dot"></span> LIVE AI NEGOTIATION FEED — Step {st.session_state.step}</div>
              <div class="chat-scroll" id="chatscroll">{messages_html}</div>
            </div>
            <script>
              var el = document.getElementById('chatscroll');
              if(el) el.scrollTop = el.scrollHeight;
            </script>
            """, unsafe_allow_html=True)

    with tab2:
        col_chart1, col_chart2 = st.columns(2)
        with col_chart1:
            st.markdown('<div class="section-title">Demand vs Allocated</div>', unsafe_allow_html=True)
            agent_names  = list(agents.keys())
            demands      = [a.demand for a in agents.values()]
            allocations  = [a.allocated for a in agents.values()]
            light_colors = [AGENT_CONFIGS[n]["light_color"] for n in agent_names]
            agent_colors = [AGENT_CONFIGS[n]["color"] for n in agent_names]

            bar_fig = go.Figure(data=[
                go.Bar(name="Demand",    x=agent_names, y=demands,     marker_color=light_colors, marker_line_width=0),
                go.Bar(name="Allocated", x=agent_names, y=allocations, marker_color=agent_colors,  marker_line_width=0),
            ])
            bar_fig.update_layout(
                barmode="group", height=350,
                margin=dict(t=10, b=30, l=30, r=10),
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#8B949E", size=13),
                legend=dict(font=dict(color="#8B949E", size=12), bgcolor="rgba(0,0,0,0)", orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                xaxis=dict(gridcolor="#21262D"), yaxis=dict(gridcolor="#21262D", title="Power (MW)")
            )
            st.plotly_chart(bar_fig, use_container_width=True, key=f"bar_{st.session_state.step}")
            
        with col_chart2:
            st.markdown('<div class="section-title">Satisfaction Metrics</div>', unsafe_allow_html=True)
            gauge_fig = go.Figure()
            for i, (name, agent) in enumerate(agents.items()):
                gauge_fig.add_trace(go.Indicator(
                    mode="gauge+number",
                    value=agent.satisfaction,
                    domain={'x': [0.1, 0.9], 'y': [0.1 + (i*0.3), 0.3 + (i*0.3)]},
                    title={"text": f"{agent.avatar} {name}", "font": {"size": 14, "color": "#8B949E"}},
                    number={"suffix": "%", "font": {"size": 20, "color": agent.color}},
                    gauge={
                        "axis": {"range": [0, 100], "tickcolor": "#30363D", "tickfont": {"color": "#6E7681"}},
                        "bar": {"color": agent.color, "thickness": 0.25},
                        "bgcolor": "#161B22",
                        "borderwidth": 0,
                        "steps": [
                            {"range": [0,  40], "color": "#2D1515"},
                            {"range": [40, 70], "color": "#2D2415"},
                            {"range": [70,100], "color": "#152D1E"},
                        ],
                        "threshold": {"line": {"color": "#2ECC71", "width": 2}, "value": 80}
                    }
                ))
            gauge_fig.update_layout(height=350, margin=dict(t=20, b=20, l=20, r=20), paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(gauge_fig, use_container_width=True, key=f"multi_gauge_{st.session_state.step}")

        if st.session_state.step > 1:
            st.markdown('<div class="section-title">Resource Allocation Timeline</div>', unsafe_allow_html=True)
            history = st.session_state.history
            steps = [h["step"] for h in history]
            timeline_fig = go.Figure()
            for name in ["HospitalBot", "FireBot", "WaterBot"]:
                color = AGENT_CONFIGS[name]["color"]
                avatar = AGENT_CONFIGS[name]["avatar"]
                timeline_fig.add_trace(go.Scatter(
                    x=steps, y=[h[f"{name}_alloc"] for h in history],
                    name=f"{avatar} {name} Allocated",
                    line=dict(color=color, width=3),
                    mode="lines+markers"
                ))
            timeline_fig.update_layout(
                height=300, margin=dict(t=10, b=40, l=50, r=20),
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#8B949E", size=12),
                legend=dict(font=dict(color="#8B949E", size=12), bgcolor="rgba(0,0,0,0)"),
                xaxis=dict(title="Simulation Step", gridcolor="#21262D", title_font_color="#6E7681"),
                yaxis=dict(title="Power (MW)",      gridcolor="#21262D", title_font_color="#6E7681")
            )
            st.plotly_chart(timeline_fig, use_container_width=True, key=f"timeline_{st.session_state.step}")

    with tab3:
        st.markdown('<div class="section-title">Explainable AI — Decision Rationale</div>', unsafe_allow_html=True)
        for name, expl in st.session_state.explanations.items():
            agent_color = AGENT_CONFIGS[name]["color"]
            reasons_html = "".join([f'<div class="explain-reason">• {r}</div>' for r in expl["reasons"]])
            sat = expl["satisfaction"]
            sat_color = "#27AE60" if sat >= 80 else "#F39C12" if sat >= 50 else "#E74C3C"
            st.markdown(f"""
            <div class="explain-card" style="border-left-color:{agent_color}; margin-bottom: 20px;">
              <div class="explain-summary">{expl['summary']}</div>
              {reasons_html}
              <div style="margin-top:10px;display:flex;gap:8px;flex-wrap:wrap;">
                <span class="status-badge" style="background:{sat_color}22;color:{sat_color}">Satisfaction {sat}%</span>
                <span class="status-badge" style="background:#21262D;color:#8B949E">Confidence {expl['confidence']}%</span>
              </div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown('<div class="section-title">System Fairness Metrics</div>', unsafe_allow_html=True)
        fairness_score = st.session_state.fairness
        fair_label, fair_emoji, fair_color = get_fairness_label(fairness_score)
        
        st.markdown(f'<div style="font-size:20px;margin-bottom:10px">{fair_emoji} <strong style="color:{fair_color}">{fair_label}</strong> — System Fairness Index: {fairness_score}%</div>', unsafe_allow_html=True)

        if st.session_state.ethics_flag:
            st.markdown(f'<div class="ethics-alert">{st.session_state.ethics_flag}</div>', unsafe_allow_html=True)
        if st.session_state.coalition:
            st.markdown(f'<div class="coalition-box">{st.session_state.coalition}</div>', unsafe_allow_html=True)
        if st.session_state.reduction_log:
            st.markdown('<div class="section-title" style="margin-top:20px">Negotiation Audit Log</div>', unsafe_allow_html=True)
            for agent_name, log_msg in st.session_state.reduction_log.items():
                color = AGENT_CONFIGS[agent_name]["color"]
                st.markdown(f'<div style="border-left:3px solid {color};background:#161B22;padding:10px 14px;border-radius:0 6px 6px 0;font-size:14px;color:#8B949E;margin-bottom:8px"><strong style="color:{color}">{agent_name}</strong><br>{log_msg}</div>', unsafe_allow_html=True)
