from langgraph.graph import StateGraph
from langgraph.graph import END

from state import TravelState

from agents.planner_agent import planner_agent
from agents.destination_agent import destination_agent
from tools.route_tool import route_tool
from tools.cost_tool import cost_tool
from agents.ranking_agent import ranking_agent
from agents.critic_agent import critic_agent
from agents.reflection_agent import reflection_agent
from agents.itinerary_agent import itinerary_agent


builder = StateGraph(TravelState)

builder.add_node(
    "planner",
    planner_agent
)

builder.add_node(
    "destination",
    destination_agent
)

builder.add_node(
    "route_tool",
    route_tool
)

builder.add_node(
    "cost_tool",
    cost_tool
)

builder.add_node(
    "ranking",
    ranking_agent
)

builder.add_node(
    "critic",
    critic_agent
)

builder.add_node(
    "reflection",
    reflection_agent
)

builder.add_node(
    "itinerary",
    itinerary_agent
)

builder.set_entry_point("planner")

builder.add_edge(
    "planner",
    "destination"
)

builder.add_edge(
    "destination",
    "route_tool"
)

builder.add_edge(
    "route_tool",
    "cost_tool"
)

builder.add_edge(
    "cost_tool",
    "ranking"
)

builder.add_edge(
    "ranking",
    "critic"
)

builder.add_edge(
    "critic",
    "reflection"
)


# Conditional edge from reflection
def route_decision(state: TravelState):
    if state.get("retry_count", 0) > 3:
        print("[Graph] Max retries reached (> 3). Forcing END to prevent infinite loop.")
        return "END"
        
    decision = state.get("decision", "REPLAN")
    if decision == "APPROVE":
        return "itinerary"
        
    # Check if there are remaining candidate destinations that haven't been rejected
    candidates = state.get("candidate_destinations") or []
    rejected = state.get("rejected_destinations") or []
    remaining = [c for c in state["candidate_destinations"] if c not in state["rejected_destinations"]]
    
    if remaining:
        print(f"[Graph] Re-routing to 'ranking' to evaluate remaining candidates: {remaining}")
        return "ranking"
    else:
        # Current batch is exhausted. If no candidate_destinations were generated in the last batch run,
        # it means all possible candidates are exhausted and we must stop to prevent an infinite loop.
        if not candidates:
            print("[Graph] All candidate destinations exhausted. Stopping execution.")
            return "END"
            
        print("[Graph] All candidates in current batch rejected. Re-routing to 'destination' for new candidates.")
        return "destination"


builder.add_conditional_edges(
    "reflection",
    route_decision,
    {
        "itinerary": "itinerary",
        "ranking": "ranking",
        "destination": "destination",
        "END": END
    }
)

builder.add_edge(
    "itinerary",
    END
)

graph = builder.compile()