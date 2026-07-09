"""
models.py
This module defines the structured Pydantic models for our research output.
We use Pydantic to ensure the LLM returns well-structured, predictable data.
"""

### IMPORTS ###
from pydantic import BaseModel, Field
from typing import List, Literal, Optional

### MODELS ###

class AppResearch(BaseModel):
    app_name: str = Field(description="The name of the app")
    category: str = Field(description="The category of the app")
    one_liner: str = Field(description="What the app does in one line")
    
    auth_methods: str = Field(description="Auth methods: OAuth2, API key, Basic, token, or other")
    self_serve_vs_gated: Literal["self-serve", "paid-plan gated", "admin-gated", "partner-gated", "contact-sales", "unavailable", "Unclear"] = Field(description="Is access self-serve or gated?")
    api_surface: str = Field(description="REST, GraphQL, SDK, CLI, webhooks, no public API, or unclear")
    api_breadth: Literal["Broad", "Medium", "Narrow", "Unclear"] = Field(description="How broad is the API surface?")
    existing_mcp: Literal["Yes", "No", "Unclear"] = Field(description="Does it have an existing MCP?")
    
    buildability_verdict: Literal["Build now", "Build with limitations", "Needs outreach", "Not buildable today", "Unclear"] = Field(description="The final verdict on buildability")
    main_blocker: str = Field(description="The main blocker, if any. Otherwise 'None'.")
    confidence: Literal["High", "Medium", "Low"] = Field(description="Confidence level of this research")
    
    evidence_urls: List[str] = Field(description="List of URLs proving these claims")
    evidence_snippets: List[str] = Field(description="Short quotes from the documentation supporting the claims")
    
    validation_notes: Optional[str] = Field(default="", description="Notes from the validation agent")

class PatternAnalysis(BaseModel):
    top_five_findings: List[str]
    common_blockers: List[str]
    easy_wins: List[str]
    outreach_targets: List[str]
    overall_summary: str
