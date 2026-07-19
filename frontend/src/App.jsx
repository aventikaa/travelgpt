import { useState } from "react";
import SearchBar from "./components/SearchBar";
import ResultCard from "./components/ResultCard";
import ProgressBar from "./components/ProgressBar";
import { generateTrip } from "./services/api";
import Itinerary from "./components/ItineraryCard";
import "./styles/Navbar.css";
import "./styles/App.css";
import "./styles/Navbar.css";
import "./styles/SearchBar.css";
import "./styles/ProgressBar.css";
import "./styles/ResultCard.css";
import "./styles/CostCard.css";
import "./styles/Itinerary.css";

function App() {

  const [trip, setTrip] = useState(null);
  const [loading, setLoading] = useState(false);

  async function handleSearch(query) {

    setLoading(true);
    setTrip(null);

    try {

      const result = await generateTrip(query);

      setTrip(result);

    }

    catch (err) {

      alert(err.message);

    }

    finally {

      setLoading(false);

    }

  }

  return (

    <div className="app">

      <div className="hero">

        <h1>✈ TravelGPT</h1>

        <p>
          Multi-Agent AI Travel Planner
        </p>

      </div>

      <SearchBar
        loading={loading}
        onSearch={handleSearch}
      />

      {loading && <ProgressBar />}

      {trip &&

        <ResultCard
          trip={trip}
        />

      }

    </div>

  );

}

export default App;
