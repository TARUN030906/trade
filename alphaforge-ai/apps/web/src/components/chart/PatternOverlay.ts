export interface PatternPoint {
    index: number;
    price: number;
}

export interface DetectedPattern {
    id: string;
    symbol: string;
    timeframe: string;
    pattern_name: string;
    pattern_type: string;
    start_index: number;
    end_index: number;
    start_time: string;
    end_time: string;
    confidence_score: number;
    strength_score: number;
    quality_score: number;
    completion_pct: number;
    points: PatternPoint[];
    risk_notes: string[];
}

/**
 * Draws pattern geometries (labels, zones, connector lines) directly on the HTML5 Canvas.
 */
export function drawPatternOverlays(
    ctx: CanvasRenderingContext2D,
    patterns: DetectedPattern[],
    getX: (idx: number) => number,
    getY: (price: number) => number,
    startIndex: number,
    endIndex: number
) {
    patterns.forEach((pat) => {
        // Only render if pattern is within visible window range
        if (pat.end_index < startIndex || pat.start_index > endIndex) {
            return;
        }

        ctx.save();

        const isBull = pat.pattern_name.toLowerCase().includes("bull") ||
            pat.pattern_name.toLowerCase().includes("morning") ||
            pat.pattern_name.toLowerCase().includes("hammer") ||
            pat.pattern_name.toLowerCase().includes("bottom");

        const color = isBull ? "rgba(34, 197, 94, 0.85)" : "rgba(239, 68, 68, 0.85)";

        // 1. Draw connecting lines if pattern has multiple vertices
        if (pat.points && pat.points.length > 1) {
            ctx.beginPath();
            ctx.strokeStyle = color;
            ctx.lineWidth = 2;
            ctx.setLineDash([4, 4]); // Dashed indicator line

            pat.points.forEach((pt, j) => {
                const x = getX(pt.index);
                const y = getY(pt.price);
                if (j === 0) {
                    ctx.moveTo(x, y);
                } else {
                    ctx.lineTo(x, y);
                }
            });
            ctx.stroke();

            // Draw small circles on points
            pat.points.forEach((pt) => {
                ctx.beginPath();
                ctx.arc(getX(pt.index), getY(pt.price), 4, 0, 2 * Math.PI);
                ctx.fillStyle = ctx.strokeStyle;
                ctx.fill();
            });
        }

        // 2. Draw Text name tag label at the end index point
        if (pat.points && pat.points.length > 0) {
            const lastPt = pat.points[pat.points.length - 1];
            const tagX = getX(lastPt.index);
            // Place above or below candle depending on direction
            const tagY = getY(lastPt.price) + (isBull ? 25 : -25);

            // Draw background tag pill
            ctx.font = "bold 9px sans-serif";
            const txt = `${pat.pattern_name} (${Math.round(pat.confidence_score * 100)}%)`;
            const textWidth = ctx.measureText(txt).width;

            ctx.fillStyle = isBull ? "rgba(20, 83, 45, 0.9)" : "rgba(127, 29, 29, 0.9)";
            ctx.strokeStyle = color;
            ctx.lineWidth = 1;

            // Rect coords
            const rx = tagX - textWidth / 2 - 4;
            const ry = tagY - 7;
            const rw = textWidth + 8;
            const rh = 14;

            ctx.beginPath();
            if (ctx.roundRect) {
                ctx.roundRect(rx, ry, rw, rh, 3);
            } else {
                ctx.rect(rx, ry, rw, rh);
            }
            ctx.fill();
            ctx.stroke();

            // Text
            ctx.fillStyle = "#ffffff";
            ctx.fillText(txt, tagX - textWidth / 2, tagY + 3);
        }

        ctx.restore();
    });
}
