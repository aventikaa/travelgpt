from state import TravelState

# Mock stay rates: Maps destination -> {standard_rate, premium_rate}
MOCK_STAY_RATES = {
    "goa": {"standard": 2000.0, "premium": 4000.0},
    "varkala": {"standard": 1500.0, "premium": 3000.0},
    "pondicherry": {"standard": 1800.0, "premium": 3500.0},
    "gokarna": {"standard": 1200.0, "premium": 2500.0},
    "kovalam": {"standard": 2000.0, "premium": 4000.0},
    "udupi": {"standard": 1000.0, "premium": 2000.0},
    "murudeshwar": {"standard": 1000.0, "premium": 2000.0}
}


def cost_tool(state: TravelState) -> TravelState:
    print("\n--- [Cost Tool Node Execution] ---")
    
    candidates_data = state.get("candidates_data", [])
    if not candidates_data:
        print("[Cost Tool] Warning: No candidates_data found in state. Skipping cost calculation.")
        return state
        
    days = state.get("days", 4)
    budget = state.get("budget", 20000)
    preferences = [pref.lower() for pref in state.get("preferences", [])]
    
    # Stay cost tier based on budget
    tier = "premium" if budget >= 25000 else "standard"
    
    # Food cost rate
    has_food_pref = any(p in preferences for p in ["food", "foodie", "gourmet"])
    daily_food_rate = 1500.0 if has_food_pref else 800.0
    food_cost = daily_food_rate * days
    
    # Miscellaneous cost rate
    has_misc_pref = any(p in preferences for p in ["shopping", "adventure", "sightseeing", "activities"])
    daily_misc_rate = 800.0 if has_misc_pref else 400.0
    misc_cost = daily_misc_rate * days
    
    for candidate in candidates_data:
        destination = candidate["destination"]
        dest_key = destination.strip().lower()
        travel_cost = candidate.get("travel_cost", 0.0)
        
        # Determine stay cost
        rates = MOCK_STAY_RATES.get(dest_key, {"standard": 1500.0, "premium": 3000.0})
        daily_stay_rate = rates[tier]
        stay_cost = daily_stay_rate * days
        
        # Total cost
        total_cost = travel_cost + stay_cost + food_cost + misc_cost
        
        # Apply details to candidate
        candidate["stay_cost"] = stay_cost
        candidate["food_cost"] = food_cost
        candidate["misc_cost"] = misc_cost
        candidate["total_cost"] = total_cost
        
    state["candidates_data"] = candidates_data
    
    print(f"[Cost Tool] Cost calculations completed for all candidates:")
    for c in candidates_data:
        print(f"  - {c['destination']}: Stay={c['stay_cost']} INR, Food={c['food_cost']} INR, Misc={c['misc_cost']} INR, Total Cost={c['total_cost']} INR (Budget limit: {budget} INR)")
        
    print("--- [Cost Tool Completed] ---\n")
    return state
