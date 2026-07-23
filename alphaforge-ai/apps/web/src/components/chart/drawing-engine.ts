export interface DrawingPoint {
    index: number; // Candle index along the chart array
    price: number; // Financial price value
}

export interface DrawingItem {
    id: string;
    type: string; // trendline, ray, horizontal, vertical, rectangle, fibonacci, arrow, text
    points: DrawingPoint[];
    color: string;
    thickness: number;
    text?: string;
}

export interface Candle {
    timestamp: string;
    open: number;
    high: number;
    low: number;
    close: number;
    volume: number;
}

/**
 * Handles snapping coordinate logic to candle OHLC bounds.
 */
export function getMagnetSnapPrice(
    mousePrice: number,
    candle: Candle,
    priceRange: number
): number {
    const ohlc = [candle.open, candle.high, candle.low, candle.close];
    const snapThreshold = priceRange * 0.02; // Snap within 2% of vertical range delta

    let closestVal = mousePrice;
    let minDiff = Infinity;

    ohlc.forEach((val) => {
        const diff = Math.abs(val - mousePrice);
        if (diff < minDiff && diff <= snapThreshold) {
            minDiff = diff;
            closestVal = val;
        }
    });

    return closestVal;
}

/**
 * Renders a specific drawing element on the Canvas context.
 * Points are mapped from index/price structures into raw canvas coordinates [x, y].
 */
