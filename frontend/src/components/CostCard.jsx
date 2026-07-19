export default function CostCard({ trip }) {

    return (

        <div className="cost">

            <h3>

                💰 Cost Breakdown

            </h3>

            <p>

                Travel

                <span>

                    ₹{trip.travel_cost}

                </span>

            </p>

            <p>

                Stay

                <span>

                    ₹{trip.stay_cost}

                </span>

            </p>

            <p>

                Food

                <span>

                    ₹{trip.food_cost}

                </span>

            </p>

            <p>

                Misc

                <span>

                    ₹{trip.misc_cost}

                </span>

            </p>

            <hr />

            <h2>

                ₹{trip.total_cost}

            </h2>

        </div>

    )

}