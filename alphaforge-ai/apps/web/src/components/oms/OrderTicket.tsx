'use client';

import React, { useState } from 'react';
import { OrderSide, OrderType, AssetType, TimeInForce, OrderRequest } from '../../types/oms';

interface OrderTicketProps {
    onOrderPlaced?: (orderId: string) => void;
    defaultPortfolioId?: string;
    defaultSymbol?: string;
}

export const OrderTicket: React.FC<OrderTicketProps> = ({
    onOrderPlaced,
    defaultPortfolioId = 'default_portfolio',
    defaultSymbol = 'AAPL'
}) => {
    const [side, setSide] = useState<OrderSide>('BUY');
    const [symbol, setSymbol] = useState(defaultSymbol);
    const [assetType, setAssetType] = useState<AssetType>('EQUITY');
    const [type, setType] = useState<OrderType>('LIMIT');
    const [quantity, setQuantity] = useState<number>(10);
    const [price, setPrice] = useState<string>('150.00');
    const [stopPrice, setStopPrice] = useState<string>('');
    const [timeInForce, setTimeInForce] = useState<TimeInForce>('DAY');
    const [brokerId, setBrokerId] = useState('mock_broker');

    // Trailing stop
    const [trailingAmount, setTrailingAmount] = useState<string>('');
    const [trailingPercent, setTrailingPercent] = useState<string>('');

    // Bracket / OCO
    const [takeProfitPrice, setTakeProfitPrice] = useState<string>('');
    const [stopLossPrice, setStopLossPrice] = useState<string>('');

    const [isLoading, setIsLoading] = useState(false);
    const [message, setMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setIsLoading(true);
        setMessage(null);

        const payload: OrderRequest = {
            portfolio_id: defaultPortfolioId,
            symbol,
            asset_type: assetType,
            side,
            type,
            quantity,
            time_in_force: timeInForce,
            broker_id: brokerId,
        };

        if (type !== 'MARKET' && price) payload.price = parseFloat(price);
        if ((type === 'STOP' || type === 'STOP_LIMIT') && stopPrice) payload.stop_price = parseFloat(stopPrice);
        if (type === 'TRAILING_STOP') {
            if (trailingAmount) payload.trailing_amount = parseFloat(trailingAmount);
            if (trailingPercent) payload.trailing_percent = parseFloat(trailingPercent);
        }
        if (type === 'BRACKET') {
            if (takeProfitPrice) payload.take_profit_price = parseFloat(takeProfitPrice);
            if (stopLossPrice) payload.stop_loss_price = parseFloat(stopLossPrice);
        }

        try {
            const response = await fetch('/api/oms/order', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            if (!response.ok) {
                const err = await response.json();
                throw new Error(err.detail || 'Failed to place order');
            }

            const result = await response.json();
            setMessage({ type: 'success', text: `Order placed successfully! ID: ${result.order_id}` });
            if (onOrderPlaced) onOrderPlaced(result.order_id);
        } catch (err: any) {
            setMessage({ type: 'error', text: err.message || 'System error placing order' });
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div className="bg-slate-900/80 backdrop-blur-md border border-slate-800 rounded-xl p-6 text-white shadow-2xl">
            <h2 className="text-xl font-bold mb-4 tracking-wide text-slate-100 border-b border-slate-800 pb-2">
                Execution Order Ticket
            </h2>

            <form onSubmit={handleSubmit} className="space-y-4">
                {/* BUY / SELL Switcher */}
                <div className="grid grid-cols-2 gap-2 bg-slate-950 p-1 rounded-lg">
                    <button
                        type="button"
                        onClick={() => setSide('BUY')}
                        className={`py-2 rounded-md font-semibold transition-all ${side === 'BUY'
                                ? 'bg-emerald-600 text-white shadow-lg'
                                : 'text-slate-400 hover:text-slate-200'
                            }`}
                    >
                        BUY
                    </button>
                    <button
                        type="button"
                        onClick={() => setSide('SELL')}
                        className={`py-2 rounded-md font-semibold transition-all ${side === 'SELL'
                                ? 'bg-rose-600 text-white shadow-lg'
                                : 'text-slate-400 hover:text-slate-200'
                            }`}
                    >
                        SELL
                    </button>
                </div>

                {/* Symbol and Asset Type */}
                <div className="grid grid-cols-2 gap-4">
                    <div>
                        <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">Symbol</label>
                        <input
                            type="text"
                            value={symbol}
                            onChange={(e) => setSymbol(e.target.value.toUpperCase())}
                            className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-white outline-none focus:border-slate-600"
                            required
                        />
                    </div>
                    <div>
                        <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">Asset Class</label>
                        <select
                            value={assetType}
                            onChange={(e) => setAssetType(e.target.value as AssetType)}
                            className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-white outline-none focus:border-slate-600"
                        >
                            <option value="EQUITY">Equity</option>
                            <option value="ETF">ETF</option>
                            <option value="FUTURE">Future</option>
                            <option value="OPTION">Option</option>
                            <option value="COMMODITY">Commodity</option>
                            <option value="FOREX">Forex</option>
                        </select>
                    </div>
                </div>

                {/* Order Type and Broker */}
                <div className="grid grid-cols-2 gap-4">
                    <div>
                        <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">Order Type</label>
                        <select
                            value={type}
                            onChange={(e) => setType(e.target.value as OrderType)}
                            className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-white outline-none focus:border-slate-600"
                        >
                            <option value="MARKET">Market</option>
                            <option value="LIMIT">Limit</option>
                            <option value="STOP">Stop</option>
                            <option value="STOP_LIMIT">Stop Limit</option>
                            <option value="TRAILING_STOP">Trailing Stop</option>
                            <option value="BRACKET">Bracket Order</option>
                        </select>
                    </div>
                    <div>
                        <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">Broker Adapter</label>
                        <select
                            value={brokerId}
                            onChange={(e) => setBrokerId(e.target.value)}
                            className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-white outline-none focus:border-slate-600"
                        >
                            <option value="mock_broker">Mock Simulator Broker</option>
                            <option value="interactive_brokers">Interactive Brokers (Future)</option>
                            <option value="alpaca">Alpaca Adapter (Future)</option>
                        </select>
                    </div>
                </div>

                {/* Quantity and Price */}
                <div className="grid grid-cols-2 gap-4">
                    <div>
                        <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">Quantity</label>
                        <input
                            type="number"
                            value={quantity}
                            onChange={(e) => setQuantity(Math.max(1, parseInt(e.target.value) || 0))}
                            className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-white outline-none focus:border-slate-600"
                            required
                        />
                    </div>
                    {type !== 'MARKET' && (
                        <div>
                            <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">Price</label>
                            <input
                                type="text"
                                value={price}
                                onChange={(e) => setPrice(e.target.value)}
                                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-white outline-none focus:border-slate-600"
                                required
                            />
                        </div>
                    )}
                </div>

                {/* Stop triggers */}
                {(type === 'STOP' || type === 'STOP_LIMIT') && (
                    <div>
                        <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">Stop Trigger Price</label>
                        <input
                            type="text"
                            value={stopPrice}
                            onChange={(e) => setStopPrice(e.target.value)}
                            className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-white outline-none focus:border-slate-600"
                            placeholder="e.g. 145.00"
                            required
                        />
                    </div>
                )}

                {/* Trailing configs */}
                {type === 'TRAILING_STOP' && (
                    <div className="grid grid-cols-2 gap-4 bg-slate-950/50 p-3 rounded-lg border border-slate-850">
                        <div>
                            <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">Amt (ticks)</label>
                            <input
                                type="text"
                                value={trailingAmount}
                                onChange={(e) => {
                                    setTrailingAmount(e.target.value);
                                    setTrailingPercent('');
                                }}
                                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-white outline-none focus:border-slate-600"
                                placeholder="e.g. 2.00"
                            />
                        </div>
                        <div>
                            <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">Percent (%)</label>
                            <input
                                type="text"
                                value={trailingPercent}
                                onChange={(e) => {
                                    setTrailingPercent(e.target.value);
                                    setTrailingAmount('');
                                }}
                                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-white outline-none focus:border-slate-600"
                                placeholder="e.g. 1.5"
                            />
                        </div>
                    </div>
                )}

                {/* BRACKET triggers */}
                {type === 'BRACKET' && (
                    <div className="grid grid-cols-2 gap-4 bg-slate-950/50 p-3 rounded-lg border border-slate-850">
                        <div>
                            <label className="block text-xs font-semibold text-emerald-400 uppercase mb-1">Take Profit Price</label>
                            <input
                                type="text"
                                value={takeProfitPrice}
                                onChange={(e) => setTakeProfitPrice(e.target.value)}
                                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-white outline-none focus:border-slate-600"
                                placeholder="e.g. 165.00"
                            />
                        </div>
                        <div>
                            <label className="block text-xs font-semibold text-rose-450 uppercase mb-1">Stop Loss Price</label>
                            <input
                                type="text"
                                value={stopLossPrice}
                                onChange={(e) => setStopLossPrice(e.target.value)}
                                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-white outline-none focus:border-slate-600"
                                placeholder="e.g. 140.00"
                            />
                        </div>
                    </div>
                )}

                {/* Time In Force */}
                <div>
                    <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">Time In Force</label>
                    <div className="grid grid-cols-4 gap-2">
                        {(['DAY', 'GTC', 'IOC', 'FOK'] as TimeInForce[]).map((tif) => (
                            <button
                                key={tif}
                                type="button"
                                onClick={() => setTimeInForce(tif)}
                                className={`py-1.5 rounded text-xs font-semibold transition-all ${timeInForce === tif
                                        ? 'bg-slate-700 text-white'
                                        : 'bg-slate-950 text-slate-400 hover:text-slate-200 border border-slate-850'
                                    }`}
                            >
                                {tif}
                            </button>
                        ))}
                    </div>
                </div>

                {/* Status Message */}
                {message && (
                    <div
                        className={`p-3 rounded-lg text-sm border font-medium ${message.type === 'success'
                                ? 'bg-emerald-950/50 border-emerald-800 text-emerald-300'
                                : 'bg-rose-950/50 border-rose-800 text-rose-300'
                            }`}
                    >
                        {message.text}
                    </div>
                )}

                {/* Send Button */}
                <button
                    type="submit"
                    disabled={isLoading}
                    className={`w-full py-3 rounded-lg font-bold transition-all shadow-md ${side === 'BUY'
                            ? 'bg-emerald-600 hover:bg-emerald-500 text-white'
                            : 'bg-rose-600 hover:bg-rose-500 text-white'
                        } ${isLoading ? 'opacity-50 cursor-not-allowed' : ''}`}
                >
                    {isLoading ? 'Transmitting Order...' : `SUBMIT ${side} ORDER`}
                </button>
            </form>
        </div>
    );
};
