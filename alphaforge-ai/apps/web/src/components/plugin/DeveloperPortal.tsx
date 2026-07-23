"use client";

import React, { useState } from "react";
import { Code2, Terminal, RefreshCw, FileCode, CheckCircle2 } from "lucide-react";

interface DeveloperPortalProps {
    onGenerateBoilerplate: (pluginId: string, lang: string) => Promise<any>;
}

export function DeveloperPortal({ onGenerateBoilerplate }: DeveloperPortalProps) {
    const [pluginId, setPluginId] = useState("plg_order_book");
    const [language, setLanguage] = useState("ts");
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState<any | null>(null);

    const handleGenerate = async () => {
        if (!pluginId.trim()) return;
        setLoading(true);
        try {
            const data = await onGenerateBoilerplate(pluginId, language);
            setResult(data);
        } catch (e) {
            console.error(e);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="rounded-2xl border border-zinc-900 bg-zinc-950/20 p-6 backdrop-blur-md space-y-5">

            {/* Title */}
            <div className="border-b border-zinc-900 pb-3">
                <h3 className="text-xs font-bold text-teal-400 uppercase tracking-widest flex items-center gap-1.5">
                    <Code2 className="h-4 w-4 text-teal-400" />
                    <span>Developer SDK & Manifest Gen</span>
                </h3>
                <p className="text-[10px] text-zinc-550 mt-1">
                    Generate quickstart project templates conformant to AlphaForge capability isolation security rules.
                </p>
            </div>

            <div className="grid grid-cols-2 gap-4">
                <div>
                    <label className="text-[9px] font-bold text-zinc-500 uppercase tracking-wider block mb-1">Target Plugin ID</label>
                    <input
                        type="text"
                        className="w-full bg-zinc-900 border border-zinc-800 rounded-lg px-3 py-1.5 text-xs text-zinc-205 outline-none font-mono focus:border-teal-500"
                        value={pluginId}
                        onChange={(e) => setPluginId(e.target.value)}
                    />
                </div>

                <div>
                    <label className="text-[9px] font-bold text-zinc-500 uppercase tracking-wider block mb-1">Developer Language</label>
                    <select
                        className="w-full bg-zinc-900 border border-zinc-800 rounded-lg px-3 py-1.5 text-xs text-zinc-205 outline-none focus:border-teal-500"
                        value={language}
                        onChange={(e) => setLanguage(e.target.value)}
                    >
                        <option value="ts">TypeScript App SDK</option>
                        <option value="py">Python Analytics SDK</option>
                    </select>
                </div>
            </div>

            <button
                onClick={handleGenerate}
                disabled={loading}
                className="w-full bg-zinc-900 hover:bg-zinc-800 border border-zinc-800 text-teal-400 font-bold py-2 rounded-lg text-xs transition-all flex items-center justify-center gap-1.5"
            >
                <FileCode className="h-3.5 w-3.5" />
                <span>{loading ? "Generating boilerplate..." : "Build Boilerplate Template"}</span>
            </button>

            {/* Result Display */}
            {result && (
                <div className="space-y-3 pt-3 border-t border-zinc-900 font-mono text-[10px]">

                    <div>
                        <div className="flex justify-between items-center mb-1">
                            <span className="text-[8px] font-bold text-zinc-550 uppercase">manifest.json</span>
                            <span className="text-[8px] text-emerald-450 flex items-center gap-1">
                                <CheckCircle2 className="h-3 w-3 text-emerald-400" />
                                <span>Signed (Dummy Signature)</span>
                            </span>
                        </div>
                        <pre className="bg-zinc-950/70 border border-zinc-900 rounded p-2.5 text-zinc-400 overflow-x-auto leading-relaxed max-h-[140px]">
                            {result.manifest_json}
                        </pre>
                    </div>

                    <div>
                        <span className="block text-[8px] font-bold text-zinc-550 uppercase mb-1">
                            {language === "ts" ? "index.ts" : "plugin.py"}
                        </span>
                        <pre className="bg-zinc-950/70 border border-zinc-900 rounded p-2.5 text-teal-300/80 overflow-x-auto leading-relaxed max-h-[140px]">
                            {result.source_code}
                        </pre>
                    </div>

                </div>
            )}

        </div>
    );
}
