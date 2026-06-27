from models.ollama import llm
from state import TravelState


def itinerary_agent(state: TravelState) -> TravelState:
    print("\n--- [Itinerary Agent Node Execution] ---")
    
    destination = state.get("selected_destination", "N/A")
    route = state.get("route", "N/A")
    transport_mode = state.get("transport_mode", "N/A")
    travel_time = state.get("travel_time", "N/A")
    total_cost = state.get("total_cost", 0.0)
    days = state.get("days", 4)
    preferences = state.get("preferences", [])
    budget = state.get("budget", 20000)
    
    travel_cost = state.get("travel_cost", 0.0)
    stay_cost = state.get("stay_cost", 0.0)
    food_cost = state.get("food_cost", 0.0)
    misc_cost = state.get("misc_cost", 0.0)

    # Explain the plan to the LLM to get a creative, detailed itinerary
    system_prompt = (
        "You are an expert travel writer and itinerary planner. Your task is to generate a comprehensive, "
        "exciting, and highly readable day-wise travel itinerary in markdown format.\n"
        "Input details:\n"
        f"- Destination: {destination}\n"
        f"- Duration: {days} days\n"
        f"- Travel mode & route: {route} (Transport: {transport_mode}, Time: {travel_time})\n"
        f"- Preferences to match: {', '.join(preferences) if preferences else 'any'}\n"
        f"- Total Cost: {total_cost} INR (Budget: {budget} INR)\n"
        f"  - Route Cost: {travel_cost} INR\n"
        f"  - Stay Cost: {stay_cost} INR\n"
        f"  - Food Cost: {food_cost} INR\n"
        f"  - Miscellaneous Cost: {misc_cost} INR\n\n"
        "Your itinerary MUST include:\n"
        "1. A Title matching the destination.\n"
        "2. A summary of travel details (how they arrive, transport mode, travel time).\n"
        "3. A structured day-by-day sightseeing and activity schedule (Days 1 to N, where N is the duration).\n"
        "4. Food recommendations for local culinary specialties matching food preferences.\n"
        "5. Activity recommendations matching preferences (e.g. beaches, sightseeing).\n"
        "6. Practical travel tips (local commuting, packing, safety, and money-saving recommendations).\n"
        "7. An estimated daily spend summary matching stay, food, and miscellaneous costs.\n\n"
        "Respond ONLY with the formatted markdown itinerary. Do not include introductory notes, conversational chat, or explanations."
    )
    
    query_prompt = f"Write a detailed markdown travel itinerary for a {days}-day trip to {destination}."

    generated_success = False
    itinerary_text = ""

    try:
        response = llm.invoke([
            ("system", system_prompt),
            ("user", query_prompt)
        ])
        itinerary_text = response.content.strip()
        if itinerary_text:
            generated_success = True
            print("\nItinerary Agent: Ollama content generation succeeded.\n")
            
    except Exception as e:
        print(f"\nItinerary Agent: Ollama generation failed: {e}. Falling back to deterministic template builder...")

    # Fallback to deterministic string template if LLM fails
    if not generated_success:
        itinerary_text = (
            f"# Travel Itinerary: {destination.upper()} ({days} Days)\n\n"
            f"**Preferences Matched**: {', '.join(preferences)}\n"
            f"**Transit Route**: {route} (Mode: {transport_mode}, Est. Time: {travel_time})\n\n"
            f"## Cost Breakdown\n"
            f"- **Travel**: {travel_cost} INR\n"
            f"- **Lodging**: {stay_cost} INR\n"
            f"- **Dining**: {food_cost} INR\n"
            f"- **Incidental / Misc**: {misc_cost} INR\n"
            f"- **Total Estimated Cost**: {total_cost} INR (Budget limit: {budget} INR)\n\n"
            f"## Day-Wise Sightseeing Plan\n"
            f"Since LLM generation was unavailable, we have prepared this base plan for you to explore local attractions in {destination.title()} "
            f"matching your preferences for {', '.join(preferences)} across {days} days. Enjoy your trip!\n"
        )

    state["itinerary"] = itinerary_text
    print(f"[Itinerary Agent] Itinerary generated successfully for '{destination}':\n")
    print(itinerary_text[:300] + "\n... [truncated for display] ...\n")
    print("--- [Itinerary Agent Completed] ---\n")
    return state
