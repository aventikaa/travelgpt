from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from graph.travel_graph import graph

app = FastAPI(
    title="TravelGPT API",
    version="1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
class TripRequest(BaseModel):
    query: str


@app.get("/")
def home():
    return {
        "status": "TravelGPT Backend Running"
    }


@app.post("/plan")
def generate_trip(request: TripRequest):

    initial_state = {
        "user_query": request.query
    }

    result = graph.invoke(initial_state)

    return  {
    "destination": result.get("selected_destination"),
    "route": result.get("route"),
    "transport_mode": result.get("transport_mode"),
    "travel_time": result.get("travel_time"),

    "travel_cost": result.get("travel_cost"),
    "stay_cost": result.get("stay_cost"),
    "food_cost": result.get("food_cost"),
    "misc_cost": result.get("misc_cost"),
    "total_cost": result.get("total_cost"),

    "itinerary": result.get("itinerary"),
    "reasoning": result.get("reasoning")
}