"use client";

import React, { useState } from "react";
import {
    Search,
    Database,
    Network,
    ShieldAlert,
    FileText,
    Plus,
    Activity,
    CheckCircle,
    Server,
    UserCheck,
    Eye,
    BookOpen
} from "lucide-react";

const generateRandomId = () => Math.random().toString(36).substring(2, 11);

interface SearchResult {
    record_id: string;
    name: string;
    data_type: string;
    classification_level: string;
    score: number;
    matched_entities: string[];
    text_snippet: string;
}

interface Citation {
    citation_id: string;
    record_id: string;
    source_name: string;
    data_type: string;
    confidence: number;
}

interface RAGContext {
    snapshot_id: string;
    query: string;
    assembled_context: string;
    summary: string;
    citations: Citation[];
    data_quality_score: number;
    timestamp: string;
}

interface DocumentItem {
    name: string;
    description: string;
    data_type: string;
    source_system: string;
    classification_level: string;
    processed_chunks: number;
    resolved_entity?: string;
}

interface GraphNode {
    id: string;
    name: string;
    type: string;
    ref_id: string;
    quality: number;
}

interface GraphLink {
    source: string;
    target: string;
    type: string;
    weight: number;
}

interface AuditLog {
    id: string;
    action: string;
    resource_type: string;
    access_granted: boolean;
    classification_checked: string;
    timestamp: string;
}

