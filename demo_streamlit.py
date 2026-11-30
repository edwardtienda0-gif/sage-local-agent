import json
from datetime import datetime, timezone
import streamlit as st

st.set_page_config(
    page_title="Sage — Offline AI Operations Sandbox",
    page_icon="⚙️",
    layout="wide",
)

# Initialize session state using Sage's deterministic schema
if "sage_state" not in st.session_state:
    st.session_state.sage_state = {
        "agent_metadata": {
            "name": "Sage",
            "version": "1.2.0",
            "mode": "offline_edge_simulation",
            "local_model": "llama3.2:3b",
            "stt_engine": "faster-whisper-tiny.en",
        },
        "environment": {
            "location_zone": "Workshop_Bay_01",
            "network_status": "offline",
            "power_source": "24V_DC_Battery_Node",
        },
        "active_tasks": [
            {
                "task_id": "OPS-104",
                "title": "Diagnostic teardown & torque spec verification",
                "status": "in_progress",
                "priority": "high",
            },
            {
                "task_id": "OPS-105",
                "title": "Inventory audit: metric sockets & electrical connectors",
                "status": "pending",
                "priority": "medium",
            },
        ],
        "session_metrics": {
            "turns_since_handoff": 14,
            "max_context_threshold": 20,
            "last_checkpoint": "2026-11-30T13:00:00Z",
        },
    }

if "logs" not in st.session_state:
    st.session_state.logs = [
        "[SYSTEM] Loaded state.json and traits.json into local context.",
        "[RAG] Indexed 42 technical manual entries in local ChromaDB.",
    ]

# Header
st.title("⚙️ Sage — Local AI Operations & State Architecture Sandbox")
st.caption(
    "Interactive browser simulation of Sage's 4-tier persistence layer (`state.json`, `handoff.md`, `traits.json`, and local RAG) designed by Edward Anthony Tienda."
)

# Sidebar: Behavioral Traits & Context Guardrails
with st.sidebar:
    st.header("🎛️ `traits.json` Behavioral Weights")
    concise_mode = st.toggle("Hands-Free Concise Mode (< 3 sentences)", value=True)
    verify_first = st.toggle("Strict Pre-Action Verification", value=True)
    max_turns = st.slider("Context Window Reset Threshold (Turns)", 10, 30, 20)
    st.session_state.sage_state["session_metrics"]["max_context_threshold"] = max_turns

    st.divider()
    turns = st.session_state.sage_state["session_metrics"]["turns_since_handoff"]
    st.metric(
        label="Context Window Load",
        value=f"{turns} / {max_turns} turns",
        delta="Handoff Recommended" if turns >= max_turns else "Optimal Window",
        delta_color="inverse" if turns >= max_turns else "normal",
    )

    if st.button("🔄 Trigger `handoff.md` Context Reset", use_container_width=True):
        st.session_state.sage_state["session_metrics"]["turns_since_handoff"] = 0
        st.session_state.sage_state["session_metrics"]["last_checkpoint"] = (
            datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        )
        st.session_state.logs.append(
            "[HANDOFF] Compressed session history into handoff.md and cleared volatile context buffer."
        )
        st.rerun()

# Main 2-Column Layout
col1, col2 = st.columns([1.15, 1])

with col1:
    st.subheader("1. Simulate Operational Voice / Task Command")
    preset_prompt = st.selectbox(
        "Choose a sample field command or write your own below:",
        [
            "Log new task: Inspect alternator bracket clearance on Bay 01 build",
            "Check torque spec for 10mm intake manifold bolts from local manual",
            "Mark task OPS-104 complete and summarize open blockers",
        ],
    )
    user_input = st.text_input("Command Input:", value=preset_prompt)

    if st.button("▶️ Execute Local Routing Pipeline", type="primary"):
        state = st.session_state.sage_state
        state["session_metrics"]["turns_since_handoff"] += 1
        cmd_lower = user_input.lower()

        if "log new task" in cmd_lower:
            new_id = f"OPS-{104 + len(state['active_tasks'])}"
            clean_title = user_input.split(":", 1)[-1].strip()
            state["active_tasks"].append(
                {
                    "task_id": new_id,
                    "title": clean_title,
                    "status": "pending",
                    "priority": "high",
                }
            )
            response = (
                f"Logged `{new_id}` ({clean_title}) to `state.json`."
                if concise_mode
                else f"Acknowledged. Created operational ticket `{new_id}` for '{clean_title}' and persisted updated state to disk."
            )
            route = "State_Mutation_Handler -> state.json"

        elif "complete" in cmd_lower or "ops-104" in cmd_lower:
            for t in state["active_tasks"]:
                if t["task_id"] == "OPS-104":
                    t["status"] = "completed"
            response = (
                "Marked OPS-104 completed. 1 pending task remains in queue."
                if concise_mode
                else "Updated task OPS-104 to `completed` in `state.json`. Remaining active item: OPS-105."
            )
            route = "Task_Status_Updater -> state.json + SQLite"

        else:
            response = (
                "Retrieved local ChromaDB entry: M6/10mm intake bolts spec at 89 in-lbs (10 Nm) in two-pass sequence."
                if concise_mode
                else "Queried local ChromaDB technical index (offline): Standard 10mm head M6 intake bolts require 89 in-lbs (10 Nm), torqued center-outward."
            )
            route = "Local_RAG_Retriever -> ChromaDB (Offline)"

        if verify_first:
            response += " [Verified against active workspace state]"

        st.success(f"**Sage Response:** {response}")
        st.session_state.logs.append(f"[ROUTE: {route}] Input: '{user_input}'")

    st.subheader("2. Generated `handoff.md` Checkpoint Preview")
    completed = [
        t["task_id"]
        for t in st.session_state.sage_state["active_tasks"]
        if t["status"] == "completed"
    ]
    pending = [
        f"{t['task_id']}: {t['title']}"
        for t in st.session_state.sage_state["active_tasks"]
        if t["status"] != "completed"
    ]
    handoff_md = f"""# SAGE SESSION HANDOFF LOG
**Checkpoint:** `{st.session_state.sage_state['session_metrics']['last_checkpoint']}` | **Turns:** `{st.session_state.sage_state['session_metrics']['turns_since_handoff']}/{max_turns}`

### Completed Tasks
{chr(10).join([f"- {c}" for c in completed]) if completed else "- None yet in current window"}

### Active / Pending Queue
{chr(10).join([f"- {p}" for p in pending]) if pending else "- All tasks cleared"}

### Active Behavioral Guardrails
- Concise Workshop TTS: `{concise_mode}`
- Pre-Action State Verification: `{verify_first}`
"""
    st.code(handoff_md, language="markdown")

with col2:
    st.subheader("3. Live Deterministic `state.json`")
    st.json(st.session_state.sage_state)

    st.subheader("4. Execution & Routing Trace")
    for entry in reversed(st.session_state.logs[-6:]):
        st.text(entry)
