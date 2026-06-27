import re
from models.ollama import llm
from state import TravelState


def critic_agent(state: TravelState) -> TravelState:
    print("\n--- [Critic Agent Node Execution] ---")
    
    selected_dest = state.get("selected_destination")
    if not selected_dest:
        print("[Critic Agent] No selected destination to critique.")
        state["critic_feedback"] = "No destination selected."
        return state
        
    budget = state.get("budget", 20000)
    preferences = state.get("preferences", [])
    candidates_data = state.get("candidates_data", [])
    
    # Extract details of the selected candidate
    selected_data = next((c for c in candidates_data if c["destination"] == selected_dest), None)
    if not selected_data:
        selected_data = {}
        
    total_cost = selected_data.get("total_cost", 0.0)
    route = selected_data.get("route", "N/A")
    transport_mode = selected_data.get("transport_mode", "N/A")
    travel_time = selected_data.get("travel_time", "N/A")
    
    # Extract alternative candidates details
    other_candidates = [c for c in candidates_data if c["destination"] != selected_dest]
    other_info_list = []
    for c in other_candidates:
        other_info_list.append(
            f"- {c['destination']}: Total Cost = {c.get('total_cost')} INR, Route = {c.get('route')} ({c.get('transport_mode')})"
        )
    other_candidates_str = "\n".join(other_info_list) if other_info_list else "None"
    
    system_prompt = (
        "You are an expert travel critic agent. Your task is to critique the proposed travel plan for the selected destination "
        "and provide structural feedback focusing on potential risks and better options among the alternatives.\n\n"
        "Critique criteria:\n"
        "1. Budget Risks: Evaluate if the total cost is close to or exceeds the budget limit.\n"
        "2. Travel Risks: Analyze if the transit duration or transport mode poses any inconvenience.\n"
        "3. Weak Preference Matches: Identify if any user preferences are not fully matched.\n"
        "4. Better Alternatives: Compare with other candidates and suggest if another option might be a better fit.\n\n"
        "Selected Plan:\n"
        f"- Destination: {selected_dest}\n"
        f"- Total Cost: {total_cost} INR (Budget Limit: {budget} INR)\n"
        f"- Route: {route} (Mode: {transport_mode}, Transit Time: {travel_time})\n"
        f"- User Preferences: {preferences}\n\n"
        "Alternative Candidates:\n"
        f"{other_candidates_str}\n\n"
        "Provide a clear, detailed critique in plain text format. Focus on risks. Keep it concise."
    )
    
    query_prompt = f"Critique the selected plan for {selected_dest} and compare it to alternatives."
    
    feedback = ""
    try:
        response = llm.invoke([
            ("system", system_prompt),
            ("user", query_prompt)
        ])
        feedback = response.content.strip()
        print("[Critic Agent] LLM execution succeeded.")
    except Exception as e:
        print(f"[Critic Agent] LLM execution failed: {e}. Using deterministic critic feedback.")
        
        # Rule-based fallback critique
        critique_parts = []
        if total_cost > budget:
            critique_parts.append(f"[Budget Risk] Total cost ({total_cost} INR) exceeds budget ({budget} INR).")
        elif total_cost >= budget * 0.9:
            critique_parts.append(f"[Budget Risk] Total cost ({total_cost} INR) is very close to budget limit ({budget} INR).")
            
        try:
            hours_match = re.findall(r"[-+]?\d*\.\d+|\d+", travel_time)
            hours = float(hours_match[0]) if hours_match else 6.0
            if hours > 8:
                critique_parts.append(f"[Travel Risk] Long transit duration of {travel_time} via {transport_mode}.")
        except Exception:
            pass
            
        if other_candidates:
            cheaper_options = [c for c in other_candidates if c.get("total_cost", 999999) < total_cost]
            if cheaper_options:
                cheaper_names = ", ".join([c["destination"] for c in cheaper_options])
                critique_parts.append(f"[Alternative Option] {cheaper_names} are cheaper than {selected_dest}.")
                
        if not critique_parts:
            critique_parts.append(f"No major risks identified. {selected_dest} fits within constraints.")
            
        feedback = "\n".join(critique_parts)
        
    state["critic_feedback"] = feedback
    print(f"[Critic Feedback for {selected_dest}]:\n{feedback}\n")
    print("--- [Critic Agent Completed] ---\n")
    return state
