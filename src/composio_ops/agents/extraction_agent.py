"""
extraction_agent.py
This module uses the LLM's training knowledge to extract structured AppResearch data.

UPDATED STRATEGY:
Instead of fetching web pages (which wastes tokens on HTML boilerplate and burns
through the daily quota), we ask the LLM to use its own training knowledge about
the app. The LLM already knows Salesforce, HubSpot, Stripe, etc. extremely well.
Discovery URLs are passed as hints only (not fetched) so the LLM can reference them.

FLOW: App Name + Category + URL hints → LLM knowledge-based extraction → AppResearch
"""

### IMPORTS ###
import os
import time
from typing import List
from composio_ops.config import ResearchToolAdapter
from composio_ops.domain.models import AppResearch
from composio_ops.adapters.llm_adapter import LLMClient

### CORE LOGIC ###

class ExtractionAgent:
    """
    Stage 3 of the pipeline DAG: Structured Extraction.
    Uses LLM training knowledge to produce a typed AppResearch record.
    """

    def __init__(self, adapter: ResearchToolAdapter):
        self.adapter = adapter
        self.llm = LLMClient()

    def run_extraction(self, app_name: str, category: str, urls: List[str]) -> AppResearch:
        """
        Uses the LLM's knowledge to extract API/auth research for the given app.
        URL hints are provided as context but not fetched (saves tokens).
        """
        ### STEP 1: Build concise system + user prompts ###
        system_prompt = f"""You are an expert API researcher for Composio, evaluating whether apps can be turned into agent-callable toolkits.

Use your training knowledge to research: {app_name} (Category: {category})

Provide the following fields:
- app_name: exact name
- category: the category given
- one_liner: what the app does in one sentence
- auth_methods: e.g. "OAuth 2.0, API key" 
- self_serve_vs_gated: MUST be one of exactly: "self-serve", "paid-plan gated", "admin-gated", "partner-gated", "contact-sales", "unavailable", "Unclear"
- api_surface: e.g. "REST, GraphQL, webhooks"
- api_breadth: MUST be one of exactly: "Broad", "Medium", "Narrow", "Unclear"
- existing_mcp: MUST be one of exactly: "Yes", "No", "Unclear"
- buildability_verdict: MUST be one of exactly: "Build now", "Build with limitations", "Needs outreach", "Not buildable today", "Unclear"
- main_blocker: the biggest obstacle, or "None" if build-ready
- confidence: MUST be one of exactly: "High", "Medium", "Low"
- evidence_urls: list of known official doc URLs (use your knowledge, e.g. ["https://developer.{app_name.lower().replace(' ', '')}.com"])
- evidence_snippets: short quotes or facts from official docs you know about
- validation_notes: empty string ""

Rules:
- Be accurate. These are well-known apps — use your knowledge confidently.
- If self-serve free developer access is available, mark "self-serve".
- If API requires contacting sales or enterprise plan, mark appropriately.
- Return ONLY valid JSON."""

        user_prompt = f"""Research {app_name} for API buildability. Known developer docs hints: {', '.join(urls[:2]) if urls else 'none available'}.

Return a complete JSON record for this app."""

        ### STEP 2: Call LLM with schema enforcement ###
        try:
            # Small delay between calls to respect per-minute rate limits
            time.sleep(1)

            research = self.llm.complete_json(
                system_prompt,
                user_prompt,
                schema=AppResearch
            )
            return research

        except Exception as e:
            # Fallback: low-confidence error record so the pipeline never crashes
            return AppResearch(
                app_name=app_name,
                category=category,
                one_liner=f"{app_name} — research unavailable",
                auth_methods="Unclear",
                self_serve_vs_gated="Unclear",
                api_surface="Unclear",
                api_breadth="Unclear",
                existing_mcp="Unclear",
                buildability_verdict="Unclear",
                main_blocker=str(e)[:200],
                confidence="Low",
                evidence_urls=[],
                evidence_snippets=[]
            )
