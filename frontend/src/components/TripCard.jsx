export default function TripCard({ trip }) {

    if (!trip) return null;

    return (

        <div>

            <h2>{trip.destination}</h2>

            <p><b>Route:</b> {trip.route}</p>

            <p><b>Transport:</b> {trip.transport_mode}</p>

            <p><b>Travel Time:</b> {trip.travel_time}</p>

            <p><b>Total Cost:</b> ₹{trip.total_cost}</p>

            <hr />

            <pre
                style={{
                    whiteSpace: "pre-wrap"
                }}
            >
                {trip.itinerary}
            </pre>

        </div>

    );

}