import json
import re
from pydantic import BaseModel, Field
from models.ollama import llm
from state import TravelState


class ReflectionDecision(BaseModel):
    decision: str = Field(
        description="The final validation decision. MUST be either 'APPROVE' or 'REPLAN'."
    )
    reasoning: str = Field(
        description="Detailed reasoning behind the decision, referencing the Critic feedback and budget constraints."
    )


def reflection_agent(state: TravelState) -> TravelState:
    print("\n--- [Reflection Agent Node Execution] ---")
    
    budget = state.get("budget", 20000)
    selected_dest = state.get("selected_destination")
    critic_feedback = state.get("critic_feedback", "No feedback available.")
    
    total_cost = state.get("total_cost", 0.0)
    
    # Initialize/increment retry counter
    retry_count = state.get("retry_count", 0)
    
    decision = None
    reasoning = None
    extracted_success = False
    
    # Pre-checks:
    # 1. No candidate selected
    if not selected_dest:
        decision = "REPLAN"
        reasoning = "No remaining candidates to evaluate."
        extracted_success = True
    # 2. Hard budget violation
    elif total_cost > budget:
        decision = "REPLAN"
        reasoning = f"Total cost ({total_cost} INR) exceeds budget ({budget} INR)."
        extracted_success = True
        
    if not extracted_success:
        system_prompt = (
            "You are a reflection agent in a travel planning system. Your job is to make a final decision: "
            "APPROVE the proposed plan or REPLAN (reject it and try a different candidate).\n\n"
            "Constraints:\n"
            f"- Budget Limit: {budget} INR\n"
            f"- Selected Destination: {selected_dest}\n"
            f"- Proposed Plan Total Cost: {total_cost} INR\n\n"
            "Critic Feedback:\n"
            f"{critic_feedback}\n\n"
            "Rules:\n"
            "1. If the Total Cost is strictly greater than the Budget Limit, you MUST decide REPLAN.\n"
            "2. If the Critic feedback identifies critical risks (such as budget overruns, long/uncomfortable transit times), you should decide REPLAN.\n"
            "3. If the plan fits within budget constraints and the Critic's suggestions are minor, decide APPROVE.\n\n"
            "Respond ONLY with a valid JSON object matching this schema:\n"
            "{\n"
            '  "decision": "APPROVE" or "REPLAN",\n'
            '  "reasoning": "Detailed justification."\n'
            "}\n"
            "Do not include any extra text, markdown formatting (like ```json), or explanations."
        )
        
        query_prompt = "Reflect on the plan and Critic feedback and respond with your decision (APPROVE or REPLAN) and reasoning."
        
        try:
            structured_llm = llm.with_structured_output(ReflectionDecision)
            extracted = structured_llm.invoke([
                ("system", system_prompt),
                ("user", query_prompt)
            ])
            
            if extracted and extracted.decision:
                decision = extracted.decision.strip().upper()
                reasoning = extracted.reasoning
                extracted_success = True
                print("[Reflection Agent] Structured output extraction succeeded.")
        except Exception as e:
            print(f"[Reflection Agent] Structured output failed: {e}. Falling back to manual JSON parsing...")
            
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
                decision = str(data.get("decision", "")).strip().upper()
                reasoning = data.get("reasoning", "")
                if decision in ["APPROVE", "REPLAN"]:
                    extracted_success = True
                    print("[Reflection Agent] Manual JSON parsing succeeded.")
            except Exception as fallback_err:
                print(f"[Reflection Agent] Manual parsing failed: {fallback_err}. Using rule-based validation.")
                
    # Rule-based fallback if everything else fails
    if not extracted_success or decision not in ["APPROVE", "REPLAN"]:
        if total_cost > budget:
            decision = "REPLAN"
            reasoning = f"Rule-based fallback: Total cost ({total_cost} INR) exceeds budget ({budget} INR)."
        else:
            decision = "APPROVE"
            reasoning = f"Rule-based fallback: Total cost ({total_cost} INR) is within budget ({budget} INR)."
            
    # Print the extensive debug logging required
    print(f"\n================ [REFLECTION DEBUG LOG] ================")
    print(f"Current Destination  : {selected_dest}")
    print(f"Budget               : {budget} INR")
    print(f"Total Cost           : {total_cost} INR")
    print(f"Rejected Destinations: {state.get('rejected_destinations') or []}")
    print(f"Decision             : {decision}")
    print(f"Reasoning            : {reasoning}")
    print(f"Retry Count          : {retry_count}")
    print(f"=========================================================\n")
    
    state["decision"] = decision
    state["reasoning"] = reasoning
    
    if decision == "REPLAN":
        # Increment retry count
        state["retry_count"] = retry_count + 1
        
        # Add current destination to rejected list
        rejected = state.get("rejected_destinations") or []
        if selected_dest and selected_dest not in rejected:
            rejected.append(selected_dest)
        state["rejected_destinations"] = rejected
        
        # Reset current plan parameters so they are generated/calculated fresh or not carried over
        state["selected_destination"] = None
        state["route"] = None
        state["transport_mode"] = None
        state["travel_time"] = None
        state["travel_cost"] = None
        state["stay_cost"] = None
        state["food_cost"] = None
        state["misc_cost"] = None
        state["total_cost"] = None
        print(f"[Reflection Agent] Re-planning triggered. '{selected_dest}' added to rejected list: {state['rejected_destinations']}")
    else:
        print(f"[Reflection Agent] Plan approved for '{selected_dest}'!")
        
    print("--- [Reflection Agent Completed] ---\n")
    return state
