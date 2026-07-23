'use client';

import React, { useState } from 'react';

interface RuleBuilderProps {
    onSaveRule: (name: string, expression: string, priority: string) => void;
}

export default function RuleBuilder({ onSaveRule }: RuleBuilderProps) {
    const [ruleName, setRuleName] = useState('');
    const [priority, setPriority] = useState('MEDIUM');

    // Rule components: Left Side (Variable), Operator, Right Side (Constant or Variable)
    const [variableA, setVariableA] = useState('Price');
    const [operator, setOperator] = useState('>');
    const [compareType, setCompareType] = useState<'CONSTANT' | 'VARIABLE'>('CONSTANT');
    const [valueConst, setValueConst] = useState('150');
    const [variableB, setVariableB] = useState('EMA_50');

    // Multi-condition composition list (evaluated with AND gate)
    const [conditionsList, setConditionsList] = useState<{
        id: string;
        expression: string;
    }[]>([]);

    const handleAddCondition = () => {
        let rightExpr = compareType === 'CONSTANT' ? valueConst : variableB;
        let singleExpr = `${variableA} ${operator} ${rightExpr}`;

        setConditionsList((prev) => [
            ...prev,
            { id: Math.random().toString(), expression: singleExpr },
        ]);
    };

    const handleRemoveCondition = (id: string) => {
        setConditionsList((prev) => prev.filter((item) => item.id !== id));
    };

    const compiledExpression = conditionsList.length > 0
        ? conditionsList.map((c) => c.expression).join(' AND ')
        : `${variableA} ${operator} ${compareType === 'CONSTANT' ? valueConst : variableB}`;

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        if (!ruleName) return;
        onSaveRule(ruleName, compiledExpression, priority);
        setRuleName('');
        setConditionsList([]);
    };

    return (
        <div className="bg-slate-900 border border-slate-800 rounded-lg p-5 shadow-lg">
            <h3 className="text-lg font-semibold text-white mb-4">Intelligent Rule Builder</h3>

            <form onSubmit={handleSubmit} className="space-y-4">
                <div>
                    <label className="block text-xs font-semibold text-slate-400 uppercase tracking-widest mb-1">
                        Rule Name
                    </label>
                    <input
                        type="text"
                        className="w-full bg-slate-950 border border-slate-800 rounded px-3 py-2 text-white focus:outline-none focus:border-indigo-500"
                        placeholder="e.g. BTC breakout above EMA 50"
                        value={ruleName}
                        onChange={(e) => setRuleName(e.target.value)}
                        required
                    />
                </div>

                <div className="grid grid-cols-2 gap-4">
                    <div>
                        <label className="block text-xs font-semibold text-slate-400 uppercase tracking-widest mb-1">
                            Priority
                        </label>
                        <select
                            className="w-full bg-slate-950 border border-slate-800 rounded px-3 py-2 text-white focus:outline-none"
                            value={priority}
                            onChange={(e) => setPriority(e.target.value)}
                        >
                            <option value="CRITICAL">Critical</option>
                            <option value="HIGH">High</option>
                            <option value="MEDIUM">Medium</option>
                            <option value="LOW">Low</option>
                            <option value="INFO">Informational</option>
                        </select>
                    </div>
                </div>

                {/* Condition composer */}
                <div className="bg-slate-950 border border-slate-800 rounded p-4 space-y-3">
                    <div className="flex justify-between items-center pb-2 border-b border-slate-850">
                        <span className="text-sm font-medium text-slate-300">Rule Conditions</span>
                        <span className="text-xs text-indigo-400 font-semibold uppercase tracking-wider">Gate: AND</span>
                    </div>

                    {/* Condition Composer Row */}
                    <div className="space-y-3">
                        <div className="grid grid-cols-3 gap-2">
                            <select
                                className="bg-slate-900 border border-slate-800 rounded px-2 py-1 text-xs text-white"
                                value={variableA}
                                onChange={(e) => setVariableA(e.target.value)}
                            >
                                <option value="Price">Price</option>
                                <option value="Volume">Volume</option>
                                <option value="RSI_14">RSI (14)</option>
                                <option value="EMA_50">EMA (50)</option>
                                <option value="SMA_20">SMA (20)</option>
                                <option value="Sentiment">Sentiment</option>
                                <option value="Regime">Regime (Bull/Bear)</option>
                                <option value="PCR">Put-Call Ratio (PCR)</option>
                                <option value="IV">Implied Volatility (IV)</option>
                            </select>

                            <select
                                className="bg-slate-900 border border-slate-800 rounded px-2 py-1 text-xs text-white"
                                value={operator}
                                onChange={(e) => setOperator(e.target.value)}
                            >
                                <option value=">">&gt; greater than</option>
                                <option value="<">&lt; less than</option>
                                <option value="==">== equals</option>
                                <option value="!=">!= not equals</option>
                                <option value="CROSSOVER">CROSSOVER</option>
                                <option value="CROSSUNDER">CROSSUNDER</option>
                            </select>

                            <div className="flex space-x-1">
                                <button
                                    type="button"
                                    onClick={() => setCompareType(compareType === 'CONSTANT' ? 'VARIABLE' : 'CONSTANT')}
                                    className="bg-slate-800 hover:bg-slate-700 px-2 py-1 text-[10px] text-slate-300 rounded font-mono uppercase"
                                    title="Toggle compare with Constant value or Indicator variable"
                                >
                                    {compareType === 'CONSTANT' ? 'Const' : 'Var'}
                                </button>
                                {compareType === 'CONSTANT' ? (
                                    <input
                                        type="text"
                                        className="w-full bg-slate-900 border border-slate-800 rounded px-2 py-1 text-xs text-white"
                                        placeholder="Value"
                                        value={valueConst}
                                        onChange={(e) => setValueConst(e.target.value)}
                                    />
                                ) : (
                                    <select
                                        className="w-full bg-slate-900 border border-slate-800 rounded px-2 py-1 text-xs text-white"
                                        value={variableB}
                                        onChange={(e) => setVariableB(e.target.value)}
                                    >
                                        <option value="Price">Price</option>
                                        <option value="EMA_50">EMA (50)</option>
                                        <option value="SMA_20">SMA (20)</option>
                                        <option value="RSI_14">RSI (14)</option>
                                    </select>
                                )}
                            </div>
                        </div>

                        <button
                            type="button"
                            onClick={handleAddCondition}
                            className="w-full border border-dashed border-indigo-500/50 text-indigo-400 hover:bg-indigo-500/5 text-xs py-1 rounded transition"
                        >
                            + Add Condition Block
                        </button>
                    </div>

                    {/* Active condition criteria builder stack list */}
                    {conditionsList.length > 0 && (
                        <div className="mt-3 space-y-1">
                            {conditionsList.map((item) => (
                                <div key={item.id} className="flex justify-between items-center py-1 px-2 bg-slate-900 rounded border border-slate-850">
                                    <code className="text-xs text-green-400">{item.expression}</code>
                                    <button
                                        type="button"
                                        onClick={() => handleRemoveCondition(item.id)}
                                        className="text-red-400 hover:text-red-300 text-xs px-1"
                                    >
                                        &times;
                                    </button>
                                </div>
                            ))}
                        </div>
                    )}
                </div>

                {/* Dynamic preview */}
                <div className="bg-slate-950/60 p-3 rounded border border-slate-850 text-slate-400 text-xs">
                    <span className="font-semibold block mb-1 text-slate-500 uppercase tracking-widest text-[10px]">
                        Expression Preview
                    </span>
                    <code className="text-slate-300 whitespace-pre-wrap word-break">
                        {compiledExpression || '(Empty Expression)'}
                    </code>
                </div>

                <button
                    type="submit"
                    className="w-full bg-indigo-600 hover:bg-indigo-700 text-white font-semibold py-2.5 rounded transition text-sm shadow-indigo-600/20"
                >
                    Compile and Register Rule
                </button>
            </form>
        </div>
    );
}
