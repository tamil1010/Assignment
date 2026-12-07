"""LLM setup, orchestrator (structured output), specialist ReAct agents, final response prompt."""
import logging
import os
from typing import List, Literal, Optional

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import create_react_agent
from pydantic import BaseModel, Field

from tools import search_hospitals, search_food, search_shopping

load_dotenv()
logger = logging.getLogger("smart_district")


def get_llm() -> ChatGoogleGenerativeAI:
    """Create the Gemini chat model. Key comes from the environment, never hardcoded."""
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("GOOGLE_API_KEY is not set. Add it to your .env file.")
    return ChatGoogleGenerativeAI(
        model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
        temperature=0,
        google_api_key=api_key,
    )


def message_text(content) -> str:
    """Gemini may return a string or a list of content blocks; normalise to text."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in content)
    return str(content)


# ---------------------------------------------------------------- Orchestrator
class RoutingDecision(BaseModel):
    """Structured output the orchestrator must return."""
    district: Optional[str] = Field(
        default=None, description="District name exactly as the user wrote it, or null if none mentioned."
    )
    categories: List[Literal["hospitals", "food", "shopping"]] = Field(
        description="Categories requested. Use all three if the user asks for everything/all places."
    )


ROUTER_PROMPT = (
    "You are the orchestrator of a Smart District assistant. From the user's query, extract:\n"
    "- district: the district name as written (do not validate it, do not correct it).\n"
    "- categories: any of hospitals, food, shopping. Medical/doctor/clinic -> hospitals; "
    "restaurant/eat/biryani -> food; shop/mall/market/buy -> shopping. "
    "'all places', 'everything', 'all available' -> all three."
)


def build_orchestrator():
    """One LLM with structured output: a single call yields reliable routing."""
    return get_llm().with_structured_output(RoutingDecision)


# ----------------------------------------------------------------- Specialists
HOSPITAL_PROMPT = (
    "You are the Hospital Specialist. Always call search_hospitals for the given district. "
    "Match the user's medical need to the specialities returned. Use ONLY tool data; "
    "if nothing matches, say so. Never invent hospitals or details."
)
FOOD_PROMPT = (
    "You are the Food Specialist. Always call search_food for the given district. "
    "Consider the user's preferences (veg/non-veg, dish, cuisine) against the returned data. "
    "Use ONLY tool data. Never invent restaurants or details."
)
SHOPPING_PROMPT = (
    "You are the Shopping Specialist. Always call search_shopping for the given district. "
    "Use ONLY tool data. Never invent shops or details."
)


def build_specialists(llm):
    """Each specialist is an independent LangGraph ReAct agent with its own single tool."""
    return {
        "hospitals": create_react_agent(llm, [search_hospitals], prompt=HOSPITAL_PROMPT),
        "food": create_react_agent(llm, [search_food], prompt=FOOD_PROMPT),
        "shopping": create_react_agent(llm, [search_shopping], prompt=SHOPPING_PROMPT),
    }


# -------------------------------------------------------------- Final response
FINAL_PROMPT = (
    "You are the Final Response Agent. Combine the specialist outputs below into one clear, "
    "well-organised answer for the user's query. Use ONLY the information provided; "
    "do not add places or details."
)

if __name__ == "__main__":
    # Test one specialist independently
    specs = build_specialists(get_llm())
    out = specs["hospitals"].invoke({"messages": [("user", "District: Kovai. Request: heart doctor")]})
    print(message_text(out["messages"][-1].content))
