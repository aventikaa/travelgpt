from flask import Flask, request, jsonify
from graph.travel_graph import graph
import traceback

app = Flask(__name__)


def validate_plan_request(data):
    if not data:
        return "Missing JSON request body"
        
    budget = data.get("budget")
    source = data.get("source")
    days = data.get("days")
    preferences = data.get("preferences")
    
    if budget is None:
        return "Missing required field: 'budget'"
    if not isinstance(budget, int) or budget <= 0:
        return "Field 'budget' must be a positive integer"
        
    if source is None:
        return "Missing required field: 'source'"
    if not isinstance(source, str) or not source.strip():
        return "Field 'source' must be a non-empty string"
        
    if days is None:
        return "Missing required field: 'days'"
    if not isinstance(days, int) or days <= 0:
        return "Field 'days' must be a positive integer"
        
    if preferences is not None:
        if not isinstance(preferences, list) or not all(isinstance(p, str) for p in preferences):
            return "Field 'preferences' must be a list of strings"
            
    return None


@app.route("/plan-trip", methods=["POST"])
def plan_trip():
    try:
        data = request.get_json(silent=True)
        validation_error = validate_plan_request(data)
        if validation_error:
            return jsonify({
                "error": "Validation Error",
                "message": validation_error
            }), 400
            
        # Initialize state with request parameters
        # This will bypass the LLM constraint extraction inside planner_agent
        state = {
            "budget": data["budget"],
            "source": data["source"],
            "days": data["days"],
            "preferences": data.get("preferences", []),
            "retry_count": 0,
            "rejected_destinations": []
        }
        
        # Invoke the LangGraph workflow
        result = graph.invoke(state)
        
        # Check if a destination was approved
        decision = result.get("decision")
        if decision != "APPROVE":
            return jsonify({
                "error": "Optimization Failure",
                "message": "Could not find a suitable travel plan within the given constraints.",
                "rejected_destinations": result.get("rejected_destinations", []),
                "retry_count": result.get("retry_count", 0)
            }), 422
            
        # Format successful response
        response_payload = {
            "destination": result.get("selected_destination"),
            "ranking": result.get("ranked_destinations", []),
            "reasoning": result.get("reasoning"),
            "itinerary": result.get("itinerary"),
            "costs": {
                "travel_cost": result.get("travel_cost"),
                "stay_cost": result.get("stay_cost"),
                "food_cost": result.get("food_cost"),
                "misc_cost": result.get("misc_cost"),
                "total_cost": result.get("total_cost")
            },
            "route": result.get("route")
        }
        
        return jsonify(response_payload), 200
        
    except Exception as e:
        app.logger.error(f"Error planning trip: {str(e)}\n{traceback.format_exc()}")
        return jsonify({
            "error": "Internal Server Error",
            "message": "An unexpected error occurred during trip planning.",
            "details": str(e)
        }), 500


if __name__ == "__main__":
    app.run(debug=True)