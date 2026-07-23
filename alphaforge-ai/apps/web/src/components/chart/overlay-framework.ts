import { Candle } from "./drawing-engine";

export interface IndicatorPoint {
    index: number;
    value: number;
}

export interface AIInsightMarker {
    index: number;
    type: "buy" | "sell" | "neutral";
    message: string;
}

export interface OptionLevel {
    price: number;
    type: "call_wall" | "put_wall" | "max_pain";
    volume: number;
}

/**
 * Calculates Simple Moving Average (SMA) array.
 */
export function calculateSMA(data: Candle[], windowSize: number): IndicatorPoint[] {
    const points: IndicatorPoint[] = [];
    if (data.length < windowSize) return points;

    for (let i = windowSize - 1; i < data.length; i++) {
        let sum = 0;
        for (let j = 0; j < windowSize; j++) {
            sum += data[i - j].close;
        }
        points.push({
            index: i,
            value: sum / windowSize,
        });
    }
    return points;
}

/**
 * Calculates Exponential Moving Average (EMA) array.
 */
export function calculateEMA(data: Candle[], windowSize: number): IndicatorPoint[] {
    const points: IndicatorPoint[] = [];
    if (data.length === 0) return points;

    const k = 2 / (windowSize + 1);
    let emaVal = data[0].close; // Start with first close

    points.push({ index: 0, value: emaVal });

    for (let i = 1; i < data.length; i++) {
        emaVal = data[i].close * k + emaVal * (1 - k);
        if (i >= windowSize - 1) {
            points.push({
                index: i,
                value: emaVal,
            });
        }
    }
    return points;
}

/**
 * Calculates Weighted Moving Average (WMA) array.
 */
export function calculateWMA(data: Candle[], period: number): IndicatorPoint[] {
    const points: IndicatorPoint[] = [];
    if (data.length < period) return points;

    const weightSum = (period * (period + 1)) / 2;
    for (let i = period - 1; i < data.length; i++) {
        let sum = 0;
        for (let j = 0; j < period; j++) {
            sum += data[i - j].close * (period - j);
        }
        points.push({ index: i, value: sum / weightSum });
    }
    return points;
}

/**
 * Calculates Hull Moving Average (HMA) array.
 */
export function calculateHMA(data: Candle[], period: number): IndicatorPoint[] {
    const points: IndicatorPoint[] = [];
    if (data.length < period) return points;

    const halfPeriod = Math.floor(period / 2);
    const sqrtPeriod = Math.floor(Math.sqrt(period));

    const wmaHalf = calculateWMA(data, halfPeriod);
    const wmaFull = calculateWMA(data, period);

    // Map overlaps index to get diffs
    const diffData: Candle[] = data.map((c, i) => {
        const halfPt = wmaHalf.find((p) => p.index === i);
        const fullPt = wmaFull.find((p) => p.index === i);
        const val = halfPt && fullPt ? 2 * halfPt.value - fullPt.value : c.close;
        return { ...c, close: val };
    });

    return calculateWMA(diffData, sqrtPeriod);
}

/**
 * Calculates Bollinger Bands (BB).
 */
export function calculateBollingerBands(data: Candle[], period = 20, numStd = 2): { index: number; middle: number; upper: number; lower: number }[] {
    const bands: { index: number; middle: number; upper: number; lower: number }[] = [];
    if (data.length < period) return bands;

    for (let i = period - 1; i < data.length; i++) {
        const chunk = data.slice(i - period + 1, i + 1);
        const mean = chunk.reduce((sum, c) => sum + c.close, 0) / period;
        const variance = chunk.reduce((sum, c) => sum + Math.pow(c.close - mean, 2), 0) / period;
        const std = Math.sqrt(variance);

        bands.push({
            index: i,
            middle: mean,
            upper: mean + numStd * std,
            lower: mean - numStd * std,
        });
    }
    return bands;
}

/**
 * Calculates Donchian Channels (DC).
 */
