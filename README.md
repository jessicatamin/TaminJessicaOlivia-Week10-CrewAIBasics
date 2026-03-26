# Assignment 3

## Overview

### Business problem
Identifying the top 10 travel destinations for 2025 and producing Gen-Z promotion strategies for each destination.

### How the 3 agents collaborate
1. `Market Researcher` gathers travel destination and activities trend data, plus Gen-Z consumer sentiment signals.
2. `Data Analyst` evaluates the research, identifies patterns/opportunities/risks, and selects the top destinations with promotion angles.
3. `Strategy Writer` synthesizes the analysis into a professional marketing brief (final ranked list + actionable promotion plan).

### Challenges faced
- Configuring task context dependencies so that `analysis_task` uses `research_task` output, and `strategy_task` uses both prior outputs.
- Ensuring the agents maintain Gen-Z focus in every stage of the workflow (messaging, channels, and content ideas).
- Capturing CrewAI verbose logs so the full execution trace is saved to `output.txt`.

### One thing to improve
- Add web search or a social media API integration (e.g., TikTok/Instagram trend data) to ground recommendations in real-time signals.

## Setup

1. Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. (Optional) Add environment variables in `.env`.
   - Replace `DEEPSEEK_API_KEY` in `.env` with your own API key.

## Run

```bash
python crew.py
```

The script writes its result to `output.txt`.
