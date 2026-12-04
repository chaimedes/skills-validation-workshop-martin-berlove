# ADK Roman Emperors Discussion Agent (Real & Fictional)

A multi-agent Roman history and alternate-history discussion system built using Google's **Agent Development Kit (ADK)**. The system enables users to explore and discuss authentic historical Roman Emperors alongside realistic, fictional Roman Emperors from archival text files.

---

## 📸 Demonstration in Operation

| Real Emperor Query (Search Grounding) | Fictional Emperor Query (RAG Retrieval) |
| :---: | :---: |
| ![Real Emperor Query via Google Search](./screen1.png) | ![Fictional Emperor Query via RAG](./screen2.png) |
| *Coordinator routes real history query to `real_emperor_researcher` (Google Search)* | *Coordinator routes fictional history query to `fictional_emperor_researcher` (RAG)* |

---

## 🏛️ Architecture Overview

```mermaid
flowchart TD
    User([💬 User Question]) <--> Coordinator[Roman Emperor Coordinator Root Agent]
    
    subgraph Multi-Agent Tools & Subagents
        Coordinator -->|Real History Queries| RealResearcher[Real Emperor Researcher Subagent]
        RealResearcher -->|Search Grounding| GoogleSearch[(Google Search Tool)]
        
        Coordinator -->|Fictional Archive Queries| FakeResearcher[Fictional Emperor Researcher Subagent]
        FakeResearcher -->|RAG Retrieval| RAGEngine[(Fictional Emperor RAG Engine)]
        RAGEngine -->|Data Files| Files["romulus_ii.txt<br>theodoricus_augustus.txt<br>justinianus_minor.txt"]
    end
    
    Coordinator -->|Synthesized Discussion| User
```

### 1. Root Agent: `roman_emperor_coordinator`
- Acts as the primary user-facing orchestrator.
- Evaluates incoming questions and routes them to:
  - **`real_emperor_researcher`**: for authentic Roman historical figures (e.g., Augustus, Nero, Trajan, Marcus Aurelius, Constantine, Romulus Augustulus).
  - **`fictional_emperor_researcher`**: for fictional/alternate-history figures documented in local archives.
  - **Both tools**: for comparative inquiries (e.g. comparing Romulus Augustulus with Romulus II or contrasting post-476 AD Italian history).
- Synthesizes findings into engaging, well-structured discussions that clearly distinguish historical reality from fictional lore.

### 2. Subagent: `real_emperor_researcher`
- Specialized in authentic, verified historical Roman Emperors.
- Backed by the **Google Search** tool (`google_search`) for grounding, timeline verification, and historical accuracy.

### 3. Subagent: `fictional_emperor_researcher`
- Specialized in realistic, fictional / alternate-history Roman Emperors.
- Utilizes **RAG** tools over the local archival text files:
  - `romulus_ii.txt`: **Flavius Romulus II (476–493 AD)** — Son of Romulus Augustulus, installed in Ravenna by Odoacer, cultural bridge who preserved libraries and aqueducts.
  - `theodoricus_augustus.txt`: **Flavius Theodoricus Augustus (493–526 AD)** — Co-emperor uniting Romans and Goths, governed from Rome, restored the Colosseum and funded public games.
  - `justinianus_minor.txt`: **Aurelius Justinianus Minor (526–540 AD)** — Last puppet emperor, negotiated truces with Belisarius, surrendered Western regalia in 540 AD, retired to Sicily.

---

## 📁 Project Structure

```text
.
├── app/
│   ├── __init__.py           # Exports root_agent and subagents
│   ├── agent.py              # Root coordinator and subagent definitions
│   ├── tools.py              # RAG query tools for fictional emperors
│   └── rag.py                # In-memory BM25/term retrieval engine
├── tests/
│   ├── conftest.py           # Test path configuration
│   └── test_roman_emperors_agent.py # Test suite
├── romulus_ii.txt            # Data file: Flavius Romulus II
├── theodoricus_augustus.txt  # Data file: Flavius Theodoricus Augustus
├── justinianus_minor.txt     # Data file: Aurelius Justinianus Minor
├── main.py                   # Interactive Chat Interface CLI
└── README.md                 # Project Documentation
```

---

## 🚀 Getting Started

### 1. Setup Environment

```bash
# Activate virtual environment
source .venv/bin/activate

# Install dependencies if needed
pip install -r requirements.txt
```

### 2. Run Interactive Chat CLI

```bash
./.venv/bin/python main.py
```

### 3. Run Test Suite

```bash
./.venv/bin/pytest tests/test_roman_emperors_agent.py
```

---

## 💡 Example Queries

| Type | Example User Query | Routing / Action |
|------|-------------------|------------------|
| **Real Emperor** | *"Who was Augustus and what were his major reforms?"* | Routed to `real_emperor_researcher` (Google Search) |
| **Fictional Emperor** | *"Tell me about Romulus II and his role in Ravenna."* | Routed to `fictional_emperor_researcher` (RAG) |
| **Fictional Emperor** | *"Which emperor restored the Colosseum after 493 AD?"* | Routed to `fictional_emperor_researcher` (RAG) |
| **Comparative** | *"Compare Romulus Augustulus with Romulus II."* | Calls **both** tools & synthesizes fact vs fiction |
| **General Overview** | *"What real and fictional emperors can we discuss?"* | Summarizes both historical eras & archival records |
