"""
validator_agent.py
This module acts as the verification loop in our pipeline.
It checks if the extraction agent's claims are supported by evidence
and downgrades confidence if they are not.

UPDATED: Uses a very compact prompt to minimise token usage on the free Groq tier.
FLOW: Raw AppResearch → LLM strict review → Corrected AppResearch
"""

### IMPORTS ###
import os
import time
from composio_ops.domain.models import AppResearch
from composio_ops.adapters.llm_adapter import LLMClient

### CORE LOGIC ###

class ValidatorAgent:
    """
    Stage 4 of the pipeline DAG: Validation.
    A second LLM pass that checks claims and downgrades confidence where proof is missing.
    """

    def __init__(self):
        self.llm = LLMClient()

    def run_validation(self, research: AppResearch) -> AppResearch:
        """
        Takes an AppResearch object, runs it through a strict verification prompt,
        and returns a corrected AppResearch object.
        """
        ### STEP 1: Build compact prompt to minimize tokens ###
        system_prompt = """You are a strict API research validator for Composio.

Review the provided AppResearch JSON record. Check:
1. Is the auth_method plausible for this app?
2. Is self_serve_vs_gated correct? (downgrade if unsure)
3. Is the buildability_verdict consistent with auth and access data?
4. Is existing_mcp accurate? (only mark Yes if you are certain)
5. Is confidence appropriate?

Rules:
- Be conservative. Unsupported claims → mark "Unclear" and lower confidence to "Low".
- Do NOT change correct facts. Only fix inconsistencies.
- Keep all field names and allowed values exactly the same.
- Return a corrected JSON object with all fields present."""

        research_json = research.model_dump_json()
        user_prompt = f"Validate and correct this research record:\n{research_json}"

        ### STEP 2: Call LLM with schema enforcement ###
        try:
            time.sleep(1)  # Respect rate limits

            validated_research = self.llm.complete_json(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                schema=AppResearch
            )
            return validated_research

        except Exception as e:
            # On failure, annotate and return the original unmodified
            research.validation_notes = f"Validation skipped: {str(e)[:150]}"
            return research
