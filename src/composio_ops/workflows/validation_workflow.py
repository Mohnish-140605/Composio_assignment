"""
validation_workflow.py
Handles the Validation phase.
"""
import typer
import pandas as pd
from typing import List
from composio_ops.utils.utils import save_json, save_csv, build_live_html
from composio_ops.agents.validation_agent import ValidatorAgent
from composio_ops.domain.models import AppResearch

def run_validation(data: List[AppResearch]) -> List[AppResearch]:
    typer.echo("Starting validation pass...")
    validator = ValidatorAgent()
    validated_results = []
    
    for app in data:
        typer.echo(f"Validating {app.app_name}...")
        validated_app = validator.run_validation(app)
        validated_results.append(validated_app)
        
        build_live_html(validated_results, f"Validating {app.app_name}...")
        
    save_json(validated_results, "data/verified/research_results.json")
    save_csv(validated_results, "data/verified/research_results.csv")
    
    # Save copy to reports for consistency
    save_json(validated_results, "data/reports/research_results.json")
    save_csv(validated_results, "data/reports/research_results.csv")
    
    # Generate verification_sample.csv (a sample for manual review)
    df = pd.DataFrame([d.model_dump() for d in validated_results])
    sample_df = pd.concat([
        df[df['confidence'] == 'Low'],
        df.groupby('category').head(1)
    ]).drop_duplicates(subset=['app_name'])
    sample_df.to_csv("data/verified/verification_sample.csv", index=False)
    
    typer.echo("Validation complete. Verification sample created.")
    return validated_results
