import json
import re
from typing import List
from pydantic import BaseModel, Field
from models.ollama import llm
from state import TravelState


class RankedDestination(BaseModel):
    destination: str = Field(description="Name of the destination.")
    score: float = Field(description="The score of the destination from 0 to 100 based on budget fit, travel time, preference match, and overall value.")
    reasoning: str = Field(description="Detailed reasoning for the given score.")


class RankingOutput(BaseModel):
    ranked_destinations: List[RankedDestination] = Field(description="List of ranked destinations with scores and reasoning.")


def calculate_fallback_score(candidate: dict, budget: float, preferences: List[str]) -> float:
    # 1. Budget Fit (Max 40 points)
    total_cost = candidate.get("total_cost", 0.0)
    if total_cost <= budget:
        budget_score = 40.0
    else:
        excess_ratio = (total_cost - budget) / budget
        budget_score = max(0.0, 40.0 - (excess_ratio * 100.0))
        
    # 2. Preference Match (Max 30 points)
    pref_score = 0.0
    matched_prefs = []
    dest_lower = candidate.get("destination", "").lower()
    
    dest_features = {
        "goa": ["beaches", "food", "party", "relaxing"],
        "varkala": ["beaches", "relaxing", "cliff", "nature", "food"],
        "pondicherry": ["beaches", "food", "heritage", "french", "relaxing"],
        "gokarna": ["beaches", "temple", "trekking", "relaxing"],
        "kovalam": ["beaches", "ayurveda", "relaxing"],
        "udupi": ["temple", "food", "beaches"],
        "murudeshwar": ["temple", "beach", "statue"]
    }
    
    features = dest_features.get(dest_lower, ["beaches", "sightseeing"])
    for pref in preferences:
        pref_clean = pref.lower().strip()
        if pref_clean in features:
            matched_prefs.append(pref)
            
    if preferences:
        pref_score = 30.0 * (len(matched_prefs) / len(preferences))
    else:
        pref_score = 30.0
        
    # 3. Travel Time (Max 20 points)
    time_str = candidate.get("travel_time", "6 hours")
    try:
        hours_match = re.findall(r"[-+]?\d*\.\d+|\d+", time_str)
        hours = float(hours_match[0]) if hours_match else 6.0
    except Exception:
        hours = 6.0
    time_score = max(0.0, 20.0 - (hours * 1.2))
    
    # 4. Overall Value (Max 10 points)
    value_score = 10.0
    
    return budget_score + pref_score + time_score + value_score


