import ReactMarkdown from "react-markdown";

export default function Itinerary({ itinerary }) {
    if (!itinerary) return null;

    return (
        <div className="card">
            <h2>🗺 Itinerary</h2>

            <ReactMarkdown>
                {itinerary}
            </ReactMarkdown>
        </div>
    );
}