"""
report_workflow.py
Handles the pattern analysis and HTML generation.
"""
import os
import typer
from typing import List
from composio_ops.domain.models import AppResearch, PatternAnalysis
from composio_ops.agents.pattern_agent import PatternAnalyzer
from composio_ops.presentation.html_generator import HTMLGenerator

def run_analysis(data: List[AppResearch]) -> PatternAnalysis:
    typer.echo("Starting pattern analysis...")
    analyzer = PatternAnalyzer()
    analysis = analyzer.analyze_patterns(data)
    
    os.makedirs("data/reports", exist_ok=True)
    with open("data/reports/pattern_report.json", 'w', encoding='utf-8') as f:
        f.write(analysis.model_dump_json(indent=2))
        
    typer.echo("Analysis complete.")
    return analysis

def build_html(data: List[AppResearch], analysis: PatternAnalysis):
    typer.echo("Building HTML Case Study...")
    generator = HTMLGenerator()
    generator.generate(data, analysis, "output/index.html")
    typer.echo("HTML Case Study generated.")
