# Academic Emperor History Discussion Agent (ADK)

An academic, analytical history discussion agent built with Google's **Agent Development Kit (ADK)**. The system analyzes imperial history (Roman, Byzantine, Chinese dynasties, Holy Roman, Ottoman, Mughal, etc.) from an institutional, socio-economic, and historiographical perspective, backed by a research subagent equipped with the **Google Search** tool.

---

## 📸 Demonstration in Operation (Gemini Enterprise)

| Eastern Imperial Analysis | Historiographical Evaluation |
| :---: | :---: |
| ![Gemini Enterprise Eastern Emperors Analysis](./screen1.png) | ![Gemini Enterprise Justinian I Historiography](./screen2.png) |
| *Deployed agent in Gemini Enterprise evaluating Eastern imperial dynasties* | *Academic synthesis and follow-up analysis in Gemini Enterprise UI* |

---

## 🏛️ Architecture Overview

```mermaid
flowchart TD
    User([💬 User / Scholar Inquiry]) <--> RootAgent[Academic History Coordinator<br><code>academic_emperor_historian</code>]
    
    subgraph Research Subagent & Grounding
        RootAgent -->|Uncertainty / Disputed Chronology| Researcher[Historical Search Researcher<br><code>history_search_researcher</code>]
        RootAgent -->|Need for Academic Depth / Expansion| Researcher
        Researcher -->|Search Grounding| GoogleSearch[(Google Search Tool<br><code>google_search</code>)]
    end
    
    RootAgent -->|Analytical & Historiographical Synthesis| User
```

---

## 🧠 Key Agent Design

### 1. Root Agent: `academic_emperor_historian`
- **Academic & Analytical Perspective**: Treats emperors not through romanticized "great man" tropes, but as institutional figures shaped by fiscal policies, military structures, legal codes, geopolitical shifts, and primary source biases (Tacitus, Suetonius, Sima Qian, Procopius, etc.).
- **Dynamic Routing Triggers**:
  - **Factual Uncertainty**: Automatically routes to the research subagent when questions involve obscure rulers (e.g., Third Century Crisis barracks emperors, short-lived dynasties), contested chronologies, disputed succession battles, or conflicting chronicle traditions.
  - **Conversational Depth & Expansion**: Automatically routes to the research subagent when an immediate answer would be too brief or superficial to satisfy the required academic rigor and analytical depth.

### 2. Subagent: `history_search_researcher`
- **Equipped with**: `google_search` (`from google.adk.tools import google_search`).
- **Function**: Performs targeted queries for grounded historical evidence, dates, administrative edicts, and modern historiographical debates, returning structured findings to the root agent.

---

## 📂 Project Structure

```text
emperor_history_agent/
├── __init__.py          # Exports root_agent and history_search_researcher
├── agent.py             # Agent definitions & routing instructions
├── main.py              # Interactive CLI & Single-Turn Runner
├── tests/
│   ├── conftest.py      # Path configuration for pytest
│   └── test_agent.py    # Unit tests for agent configuration and routing
└── README.md            # Agent documentation
```

---

## 🚀 Usage

### 1. Run Interactive CLI
```bash
./.venv/bin/python emperor_history_agent/main.py
```

### 2. Run Single-Turn Query
```bash
./.venv/bin/python emperor_history_agent/main.py "Analyze the administrative and fiscal reforms of Emperor Diocletian and how they reshaped the late Roman state."
```

### 3. Run Test Suite
```bash
./.venv/bin/pytest emperor_history_agent/tests/
```
