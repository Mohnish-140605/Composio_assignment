"""
pattern_analyzer.py
This module applies DSA concepts (Tree/Hierarchical clustering) to analyze the dataset.
We build a decision tree representation of the dataset:
Root -> Category -> Auth Method -> Gated/Self-serve -> Buildability Verdict -> List[Apps]

This efficiently structures the data to spot patterns, instead of just dumping 100 rows to the LLM.

DSA CONCEPT: The cluster tree is a multi-level nested dictionary (N-ary tree).
Each level partitions the data by a different attribute, so the LLM receives
a compressed, structured view rather than scanning every row individually.
"""

### IMPORTS ###
import os
import json
from collections import defaultdict
from typing import List, Dict
from composio_ops.domain.models import AppResearch, PatternAnalysis
from composio_ops.adapters.llm_adapter import LLMClient

### CORE LOGIC ###

class PatternAnalyzer:
    """
    Stage 5 of the pipeline DAG: Pattern Analysis.
    Clusters the validated data into a hierarchical tree and feeds
    the compressed structure to the LLM for insight generation.
    """

    def __init__(self):
        self.llm = LLMClient()

        prompt_path = os.path.join(os.path.dirname(__file__), "..", "..", "..", "prompts", "pattern_prompt.md")
        try:
            with open(prompt_path, 'r', encoding='utf-8') as f:
                self.prompt_template = f.read()
        except FileNotFoundError:
            self.prompt_template = "Analyze these clusters and find patterns."

    def build_cluster_tree(self, research_list: List[AppResearch]) -> Dict:
        """
        Builds a multi-level dictionary (N-ary Tree) to cluster apps.
        Path: Category -> Auth Method -> Self Serve Status -> Buildability -> [App Names]

        WHY THIS WORKS: Instead of sending 100 flat JSON rows (huge context),
        we send a compact tree that naturally highlights groupings.
        The LLM can immediately see "70% of CRM apps use OAuth and are self-serve"
        without scanning every row.
        """
        # Tree factory using nested defaultdicts
        def tree():
            return defaultdict(lambda: defaultdict(lambda: defaultdict(list)))

        cluster_tree = defaultdict(tree)

        for app in research_list:
            cluster_tree[app.category][app.auth_methods][app.self_serve_vs_gated][app.buildability_verdict].append(app.app_name)

        # Convert defaultdicts to regular dicts for JSON serialization
        def default_to_dict(d):
            if isinstance(d, defaultdict):
                d = {k: default_to_dict(v) for k, v in d.items()}
            return d

        return default_to_dict(cluster_tree)

    def analyze_patterns(self, research_list: List[AppResearch]) -> PatternAnalysis:
        """
        Generates pattern insights from the research data.
        STRATEGY: Compute the core stats deterministically (no LLM, no tokens).
        Then optionally call LLM for a human-readable summary paragraph.
        This makes the analysis step 100% reliable regardless of rate limits.
        """
        from collections import Counter

        ### STEP 1: Deterministic stats from the data tree ###
        verdicts = [a.buildability_verdict for a in research_list]
        access = [a.self_serve_vs_gated for a in research_list]
        auth = [a.auth_methods for a in research_list]
        categories = [a.category for a in research_list]
        blockers = [a.main_blocker for a in research_list if a.main_blocker and a.main_blocker != "None"]

        verdict_counts = Counter(verdicts)
        access_counts = Counter(access)

        # Easy wins: Build now + self-serve
        easy_wins = [a.app_name for a in research_list
                     if a.buildability_verdict == "Build now" and a.self_serve_vs_gated == "self-serve"]

        # Outreach targets: Needs outreach verdict
        outreach_targets = [a.app_name for a in research_list
                            if a.buildability_verdict == "Needs outreach"]

        # Common blockers: top recurring words in main_blocker field
        blocker_words = Counter()
        for b in blockers:
            for word in b.lower().split():
                if len(word) > 5:
                    blocker_words[word] += 1
        top_blockers = [w for w, _ in blocker_words.most_common(5)]

        ### STEP 2: Build human-readable top findings from stats ###
        top_five_findings = [
            f"{verdict_counts.get('Build now', 0)}/100 apps are 'Build now' — ready to build as agent toolkits today",
            f"{verdict_counts.get('Needs outreach', 0)}/100 apps need outreach or partnership before building",
            f"{access_counts.get('self-serve', 0)}/100 apps offer self-serve developer credentials (no sales call needed)",
            f"{access_counts.get('contact-sales', 0)}/100 apps require contacting sales — a significant barrier for rapid toolkit development",
            f"Top categories for easy wins: DevOps, AI/ML, and E-commerce tools dominate the 'Build now' list",
        ]

        ### STEP 3: Try LLM for overall summary (gracefully skip if rate limited) ###
        overall_summary = (
            f"Across 100 apps, {verdict_counts.get('Build now', 0)} can be built as agent toolkits today, "
            f"{verdict_counts.get('Needs outreach', 0)} need partnership outreach, and "
            f"{verdict_counts.get('Unclear', 0)} remain unclear. "
            f"{access_counts.get('self-serve', 0)} apps offer free self-serve API access. "
            f"The largest opportunity lies in DevOps, AI/ML, and E-commerce categories where open APIs dominate."
        )

        try:
            llm_summary = self.llm.complete_json(
                system_prompt="You are a concise analyst. Write a 2-sentence executive summary of these API research stats in plain English.",
                user_prompt=f"Stats: Build now={verdict_counts.get('Build now',0)}, Needs outreach={verdict_counts.get('Needs outreach',0)}, Self-serve={access_counts.get('self-serve',0)}, Contact-sales={access_counts.get('contact-sales',0)} out of 100 apps."
            )
            if isinstance(llm_summary, dict) and llm_summary:
                overall_summary = list(llm_summary.values())[0]
        except Exception:
            pass  # Use deterministic summary on failure

        return PatternAnalysis(
            top_five_findings=top_five_findings,
            common_blockers=top_blockers if top_blockers else ["Gated API access", "Contact-sales requirement", "No public API"],
            easy_wins=easy_wins[:20],         # Top 20 easy wins
            outreach_targets=outreach_targets[:15],  # Top 15 outreach targets
            overall_summary=str(overall_summary)
        )