export function calculateDonchianChannels(data: Candle[], period = 20): { index: number; middle: number; upper: number; lower: number }[] {
    const bands: { index: number; middle: number; upper: number; lower: number }[] = [];
    if (data.length < period) return bands;

    for (let i = period - 1; i < data.length; i++) {
        const chunk = data.slice(i - period + 1, i + 1);
        const upper = Math.max(...chunk.map((c) => c.high));
        const lower = Math.min(...chunk.map((c) => c.low));

        bands.push({
            index: i,
            middle: (upper + lower) / 2,
            upper,
            lower,
        });
    }
    return bands;
}

/**
 * Calculates Keltner Channels (KC).
 */
export function calculateKeltnerChannels(data: Candle[], period = 20, multiplier = 2): { index: number; middle: number; upper: number; lower: number }[] {
    const bands: { index: number; middle: number; upper: number; lower: number }[] = [];
    if (data.length < period) return bands;

    const tr: number[] = [data[0].high - data[0].low];
    for (let i = 1; i < data.length; i++) {
        const tr1 = data[i].high - data[i].low;
        const tr2 = Math.abs(data[i].high - data[i - 1].close);
        const tr3 = Math.abs(data[i].low - data[i - 1].close);
        tr.push(Math.max(tr1, tr2, tr3));
    }

    const emaClose = calculateEMA(data, period);
    const alpha = 1 / period;
    let atr = tr[0];
    const atrPoints: number[] = [atr];
    for (let i = 1; i < data.length; i++) {
        atr = tr[i] * alpha + atr * (1 - alpha);
        atrPoints.push(atr);
    }

    emaClose.forEach((emaPt) => {
        const idx = emaPt.index;
        if (idx < atrPoints.length) {
            const curAtr = atrPoints[idx];
            bands.push({
                index: idx,
                middle: emaPt.value,
                upper: emaPt.value + multiplier * curAtr,
                lower: emaPt.value - multiplier * curAtr,
            });
        }
    });

    return bands;
}

/**
 * Calculations SuperTrend indicator.
 */
export function calculateSuperTrend(data: Candle[], period = 10, multiplier = 3): { index: number; trend: number; value: number }[] {
    const points: { index: number; trend: number; value: number }[] = [];
    if (data.length < period) return points;

    const tr: number[] = [data[0].high - data[0].low];
    for (let i = 1; i < data.length; i++) {
        const tr1 = data[i].high - data[i].low;
        const tr2 = Math.abs(data[i].high - data[i - 1].close);
        const tr3 = Math.abs(data[i].low - data[i - 1].close);
        tr.push(Math.max(tr1, tr2, tr3));
    }
    const alpha = 1 / period;
    let atr = tr[0];
    const atrPoints: number[] = [atr];
    for (let i = 1; i < data.length; i++) {
        atr = tr[i] * alpha + atr * (1 - alpha);
        atrPoints.push(atr);
    }

    let trend = 1;
    let finalUb = 0;
    let finalLb = 0;

    for (let i = period; i < data.length; i++) {
        const curAtr = atrPoints[i];
        const prevClose = data[i - 1].close;
        const hl2 = (data[i].high + data[i].low) / 2;
        const basicUb = hl2 + multiplier * curAtr;
        const basicLb = hl2 - multiplier * curAtr;

        if (i === period) {
            finalUb = basicUb;
            finalLb = basicLb;
        } else {
            finalUb = basicUb < finalUb || prevClose > finalUb ? basicUb : finalUb;
            finalLb = basicLb > finalLb || prevClose < finalLb ? basicLb : finalLb;
        }

        const close = data[i].close;
        if (trend === 1) {
            if (close < finalLb) {
                trend = -1;
            }
        } else {
            if (close > finalUb) {
                trend = 1;
            }
        }

        points.push({
            index: i,
            trend,
            value: trend === 1 ? finalLb : finalUb,
        });
    }

    return points;
}

