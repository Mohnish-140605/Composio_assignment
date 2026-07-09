"""
research_workflow.py
Handles the Discovery and Extraction phases.
"""
import os
import typer
from typing import List, Optional
from composio_ops.utils.utils import load_seed_data, save_json, save_csv, build_live_html
from composio_ops.config import BasicFetchAdapter
from composio_ops.agents.discovery_agent import DiscoveryAgent
from composio_ops.agents.extraction_agent import ExtractionAgent
from composio_ops.domain.models import AppResearch

def run_research(limit: Optional[int] = None) -> List[AppResearch]:
    typer.echo(f"Starting research pass... Limit: {limit if limit else 'All'}")
    apps = load_seed_data(limit, "data/seed/apps_seed.csv")
    
    adapter = BasicFetchAdapter()
    discovery = DiscoveryAgent(adapter)
    extraction = ExtractionAgent(adapter)
    
    results = []
    
    for row in apps:
        app_name = row['App Name']
        cat = row['Category']
        typer.echo(f"Researching {app_name}...")
        
        urls = discovery.run_discovery(app_name)
        app_data = extraction.run_extraction(app_name, cat, urls)
        results.append(app_data)
        
        build_live_html(results, f"Researching {app_name}...")
        
    save_json(results, "data/raw/research_results_raw.json")
    save_csv(results, "data/raw/research_results_raw.csv")
    typer.echo("Research complete.")
    return results