def ranking_agent(state: TravelState) -> TravelState:
    print("\n--- [Ranking Agent Node Execution] ---")
    
    budget = state.get("budget", 20000)
    preferences = state.get("preferences", [])
    rejected = state.get("rejected_destinations") or []
    candidates_data = state.get("candidates_data", [])
    
    # Filter out rejected destinations
    remaining_candidates = [c for c in candidates_data if c["destination"] not in rejected]
    
    if not remaining_candidates:
        print("[Ranking Agent] Warning: No remaining candidates left to rank!")
        state["selected_destination"] = None
        state["ranked_destinations"] = []
        return state
        
    candidates_info = ""
    for idx, c in enumerate(remaining_candidates):
        candidates_info += (
            f"Candidate {idx+1}: {c['destination']}\n"
            f"  Route: {c['route']} (Mode: {c['transport_mode']}, Time: {c['travel_time']})\n"
            f"  Costs: Travel={c['travel_cost']} INR, Stay={c['stay_cost']} INR, Food={c['food_cost']} INR, Misc={c['misc_cost']} INR, Total={c['total_cost']} INR\n\n"
        )
        
    system_prompt = (
        "You are an expert travel planner ranking assistant. Your job is to score each travel option based on the user's constraints:\n"
        f"- Budget Limit: {budget} INR\n"
        f"- Preferences: {preferences}\n\n"
        "Here are the details of the available options:\n"
        f"{candidates_info}\n"
        "Score each destination from 0 to 100 based on the following criteria:\n"
        "1. Budget Fit (Max 40 points): Total cost must be within budget. If it exceeds, give a low score.\n"
        "2. Preference Match (Max 30 points): Align travel preferences with location activities.\n"
        "3. Travel Time (Max 20 points): Shorter transit times score higher.\n"
        "4. Overall Value (Max 10 points): Balanced assessment.\n\n"
        "Respond ONLY with a valid JSON object matching this schema:\n"
        "{\n"
        '  "ranked_destinations": [\n'
        '    {"destination": "Goa", "score": 85.5, "reasoning": "Fits budget and preferences well."}\n'
        '  ]\n'
        "}\n"
        "Do not include any extra text, markdown formatting (like ```json), or explanations."
    )
    
    query_prompt = "Rank the remaining candidates and return their scores and reasoning."
    
    extracted_success = False
    ranked_list = []
    
    try:
        structured_llm = llm.with_structured_output(RankingOutput)
        extracted = structured_llm.invoke([
            ("system", system_prompt),
            ("user", query_prompt)
        ])
        
        if extracted and extracted.ranked_destinations:
            for item in extracted.ranked_destinations:
                ranked_list.append({
                    "destination": item.destination,
                    "score": item.score,
                    "reasoning": item.reasoning
                })
            extracted_success = True
            print("[Ranking Agent] Structured output extraction succeeded.")
            
    except Exception as e:
        print(f"[Ranking Agent] Structured output failed: {e}. Falling back to manual JSON parsing...")
        
    if not extracted_success:
        try:
            response = llm.invoke([
                ("system", system_prompt),
                ("user", query_prompt)
            ])
            text = response.content.strip()
            
            if text.startswith("```"):
                text = re.sub(r"^```(?:json)?\n", "", text)
                text = re.sub(r"\n```$", "", text)
                
            data = json.loads(text)
            dest_list = data.get("ranked_destinations", [])
            for item in dest_list:
                ranked_list.append({
                    "destination": str(item.get("destination")),
                    "score": float(item.get("score", 0.0)),
                    "reasoning": str(item.get("reasoning", ""))
                })
            if ranked_list:
                extracted_success = True
                print("[Ranking Agent] Manual JSON parsing succeeded.")
        except Exception as fallback_err:
            print(f"[Ranking Agent] Manual parsing failed: {fallback_err}. Using deterministic rule-based ranking.")
            
    # Fallback to rule-based ranking
    if not extracted_success or not ranked_list:
        ranked_list = []
        for c in remaining_candidates:
            score = calculate_fallback_score(c, budget, preferences)
            reasoning = f"Rule-based fallback: Total cost is {c['total_cost']} INR. Budget fit, transit mode {c['transport_mode']}, and preferences were evaluated."
            ranked_list.append({
                "destination": c["destination"],
                "score": score,
                "reasoning": reasoning
            })
            
    # Sort descending by score
    ranked_list = sorted(ranked_list, key=lambda x: x["score"], reverse=True)
    state["ranked_destinations"] = ranked_list
    
    # Pick the top ranked candidate and populate active destination details in state
    top_ranked = ranked_list[0]
    top_dest_name = top_ranked["destination"]
    state["selected_destination"] = top_dest_name
    
    top_data = next((c for c in candidates_data if c["destination"] == top_dest_name), None)
    if top_data:
        state["route"] = top_data["route"]
        state["transport_mode"] = top_data["transport_mode"]
        state["travel_time"] = top_data["travel_time"]
        state["travel_cost"] = top_data["travel_cost"]
        state["stay_cost"] = top_data["stay_cost"]
        state["food_cost"] = top_data["food_cost"]
        state["misc_cost"] = top_data["misc_cost"]
        state["total_cost"] = top_data["total_cost"]
        
    print(f"[Ranking Agent] Finished ranking remaining candidates. Selected top option: '{top_dest_name}' with score {top_ranked['score']}.")
    print("--- [Ranking Agent Completed] ---\n")
    return state
