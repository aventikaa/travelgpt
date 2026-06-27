from state import TravelState

# Mock route database: Maps (source, destination) -> List of route options
# Each option is a dict with transport_mode, travel_time, travel_cost, and route description
MOCK_ROUTES = {
    ("mangalore", "goa"): [
        {
            "transport_mode": "Flight",
            "travel_time": "1.5 hours",
            "travel_cost": 4500.0,
            "route": "Mangalore (IXE) to Goa (GOI) Flight"
        },
        {
            "transport_mode": "Train",
            "travel_time": "5.5 hours",
            "travel_cost": 650.0,
            "route": "Mangalore Central to Madgaon Junction via Konkan Railway"
        },
        {
            "transport_mode": "Bus",
            "travel_time": "8 hours",
            "travel_cost": 900.0,
            "route": "KSRTC Sleeper Bus via NH 66"
        }
    ],
    ("mangalore", "varkala"): [
        {
            "transport_mode": "Train",
            "travel_time": "8.5 hours",
            "travel_cost": 800.0,
            "route": "Mangalore Central to Varkala Sivagiri via Malabar Express"
        },
        {
            "transport_mode": "Flight",
            "travel_time": "4 hours (1 stop)",
            "travel_cost": 6500.0,
            "route": "Mangalore (IXE) to Thiruvananthapuram (TRV) Flight + Taxi"
        },
        {
            "transport_mode": "Bus",
            "travel_time": "11 hours",
            "travel_cost": 1200.0,
            "route": "Overnight KSRTC Bus to Trivandrum, Taxi to Varkala"
        }
    ],
    ("mangalore", "pondicherry"): [
        {
            "transport_mode": "Train",
            "travel_time": "13.5 hours",
            "travel_cost": 950.0,
            "route": "Mangalore to Pondicherry Express"
        },
        {
            "transport_mode": "Bus",
            "travel_time": "12 hours",
            "travel_cost": 1600.0,
            "route": "Private Sleeper Bus via Bangalore"
        }
    ],
    ("mangalore", "gokarna"): [
        {
            "transport_mode": "Train",
            "travel_time": "3.5 hours",
            "travel_cost": 350.0,
            "route": "Mangalore to Gokarna Road via Passenger Train"
        },
        {
            "transport_mode": "Bus",
            "travel_time": "5 hours",
            "travel_cost": 500.0,
            "route": "KSRTC Rajahamsa Bus via NH 66"
        },
        {
            "transport_mode": "Taxi",
            "travel_time": "4 hours",
            "travel_cost": 5000.0,
            "route": "Private Cab via NH 66"
        }
    ],
    ("mangalore", "kovalam"): [
        {
            "transport_mode": "Train",
            "travel_time": "9.5 hours",
            "travel_cost": 900.0,
            "route": "Mangalore to Trivandrum Central Train + Taxi to Kovalam"
        },
        {
            "transport_mode": "Flight",
            "travel_time": "4.5 hours (1 stop)",
            "travel_cost": 7000.0,
            "route": "Mangalore (IXE) to Trivandrum (TRV) Flight + Taxi"
        }
    ],
    ("mangalore", "udupi"): [
        {
            "transport_mode": "Bus",
            "travel_time": "1.5 hours",
            "travel_cost": 120.0,
            "route": "Express Service Bus via NH 66"
        },
        {
            "transport_mode": "Taxi",
            "travel_time": "1 hour",
            "travel_cost": 1800.0,
            "route": "Private Cab via NH 66"
        }
    ],
    ("mangalore", "murudeshwar"): [
        {
            "transport_mode": "Train",
            "travel_time": "2.5 hours",
            "travel_cost": 250.0,
            "route": "Mangalore to Murudeshwar Passenger Train"
        },
        {
            "transport_mode": "Bus",
            "travel_time": "3.5 hours",
            "travel_cost": 350.0,
            "route": "KSRTC Bus via NH 66"
        }
    ]
}


def route_tool(state: TravelState) -> TravelState:
    print("\n--- [Route Tool Node Execution] ---")
    source = state.get("source", "Mangalore").strip().lower()
    
    candidates = state.get("candidate_destinations", [])
    if not candidates:
        print("[Route Tool] Warning: No candidate_destinations found in state. Defaulting to ['Goa'].")
        candidates = ["Goa"]
        state["candidate_destinations"] = candidates
        
    budget = state.get("budget", 20000)
    preferences = [pref.lower() for pref in state.get("preferences", [])]
    
    candidates_data = []
    
    for selected_dest in candidates:
        dest_key = selected_dest.strip().lower()
        
        # Find matching routes in the mock database
        routes = MOCK_ROUTES.get((source, dest_key))
        
        # Absolute fallback route in case source-destination pair is not pre-defined
        fallback_route = {
            "transport_mode": "Bus",
            "travel_time": "6 hours",
            "travel_cost": 1000.0,
            "route": f"Standard Bus Route from {source.title()} to {selected_dest.title()}"
        }
        
        selected_option = None
        
        if routes:
            # Check preferences for transport modes
            pref_flight = "flight" in preferences or "air" in preferences
            pref_train = "train" in preferences or "rail" in preferences
            pref_bus = "bus" in preferences
            pref_taxi = "taxi" in preferences or "cab" in preferences
            
            # Filter options that fit the budget
            affordable_options = [opt for opt in routes if opt["travel_cost"] <= budget]
            if not affordable_options:
                # If nothing is strictly affordable, take the absolute cheapest option
                affordable_options = sorted(routes, key=lambda x: x["travel_cost"])
                
            # Select matching option matching preference first
            for opt in affordable_options:
                mode = opt["transport_mode"].lower()
                if (pref_flight and mode == "flight") or \
                   (pref_train and mode == "train") or \
                   (pref_bus and mode == "bus") or \
                   (pref_taxi and mode == "taxi"):
                    selected_option = opt
                    break
                    
            # If no preference matched or user has no transport preferences, choose dynamically
            if not selected_option:
                if budget >= 20000:
                    flights = [o for o in affordable_options if o["transport_mode"] == "Flight"]
                    taxis = [o for o in affordable_options if o["transport_mode"] == "Taxi"]
                    if flights:
                        selected_option = flights[0]
                    elif taxis:
                        selected_option = taxis[0]
                    else:
                        selected_option = affordable_options[0]
                else:
                    trains = [o for o in affordable_options if o["transport_mode"] == "Train"]
                    buses = [o for o in affordable_options if o["transport_mode"] == "Bus"]
                    if trains:
                        selected_option = trains[0]
                    elif buses:
                        selected_option = buses[0]
                    else:
                        selected_option = affordable_options[0]
        else:
            selected_option = fallback_route
            
        candidates_data.append({
            "destination": selected_dest,
            "route": selected_option["route"],
            "transport_mode": selected_option["transport_mode"],
            "travel_time": selected_option["travel_time"],
            "travel_cost": selected_option["travel_cost"]
        })
        
    state["candidates_data"] = candidates_data
    
    print(f"[Route Tool] Route calculations completed for all candidates:")
    for c in candidates_data:
        print(f"  - {c['destination']}: Mode={c['transport_mode']}, Cost={c['travel_cost']} INR")
    print("--- [Route Tool Completed] ---\n")
    return state