export function drawElement(
    ctx: CanvasRenderingContext2D,
    item: DrawingItem,
    coords: { x: number; y: number }[],
    isActive: boolean
) {
    if (coords.length === 0) return;

    ctx.save();
    ctx.strokeStyle = item.color;
    ctx.fillStyle = item.color;
    ctx.lineWidth = item.thickness;

    if (isActive) {
        ctx.shadowBlur = 4;
        ctx.shadowColor = item.color;
    }

    const p1 = coords[0];
    const p2 = coords[1];

    switch (item.type) {
        case "trendline":
            if (!p2) break;
            ctx.beginPath();
            ctx.moveTo(p1.x, p1.y);
            ctx.lineTo(p2.x, p2.y);
            ctx.stroke();

            // Draw anchor dots
            drawAnchor(ctx, p1.x, p1.y);
            drawAnchor(ctx, p2.x, p2.y);
            break;

        case "ray":
            if (!p2) break;
            ctx.beginPath();
            ctx.moveTo(p1.x, p1.y);

            // Calculate ray extension vector to edge of screen
            const dx = p2.x - p1.x;
            const dy = p2.y - p1.y;
            const length = Math.max(ctx.canvas.width, ctx.canvas.height) * 2;
            const dist = Math.sqrt(dx * dx + dy * dy);

            if (dist > 0) {
                const extX = p1.x + (dx / dist) * length;
                const extY = p1.y + (dy / dist) * length;
                ctx.lineTo(extX, extY);
            }
            ctx.stroke();
            drawAnchor(ctx, p1.x, p1.y);
            break;

        case "horizontal":
            ctx.beginPath();
            ctx.moveTo(0, p1.y);
            ctx.lineTo(ctx.canvas.width, p1.y);
            ctx.stroke();

            // Renders price text label
            ctx.font = "10px sans-serif";
            ctx.fillText(` ${item.points[0].price.toFixed(2)}`, 10, p1.y - 4);
            drawAnchor(ctx, p1.x, p1.y);
            break;

        case "vertical":
            ctx.beginPath();
            ctx.moveTo(p1.x, 0);
            ctx.lineTo(p1.x, ctx.canvas.height);
            ctx.stroke();
            drawAnchor(ctx, p1.x, p1.y);
            break;

        case "rectangle":
            if (!p2) break;
            ctx.beginPath();
            ctx.rect(p1.x, p1.y, p2.x - p1.x, p2.y - p1.y);

            // Semi-transparent fill
            ctx.fillStyle = `${item.color}15`;
            ctx.fill();
            ctx.stroke();

            drawAnchor(ctx, p1.x, p1.y);
            drawAnchor(ctx, p2.x, p2.y);
            break;

        case "arrow":
            if (!p2) break;
            ctx.beginPath();
            ctx.moveTo(p1.x, p1.y);
            ctx.lineTo(p2.x, p2.y);
            ctx.stroke();

            // Renders arrowhead
            const angle = Math.atan2(p2.y - p1.y, p2.x - p1.x);
            ctx.beginPath();
            ctx.moveTo(p2.x, p2.y);
            ctx.lineTo(
                p2.x - 12 * Math.cos(angle - Math.PI / 6),
                p2.y - 12 * Math.sin(angle - Math.PI / 6)
            );
            ctx.lineTo(
                p2.x - 12 * Math.cos(angle + Math.PI / 6),
                p2.y - 12 * Math.sin(angle + Math.PI / 6)
            );
            ctx.closePath();
            ctx.fill();

            drawAnchor(ctx, p1.x, p1.y);
            drawAnchor(ctx, p2.x, p2.y);
            break;

        case "fibonacci":
            if (!p2) break;
            // Traces Fibonacci levels between starting vertical coordinates
            const startPrice = item.points[0].price;
            const endPrice = item.points[1].price;
            const priceDelta = endPrice - startPrice;

            const fibRatios = [0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0];
            const fibColors = ["#80808020", "#3b82f630", "#10b98130", "#eab30830", "#f9731630", "#ef444430", "#8b5cf630"];

            fibRatios.forEach((ratio, idx) => {
                const levelPrice = startPrice + priceDelta * ratio;
                // Interpolate y pixel position
                const yPercent = (levelPrice - item.points[0].price) / (item.points[1].price - item.points[0].price);
                const yCoord = p1.y + (p2.y - p1.y) * yPercent;

                ctx.strokeStyle = `${item.color}CC`;
                ctx.fillStyle = fibColors[idx];

                // Draw fill area between standard Fibonacci levels
                if (idx < fibRatios.length - 1) {
                    const nextLevelPrice = startPrice + priceDelta * fibRatios[idx + 1];
                    const nextYPercent = (nextLevelPrice - item.points[0].price) / (item.points[1].price - item.points[0].price);
                    const nextYCoord = p1.y + (p2.y - p1.y) * nextYPercent;
                    ctx.fillRect(Math.min(p1.x, p2.x), yCoord, Math.abs(p2.x - p1.x), nextYCoord - yCoord);
                }

                ctx.beginPath();
                ctx.moveTo(Math.min(p1.x, p2.x), yCoord);
                ctx.lineTo(Math.max(p1.x, p2.x), yCoord);
                ctx.stroke();

                ctx.fillStyle = "#888888";
                ctx.font = "9px sans-serif";
                ctx.fillText(` Fib ${(ratio * 100).toFixed(1)}%: ${levelPrice.toFixed(2)}`, Math.max(p1.x, p2.x) - 130, yCoord - 4);
            });

            drawAnchor(ctx, p1.x, p1.y);
            drawAnchor(ctx, p2.x, p2.y);
            break;

        case "text":
            if (item.text) {
                ctx.fillStyle = item.color;
                ctx.font = "12px sans-serif";
                ctx.fillText(item.text, p1.x + 8, p1.y + 4);

                ctx.fillStyle = `${item.color}20`;
                ctx.fillRect(p1.x + 4, p1.y - 12, ctx.measureText(item.text).width + 8, 20);
                ctx.strokeStyle = item.color;
                ctx.strokeRect(p1.x + 4, p1.y - 12, ctx.measureText(item.text).width + 8, 20);

                drawAnchor(ctx, p1.x, p1.y);
            }
            break;

        default:
            break;
    }
    ctx.restore();
}

function drawAnchor(ctx: CanvasRenderingContext2D, x: number, y: number) {
    ctx.beginPath();
    ctx.arc(x, y, 4, 0, Math.PI * 2);
    ctx.fillStyle = "#ffffff";
    ctx.fill();
    ctx.lineWidth = 1.5;
    ctx.stroke();
}
