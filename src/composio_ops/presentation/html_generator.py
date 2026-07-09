"""
html_generator.py
This module takes the structured research data and the pattern analysis,
and renders the final HTML case study using Jinja2.
"""

### IMPORTS ###
import os
import json
from jinja2 import Environment, FileSystemLoader
from typing import List
from composio_ops.domain.models import AppResearch, PatternAnalysis

### CORE LOGIC ###

class HTMLGenerator:
    def __init__(self):
        template_dir = os.path.join(os.path.dirname(__file__), "templates")
        self.env = Environment(loader=FileSystemLoader(template_dir))

    def generate(self, research_data: List[AppResearch], analysis: PatternAnalysis, output_path: str):
        """
        Renders the case_study.html template with the given data.
        """
        template = self.env.get_template("case_study.html")
        
        html_content = template.render(
            total_apps=len(research_data),
            analysis=analysis,
            research_data=research_data
        )
        
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)
        
        print(f"HTML Case Study generated successfully at {output_path}")
