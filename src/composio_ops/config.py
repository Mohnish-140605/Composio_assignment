"""
config.py
This module contains the adapter interfaces and configuration.
Following the SKILL.md guidelines, we create an abstraction layer so the pipeline 
does not care whether we use a basic fetcher, a browser, or Composio SDK.
"""

### IMPORTS ###
import os
import requests
from bs4 import BeautifulSoup
from typing import List, Dict

### INTERFACES ###

class ResearchToolAdapter:
    """Base interface for research tools."""
    
    def search(self, query: str) -> List[Dict]:
        """Search the web and return results."""
        raise NotImplementedError

    def fetch(self, url: str) -> str:
        """Fetch the content of a URL."""
        raise NotImplementedError

### ADAPTER IMPLEMENTATIONS ###

class BasicFetchAdapter(ResearchToolAdapter):
    """
    A simple adapter using requests and BeautifulSoup.
    In a fully featured environment, we might use a Composio SDK adapter instead.
    """
    
    def search(self, query: str) -> List[Dict]:
        # Using DuckDuckGo HTML search as a basic proxy since it doesn't strictly block like Google
        # This is a naive implementation; in production, use SerpAPI or Composio search tools.
        url = "https://html.duckduckgo.com/html/"
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        data = {"q": query}
        try:
            response = requests.post(url, headers=headers, data=data, timeout=10)
            soup = BeautifulSoup(response.text, "html.parser")
            results = []
            for a in soup.find_all('a', class_='result__snippet', href=True):
                if len(results) >= 3:
                    break
                results.append({"url": a['href'], "snippet": a.text})
            return results
        except Exception as e:
            return []

    def fetch(self, url: str) -> str:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        try:
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.text, "html.parser")
            # Extract basic text
            text = soup.get_text(separator=' ', strip=True)
            return text[:5000] # Return first 5000 chars to avoid massive context
        except Exception as e:
            return ""

### CONFIGURATION ###
# Add any API keys or specific settings here
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
