from typing import Dict, Any, List

class ResearchReportGenerator:
    """
    Service responsible for converting centralized ResearchSnapshot payloads
    into comprehensive, human-readable structured reports.
    """
    
    @staticmethod
    def generate_markdown_report(snapshot: Dict[str, Any]) -> str:
        """
        Builds a professional research document using markdown layout.
        """
        asset_id = snapshot.get("asset_id", "GLOBAL")
        research_type = snapshot.get("research_type", "EQUITY")
        thesis = snapshot.get("investment_thesis", "")
        bull = snapshot.get("bull_case", "")
        bear = snapshot.get("bear_case", "")
        base = snapshot.get("base_case", "")
        score = snapshot.get("confidence_score", 0.0)
        
        financials = snapshot.get("financial_statement_version", "LATEST")
        news = snapshot.get("news_references", {})
        macro = snapshot.get("macroeconomic_context", {})
        citations = snapshot.get("citations", [])
        
        report = []
        report.append(f"# ALPHA FORGE AI - RESEARCH REPORT: {asset_id}")
        report.append(f"**Research Type:** {research_type} | **Confidence Score:** {score * 100:.1f}%")
        report.append(f"**Financial Version:** {financials} | **Report Generated:** 2026-07-23")
        report.append("\n" + "---" + "\n")
        
        report.append("## Executive Investment Thesis")
        report.append(thesis)
        report.append("\n" + "---" + "\n")
        
        report.append("## Scenario Analysis Cases")
        report.append(f"### 🐂 Bullish Scenario\n{bull}\n")
        report.append(f"### 🐻 Bearish Scenario\n{bear}\n")
        report.append(f"### 🎯 Base Scenario\n{base}\n")
        report.append("\n" + "---" + "\n")
        
        report.append("## Macro & Markets Context")
        report.append(f"- **Yield Curve:** 10Y-2Y Spread is {macro.get('yield_curve', {}).get('spread_10y_2y', 0.0):.2f} "
                      f"(Inverted: {macro.get('yield_curve', {}).get('is_inverted', False)})")
        report.append(f"- **Inflation/Interest Rate Proxy:** fed rate is {macro.get('inflation_and_policy', {}).get('fed_funds_rate', 0.0)}%, "
                      f"CPI is {macro.get('inflation_and_policy', {}).get('cpi_yoy', 0.0)}%")
        report.append(f"- **Environment Classification:** {macro.get('regime', 'EXPANSION')}")
        report.append("\n" + "---" + "\n")
        
        report.append("## Evidence & Citations References")
        for cit in citations:
            report.append(f"- **[{cit.get('citation_id', 'REF')}]** {cit.get('title', 'Unknown News')} (Source: {cit.get('source', 'Press')})")
            
        return "\n".join(report)
