import { useEffect, useState } from "react";

const agents = [

    "Planner",

    "Destination",

    "Route",

    "Cost",

    "Ranking",

    "Critic",

    "Itinerary"

];

export default function ProgressBar() {

    const [step, setStep] = useState(0);

    useEffect(() => {

        const timer = setInterval(() => {

            setStep(s =>

                s < agents.length - 1 ? s + 1 : s

            );

        }, 900);

        return () => clearInterval(timer);

    }, []);

    return (

        <div>

            <h3>Travel Agents Working...</h3>

            {

                agents.map((agent, index) =>

                    <p
                        key={agent}
                        style={{

                            color: index <= step ? "green" : "gray"

                        }}

                    >

                        {index <= step ? "✔" : "○"} {agent}

                    </p>

                )

            }

        </div>

    );

}