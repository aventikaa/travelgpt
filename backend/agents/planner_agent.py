import json
import re
from typing import List
from pydantic import BaseModel, Field
from models.ollama import llm
from state import TravelState


class PlannerConstraints(BaseModel):
    budget: int = Field(description="The travel budget in local currency (e.g. rupees). Just the number.")
    source: str = Field(description="The source location/city from where the user is travelling.")
    days: int = Field(description="The number of days for the trip. Just the number.")
    preferences: List[str] = Field(description="List of travel preferences, interests, or activities (e.g. beaches, food, adventure).")


def planner_agent(state: TravelState) -> TravelState:
    # If constraints are already present in the state, skip LLM extraction
    if state.get("budget") is not None and state.get("source") is not None:
        state["retry_count"] = 0
        state["rejected_destinations"] = []
        print("[Planner Agent] Structured input detected. Skipping LLM constraint extraction.")
        return state

    query = state.get("user_query", "")

    system_prompt = (
        "You are an expert travel planner constraint extractor. "
        "Extract the following details from the user's travel query:\n"
        "1. budget (integer, in local currency e.g. rupees)\n"
        "2. source (string, starting location/city)\n"
        "3. days (integer, number of travel days)\n"
        "4. preferences (list of strings, user's travel preferences/interests)\n\n"
        "Respond ONLY with a valid JSON object matching this schema:\n"
        "{\n"
        '  "budget": 20000,\n'
        '  "source": "Mangalore",\n'
        '  "days": 4,\n'
        '  "preferences": ["beaches", "food"]\n'
        "}\n"
        "Do not include any extra text, markdown formatting (like ```json), or explanations."
    )

    extracted_success = False

    try:
        # Try using LangChain's structured output binding
        structured_llm = llm.with_structured_output(PlannerConstraints)
        extracted = structured_llm.invoke([
            ("system", system_prompt),
            ("user", query)
        ])

        if extracted:
            state["budget"] = extracted.budget
            state["source"] = extracted.source
            state["days"] = extracted.days
            state["preferences"] = extracted.preferences
            extracted_success = True
            print("\nPlanner Agent: Structured output extraction succeeded.\n")

    except Exception as e:
        print(f"\nPlanner Agent: Structured output failed/not supported: {e}. Falling back to manual JSON parsing...")

    # Fallback to manual JSON parsing if structured output failed
    if not extracted_success:
        try:
            response = llm.invoke([
                ("system", system_prompt),
                ("user", query)
            ])
            text = response.content.strip()

            # Clean up markdown formatting if the model included it
            if text.startswith("```"):
                text = re.sub(r"^```(?:json)?\n", "", text)
                text = re.sub(r"\n```$", "", text)

            data = json.loads(text)

            state["budget"] = int(data.get("budget", 20000))
            state["source"] = str(data.get("source", "Mangalore"))
            state["days"] = int(data.get("days", 4))

            prefs = data.get("preferences", [])
            if isinstance(prefs, list):
                state["preferences"] = [str(p) for p in prefs]
            else:
                state["preferences"] = [str(prefs)] if prefs else []

            extracted_success = True
            print("\nPlanner Agent: Manual JSON parsing extraction succeeded.\n")

        except Exception as fallback_err:
            print(f"\nPlanner Agent: Fallback parsing also failed: {fallback_err}. Using default fallback values.")
            # Fallback to defaults to prevent crashes
            state["budget"] = 20000
            state["source"] = "Mangalore"
            state["days"] = 4
            state["preferences"] = ["beaches", "food"]

    state["retry_count"] = 0
    state["rejected_destinations"] = []
    print("Planner Agent Completed\n")
    return state