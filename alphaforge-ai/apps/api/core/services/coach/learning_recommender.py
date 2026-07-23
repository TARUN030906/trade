import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class LearningRecommendationEngine:
    COURSES = [
        {
            "id": "risk_mgt_101",
            "title": "Mastering Risk-to-Reward and Position Sizing",
            "category": "Risk Management",
            "type": "Reading Material",
            "duration": "15 mins",
            "difficulty": "Beginner",
            "description": "Learn the basics of calculating risk per trade and defining safe stop parameters."
        },
        {
            "id": "trading_psych_1",
            "title": "Overcoming Fear, Greed, and Revenge Bias",
            "category": "Trading Psychology",
            "type": "Video Tutorial",
            "duration": "30 mins",
            "difficulty": "Intermediate",
            "description": "Strategies to regulate emotions and avoid revenge trade triggers."
        },
        {
            "id": "options_strategies",
            "title": "Hedging Portfolios using Option Spreads",
            "category": "Options Strategies",
            "type": "Practice Exercise",
            "duration": "45 mins",
            "difficulty": "Advanced",
            "description": "Interactive exercises for choosing strike prices and building protective collars."
        },
        {
            "id": "macro_econ",
            "title": "Interest Rates, Inflation, and Asset Flows",
            "category": "Macro Economics",
            "type": "Reading Material",
            "duration": "20 mins",
            "difficulty": "Intermediate",
            "description": "Understanding federal decisions and their direct impact on intraday volatility."
        },
        {
            "id": "tech_analysis_patterns",
            "title": "High Probability Chart Patterns and Volume Spikes",
            "category": "Technical Analysis Topics",
            "type": "Practice Exercise",
            "duration": "30 mins",
            "difficulty": "Beginner",
            "description": "Spotting flags, double bottoms, and breakouts with quantitative filters."
        },
        {
            "id": "portfolio_mgt",
            "title": "Modern Portfolio Theory & Core-Satellite Allocation",
            "category": "Portfolio Management",
            "type": "Video Tutorial",
            "duration": "25 mins",
            "difficulty": "Intermediate",
            "description": "Balancing long-term equity holdings and short-term tactical trades."
        }
    ]

    @staticmethod
    def recommend_learning(scores: Dict[str, float]) -> List[Dict[str, Any]]:
        """
        Produce tailored learning topics by matching weak analysis scores with categorized resources.
        """
        recommendations = []
        
        # Identify weak areas (score < 80)
        # Discipline -> Psychology
        # Risk Management / Sizing -> Risk Management, Options, Portfolio Management
        # Entry/Exit -> Technical Analysis
        # Emotional Stability -> Psychology
        
        weak_categories = []
        if scores.get("risk_management_score", 100) < 80 or scores.get("position_sizing_score", 100) < 80:
            weak_categories.extend(["Risk Management", "Options Strategies", "Portfolio Management"])
        if scores.get("trading_discipline_score", 100) < 80:
            weak_categories.append("Trading Psychology")
        if scores.get("entry_quality_score", 100) < 80 or scores.get("exit_quality_score", 100) < 80:
            weak_categories.append("Technical Analysis Topics")
        if scores.get("emotional_stability_score", 100) < 80:
            weak_categories.append("Trading Psychology")
            
        # Default to General Macro/Psychology if everything is strong
        if not weak_categories:
            weak_categories = ["Macro Economics", "Trading Psychology"]
            
        for course in LearningRecommendationEngine.COURSES:
            if course["category"] in weak_categories:
                recommendations.append(course)
                
        return recommendations[:4] # Cap at 4 items
