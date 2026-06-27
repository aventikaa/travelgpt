from typing import TypedDict, List, Optional


class TravelState(TypedDict):
    user_query: str
    budget: Optional[int]
    source: Optional[str]
    days: Optional[int]
    preferences: Optional[List[str]]
    candidate_destinations: Optional[List[str]]
    selected_destination: Optional[str]
    route: Optional[str]
    travel_time: Optional[str]
    transport_mode: Optional[str]
    travel_cost: Optional[float]
    stay_cost: Optional[float]
    food_cost: Optional[float]
    misc_cost: Optional[float]
    total_cost: Optional[float]
    decision: Optional[str]
    itinerary: Optional[str]
    rejected_destinations: Optional[List[str]]
    candidates_data: Optional[List[dict]]
    ranked_destinations: Optional[List[dict]]
    critic_feedback: Optional[str]
    retry_count: Optional[int]
    reasoning: Optional[str]