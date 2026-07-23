"use client";

import { useState } from "react";
import { MarketRegimeView } from "../../../components/regime/MarketRegimeView";
import { Search } from "lucide-react";

export default function MarketPage() {
    const [selectedSymbol, setSelectedSymbol] = useState("INFY");
    const [searchInput, setSearchInput] = useState("");

    const handleSearch = (e: React.FormEvent) => {
        e.preventDefault();
        if (searchInput.trim()) {
            setSelectedSymbol(searchInput.trim().toUpperCase());
        }
    };

    return (
        <div className="flex flex-col h-full bg-[#09090b]">
            {/* Search header bar */}
            <div className="flex justify-between items-center py-3 px-6 border-b border-zinc-800">
                <h1 className="text-md font-bold text-zinc-100 font-mono tracking-tight uppercase">Index Core Platform</h1>
                <form onSubmit={handleSearch} className="relative flex items-center">
                    <input
                        type="text"
                        placeholder="Search ticker symbol (e.g. INFY, RELIANCE)..."
                        value={searchInput}
                        onChange={(e) => setSearchInput(e.target.value)}
                        className="bg-zinc-900 border border-zinc-800 text-xs px-3 py-1.5 pl-8 rounded-lg text-zinc-200 focus:outline-none focus:border-indigo-500 w-64"
                    />
                    <Search className="absolute left-2.5 h-3.5 w-3.5 text-zinc-500" />
                </form>
            </div>

            <MarketRegimeView symbol={selectedSymbol} />
        </div>
    );
}
