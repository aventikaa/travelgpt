import sys
import os

# Ensure the backend directory is in the Python search path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from graph.travel_graph import graph


def run_test(name, query):
    print("\n" + "=" * 60)
    print(f"RUNNING TEST: {name}")
    print(f"Query: {query.strip()}")
    print("=" * 60)
    
    state = {
        "user_query": query
    }
    
    try:
        result = graph.invoke(state)
        print(f"\n--- {name.upper()} EXECUTION COMPLETED ---")
        print(f"Selected Destination: {result.get('selected_destination')}")
        print(f"Budget               : {result.get('budget')} INR")
        print(f"Total Cost           : {result.get('total_cost')} INR")
        print(f"Rejected Destinations: {result.get('rejected_destinations')}")
        print(f"Final Decision       : {result.get('decision')}")
        print(f"Retry Count          : {result.get('retry_count')}")
        
        if result.get("itinerary"):
            print("Itinerary Generated  : Yes (Itinerary Agent executed)")
            print("-" * 40)
            print("Itinerary Snippet:")
            lines = result["itinerary"].split("\n")
            print("\n".join(lines[:10]))
            print("...")
            print("-" * 40)
        else:
            print("Itinerary Generated  : No")
            
    except Exception as e:
        import traceback
        print(f"Execution failed with error: {e}")
        traceback.print_exc()


if __name__ == "__main__":
    print("Starting TravelGPT Graph Verification Tests...")
    
    # Test 1: Budget = 20000, Source = Mangalore, Days = 4, Preferences = beaches, food
    run_test(
        "Test 1 - Budget 20000 (Goa/Varkala rejected, Pondicherry approved)",
        """
        I have 20000 rupees.
        I am travelling from Mangalore.
        I have 4 days.
        I like beaches and food.
        """
    )
    
    # Test 2: Budget = 10000 (Expect safe stop / multiple rejections)
    run_test(
        "Test 2 - Budget 10000 (Expect all rejected, safe exit)",
        """
        I have 10000 rupees.
        I am travelling from Mangalore.
        I have 4 days.
        I like beaches and food.
        """
    )
    
    # Test 3: Budget = 50000 (Expect Goa approved immediately)
    run_test(
        "Test 3 - Budget 50000 (Expect Goa approved immediately)",
        """
        I have 50000 rupees.
        I am travelling from Mangalore.
        I have 4 days.
        I like beaches and food.
        """
    )
