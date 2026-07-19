from state import TravelState


def reflection_agent(state: TravelState) -> TravelState:
    print("\n--- [Reflection Agent Node Execution] ---")

    budget = state.get("budget", 20000)
    total_cost = state.get("total_cost", 0)

    selected_destination = state.get("selected_destination")

    if not selected_destination:
        state["decision"] = "REPLAN"
        return state

    if total_cost <= budget:
        state["decision"] = "APPROVE"

        print(
            f"[Reflection Agent] APPROVED: {selected_destination}"
        )

    else:
        state["decision"] = "REPLAN"

        rejected = state.get("rejected_destinations", [])

        if selected_destination not in rejected:
            rejected.append(selected_destination)

        state["rejected_destinations"] = rejected

        state["retry_count"] = state.get(
            "retry_count",
            0
        ) + 1

        print(
            f"[Reflection Agent] REPLAN: {selected_destination}"
        )

    print("--- [Reflection Agent Completed] ---\n")

    return state