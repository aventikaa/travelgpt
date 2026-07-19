import { useState } from "react";

export default function SearchBar({ onSearch, loading }) {

    const [query, setQuery] = useState("");

    function handleSubmit(e) {
        e.preventDefault();

        if (!query.trim()) return;

        onSearch(query);
    }

    return (

        <form className="search" onSubmit={handleSubmit}>
            <textarea
                rows="4"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Example: Plan a 4 day beach trip from Mangalore under ₹20,000"
            />

            <br />

            <button disabled={loading}>

                {loading ? "Planning..." : "Generate Trip"}

            </button>

        </form>

    );

}