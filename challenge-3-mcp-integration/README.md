# ADK Astrology & Tarot Birthdate Multi-Agent System (with MCP Subagents)

A modular, multi-agent astrological, numerological, and tarot birth card consultation system built using Google's **Agent Development Kit (ADK)** and the **Model Context Protocol (MCP)**.

The system interacts with users to gather their date of birth, delegates calculation tasks across specialized subagents connected to local and remote MCP servers, and synthesizes findings into a comprehensive, cohesive cosmic reading and prediction.

---

## 📸 Demonstration in Operation

### Multi-Agent MCP Consultation (ADK Web UI)
![Astrology and Tarot MCP Multi-Agent System](./screen1.png)
*Coordinator delegating to local Astrology MCP server and remote Tarot Birth Card MCP server to synthesize full cosmic reading.*

---

## 🌟 Key Features

1. **Custom Astrology MCP Server**:
   - Stands up a custom Python MCP Server (`app/mcp_server.py`) over stdio transport.
   - Exposes deterministic functions to calculate:
     - **Western Zodiac**: Sun sign, element (Fire/Earth/Air/Water), modality (Cardinal/Fixed/Mutable), ruling planet, glyph, decan, and decan sub-ruler.
     - **Chinese Zodiac**: Animal sign, lunar element (Wu Xing: Wood/Fire/Earth/Metal/Water), and Yin/Yang polarity.
     - **Numerology Life Path**: Step-by-step reduction formula with Master Number (11, 22, 33) support.
     - **Astrological Predictions**: Transits, focal growth areas, actionable guidance, and affirmations.
2. **Tarot Birth Card Calculator MCP Integration**:
   - The `tarot_subagent` connects to the **Tarot Birth Card Calculator MCP** (`https://tarotbirthcardcalculator.com/mcp`) via ADK's `McpToolset` using `StreamableHTTPConnectionParams`.
   - Computes Personality Cards, Soul Cards, card pair titles, keywords, readings, and reduction steps.
3. **Master Coordinator Root Agent**:
   - `astrology_coordinator_agent` orchestrates the multi-agent workflow:
     - Prompts user for their birthdate if not initially supplied.
     - Invokes both subagents concurrently or sequentially.
     - Unifies all data points into a cohesive, structured cosmic reading.
4. **Google Cloud Vertex AI & ADC Grounding**:
   - Seamlessly uses Application Default Credentials (ADC) to power live Gemini calls (`gemini-2.5-flash`), with optional AI Studio API key support.

---

## 🏗️ Architecture

```mermaid
flowchart TD
    User([💬 User / Birthdate]) <--> Coordinator[Astrology Coordinator Root Agent]
    
    subgraph Multi-Agent MCP Ecosystem
        Coordinator -->|1. Request Signs & Predictions| AstroAgent[Astrology Calculator Subagent]
        AstroAgent -->|2. Stdio MCP Protocol| AstroMCP[(Custom Astrology MCP Server)]
        AstroMCP -->|3. Calculate Signs, Decans, Life Path, Prediction| AstroEngine[Astrology & Numerology Engine]
        
        Coordinator -->|4. Request Birth Cards| TarotAgent[Tarot Birth Card Subagent]
        TarotAgent -->|5. Streamable HTTP MCP Protocol| TarotMCP[(Tarot Birth Card MCP Server<br>tarotbirthcardcalculator.com/mcp)]
        TarotMCP -->|6. Personality & Soul Cards| TarotService[Tarot Calculation Service]
    end
    
    Coordinator -->|7. Cohesive Astrological Synthesis & Reading| User
```

---

## 📁 Project Structure

```text
challenge-3-mcp-integration/
├── app/
│   ├── __init__.py                # Exports root_agent and subagents
│   ├── agent.py                   # Root coordinator & subagent definitions
│   ├── astrology_calculator.py    # Deterministic astrological & numerological calculation engine
│   ├── mcp_server.py              # Custom Python MCP Server (Stdio)
│   └── tools.py                   # MCP Toolset factories & direct helpers
├── tests/
│   ├── conftest.py                # Pytest configuration & SSL cert setup
│   └── test_astrology_agent.py    # Comprehensive test suite
├── main.py                        # Interactive Chat CLI & Runner
├── requirements.txt               # Project dependencies
├── .env.example                   # Environment configuration template
└── README.md                      # Documentation
```

---

## 🚀 Getting Started

### 1. Installation

```bash
# Activate virtual environment
source .venv/bin/activate

# Install dependencies if needed
pip install -r challenge-3-mcp-integration/requirements.txt
```

