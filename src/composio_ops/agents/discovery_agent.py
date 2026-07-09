"""
discovery_agent.py
This module represents the first stage of the research pipeline: Discovery.
It takes an app name and uses the configured ResearchToolAdapter to find relevant URLs.
"""

### IMPORTS ###
from typing import List
from composio_ops.config import ResearchToolAdapter

### CORE LOGIC ###

class DiscoveryAgent:
    def __init__(self, adapter: ResearchToolAdapter):
        self.adapter = adapter
    
    def run_discovery(self, app_name: str) -> List[str]:
        """
        Runs search queries to find official developer documentation for the app.
        Returns a list of URLs found.
        """
        # We use a set of standard queries as defined in SKILL.md
        queries = [
            f"{app_name} API documentation",
            f"{app_name} developer authentication",
            f"{app_name} pricing API access"
        ]
        
        urls = set()
        for query in queries:
            results = self.adapter.search(query)
            for res in results:
                # Naive filter to avoid some generic aggregators, focusing on the app's domain if possible
                # In a real system, we'd use LLM to filter URLs, but here we just collect top results.
                urls.add(res['url'])
                
        return list(urls)