export default function KnowledgeDashboard() {
    const [activeTab, setActiveTab] = useState<"search" | "ingest" | "graph" | "governance">("search");

    // Search States
    const [searchQuery, setSearchQuery] = useState("");
    const [searchClearance, setSearchClearance] = useState("INTERNAL");
    const [searchResults, setSearchResults] = useState<SearchResult[]>([
        {
            record_id: "rec-1",
            name: "Apple_Q3_Financial_Release.pdf",
            data_type: "Financial Statement",
            classification_level: "INTERNAL",
            score: 0.92,
            matched_entities: ["Apple Inc."],
            text_snippet: "Apple Inc. reports record Q3 revenues exceeding expectations, driven by global iPhone upgrades and service memberships expansion."
        },
        {
            record_id: "rec-2",
            name: "US_Macro_Inflation_Forecast.csv",
            data_type: "Economic Data",
            classification_level: "PUBLIC",
            score: 0.74,
            matched_entities: ["Fed Funds Rate"],
            text_snippet: "CPI indicators rose by 0.3% month-on-month, holding fed funds rates steady near historic bands."
        }
    ]);
    const [ragContext, setRagContext] = useState<RAGContext | null>({
        snapshot_id: "snap-a4b9-11ed",
        query: "AAPL Q3 and inflation rate outlook",
        assembled_context: "[REF-1] Apple Q3 revenue reports overperformed.\n[REF-2] CPI indexes holding interest rate bands study.",
        summary: "Verified performance showing revenue boosts alongside stable interest rate bands.",
        citations: [
            { citation_id: "REF-1", record_id: "rec-1", source_name: "Apple_Q3_Financial_Release.pdf", data_type: "Financial Statement", confidence: 0.92 },
            { citation_id: "REF-2", record_id: "rec-2", source_name: "US_Macro_Inflation_Forecast.csv", data_type: "Economic Data", confidence: 0.74 }
        ],
        data_quality_score: 0.83,
        timestamp: "2026-07-22T22:50:00"
    });
    const [isLoading, setIsLoading] = useState(false);

    // Ingest States
    const [docName, setDocName] = useState("");
    const [docType, setDocType] = useState("News");
    const [docSource, setDocSource] = useState("Reuters");
    const [docClearance, setDocClearance] = useState("INTERNAL");
    const [docContent, setDocContent] = useState("");
    const [documents, setDocuments] = useState<DocumentItem[]>([
        { name: "Apple_Q3_Financial_Release.pdf", description: "Apple Inc. record revenues Q3", data_type: "Financial Statement", source_system: "SEC EDGAR", classification_level: "INTERNAL", processed_chunks: 12, resolved_entity: "Apple Inc." },
        { name: "US_Macro_Inflation_Forecast.csv", description: "CPI metrics overview", data_type: "Economic Data", source_system: "FRED Database", classification_level: "PUBLIC", processed_chunks: 4, resolved_entity: "Fed Funds Rate" }
    ]);

    // Graph States
    const [nodes, setNodes] = useState<GraphNode[]>([
        { id: "node-1", name: "Apple Inc.", type: "Stock", ref_id: "AAPL", quality: 0.98 },
        { id: "node-2", name: "Tim Cook", type: "Executive", ref_id: "EXEC-COOK", quality: 0.95 },
        { id: "node-3", name: "S&P 500 Index", type: "Index", ref_id: "SPX", quality: 1.0 },
        { id: "node-4", name: "Technology Sector", type: "Sector", ref_id: "SEC-TECH", quality: 0.9 },
        { id: "node-5", name: "Supplier Co", type: "Institution", ref_id: "SUPP-01", quality: 0.75 }
    ]);
    const [links, setLinks] = useState<GraphLink[]>([
        { source: "node-2", target: "node-1", type: "Executive of", weight: 1.0 },
        { source: "node-1", target: "node-3", type: "Member of", weight: 0.95 },
        { source: "node-1", target: "node-4", type: "Industry Sector", weight: 1.0 },
        { source: "node-5", target: "node-1", type: "Supplier", weight: 0.8 }
    ]);

    const [newNodeName, setNewNodeName] = useState("");
    const [newNodeType, setNewNodeType] = useState("Stock");
    const [newNodeRef, setNewNodeRef] = useState("");

    const [newLinkSource, setNewLinkSource] = useState("");
    const [newLinkTarget, setNewLinkTarget] = useState("");
    const [newLinkType, setNewLinkType] = useState("Supplier");
    const [newLinkWeight, setNewLinkWeight] = useState("1.0");

    // Governance States
    const [userClearance, setUserClearance] = useState("INTERNAL");
    const [resourceClearance, setResourceClearance] = useState("RESTRICTED");
    const [clearanceResult, setClearanceResult] = useState<boolean | null>(null);
    const [audits, setAudits] = useState<AuditLog[]>([
        { id: "aud-1", action: "QUERY", resource_type: "DataLakeRecord", access_granted: true, classification_checked: "INTERNAL", timestamp: "2026-07-22 22:45" },
        { id: "aud-2", action: "EXTRACT", resource_type: "KnowledgeSnapshot", access_granted: false, classification_checked: "CONFIDENTIAL", timestamp: "2026-07-22 22:47" }
    ]);

    // Handlers
    const handleSearch = (e: React.FormEvent) => {
        e.preventDefault();
        if (!searchQuery.trim()) return;
        setIsLoading(true);

        setTimeout(() => {
            // Perform basic matching simulating API filter logic
            const filtered = [
                {
                    record_id: `rec-${Math.random()}`,
                    name: `Resolved_Insight_${searchQuery.replace(/ /g, "_")}.md`,
                    data_type: "Research Note",
                    classification_level: searchClearance,
                    score: 0.88,
                    matched_entities: [searchQuery.toUpperCase().includes("AAPL") ? "Apple Inc." : "Inferred Entity"],
                    text_snippet: `Extracted semantic content parsing: ${searchQuery}. Relevant financial parameters registered inside enterprise data indices.`
                }
            ];
            setSearchResults(filtered);

            setRagContext({
                snapshot_id: `snap-${generateRandomId()}`,
                query: searchQuery,
                assembled_context: `[REF-1] Extracted details for: ${searchQuery}.`,
                summary: `Evaluated financial signals context matching: ${searchQuery}`,
                citations: [
                    { citation_id: "REF-1", record_id: filtered[0].record_id, source_name: filtered[0].name, data_type: "Research Note", confidence: 0.88 }
                ],
                data_quality_score: 0.88,
                timestamp: new Date().toISOString()
            });

            // Log Audit
            setAudits(prev => [
                {
                    id: `aud-${generateRandomId()}`,
                    action: "QUERY",
                    resource_type: "DataLakeRecord",
                    access_granted: true,
                    classification_checked: searchClearance,
                    timestamp: "2026-07-22 22:54"
                },
                ...prev
            ]);

            setIsLoading(false);
        }, 800);
    };

    const handleIngest = (e: React.FormEvent) => {
        e.preventDefault();
        if (!docName || !docContent) return;

        const newDoc: DocumentItem = {
            name: docName,
            description: docContent.substring(0, 80) + "...",
            data_type: docType,
            source_system: docSource,
            classification_level: docClearance,
            processed_chunks: Math.ceil(docContent.length / 300),
            resolved_entity: docContent.includes("Apple") ? "Apple Inc." : "General Symbol"
        };

        setDocuments(prev => [newDoc, ...prev]);

        // Auto resolve graph nodes if matching keywords
        if (docContent.includes("Apple") && !nodes.some(n => n.name === "Apple Inc.")) {
            setNodes(prev => [...prev, { id: `node-${generateRandomId()}`, name: "Apple Inc.", type: "Stock", ref_id: "AAPL", quality: 0.98 }]);
        }

        // Add audit log
        setAudits(prev => [
            {
                id: `aud-${generateRandomId()}`,
                action: "INGEST",
                resource_type: "DataLakeRecord",
                access_granted: true,
                classification_checked: docClearance,
                timestamp: "2026-07-22 20:30"
            },
            ...prev
        ]);

        // Reset
        setDocName("");
        setDocContent("");
    };

    const handleAddNode = (e: React.FormEvent) => {
        e.preventDefault();
        if (!newNodeName) return;

        const node: GraphNode = {
            id: `node-${generateRandomId()}`,
            name: newNodeName,
            type: newNodeType,
            ref_id: newNodeRef || `REG-${newNodeName.substring(0, 3).toUpperCase()}`,
            quality: 0.90
        };

        setNodes(prev => [...prev, node]);
        setNewNodeName("");
        setNewNodeRef("");
    };

    const handleAddLink = (e: React.FormEvent) => {
        e.preventDefault();
        if (!newLinkSource || !newLinkTarget) return;

        const link: GraphLink = {
            source: newLinkSource,
            target: newLinkTarget,
            type: newLinkType,
            weight: parseFloat(newLinkWeight) || 1.0
        };

        setLinks(prev => [...prev, link]);
    };

    const handleCheckClearance = () => {
        const levels = ["PUBLIC", "INTERNAL", "RESTRICTED", "CONFIDENTIAL"];
        const uIdx = levels.indexOf(userClearance);
        const rIdx = levels.indexOf(resourceClearance);
        const allowed = uIdx >= rIdx;
        setClearanceResult(allowed);

        setAudits(prev => [
            {
                id: `aud-${generateRandomId()}`,
                action: "GOVERNANCE",
                resource_type: "AccessClearanceCheck",
                access_granted: allowed,
                classification_checked: `${userClearance} vs ${resourceClearance}`,
                timestamp: "2026-07-22 20:35"
            },
            ...prev
        ]);
    };

    return (
        <div className="flex h-screen bg-[#05070A] text-white">
            {/* Sidebar Navigation */}
            <div className="w-64 border-r border-[#1A202C] bg-[#0A0D14] p-4 flex flex-col justify-between">
                <div>
                    <div className="mb-8 flex items-center space-x-2">
                        <Database className="h-6 w-6 text-[#38BDF8]" />
                        <span className="text-lg font-bold tracking-wider text-[#38BDF8]">Enterprise Knowledge</span>
                    </div>

                    <nav className="space-y-1">
                        <button
                            onClick={() => setActiveTab("search")}
                            className={`flex w-full items-center space-x-3 rounded px-3 py-2 text-sm font-medium transition ${activeTab === "search" ? "bg-[#1E293B] text-[#38BDF8] border-l-2 border-[#38BDF8]" : "text-[#94A3B8] hover:bg-[#111827] hover:text-white"
                                }`}
                        >
                            <Search className="h-4 w-4" />
                            <span>Semantic Search</span>
                        </button>
                        <button
                            onClick={() => setActiveTab("ingest")}
                            className={`flex w-full items-center space-x-3 rounded px-3 py-2 text-sm font-medium transition ${activeTab === "ingest" ? "bg-[#1E293B] text-[#38BDF8] border-l-2 border-[#38BDF8]" : "text-[#94A3B8] hover:bg-[#111827] hover:text-white"
                                }`}
                        >
                            <FileText className="h-4 w-4" />
                            <span>Document Library</span>
                        </button>
                        <button
                            onClick={() => setActiveTab("graph")}
                            className={`flex w-full items-center space-x-3 rounded px-3 py-2 text-sm font-medium transition ${activeTab === "graph" ? "bg-[#1E293B] text-[#38BDF8] border-l-2 border-[#38BDF8]" : "text-[#94A3B8] hover:bg-[#111827] hover:text-white"
                                }`}
                        >
                            <Network className="h-4 w-4" />
                            <span>Knowledge Graph</span>
                        </button>
                        <button
                            onClick={() => setActiveTab("governance")}
                            className={`flex w-full items-center space-x-3 rounded px-3 py-2 text-sm font-medium transition ${activeTab === "governance" ? "bg-[#1E293B] text-[#38BDF8] border-l-2 border-[#38BDF8]" : "text-[#94A3B8] hover:bg-[#111827] hover:text-white"
                                }`}
                        >
                            <ShieldAlert className="h-4 w-4" />
                            <span>Governance Portal</span>
                        </button>
                    </nav>
                </div>

                <div className="border-t border-[#1A202C] pt-4 text-xs text-[#64748B]">
                    <div className="flex items-center space-x-2">
                        <Server className="h-3.5 w-3.5" />
                        <span>Governed Schema Node 1.0</span>
                    </div>
                </div>
            </div>

            {/* Main Content Area */}
            <main className="flex-1 overflow-y-auto p-8">
                {/* 1. SEMANTIC SEARCH TAB */}
                {activeTab === "search" && (
                    <div className="space-y-6">
                        <div>
                            <h1 className="text-2xl font-bold tracking-tight text-white">Hybrid Semantic Search</h1>
                            <p className="text-sm text-[#94A3B8]">Query vector indexes and resolved knowledge networks in a single workspace.</p>
                        </div>

                        <form onSubmit={handleSearch} className="flex space-x-4 bg-[#0A0D14] p-4 rounded-lg border border-[#1A202C]">
                            <div className="relative flex-1">
                                <Search className="absolute left-3 top-2.5 h-4 w-4 text-[#64748B]" />
                                <input
                                    type="text"
                                    placeholder="Type natural language financial questions... (e.g. AAPL Q3)"
                                    value={searchQuery}
                                    onChange={(e) => setSearchQuery(e.target.value)}
                                    className="w-full rounded border border-[#1A202C] bg-[#05070A] pl-10 pr-4 py-2 text-sm text-white placeholder-[#64748B] focus:outline-none focus:ring-1 focus:ring-[#38BDF8]"
                                />
                            </div>

                            <select
                                value={searchClearance}
                                onChange={(e) => setSearchClearance(e.target.value)}
                                className="rounded border border-[#1A202C] bg-[#05070A] px-3 py-2 text-xs text-white uppercase"
                            >
                                <option value="PUBLIC">Public</option>
                                <option value="INTERNAL">Internal</option>
                                <option value="RESTRICTED">Restricted</option>
                                <option value="CONFIDENTIAL">Confidential</option>
                            </select>

                            <button
                                type="submit"
                                disabled={isLoading}
                                className="rounded bg-[#0284C7] px-4 py-2 text-sm font-semibold hover:bg-[#0369A1] transition disabled:opacity-50"
                            >
                                {isLoading ? "Searching..." : "Search"}
                            </button>
                        </form>

                        <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
                            {/* Matches */}
                            <div className="lg:col-span-2 space-y-4">
                                <h3 className="text-sm font-semibold text-[#94A3B8] uppercase tracking-wider flex items-center">
                                    <BookOpen className="mr-2 h-4 w-4 text-[#38BDF8]" />
                                    Semantic Search Matches
                                </h3>

                                <div className="space-y-4">
                                    {searchResults.map((res) => (
                                        <div key={res.record_id} className="bg-[#0A0D14] p-4 rounded border border-[#1A202C] hover:border-[#38BDF8] transition">
                                            <div className="flex items-center justify-between mb-2">
                                                <div className="flex items-center space-x-2">
                                                    <span className="text-sm font-bold text-white">{res.name}</span>
                                                    <span className="rounded bg-[#1E293B] px-2 py-0.5 text-xxs text-[#38BDF8]">{res.data_type}</span>
                                                </div>
                                                <div className="flex items-center space-x-1.5">
                                                    <span className="text-xs text-[#94A3B8]">Confidence Score:</span>
                                                    <span className="text-xs font-bold text-[#10B981]">{(res.score * 100).toFixed(0)}%</span>
                                                </div>
                                            </div>
                                            <p className="text-sm text-[#94A3B8] leading-relaxed mb-3">{res.text_snippet}</p>
                                            <div className="flex items-center justify-between pt-2 border-t border-[#161D2A] text-xs">
                                                <div className="flex space-x-1.5 items-center">
                                                    <span className="text-[#64748B]">Matched Nodes:</span>
                                                    {res.matched_entities.map((m) => (
                                                        <span key={m} className="rounded bg-[#0284C7]/20 border border-[#0284C7]/30 text-[#0284C7] px-1.5 py-0.5 font-medium">{m}</span>
                                                    ))}
                                                </div>
                                                <span className="rounded text-[#EF4444] border border-[#EF4444]/30 bg-[#EF4444]/10 px-2 py-0.5 text-xxs font-semibold uppercase">{res.classification_level}</span>
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            </div>

                            {/* RAG Context Snapshot Panel */}
                            <div className="space-y-4">
                                <h3 className="text-sm font-semibold text-[#94A3B8] uppercase tracking-wider flex items-center">
                                    <Activity className="mr-2 h-4 w-4 text-[#38BDF8]" />
                                    Immutable RAG Snapshot
                                </h3>

                                {ragContext ? (
                                    <div className="bg-[#0D1527] border border-[#1E3A8A] rounded-lg p-5 space-y-4">
                                        <div className="flex items-center justify-between border-b border-[#1E293B] pb-3">
                                            <div className="flex flex-col">
                                                <span className="text-xxs text-[#38BDF8] uppercase tracking-widest font-semibold">Snapshot ID</span>
                                                <span className="text-xs font-mono text-white">{ragContext.snapshot_id}</span>
                                            </div>
                                            <span className="rounded bg-[#10B981]/20 text-[#10B981] px-2 py-0.5 text-xxs font-bold">VERIFIED</span>
                                        </div>

                                        <div>
                                            <span className="text-xxs text-[#94A3B8] uppercase">Synthesized Summary</span>
                                            <p className="text-xs text-white leading-relaxed mt-1 font-medium">{ragContext.summary}</p>
                                        </div>

                                        <div>
                                            <span className="text-xxs text-[#94A3B8] uppercase">Citation Evidence Chain</span>
                                            <textarea
                                                readOnly
                                                value={ragContext.assembled_context}
                                                className="w-full text-xxs font-mono bg-[#05070A] rounded text-[#94A3B8] p-2 mt-1 focus:outline-none resize-none"
                                                rows={4}
                                            />
                                        </div>

                                        <div className="grid grid-cols-2 gap-4 border-t border-[#1E293B] pt-3">
                                            <div>
                                                <span className="text-xxs text-[#94A3B8] uppercase block">Data Quality</span>
                                                <span className="text-sm font-bold text-white">{(ragContext.data_quality_score * 100).toFixed(0)}%</span>
                                            </div>
                                            <div>
                                                <span className="text-xxs text-[#94A3B8] uppercase block">Retrieved At</span>
                                                <span className="text-xxs text-[#94A3B8] block mt-0.5">{ragContext.timestamp.substring(11, 16)} Z</span>
                                            </div>
                                        </div>
                                    </div>
                                ) : (
                                    <div className="bg-[#0A0D14] border border-[#1A202C] rounded-lg p-5 text-center text-xs text-[#64748B]">
                                        Submit a query to generate an immutable RAG retrieval snapshot.
                                    </div>
                                )}
                            </div>
                        </div>
                    </div>
                )}

                {/* 2. DOCUMENT LIBRARY TAB */}
                {activeTab === "ingest" && (
                    <div className="space-y-6">
                        <div>
                            <h1 className="text-2xl font-bold tracking-tight text-white">Document Ingestion Library</h1>
                            <p className="text-sm text-[#94A3B8]">Register new structured resources or upload files for layout parsing and vectorization.</p>
                        </div>

                        <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
                            <form onSubmit={handleIngest} className="bg-[#0A0D14] border border-[#1A202C] rounded-lg p-5 space-y-4">
                                <h3 className="text-sm font-semibold text-white">Ingest New File</h3>

                                <div>
                                    <label className="text-xxs text-[#94A3B8] uppercase block mb-1">Document Name</label>
                                    <input
                                        type="text"
                                        placeholder="Apple_2026_Report.md"
                                        value={docName}
                                        onChange={(e) => setDocName(e.target.value)}
                                        className="w-full rounded border border-[#1A202C] bg-[#05070A] px-3 py-1.5 text-xs text-white placeholder-gray-600 focus:outline-none focus:ring-1 focus:ring-[#38BDF8]"
                                        required
                                    />
                                </div>

                                <div className="grid grid-cols-2 gap-4">
                                    <div>
                                        <label className="text-xxs text-[#94A3B8] uppercase block mb-1">Data Type</label>
                                        <select
                                            value={docType}
                                            onChange={(e) => setDocType(e.target.value)}
                                            className="w-full rounded border border-[#1A202C] bg-[#05070A] px-2 py-1 text-xs text-white"
                                        >
                                            <option value="News">News</option>
                                            <option value="Financial Statement">Financial Statement</option>
                                            <option value="Research Note">Research Note</option>
                                            <option value="Economic Data">Economic Data</option>
                                        </select>
                                    </div>
                                    <div>
                                        <label className="text-xxs text-[#94A3B8] uppercase block mb-1">Source System</label>
                                        <input
                                            type="text"
                                            value={docSource}
                                            onChange={(e) => setDocSource(e.target.value)}
                                            className="w-full rounded border border-[#1A202C] bg-[#05070A] px-2 py-1 text-xs text-white"
                                        />
                                    </div>
                                </div>

                                <div>
                                    <label className="text-xxs text-[#94A3B8] uppercase block mb-1">Governance Access Level</label>
                                    <select
                                        value={docClearance}
                                        onChange={(e) => setDocClearance(e.target.value)}
                                        className="w-full rounded border border-[#1A202C] bg-[#05070A] px-2 py-1 text-xs text-white"
                                    >
                                        <option value="PUBLIC">PUBLIC</option>
                                        <option value="INTERNAL">INTERNAL</option>
                                        <option value="RESTRICTED">RESTRICTED</option>
                                        <option value="CONFIDENTIAL">CONFIDENTIAL</option>
                                    </select>
                                </div>

                                <div>
                                    <label className="text-xxs text-[#94A3B8] uppercase block mb-1">Raw Content / Text Body</label>
                                    <textarea
                                        placeholder="Paste financial metrics or note summaries..."
                                        value={docContent}
                                        onChange={(e) => setDocContent(e.target.value)}
                                        className="w-full rounded border border-[#1A202C] bg-[#05070A] p-2 text-xs text-white placeholder-gray-600 focus:outline-none focus:ring-1 focus:ring-[#38BDF8]"
                                        rows={6}
                                        required
                                    />
                                </div>

                                <button
                                    type="submit"
                                    className="w-full rounded bg-[#4F46E5] hover:bg-[#4338CA] py-2 text-xs font-semibold flex items-center justify-center space-x-1.5 text-white"
                                >
                                    <Plus className="h-4 w-4" />
                                    <span>Ingest Document</span>
                                </button>
                            </form>

                            <div className="lg:col-span-2 space-y-4">
                                <h3 className="text-sm font-semibold text-[#94A3B8] uppercase tracking-wider flex items-center">
                                    <BookOpen className="mr-2 h-4 w-4 text-[#38BDF8]" />
                                    Metadata Catalog ({documents.length} Records)
                                </h3>

                                <div className="space-y-3">
                                    {documents.map((doc, idx) => (
                                        <div key={idx} className="bg-[#0A0D14] border border-[#1A202C] rounded p-4 flex items-center justify-between">
                                            <div className="space-y-1">
                                                <div className="flex items-center space-x-2">
                                                    <span className="text-sm font-bold text-white">{doc.name}</span>
                                                    <span className="rounded bg-[#1E293B] text-xxs text-[#94A3B8] px-2 py-0.5">{doc.data_type}</span>
                                                </div>
                                                <p className="text-xs text-[#94A3B8] max-w-lg">{doc.description}</p>
                                                <div className="flex space-x-2 text-xxs text-[#64748B]">
                                                    <span>Source: {doc.source_system}</span>
                                                    <span>•</span>
                                                    <span>Parsed Chunks: {doc.processed_chunks}</span>
                                                    <span>•</span>
                                                    <span>Resolved: {doc.resolved_entity || "None"}</span>
                                                </div>
                                            </div>

                                            <div className="text-right">
                                                <span className="rounded bg-[#EF4444]/10 border border-[#EF4444]/30 text-[#EF4444] px-2 py-0.5 text-xxs font-bold uppercase block">{doc.classification_level}</span>
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        </div>
                    </div>
                )}

                {/* 3. KNOWLEDGE GRAPH TAB */}
                {activeTab === "graph" && (
                    <div className="space-y-6">
                        <div>
                            <h1 className="text-2xl font-bold tracking-tight text-white">Financial Knowledge Graph</h1>
                            <p className="text-sm text-[#94A3B8]">Browse structural entities and directed relationships mapping business dependencies.</p>
                        </div>

                        <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
                            <div className="space-y-6">
                                {/* Add Entity */}
                                <form onSubmit={handleAddNode} className="bg-[#0A0D14] border border-[#1A202C] rounded-lg p-5 space-y-4">
                                    <h3 className="text-sm font-semibold text-white">Register Graph Entity</h3>

                                    <div>
                                        <label className="text-xxs text-[#94A3B8] uppercase block mb-1">Entity Name</label>
                                        <input
                                            type="text"
                                            placeholder="e.g. S&P 500 Index"
                                            value={newNodeName}
                                            onChange={(e) => setNewNodeName(e.target.value)}
                                            className="w-full rounded border border-[#1A202C] bg-[#05070A] px-3 py-1.5 text-xs text-white"
                                            required
                                        />
                                    </div>

                                    <div>
                                        <label className="text-xxs text-[#94A3B8] uppercase block mb-1">Entity Type</label>
                                        <select
                                            value={newNodeType}
                                            onChange={(e) => setNewNodeType(e.target.value)}
                                            className="w-full rounded border border-[#1A202C] bg-[#05070A] px-2 py-1 text-xs text-white"
                                        >
                                            <option value="Stock">Stock</option>
                                            <option value="Executive">Executive</option>
                                            <option value="Index">Index</option>
                                            <option value="Sector">Sector</option>
                                            <option value="Country">Country</option>
                                            <option value="Institution">Institution</option>
                                        </select>
                                    </div>

                                    <div>
                                        <label className="text-xxs text-[#94A3B8] uppercase block mb-1">External Ref ID (Ticker/CIK)</label>
                                        <input
                                            type="text"
                                            placeholder="e.g. SPX"
                                            value={newNodeRef}
                                            onChange={(e) => setNewNodeRef(e.target.value)}
                                            className="w-full rounded border border-[#1A202C] bg-[#05070A] px-3 py-1.5 text-xs text-white"
                                        />
                                    </div>

                                    <button
                                        type="submit"
                                        className="w-full rounded bg-[#0284C7] hover:bg-[#0369A1] py-2 text-xs font-semibold text-white"
                                    >
                                        Add Entity Node
                                    </button>
                                </form>

                                {/* Add Link */}
                                <form onSubmit={handleAddLink} className="bg-[#0A0D14] border border-[#1A202C] rounded-lg p-5 space-y-4">
                                    <h3 className="text-sm font-semibold text-white">Create Directed Link</h3>

                                    <div className="grid grid-cols-2 gap-4">
                                        <div>
                                            <label className="text-xxs text-[#94A3B8] uppercase block mb-1">Source Entity</label>
                                            <select
                                                value={newLinkSource}
                                                onChange={(e) => setNewLinkSource(e.target.value)}
                                                className="w-full rounded border border-[#1A202C] bg-[#05070A] px-2 py-1 text-xs text-white"
                                                required
                                            >
                                                <option value="">Select...</option>
                                                {nodes.map(n => <option key={n.id} value={n.id}>{n.name}</option>)}
                                            </select>
                                        </div>
                                        <div>
                                            <label className="text-xxs text-[#94A3B8] uppercase block mb-1">Target Entity</label>
                                            <select
                                                value={newLinkTarget}
                                                onChange={(e) => setNewLinkTarget(e.target.value)}
                                                className="w-full rounded border border-[#1A202C] bg-[#05070A] px-2 py-1 text-xs text-white"
                                                required
                                            >
                                                <option value="">Select...</option>
                                                {nodes.map(n => <option key={n.id} value={n.id}>{n.name}</option>)}
                                            </select>
                                        </div>
                                    </div>

                                    <div>
                                        <label className="text-xxs text-[#94A3B8] uppercase block mb-1">Relationship Type</label>
                                        <select
                                            value={newLinkType}
                                            onChange={(e) => setNewLinkType(e.target.value)}
                                            className="w-full rounded border border-[#1A202C] bg-[#05070A] py-1 text-xs text-white"
                                        >
                                            <option value="Ownership">Ownership</option>
                                            <option value="Competitor">Competitor</option>
                                            <option value="Supplier">Supplier</option>
                                            <option value="Customer">Customer</option>
                                            <option value="Member of">Member of</option>
                                            <option value="Sector Membership">Sector Membership</option>
                                            <option value="Executive of">Executive of</option>
                                        </select>
                                    </div>

                                    <div>
                                        <label className="text-xxs text-[#94A3B8] uppercase block mb-1">Link Weight (0.0 to 1.0)</label>
                                        <input
                                            type="number"
                                            step="0.1"
                                            value={newLinkWeight}
                                            onChange={(e) => setNewLinkWeight(e.target.value)}
                                            className="w-full border border-[#1A202C] bg-[#05070A] px-2 py-1 text-xs text-white text-center"
                                        />
                                    </div>

                                    <button
                                        type="submit"
                                        className="w-full rounded bg-[#4F46E5] hover:bg-[#4338CA] py-2 text-xs font-semibold text-white"
                                    >
                                        Link Nodes
                                    </button>
                                </form>
                            </div>

                            {/* Node Graph Network List */}
                            <div className="lg:col-span-2 space-y-4">
                                <h3 className="text-sm font-semibold text-[#94A3B8] uppercase tracking-wider flex items-center">
                                    <Network className="mr-2 h-4 w-4 text-[#38BDF8]" />
                                    Entity Network Graph (BFS View)
                                </h3>

                                <div className="bg-[#0A0D14] border border-[#1A202C] rounded-lg p-5 min-h-[400px] flex flex-col justify-between">
                                    <div className="overflow-x-auto">
                                        <table className="w-full text-left text-xs text-[#94A3B8] max-w-full">
                                            <thead>
                                                <tr className="border-b border-[#1A202C] text-[#64748B] uppercase text-xxs">
                                                    <th className="py-2">Source Entity</th>
                                                    <th className="py-2">Edge Connection</th>
                                                    <th className="py-2">Target Entity</th>
                                                    <th className="py-2 text-right">Relationship Weight</th>
                                                </tr>
                                            </thead>
                                            <tbody>
                                                {links.map((link, idx) => {
                                                    const srcNode = nodes.find(n => n.id === link.source)?.name || link.source;
                                                    const tgtNode = nodes.find(n => n.id === link.target)?.name || link.target;
                                                    return (
                                                        <tr key={idx} className="border-b border-[#111827] hover:bg-[#111827]/40">
                                                            <td className="py-3 text-white font-semibold">{srcNode}</td>
                                                            <td className="py-3">
                                                                <span className="rounded bg-[#1E293B]/20 text-[#38BDF8] border border-[#38BDF8]/20 px-2 py-0.5 font-mono text-xxs">
                                                                    {link.type.toUpperCase()}
                                                                </span>
                                                            </td>
                                                            <td className="py-3 text-white font-semibold">{tgtNode}</td>
                                                            <td className="py-3 text-right font-mono text-[#10B981]">{(link.weight * 100).toFixed(0)}%</td>
                                                        </tr>
                                                    );
                                                })}
                                            </tbody>
                                        </table>
                                    </div>

                                    <div className="flex flex-wrap gap-2 pt-4 border-t border-[#1A202C]">
                                        <span className="text-xxs text-[#64748B] uppercase tracking-wider block w-full mb-1">Active Classes Registry:</span>
                                        {nodes.map(n => (
                                            <span key={n.id} className="rounded border border-[#1A202C] bg-[#05070A] text-[#94A3B8] px-2 py-1 flex items-center space-x-1.5 text-xxs">
                                                <span className="w-1.5 h-1.5 bg-[#4F46E5] rounded-full inline-block"></span>
                                                <span className="font-semibold text-white">{n.name}</span>
                                                <span className="text-[#64748B]">({n.type})</span>
                                            </span>
                                        ))}
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                )}

                {/* 4. GOVERNANCE & ACCESS CONTROL TAB */}
                {activeTab === "governance" && (
                    <div className="space-y-6">
                        <div>
                            <h1 className="text-2xl font-bold tracking-tight text-white">Governance & Audit Console</h1>
                            <p className="text-sm text-[#94A3B8]">Review classifications clearance gates and trace analytical queries auditing records.</p>
                        </div>

                        <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
                            <div className="bg-[#0A0D14] border border-[#1A202C] rounded-lg p-5 space-y-4">
                                <h3 className="text-sm font-semibold text-white">Clearance Evaluator Helper</h3>

                                <div>
                                    <label className="text-xxs text-[#94A3B8] uppercase block mb-1">User Classification Clearance</label>
                                    <select
                                        value={userClearance}
                                        onChange={(e) => setUserClearance(e.target.value)}
                                        className="w-full rounded border border-[#1A202C] bg-[#05070A] px-2 py-1 text-xs text-white"
                                    >
                                        <option value="PUBLIC">PUBLIC</option>
                                        <option value="INTERNAL">INTERNAL</option>
                                        <option value="RESTRICTED">RESTRICTED</option>
                                        <option value="CONFIDENTIAL">CONFIDENTIAL</option>
                                    </select>
                                </div>

                                <div>
                                    <label className="text-xxs text-[#94A3B8] uppercase block mb-1">Target Document Classification</label>
                                    <select
                                        value={resourceClearance}
                                        onChange={(e) => setResourceClearance(e.target.value)}
                                        className="w-full rounded border border-[#1A202C] bg-[#05070A] px-2 py-1 text-xs text-white"
                                    >
                                        <option value="PUBLIC">PUBLIC</option>
                                        <option value="INTERNAL">INTERNAL</option>
                                        <option value="RESTRICTED">RESTRICTED</option>
                                        <option value="CONFIDENTIAL">CONFIDENTIAL</option>
                                    </select>
                                </div>

                                <button
                                    onClick={handleCheckClearance}
                                    className="w-full rounded bg-[#4F46E5] hover:bg-[#4338CA] py-2 text-xs font-semibold text-white flex items-center justify-center space-x-1.5"
                                >
                                    <UserCheck className="h-4 w-4" />
                                    <span>Verify Clearances</span>
                                </button>

                                {clearanceResult !== null && (
                                    <div className={`p-4 rounded text-center text-xs font-bold border ${clearanceResult ? "bg-[#10B981]/15 text-[#10B981] border-[#10B981]/30" : "bg-[#EF4444]/15 text-[#EF4444] border-[#EF4444]/30"
                                        }`}>
                                        {clearanceResult ? "✓ ACCESS GRANTED" : "❌ ACCESS DENIED (CLEARANCE LEVEL INSUFFICIENT)"}
                                    </div>
                                )}
                            </div>

                            <div className="lg:col-span-2 space-y-4">
                                <h3 className="text-sm font-semibold text-[#94A3B8] uppercase tracking-wider flex items-center">
                                    <ShieldAlert className="mr-2 h-4 w-4 text-[#38BDF8]" />
                                    Knowledge Audit Logs Database
                                </h3>

                                <div className="bg-[#0A0D14] border border-[#1A202C] rounded-lg p-5">
                                    <div className="space-y-3">
                                        {audits.map((log) => (
                                            <div key={log.id} className="border-b border-[#111827] pb-3 flex items-center justify-between text-xs">
                                                <div className="space-y-1">
                                                    <div className="flex items-center space-x-2">
                                                        <span className="font-mono text-xxs text-[#64748B]">{log.id}</span>
                                                        <span className="rounded bg-[#1E293B] text-white px-2 py-0.2 text-xxs font-mono">{log.action}</span>
                                                        <span className="text-[#94A3B8]">Resource: {log.resource_type}</span>
                                                    </div>
                                                    <div className="text-xxs text-[#64748B]">Checked parameter: {log.classification_checked}</div>
                                                </div>
                                                <div className="flex items-center space-x-2">
                                                    <span className="text-xxs text-[#64748B]">{log.timestamp}</span>
                                                    <span className={`rounded px-2 py-0.5 text-xxs font-bold ${log.access_granted ? "bg-[#10B981]/10 text-[#10B981]" : "bg-[#EF4444]/10 text-[#EF4444]"
                                                        }`}>
                                                        {log.access_granted ? "ALLOWED" : "DENIED"}
                                                    </span>
                                                </div>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                )}
            </main>
        </div>
    );
}
