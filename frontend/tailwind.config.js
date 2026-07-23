/** @type {import('tailwindcss').Config} */
export default {
    content: [
        "./src/**/*.{js,ts,jsx,tsx,mdx}",
    ],
    theme: {
        extend: {
            colors: {
                darkBg: "#05070f",
                cardBg: "rgba(13, 20, 38, 0.45)",
                borderHighlight: "rgba(255, 255, 255, 0.08)",
            }
        },
    },
    plugins: [],
}