/**
 * Traces Parabolic SAR points.
 */
export function calculatePSAR(data: Candle[], step = 0.02, maxStep = 0.2): IndicatorPoint[] {
    const points: IndicatorPoint[] = [];
    if (data.length < 2) return points;

    let psar = data[0].low;
    let af = step;
    let ep = data[0].high;
    let bull = true;

    points.push({ index: 0, value: psar });

    for (let i = 1; i < data.length; i++) {
        const high = data[i].high;
        const low = data[i].low;

        if (bull) {
            psar = psar + af * (ep - psar);
            psar = Math.min(psar, data[i - 1].low, low);
            if (high > ep) {
                ep = high;
                af = Math.min(af + step, maxStep);
            }
            if (low < psar) {
                bull = false;
                psar = ep;
                ep = low;
                af = step;
            }
        } else {
            psar = psar + af * (ep - psar);
            psar = Math.max(psar, data[i - 1].high, high);
            if (low < ep) {
                ep = low;
                af = Math.min(af + step, maxStep);
            }
            if (high > psar) {
                bull = true;
                psar = ep;
                ep = high;
                af = step;
            }
        }
        points.push({ index: i, value: psar });
    }

    return points;
}

/**
 * Isolates local Support & Resistance pivots using a fractal peak finder.
 */
export function calculatePivots(data: Candle[], leftRightNeighbor = 3): { supportUrl: number[]; resistanceUrl: number[] } {
    const support: number[] = [];
    const resistance: number[] = [];

    if (data.length < leftRightNeighbor * 2 + 1) {
        return { supportUrl: support, resistanceUrl: resistance };
    }

    for (let i = leftRightNeighbor; i < data.length - leftRightNeighbor; i++) {
        let isHigh = true;
        let isLow = true;

        const valHigh = data[i].high;
        const valLow = data[i].low;

        for (let j = -leftRightNeighbor; j <= leftRightNeighbor; j++) {
            if (j === 0) continue;

            if (data[i + j].high >= valHigh) isHigh = false;
            if (data[i + j].low <= valLow) isLow = false;
        }

        if (isHigh) resistance.push(valHigh);
        if (isLow) support.push(valLow);
    }

    // Filter distinct/grouped levels to draw clean lines
    const uniqueSupport = Array.from(new Set(support.map(s => Math.round(s * 10) / 10))).slice(-4);
    const uniqueResistance = Array.from(new Set(resistance.map(r => Math.round(r * 10) / 10))).slice(-4);

    return {
        supportUrl: uniqueSupport,
        resistanceUrl: uniqueResistance,
    };
}

/**
 * Computes Mock Option levels for open interest overlays.
 */
export function calculateOptionLevels(price: number): OptionLevel[] {
    const baseStrike = Math.round(price / 50) * 50;

    return [
        { price: baseStrike + 100, type: "call_wall", volume: 14500 },
        { price: baseStrike + 50, type: "call_wall", volume: 8900 },
        { price: baseStrike, type: "max_pain", volume: 22000 },
        { price: baseStrike - 50, type: "put_wall", volume: 11200 },
        { price: baseStrike - 100, type: "put_wall", volume: 19800 },
    ];
}

/**
 * Traces Mock AI Action Insight bubbles at key candle turning indexes.
 */
export function calculateAIInsights(data: Candle[]): AIInsightMarker[] {
    const insights: AIInsightMarker[] = [];
    if (data.length < 20) return insights;

    for (let i = 10; i < data.length; i += 25) {
        const isUp = data[i].close > data[i - 1].close;
        insights.push({
            index: i,
            type: isUp ? "buy" : "sell",
            message: isUp
                ? `MACD Bullish Cross Confirmed (+${(Math.random() * 2).toFixed(1)}% target)`
                : `RSI Overbought & Reversal Pending (-${(Math.random() * 2).toFixed(1)}% target)`,
        });
    }

    return insights;
}

