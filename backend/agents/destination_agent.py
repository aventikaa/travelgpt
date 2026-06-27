import json
import re
from typing import List
from pydantic import BaseModel, Field
from models.ollama import llm
from state import TravelState


class DestinationCandidates(BaseModel):
    candidate_destinations: List[str] = Field(
        description="A list of exactly 5 recommended candidate destinations for the trip."
    )


def destination_agent(state: TravelState) -> TravelState:
    budget = state.get("budget", 20000)
    source = state.get("source", "Mangalore")
    days = state.get("days", 4)
    preferences = state.get("preferences", [])
    rejected_destinations = state.get("rejected_destinations") or []

    # Format rejection list for the LLM instruction
    rejections_info = ""
    if rejected_destinations:
        rejections_info = f"\n- PREVIOUSLY REJECTED DESTINATIONS (DO NOT RECOMMEND OR INCLUDE THESE): {', '.join(rejected_destinations)}"

    system_prompt = (
        "You are an expert travel planner destination recommender. "
        "Based on the user's travel constraints, generate exactly 5 suitable candidate destinations.\n"
        "Consider the following details:\n"
        f"- Source starting location: {source}\n"
        f"- Budget: {budget} (local currency)\n"
        f"- Trip duration: {days} days\n"
        f"- Travel preferences: {', '.join(preferences) if preferences else 'any'}"
        f"{rejections_info}\n\n"
        "Respond ONLY with a valid JSON object matching this schema:\n"
        "{\n"
        '  "candidate_destinations": ["Goa", "Varkala", "Pondicherry", "Gokarna", "Kovalam"]\n'
        "}\n"
        "Do not include any extra text, markdown formatting (like ```json), or explanations."
    )

    query_prompt = f"Recommend exactly 5 destinations for a {days}-day trip from {source} within budget {budget} matching preferences: {preferences}."
    if rejected_destinations:
        query_prompt += f" You MUST EXCLUDE these previously rejected destinations: {rejected_destinations}."

    extracted_success = False

    try:
        # Try structured output binding
        structured_llm = llm.with_structured_output(DestinationCandidates)
        extracted = structured_llm.invoke([
            ("system", system_prompt),
            ("user", query_prompt)
        ])

        if extracted and extracted.candidate_destinations:
            # Filter out any rejected destinations that the LLM might have still suggested
            filtered_candidates = [c for c in extracted.candidate_destinations if c not in rejected_destinations]
            if filtered_candidates:
                state["candidate_destinations"] = filtered_candidates
                extracted_success = True
                print("\nDestination Agent: Structured output extraction succeeded.\n")

    except Exception as e:
        print(f"\nDestination Agent: Structured output failed/not supported: {e}. Falling back to manual JSON parsing...")

    # Fallback to manual JSON parsing
    if not extracted_success:
        try:
            response = llm.invoke([
                ("system", system_prompt),
                ("user", query_prompt)
            ])
            text = response.content.strip()

            # Clean up markdown if present
            if text.startswith("```"):
                text = re.sub(r"^```(?:json)?\n", "", text)
                text = re.sub(r"\n```$", "", text)

            data = json.loads(text)
            candidates = data.get("candidate_destinations", [])
            if isinstance(candidates, list) and candidates:
                filtered_candidates = [str(c) for c in candidates if str(c) not in rejected_destinations]
                if filtered_candidates:
                    state["candidate_destinations"] = filtered_candidates
                    extracted_success = True
                    print("\nDestination Agent: Manual JSON parsing extraction succeeded.\n")

        except Exception as fallback_err:
            print(f"\nDestination Agent: Fallback parsing also failed: {fallback_err}. Using rule-based fallback values.")

    # Rule-based fallback if everything else fails
    if not extracted_success or not state.get("candidate_destinations"):
        if budget >= 20000:
            candidates = [
                "Goa",
                "Varkala",
                "Pondicherry",
                "Gokarna",
                "Kovalam"
            ]
        else:
            candidates = [
                "Gokarna",
                "Murudeshwar",
                "Udupi",
                "Kovalam",
                "Varkala"
            ]
        state["candidate_destinations"] = [c for c in candidates if c not in rejected_destinations]

    print(f"Destination Agent Completed. Candidates: {state['candidate_destinations']}\n")
    return state