### 2. Environment Configuration

To configure credentials for Google Cloud Vertex AI (ADC) or Google AI Studio:

```bash
cp challenge-3-mcp-integration/.env.example challenge-3-mcp-integration/.env
```

Ensure ADC is active:
```bash
gcloud auth application-default login
```

### 3. Run in the Agent Playground (Web UI)

You can launch and interact with the agent in the **ADK Agent Playground**:

```bash
# From workspace root:
./.venv/bin/adk web challenge-3-mcp-integration

# Or from inside the challenge directory:
cd challenge-3-mcp-integration
../.venv/bin/adk web .
```

Once started, open your browser to **`http://127.0.0.1:8000`** (or the URL shown in terminal) to interact with the agent, test tool calls, inspect subagent event traces, and view streaming responses in real time.

---

### 4. Run the Interactive Chat CLI

```bash
./.venv/bin/python challenge-3-mcp-integration/main.py
```

**Example Conversation Flow:**

```text
🔮 [Astrology Coordinator] Welcome! To reveal your Western astrological signs,
   Chinese zodiac, Numerology Life Path, Tarot birth cards, and cosmic prediction,
   please enter your birthdate (e.g., 'May 15, 1990' or '1990-05-15'):

💬 User (Enter Birthdate) > May 15, 1990

⏳ Consulting celestial MCP servers and calculating birth chart...

✨ Executive Cosmic Snapshot
• Western Sun Sign: Taurus ♉ (Fixed Earth)
• Chinese Zodiac: Yang Metal Horse 🐎
• Numerology: Life Path 3 (The Creative Communicator)
• Tarot Birth Cards: The World (XXI) & The Empress (III) — "The Warm Wanderer"

♈ Western Astrology & Zodiac Profile
• Sun Sign: Taurus (April 20 – May 20)
• Glyph & Symbol: ♉ The Bull
• Element & Modality: Fixed Earth
• Ruling Planet: Venus
• Decan: 3rd Decan (Saturn sub-ruler)
• Core Strengths: Grounded, sensual, steadfast, loyal, aesthetically gifted
• Cosmic Motto: "I build and nurture enduring beauty."

🐉 Eastern / Chinese Zodiac Wisdom
• Sign: Yang Metal Horse 🐎 (1990)
• Archetype: Energetic, independent, passionate, free-spirited, loyal

🔢 Numerology Life Path
• Life Path Number: 3 — The Creative Communicator
• Calculation: Month: 5 | Day: 1+5=6 | Year: 1+9+9+0=19 -> 1 | Total: 5 + 6 + 1 = 12 -> 3
• Essence: Expression, joy, artistic talent, optimism, social magnetism

🃏 Tarot Birth Cards (via Tarot MCP)
• Pair: The World & The Empress ("The Warm Wanderer")
• Personality Card: The World (XXI) — "Bringing it all together"
• Soul Card: The Empress (III) — "Care and comfort"
• Reading: "Wherever you go, you make people feel at home."

🔮 Cosmic Prediction & Planetary Guidance
• Focus: Tangible Abundance, Foundation Mastery, Sustainable Growth
• Planetary Climate: Constructive transits harmonize your material resources and long-term plans.
• Actionable Advice: Trust in steady compounding effort and cultivate peace and beauty.
• Affirmation: "I build lasting value with calm clarity and unshakeable resilience."
```

### 5. Running the Automated Tests

Execute the full automated test suite verifying calculation algorithms, custom MCP server tool dispatch, remote Tarot MCP integration, and end-to-end multi-agent runner:

```bash
PYTHONPATH=challenge-3-mcp-integration ./.venv/bin/pytest -v challenge-3-mcp-integration/tests/test_astrology_agent.py
```

---

## 💡 Example Queries

| Type | Example User Query | Subagent Routing / Action |
|------|-------------------|---------------------------|
| **Full Profile** | *"What are my signs and tarot cards for May 15, 1990?"* | Calls both `astrology_calculator_subagent` (custom MCP) and `tarot_subagent` (Tarot MCP) |
| **Horoscope & Life Path** | *"Tell me my horoscope and life path for 1985-11-23"* | Calls `astrology_calculator_subagent` via custom MCP server |
| **Tarot Focus** | *"What are my tarot birth cards for July 7, 2000?"* | Calls `tarot_subagent` via Tarot MCP server |
| **Interactive Prompt** | *"Hi! Can you give me my cosmic reading?"* | Coordinator prompts for user's birthdate |
