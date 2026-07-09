import os
import json
import pandas as pd
from typing import List, Optional
from composio_ops.domain.models import AppResearch, PatternAnalysis
from composio_ops.presentation.html_generator import HTMLGenerator

def load_seed_data(limit: Optional[int] = None, path: str = "data/seed/apps_seed.csv"):
    try:
        df = pd.read_csv(path)
        if limit:
            df = df.head(limit)
        return df.to_dict('records')
    except FileNotFoundError:
        print(f"Error: {path} not found.")
        return []

def save_json(data: List[AppResearch], path: str):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump([d.model_dump() for d in data], f, indent=2)

def load_json(path: str) -> List[AppResearch]:
    try:
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return [AppResearch(**d) for d in data]
    except FileNotFoundError:
        return []

def save_csv(data: List[AppResearch], path: str):
    if not data: return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df = pd.DataFrame([d.model_dump() for d in data])
    df.to_csv(path, index=False)

def build_live_html(results: List[AppResearch], status: str):
    """Generates a temporary HTML file during the pipeline to show live progress."""
    dummy_analysis = PatternAnalysis(
        top_five_findings=[f"Live Progress: {status}"],
        common_blockers=["Waiting for analysis phase..."],
        easy_wins=[],
        outreach_targets=[],
        overall_summary=f"Processing app {len(results)}... Final insights will be generated once validation completes."
    )
    generator = HTMLGenerator()
    generator.generate(results, dummy_analysis, "output/index.html")
