
import streamlit as st

from langchain.agents import create_agent
from langchain.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI

# Import the two specialist agents
from main import ask as ask_stats
from agents.rag_agent import ask_tactics


# ---------------------------------------
# 1. Statistics specialist tool
# ---------------------------------------

@tool
def football_statistics(question: str) -> str:
    """Answer football questions using statistical data and analysis."""

    return ask_stats([
        {"role": "user", "content": question}
    ])


# ---------------------------------------
# 2. Tactics specialist tool
# ---------------------------------------

@tool
def football_tactics(question: str) -> str:
    """Answer football tactics questions using the PDF knowledge base."""

    return ask_tactics(question)


# ---------------------------------------
# 3. Configure the coordinator LLM
# ---------------------------------------

model = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    google_api_key=st.secrets["GEMINI_API_KEY"],
    temperature=0
)


# ---------------------------------------
# 4. Create the coordinator agent
# ---------------------------------------

coordinator = create_agent(
    model=model,
    tools=[
        football_statistics,
        football_tactics
    ],
    system_prompt="""
    You are the main coordinator of a football analysis system.

    You have access to two specialist agents:

    1. football_statistics:
       Use this for numerical and statistical questions,
       match statistics, team performance, expected goals,
       probability calculations and data analysis.

    2. football_tactics:
       Use this for tactical questions, formations,
       build-up play, pressing, defensive organisation,
       player positioning and tactical principles.
       Its knowledge comes from a football tactics PDF database.

    DECISION RULES:

    - For statistical questions, call football_statistics.
    - For tactical questions, call football_tactics.
    - For questions requiring both statistical and tactical
      analysis, call both tools.
    - Do not call a specialist if its expertise is not needed.
    - Do not invent statistics or tactical evidence.
    - Clearly distinguish statistical findings from tactical
      interpretations.
    - Combine the specialist responses into one clear answer.
    """
)


# ---------------------------------------
# 5. Main function called by Streamlit
# ---------------------------------------

def ask(messages: list) -> str:

    result = coordinator.invoke({
        "messages": messages
    })

    content = result["messages"][-1].content

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        return "".join(
            block.get("text", "")
            for block in content
            if isinstance(block, dict)
        )

    return str(content)
