from state import TravelState


def reflection_agent(state: TravelState) -> TravelState:
    print("\n--- [Reflection Agent] ---")

    budget = state.get("budget", 0)
    total_cost = state.get("total_cost", 0)

    selected = state.get("selected_destination")

    rejected = state.get("rejected_destinations", [])
    retry = state.get("retry_count", 0)

    # ------------------------
    # Hard Rules
    # ------------------------

    if total_cost <= budget:

        state["decision"] = "APPROVE"
        state["reasoning"] = "Plan satisfies budget."

        print(f"[Reflection] APPROVED -> {selected}")

        return state

    # ------------------------
    # Reject
    # ------------------------

    state["decision"] = "REPLAN"

    state["reasoning"] = (
        f"{selected} exceeds budget "
        f"({total_cost} > {budget})"
    )

    if selected not in rejected:
        rejected.append(selected)

    state["rejected_destinations"] = rejected
    state["retry_count"] = retry + 1

    print(f"[Reflection] REJECTED -> {selected}")
    print(f"[Reflection] Rejected list = {rejected}")

    return state