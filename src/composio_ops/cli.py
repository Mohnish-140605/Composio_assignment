"""
cli.py
The entrypoint for the Composio Product Ops Research Agent pipeline.
Uses Typer to provide a clean CLI.
"""

### IMPORTS ###
import typer
from dotenv import load_dotenv
from composio_ops.utils.utils import load_json
from composio_ops.domain.models import PatternAnalysis
import json

from composio_ops.workflows.research_workflow import run_research
from composio_ops.workflows.validation_workflow import run_validation
from composio_ops.workflows.report_workflow import run_analysis, build_html

load_dotenv()

app = typer.Typer(help="Composio Product Ops Research Agent CLI")

@app.command()
def research(limit: int = typer.Option(None, help="Limit the number of apps to research")):
    """Run Discovery and Extraction agents on the seed data."""
    run_research(limit)

@app.command()
def validate():
    """Run Validator agent on the extracted research."""
    data = load_json("data/raw/research_results_raw.json")
    if not data:
        typer.echo("No raw data found. Run 'research' first.")
        raise typer.Exit()
        
    run_validation(data)

@app.command()
def analyze():
    """Run Pattern Analyzer on the validated data."""
    data = load_json("data/reports/research_results.json")
    if not data:
        typer.echo("No validated data found. Run 'validate' first.")
        raise typer.Exit()
        
    run_analysis(data)

@app.command()
def build():
    """Generate the static HTML Case Study."""
    data = load_json("data/reports/research_results.json")
    try:
        with open("data/reports/pattern_report.json", 'r', encoding='utf-8') as f:
            analysis_dict = json.load(f)
            analysis = PatternAnalysis(**analysis_dict)
    except FileNotFoundError:
        typer.echo("No analysis data found. Run 'analyze' first.")
        raise typer.Exit()
        
    build_html(data, analysis)

@app.command()
def all(limit: int = typer.Option(None, help="Limit the number of apps to process")):
    """Run the entire pipeline: Research -> Validate -> Analyze -> Build HTML."""
    typer.echo("Running full pipeline...")
    research(limit=limit)
    validate()
    analyze()
    build()
    typer.echo("Pipeline successfully completed.")

if __name__ == "__main__":
    app()
