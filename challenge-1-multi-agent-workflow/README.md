# ADK Weather Prediction Agent

A modular, multi-agent weather prediction system built using Google's **Agent Development Kit (ADK)**. The agent receives user requests for specific areas and future times, executes a fully developed subagent research, validation, and refinement workflow, and maintains an interactive Human-in-the-Loop (HITL) review loop allowing users to accept or reject predictions with feedback.

---

## 📸 Demonstration in Operation

| Multi-Agent Workflow Execution | HITL Review & Re-Evaluation Loop |
| :---: | :---: |
| ![Multi-Agent Workflow Execution](./screen1.png) | ![HITL Review and Refinement](./screen2.png) |
| *Coordinator invokes researcher, validator, and refiner subagents* | *User rejection triggers feedback capture and pipeline re-evaluation* |

---

## 🌟 Key Features

1. **Subagent Task Division**:
   - **`WeatherResearcherAgent`**: Gathers current weather telemetry (temperature, humidity, atmospheric pressure, wind, cloud cover) and numerical forecast models.
   - **`WeatherValidatorAgent`**: Validates physical plausibility, thermodynamic consistency, and incorporates user critique/feedback into confidence scoring.
   - **`WeatherRefinerAgent`**: Formulates the best-guess estimate with key metrics, confidence level, and actionable explanations into a user-friendly format.
2. **Session State Data Passing**:
   - Subagents communicate and pass intermediate findings asynchronously via ADK session state (`weather_research`, `weather_validation`, `final_prediction`, `workflow_status`, `rejection_feedback`, `prediction_history`).
3. **Interactive Human-in-the-Loop (HITL) Review Cycle**:
   - Presents the prediction for user reasonableness review.
   - **On Reject**: Captures user critique in session state, updates retry count, and re-executes the subagent pipeline with calibrated parameters.
   - **On Accept**: Saves the prediction to the session's permanent history, resets the active request, and prompts the user for their next prediction request.

---

## 🏗️ Architecture

```mermaid
flowchart TD
    User([💬 User]) <--> Coordinator[WeatherPredictionCoordinator Root Agent]
    
    subgraph Subagent Workflow
        Coordinator -->|1. Request Info in State| Researcher[WeatherResearcher Subagent]
        Researcher -->|2. fetch_current_weather & fetch_forecast_signals| Tools[(Meteorological Tools)]
        Researcher -->|3. session.state.weather_research| Validator[WeatherValidator Subagent]
        Validator -->|4. validate_weather_consistency| Tools
        Validator -->|5. session.state.weather_validation| Refiner[WeatherRefiner Subagent]
        Refiner -->|6. session.state.final_prediction| Coordinator
    end
    
    Coordinator -->|7. Present Prediction & Ask Review| User
    User -->|Reject with Feedback| Coordinator
    User -->|Accept| Coordinator
    Coordinator -->|Prompt for Next Request| User
```

---

## 📁 Project Structure

```text
.
├── app/
│   ├── __init__.py           # Exports root_agent for ADK Runner
│   ├── agent.py              # Root coordinator & subagent definitions
│   ├── tools.py              # Meteorological APIs and validation tools
│   └── state_models.py       # Pydantic state models & schemas
├── tests/
│   └── test_weather_agent.py # End-to-end automated test suite
├── main.py                   # Interactive Chat Interface
├── .env.example              # Environment variables template
├── requirements.txt          # Python dependencies
└── README.md                 # Project documentation
```

---

## 🚀 Getting Started

### 1. Installation

```bash
# Clone or navigate to the workspace
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Environment Configuration (Optional)

Create a `.env` file if you wish to configure Gemini models:
```bash
cp .env.example .env
# Edit .env and set GEMINI_API_KEY if desired
```

### 3. Run the Interactive Chat Interface

```bash
./.venv/bin/python main.py
```

**Example Conversation Flow:**
```text
💬 User > Predict weather for Seattle tomorrow

[Coordinator] 📍 Initiating weather prediction workflow for Seattle (tomorrow)...
[Researcher] 🔬 Gathered meteorological data for Seattle (tomorrow).
[Validator] ⚖️ Data validation complete. Confidence: HIGH (85%).
[Refiner] 🌤️ Weather Prediction for Seattle, USA (tomorrow)
• Current Conditions: Mainly clear at 58.5°F (14.7°C), Humidity: 68%, Pressure: 1016.2 hPa
• Predicted Weather: Scattered clouds
• Estimated Temperature Range: 52.0°F – 64.0°F (11.1°C – 17.8°C)
• Precipitation Probability: 15%
• Confidence Level: HIGH (85%)
---
🔍 Reasonableness Check: Please review this estimate. Do you accept or reject this prediction?

💬 User > Reject, that seems too cold for tomorrow

[Coordinator] ⚠️ Prediction rejected by user with feedback: "Reject, that seems too cold for tomorrow".
[Coordinator] 🔄 Re-evaluating meteorological research and refining prediction model...
[Refiner] 🔄 Updated Prediction (Re-evaluation Attempt #1)
🌤️ Weather Prediction for Seattle, USA (tomorrow)
...

💬 User > Accept, looks reasonable now!

[Coordinator] ✅ Prediction Accepted! The forecast for Seattle, USA has been saved to your records.
🌐 Next Request: What area and future time would you like a weather prediction for next?
```

### 4. Running the Automated Tests

```bash
PYTHONPATH=. ./.venv/bin/pytest -v tests/test_weather_agent.py
```
