'use client';

import React, { useState } from 'react';
import { BookOpen, FolderOpen, User, Plus, Filter, FileText } from 'lucide-react';

interface KnowledgeItem {
    id: string;
    title: string;
    content: string;
    category: string;
    created_at: string;
    metadata?: any;
    creator: {
        id: string;
        username: string;
        display_name?: string;
    };
}

interface KnowledgeLibraryProps {
    items: KnowledgeItem[];
    onCreateItem: (title: string, content: string, category: string) => Promise<void>;
}

export function KnowledgeLibrary({ items, onCreateItem }: KnowledgeLibraryProps) {
    const [filterCategory, setFilterCategory] = useState<string>('all');
    const [isOpenForm, setIsOpenForm] = useState(false);
    const [title, setTitle] = useState('');
    const [content, setContent] = useState('');
    const [category, setCategory] = useState('research_note');
    const [selectedItem, setSelectedItem] = useState<KnowledgeItem | null>(null);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!title.trim() || !content.trim()) return;

        await onCreateItem(title, content, category);
        setTitle('');
        setContent('');
        setIsOpenForm(false);
    };

    const categories = [
        { value: 'all', label: 'All Categories' },
        { value: 'research_note', label: 'Research Notes' },
        { value: 'best_practice', label: 'Best Practices' },
        { value: 'strategy_doc', label: 'Strategy Documentation' },
        { value: 'market_observation', label: 'Market Observations' },
        { value: 'template', label: 'Reusable Templates' }
    ];

    const filteredItems = filterCategory === 'all'
        ? items
        : items.filter(item => item.category === filterCategory);

    return (
        <div className="bg-slate-900/60 border border-slate-800/80 rounded-2xl p-6 backdrop-blur-xl space-y-6">
            <div className="flex items-center justify-between border-b border-slate-800/60 pb-4">
                <h3 className="text-sm font-semibold text-slate-202 flex items-center gap-2">
                    <BookOpen className="w-4 h-4 text-indigo-400" />
                    Knowledge Sharing Library
                </h3>
                <button
                    onClick={() => setIsOpenForm(!isOpenForm)}
                    className="text-xs px-2.5 py-1.5 bg-indigo-500/10 hover:bg-indigo-500/20 text-indigo-400 font-medium rounded-lg border border-indigo-500/20 transition cursor-pointer"
                >
                    {isOpenForm ? 'Cancel' : 'Contribute Article'}
                </button>
            </div>

            {/* Create Item Form */}
            {isOpenForm && (
                <form onSubmit={handleSubmit} className="p-4 bg-slate-950/40 border border-slate-800 rounded-xl space-y-3">
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                        <input
                            type="text"
                            required
                            placeholder="Article Title..."
                            value={title}
                            onChange={(e) => setTitle(e.target.value)}
                            className="px-3 py-2 bg-slate-950 border border-slate-800 focus:border-indigo-500 rounded-lg text-xs text-slate-200 outline-none placeholder-slate-700"
                        />
                        <select
                            value={category}
                            onChange={(e) => setCategory(e.target.value)}
                            className="px-3 py-2 bg-slate-950 border border-slate-800 focus:border-indigo-500 rounded-lg text-xs text-slate-400 outline-none"
                        >
                            <option value="research_note">Research Note</option>
                            <option value="best_practice">Best Practice</option>
                            <option value="strategy_doc">Strategy Documentation</option>
                            <option value="market_observation">Market Observation</option>
                            <option value="template">Reusable Template</option>
                        </select>
                    </div>
                    <textarea
                        required
                        rows={4}
                        placeholder="Write article details / strategy documentation / templates details..."
                        value={content}
                        onChange={(e) => setContent(e.target.value)}
                        className="w-full px-3 py-2 bg-slate-950 border border-slate-800 focus:border-indigo-500 rounded-lg text-xs text-slate-200 outline-none placeholder-slate-700"
                    />
                    <div className="flex justify-end">
                        <button
                            type="submit"
                            className="px-4 py-2 bg-indigo-650 hover:bg-indigo-550 text-white rounded-lg text-xs font-semibold transition cursor-pointer"
                        >
                            Publish Article
                        </button>
                    </div>
                </form>
            )}

            {/* Filter controls */}
            <div className="flex items-center gap-2 overflow-x-auto pb-1">
                <Filter className="w-3.5 h-3.5 text-slate-500 shrink-0" />
                {categories.map((cat) => (
                    <button
                        key={cat.value}
                        onClick={() => setFilterCategory(cat.value)}
                        className={`text-[10px] font-semibold px-2.5 py-1.5 rounded-lg border transition whitespace-nowrap cursor-pointer ${filterCategory === cat.value
                                ? 'bg-indigo-600 border-indigo-500 text-white'
                                : 'bg-slate-950/20 border-slate-850 hover:bg-slate-900/30 text-slate-400'
                            }`}
                    >
                        {cat.label}
                    </button>
                ))}
            </div>

            {/* Grid List */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {/* List pane */}
                <div className="space-y-2 max-h-[300px] overflow-y-auto pr-1">
                    {filteredItems.length === 0 ? (
                        <div className="text-xs text-slate-650 italic py-6 text-center">
                            No articles found in this category.
                        </div>
                    ) : (
                        filteredItems.map((item) => (
                            <div
                                key={item.id}
                                onClick={() => setSelectedItem(item)}
                                className={`p-4 rounded-xl border transition cursor-pointer text-left ${selectedItem?.id === item.id
                                        ? 'bg-gradient-to-r from-indigo-950/20 to-slate-900 border-indigo-500/40 shadow-md'
                                        : 'bg-slate-950/20 border-slate-850 hover:bg-slate-900/30'
                                    }`}
                            >
                                <span className="text-[9px] font-bold px-2 py-0.5 rounded-full bg-slate-800 text-indigo-400 border border-slate-705 uppercase">
                                    {item.category.replace('_', ' ')}
                                </span>
                                <h4 className="text-xs font-semibold text-slate-205 mt-2">
                                    {item.title}
                                </h4>
                                <div className="flex items-center gap-2 mt-2 text-[10px] text-slate-500 font-medium">
                                    <User className="w-3 h-3" />
                                    <span>{item.creator.display_name || item.creator.username}</span>
                                    <span>•</span>
                                    <span>{new Date(item.created_at).toLocaleDateString()}</span>
                                </div>
                            </div>
                        ))
                    )}
                </div>

                {/* Detail View Pane */}
                <div className="p-4 bg-slate-950/40 border border-slate-850 rounded-xl flex flex-col justify-between min-h-[220px]">
                    {selectedItem ? (
                        <div className="space-y-3">
                            <div className="flex items-center justify-between">
                                <span className="text-[9px] font-bold px-2 py-0.5 rounded-full bg-indigo-500/10 text-indigo-400 border border-indigo-500/20 uppercase">
                                    {selectedItem.category.replace('_', ' ')}
                                </span>
                                <span className="text-[10px] text-slate-500">
                                    {new Date(selectedItem.created_at).toLocaleDateString()}
                                </span>
                            </div>
                            <h4 className="text-xs font-bold text-slate-200">
                                {selectedItem.title}
                            </h4>
                            <p className="text-xs text-slate-350 leading-relaxed max-h-[140px] overflow-y-auto whitespace-pre-line">
                                {selectedItem.content}
                            </p>
                            <div className="text-[9px] text-slate-505 font-medium flex items-center gap-1.5 pt-2 border-t border-slate-900">
                                <FileText className="w-3 h-3" />
                                Contributed by: <span className="text-slate-400">@{selectedItem.creator.username}</span>
                            </div>
                        </div>
                    ) : (
                        <div className="flex-1 flex flex-col items-center justify-center text-center text-slate-600 p-4">
                            <FolderOpen className="w-8 h-8 mb-2 opacity-50" />
                            <span className="text-xs italic">Select an article to view details</span>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}
