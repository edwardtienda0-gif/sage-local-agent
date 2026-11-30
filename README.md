# Sage — Offline Voice-Enabled AI Operations Assistant

A 100% local, privacy-first AI operations and workshop assistant built in Python. Designed to provide hands-free troubleshooting retrieval, task tracking, and persistent cross-session memory without cloud APIs or internet connectivity.

---

## 1. Operational Problem & Scope
In workshop, field, and small-business environments, cloud-dependent AI tools introduce latency, recurring API costs, and connectivity bottlenecks. **Sage** solves this by running the entire voice, reasoning, and memory stack locally on standard consumer/edge hardware.

* **Primary Use Cases:** Hands-free technical retrieval, multi-step task logging, and structured session handoffs.
* **Excluded Scope:** Not designed for cloud-scale multi-tenant SaaS or autonomous physical actuation without human confirmation.

---

## 2. System Architecture & 4-Tier Memory Design
Unlike stateless chat wrappers, Sage maintains operational continuity across sessions using four distinct persistence layers:

1. **`handoff.md` (Session Continuity):** Structured plain-text protocol summarizing active objectives, completed steps, and open blockers at session boundaries.
2. **`state.json` (Deterministic Operational State):** Tracks live task status, active tools/assets, and environment variables.
3. **`traits.json` (Behavioral Routing):** Lightweight configuration weights governing response conciseness, protocol style, and verification checks.
4. **`ChromaDB` + `SQLite` (Semantic & Episodic Recall):** Stores past troubleshooting logs and reference notes for local Retrieval-Augmented Generation (RAG).

### Single-Request Execution Flow
`Microphone Input` ➔ `faster-whisper (int8 CPU STT)` ➔ `Context Loader (state.json + handoff.md + ChromaDB query)` ➔ `Ollama (Llama 3.2 3B Instruct)` ➔ `State Updater + TTS Audio / GUI Output`

---

## 3. Tech Stack
* **Language & UI:** Python 3.11+, `customtkinter` (desktop GUI), `Streamlit` (web sandbox)
* **Local Inference & Audio:** Ollama (`llama3.2:3b`), `faster-whisper` (`tiny.en`), native TTS / Piper
* **Storage & Retrieval:** `ChromaDB`, `SQLite3`, JSON, Markdown

---

## 4. Engineering Trade-Offs & Lessons Learned
* **Context Window vs. Local Latency:** Running a quantized 3B model locally keeps response latency low on CPU/unified memory, but large conversation histories degrade instruction adherence. Implementing structured `handoff.md` resets kept context sharp without losing operational state.
* **Edge Hardware Target:** Architected with low memory overhead to transition cleanly from a macOS development environment to a headless 1-liter mini-PC (Dell OptiPlex Micro) edge node.

---

## 5. Quickstart (Local Demo)
1. Install [Ollama](https://ollama.com/) and pull the local model:
   ```bash
   ollama pull llama3.2:3b
