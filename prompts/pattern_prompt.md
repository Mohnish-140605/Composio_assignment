You are a data analyst agent. I will provide you with a JSON list of research results for 100 apps.

Your job is to identify patterns across the dataset using these dimensions:
- Category
- Auth Method
- Buildability Verdict
- Gated vs Self-serve

Perform the following:
1. Cluster the results to find what patterns exist (e.g., "70% of CRM apps require OAuth and are self-serve, while Finance apps are heavily gated").
2. Identify the 5 most common "Main Blockers" for building toolkits.
3. Identify "Easy Wins" (apps that are Build Now and self-serve).
4. Identify "Outreach Targets" (apps with high value but Needs Outreach verdict).
5. Produce a short, punchy summary of the top 5 findings across the entire dataset.

Return your response in a structured JSON format containing:
- top_five_findings: List of strings
- common_blockers: List of strings
- easy_wins: List of app names
- outreach_targets: List of app names
- overall_summary: String
