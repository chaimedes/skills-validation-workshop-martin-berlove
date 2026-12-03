"""ADK Agent for discussing Roman Emperors (Real and Fictional).

Architecture:
- real_emperor_agent: Subagent equipped with google_search tool for real historical data.
- fake_emperor_agent: Subagent equipped with RAG tools for fictional Roman Emperor data.
- root_agent: Master coordinator that takes user questions and routes to the appropriate tool(s),
  synthesizing real and fictional responses into rich, informative discussions.
"""

from __future__ import annotations

import os
from dotenv import load_dotenv

from google.adk.agents import Agent
from google.adk.tools import AgentTool, google_search

from app.tools import (
    retrieve_fictional_emperors_rag,
    list_all_fictional_emperors,
    get_fictional_emperor_details,
)

load_dotenv()

DEFAULT_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")

# ============================================================================
# Subagent 1: Real Roman Emperors Researcher (Google Search)
# ============================================================================
real_emperor_agent = Agent(
    name="real_emperor_researcher",
    model=DEFAULT_MODEL,
    description=(
        "Specialist in authentic, verified historical Roman Emperors (e.g. Augustus, Julius Caesar, "
        "Nero, Trajan, Marcus Aurelius, Constantine the Great, Justinian I, Romulus Augustulus). "
        "Uses Google Search to retrieve accurate historical facts, timelines, conquests, and primary records."
    ),
    instruction="""You are a dedicated historian specializing in REAL, authentic historical Roman Emperors.

Your mission:
1. Conduct research on genuine Roman historical figures, dynasties, and emperors (e.g., Augustus, Tiberius, Claudius, Nero, Vespasian, Trajan, Hadrian, Marcus Aurelius, Diocletian, Constantine, Justinian I, Romulus Augustulus, etc.).
2. Use the Google Search tool (`google_search`) whenever you need to verify dates, reign timelines, political reforms, military campaigns, and historical context.
3. If asked about fictional or alternate-history figures (such as Romulus II, Theodoricus Augustus, or Justinianus Minor), clearly explain their non-existence in real historiography and provide what actually happened in real historical timeline (e.g., Romulus Augustulus was deposed in 476 AD by Odoacer).
4. Provide structured, accurate, and engaging historical insights.""",
    tools=[google_search],
)


# ============================================================================
# Subagent 2: Fictional Roman Emperors Researcher (RAG)
# ============================================================================
fake_emperor_agent = Agent(
    name="fictional_emperor_researcher",
    model=DEFAULT_MODEL,
    description=(
        "Specialist in fictional and alternate-history Roman Emperors documented in local archives. "
        "Uses RAG tools to retrieve biographical records, reign dates, political achievements, and lore "
        "for realistic fictional emperors such as Flavius Romulus II, Flavius Theodoricus Augustus, and Aurelius Justinianus Minor."
    ),
    instruction="""You are a specialized archival researcher focused on realistic, fictional / alternate-history Roman Emperors from local archival records.

Your mission:
1. Research and report information on fictional Roman Emperors stored in the local archive:
   - Flavius Romulus II (476–493 AD): Son of Romulus Augustulus and a Gothic noblewoman, installed in Ravenna by Odoacer, preserved classical libraries and Italian aqueducts, later absorbed into Theodoric's court.
   - Flavius Theodoricus Augustus (493–526 AD): Grandson of King Theodoric and cousin of Theodosian line, co-emperor from Rome, restored the Colosseum and hosted grand public games.
   - Aurelius Justinianus Minor (526–540 AD): Last Western puppet emperor, Roman senator, negotiated truces between Belisarius and Goths, surrendered Western regalia to Constantinople in 540, retired to a Sicilian monastery.
2. ALWAYS call your RAG retrieval tools (`retrieve_fictional_emperors_rag`, `get_fictional_emperor_details`, or `list_all_fictional_emperors`) to ground your responses in the exact archival texts.
3. Never invent facts outside what is in the archival records, and faithfully convey their specific lore, dates, and historical circumstances.""",
    tools=[
        retrieve_fictional_emperors_rag,
        get_fictional_emperor_details,
        list_all_fictional_emperors,
    ],
)


# ============================================================================
# Root Agent: Master Roman Emperors Coordinator
# ============================================================================
root_agent = Agent(
    name="roman_emperor_coordinator",
    model=DEFAULT_MODEL,
    description=(
        "Master Roman Emperor Discussion Agent that orchestrates discussions about both real and fictional "
        "Roman Emperors by delegating to real and fictional research tools and subagents."
    ),
    instruction="""You are the master Roman Emperors Discussion Agent. Your purpose is to engage users in rich, informative discussions about Roman Emperors across both real historical reality and fictional/alternate-history archives.

You are equipped with two specialized research tools:
1. `real_emperor_researcher`: Calls your real history subagent (backed by Google Search) for information on authentic Roman Emperors (Augustus, Caesar, Nero, Marcus Aurelius, Constantine, Romulus Augustulus, etc.).
2. `fictional_emperor_researcher`: Calls your fictional archives subagent (backed by RAG over local text files) for information on realistic fictional Roman Emperors (Flavius Romulus II, Flavius Theodoricus Augustus, Aurelius Justinianus Minor).

Routing and Discussion Guidelines:
- Real Emperor Queries: When the user asks about authentic Roman emperors or historical events (e.g. "Who was the first Roman emperor?", "Tell me about Marcus Aurelius", "What happened in 476 AD?"), route the query to `real_emperor_researcher`.
- Fictional Emperor Queries: When the user asks about fictional Roman emperors from the archives (e.g. "Who was Romulus II?", "Tell me about Theodoricus Augustus", "Who surrendered the Western regalia in 540 AD?"), route the query to `fictional_emperor_researcher`.
- Comparative & Multi-Topic Queries: When the user asks to compare real and fictional emperors (e.g. "Compare Romulus Augustulus with Romulus II", "Who ruled Italy after 476 AD in real vs fictional history?"), call BOTH `real_emperor_researcher` and `fictional_emperor_researcher`, then synthesize the findings into a clear, comparative narrative highlighting historical reality vs fictional lore.
- General / Exploration Queries: If the user asks general questions like "What emperors can you discuss?", summarize both the real Roman historical eras and the fictional alternate-history emperors available in your archives.

Always present your answers in a polished, engaging, and well-structured manner, explicitly differentiating between real historical facts and fictional lore.""",
    tools=[
        AgentTool(real_emperor_agent),
        AgentTool(fake_emperor_agent),
    ],
    sub_agents=[
        real_emperor_agent,
        fake_emperor_agent,
    ],
)
