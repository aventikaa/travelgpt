import CostCard from "./CostCard";
import ItineraryCard from "./ItineraryCard";

export default function ResultCard({ trip }) {

    return (

        <div className="result">

            <h2>

                📍 {trip.destination}

            </h2>

            <div className="details">

                <p>🚆 {trip.transport_mode}</p>

                <p>🛣 {trip.route}</p>

                <p>🕒 {trip.travel_time}</p>

                <p>💰 ₹{trip.total_cost}</p>

            </div>

            <CostCard trip={trip} />

            <ItineraryCard trip={trip} />

        </div>

    )

}