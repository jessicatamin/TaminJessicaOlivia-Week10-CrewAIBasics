from __future__ import annotations

import os
import sys
import traceback
from contextlib import redirect_stderr, redirect_stdout
from typing import Any, Dict, Optional

from dotenv import load_dotenv
from crewai import Agent, Crew, LLM, Process, Task


BUSINESS_PROBLEM = (
    "Analyze market trends for travel destinations in 2025. "
    "Provide final list of top 10 popular destinations and how to promote them."
)


class TeeIO:
    """Write to both a file and a live stream (e.g., console) at the same time."""

    def __init__(self, file_obj, stream_obj) -> None:
        self._file = file_obj
        self._stream = stream_obj

    def write(self, data: str) -> int:
        if self._stream:
            self._stream.write(data)
            self._stream.flush()
        if self._file:
            self._file.write(data)
            self._file.flush()
        return len(data)

    def flush(self) -> None:
        if self._stream:
            self._stream.flush()
        if self._file:
            self._file.flush()


def build_crew(inputs: Optional[Dict[str, Any]] = None) -> Crew:
    inputs = inputs or {}
    topic = str(inputs.get("topic", "Travel Destinations 2025 for Gen-Z"))

    # DeepSeek configuration is loaded via python-dotenv from `.env`.
    load_dotenv()
    deepseek_api_key = os.getenv("DEEPSEEK_API_KEY")
    deepseek_model = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
    deepseek_api_base = os.getenv("DEEPSEEK_API_BASE", "https://api.deepseek.com").rstrip(
        "/"
    )

    if not deepseek_api_key:
        raise ValueError(
            "Missing DEEPSEEK_API_KEY in .env. Please add your DeepSeek API key."
        )

    # DeepSeek is OpenAI-compatible; CrewAI routes `openai/<model>` via LiteLLM,
    # so it doesn't require `OPENAI_API_KEY` to be set.
    deepseek_llm = LLM(
        model=f"openai/{deepseek_model}",
        api_key=deepseek_api_key,
        base_url=f"{deepseek_api_base}/v1",
        temperature=0.3,
    )

    marketer_backstory = (
        "You are an experienced travel marketer focused on Gen-Z young adults. "
        "You understand how Gen-Z discovers travel ideas (short-form video, creator-led content, "
        "community recommendations) and you translate market signals into compelling messaging."
    )

    market_researcher = Agent(
        role="Market Researcher",
        goal="Gather recent data on travel destination and activities market trends, and consumer sentiment.",
        backstory=marketer_backstory,
        llm=deepseek_llm,
        verbose=True,
    )

    data_analyst = Agent(
        role="Data Analyst",
        goal="Analyze the research data, identify patterns, opportunities, and risks.",
        backstory=marketer_backstory,
        llm=deepseek_llm,
        verbose=True,
    )

    strategy_writer = Agent(
        role="Strategy Writer",
        goal="Synthesize findings into a clear list of destinations and actionable recommendation.",
        backstory=marketer_backstory,
        llm=deepseek_llm,
        verbose=True,
    )

    research_task = Task(
        agent=market_researcher,
        description=(
            f"Problem: {BUSINESS_PROBLEM}\n\n"
            f"Topic focus: {topic}\n\n"
            "Research and summarize the most relevant travel destination and activity trends for 2025, "
            "including where demand is rising, which experiences are growing (e.g., food tourism, "
            "outdoor/adventure, wellness, events/festivals, digital nomad trends), and what Gen-Z sentiment "
            "looks like (what excites them, common concerns, and what they trust). "
            "Provide a structured list of candidate destinations and activities with brief rationale."
        ),
        expected_output=(
            "A structured research brief with: (1) emerging destination candidates (more than 10), "
            "(2) key activity/experience themes, (3) Gen-Z sentiment highlights, "
            "(4) at least 5 specific, plausible signals (e.g., search/booking/social themes) and notes on uncertainty."
        ),
    )

    analysis_task = Task(
        agent=data_analyst,
        context=[research_task],
        description=(
            "Analyze the Market Researcher's brief to identify patterns and drivers behind demand. "
            "Then shortlist the top 10 destinations for 2025 for Gen-Z, balancing popularity and growth. "
            "For each of the 10 destinations, estimate: expected Gen-Z appeal, main promotion angles, "
            "and top risks/constraints (seasonality, oversaturation, safety perceptions, cost sensitivity)."
        ),
        expected_output=(
            "A ranked shortlist of 10 destinations with: why each ranks highly, "
            "Gen-Z appeal summary, promotion opportunities, and risks/mitigations."
        ),
    )

    strategy_task = Task(
        agent=strategy_writer,
        context=[research_task, analysis_task],
        description=(
            "Using the Data Analyst's ranked shortlist, produce the final deliverable: "
            "a clear list of the top 10 popular travel destinations in 2025 and how to promote them. "
            "For each destination include: a short 'Why Gen-Z will care' statement, "
            "recommended channels (e.g., TikTok/IG Reels/YouTube Shorts/creator collabs), "
            "2-3 content ideas (short-form concepts), and a practical promotion plan (steps and timing)."
        ),
        expected_output=(
            "Final answer in Markdown as a table with 10 rows (destinations) and columns: "
            "Destination, Gen-Z reason to care, Activity highlights, Promotion channels, "
            "Content ideas (2-3), and Promotion plan (bullets)."
        ),
    )

    return Crew(
        agents=[market_researcher, data_analyst, strategy_writer],
        tasks=[research_task, analysis_task, strategy_task],
        verbose=True,
        process=Process.sequential,
    )


def main() -> None:
    inputs = {"topic": "Travel Destinations 2025 for Gen-Z"}
    crew = build_crew(inputs=inputs)

    # Note: CrewAI v0.5.0's kickoff() doesn't accept an `inputs` argument.
    # We embed `inputs` into each Task's description in `build_crew()`.
    with open("output.txt", "w", encoding="utf-8") as f:
        tee_stdout = TeeIO(f, sys.stdout)
        tee_stderr = TeeIO(f, sys.stderr)

        with redirect_stdout(tee_stdout), redirect_stderr(tee_stderr):
            result: object
            try:
                try:
                    # If your CrewAI version supports it, pass inputs through kickoff.
                    result = crew.kickoff(inputs=inputs)  # type: ignore[call-arg]
                except TypeError:
                    # Otherwise, CrewAI v0.5.0 will run with the embedded topic from build_crew().
                    result = crew.kickoff()
            except Exception as e:
                # Ensure we still write a final "result" section to output.txt.
                result = f"CREW EXECUTION ERROR: {type(e).__name__}: {e}"
                print("\n\n=== ERROR TRACEBACK ===\n")
                print(traceback.format_exc())

            print("\n\n=== FINAL RESULT ===\n")
            print(result)

    # No second print: stdout has already been echoed to console via TeeIO.


if __name__ == "__main__":
    main()
