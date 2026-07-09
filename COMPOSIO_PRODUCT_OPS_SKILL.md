# SKILL.md — Composio Product Ops Research Agent

## Purpose

Use this skill when building or improving the **Composio AI Product Ops take-home project**.

The goal is to build a clean, maintainable research pipeline that evaluates 100 apps for API/auth/toolkit buildability and generates a reviewer-friendly HTML case study.

The final product must prove three things:

1. The research was not done manually row-by-row.
2. The pipeline produced structured, evidence-backed results.
3. The output was verified and improved through validation loops plus human checks.

---

## Project Goal

Build an agent-assisted research system that takes a list of apps and outputs:

- Category
- One-line description
- Auth methods
- Self-serve vs gated access
- API surface
- API breadth
- Existing MCP availability
- Buildability verdict
- Main blocker
- Confidence level
- Evidence URLs and quotes
- Verification notes

The final deliverable should be:

- A static `output/index.html` case study
- A `data/research_results.json` file
- A `data/research_results.csv` file
- A README explaining how to run the pipeline

---

## Important Operating Principle

Accuracy is more important than confidence.

Never invent API/auth information. If official evidence is missing, mark the field as `Unclear` or lower confidence.

Prefer:

1. Official developer docs
2. Official auth/API docs
3. Official help center docs
4. Official GitHub repos
5. Official pricing or developer program pages
6. Trusted docs mirrors only when official docs are unavailable

Avoid relying on:

- Marketing pages alone
- Random blogs
- SEO summaries
- LLM memory
- Unsupported assumptions

---

## Recommended Tech Stack

Use Python for the research pipeline.

Recommended libraries:

- `pydantic` for typed structured outputs
- `pandas` for CSV/export analysis
- `jinja2` for HTML generation
- `typer` or `argparse` for CLI commands
- `requests` and `beautifulsoup4` for lightweight fetching
- `playwright` for JavaScript-heavy documentation pages
- Composio SDK/MCP where available for tool calling, browsing, GitHub, file, or browser actions

Do not overbuild the frontend. A clean static HTML page is better than a complex app with weak research.

---

## Required Folder Structure

Maintain this structure unless there is a strong reason to change it:

```text
composio-product-ops-research/
│
├── README.md
├── requirements.txt
├── .env.example
│
├── data/
│   ├── apps_seed.csv
│   ├── research_results.json
│   ├── research_results.csv
│   └── verification_sample.csv
│
├── src/
│   ├── main.py
│   ├── config.py
│   ├── models.py
│   ├── discovery_agent.py
│   ├── extraction_agent.py
│   ├── validator_agent.py
│   ├── pattern_analyzer.py
│   └── html_generator.py
│
├── prompts/
│   ├── research_agent_prompt.md
│   ├── validation_prompt.md
│   └── pattern_prompt.md
│
├── templates/
│   └── case_study.html
│
└── output/
    └── index.html
```

---

## Composio SDK / MCP Usage Rule

Before writing Composio-specific code, inspect the installed SDK version and available examples in the repo/environment.

Do not guess outdated method names.

First check:

```bash
pip show composio-core composio-openai composio
python -c "import composio; print(composio.__file__)"
```

Then inspect available objects:

```python
import composio
print(dir(composio))
```

If the SDK exposes toolsets or MCP helpers, create a thin adapter instead of coupling the whole app to SDK internals.

Use this pattern:

```text
Research Pipeline
    ↓
Tool Adapter Interface
    ↓
Composio Adapter / Browser Adapter / Fallback Fetch Adapter
```

This keeps the project maintainable even if Composio SDK APIs change.

---

## Adapter Design

Create an abstraction like:

```python
class ResearchToolAdapter:
    def search(self, query: str) -> list[dict]:
        raise NotImplementedError

    def fetch(self, url: str) -> dict:
        raise NotImplementedError

    def extract(self, text: str, schema: type) -> dict:
        raise NotImplementedError
```

Then implement:

- `ComposioResearchAdapter`
- `BrowserResearchAdapter`
- `BasicFetchAdapter`

The pipeline should not care which adapter is used.

---

## Agent Workflow

The agent should run in five stages:

### 1. Discovery

For each app, search for official sources using queries like:

```text
<App> API documentation
<App> developer docs
<App> authentication API
<App> OAuth API docs
<App> API key docs
<App> public API
<App> MCP server
<App> pricing API access
<App> developer credentials
```

Output likely official URLs.

### 2. Evidence Fetching

Fetch official docs and extract useful snippets.

For each app, prioritize pages about:

- Authentication
- API reference
- Developer apps / credentials
- Pricing or plan restrictions
- Webhooks
- OAuth scopes
- MCP servers

### 3. Structured Extraction

Convert evidence into a typed `AppResearch` object.

Do not allow free-form unvalidated JSON.

### 4. Validation

Run a second pass that asks:

- Is each claim supported by a URL?
- Is the auth method proven?
- Is self-serve access proven?
- Is MCP availability proven?
- Should confidence be downgraded?

### 5. Human Verification

Generate a `verification_sample.csv` for manual review.

Sample at least:

- 2 apps from each category
- All low-confidence rows
- All apps marked as `Existing MCP: Yes`
- A few gated/contact-sales apps

---

## Buildability Rules

Use these verdicts consistently:

### Build now

Use when:

- Public API exists
- Developer credentials are accessible without partnership
- Auth is documented
- API is broad enough for useful tools

### Build with limitations

Use when:

- API exists but requires paid plan, admin approval, restricted scopes, or limited endpoints
- Auth is documented but setup is non-trivial
- Tooling is possible but not complete

### Needs outreach

Use when:

- API value is high but access is partner-gated, contact-sales, or approval-heavy
- Docs mention developer access but no self-serve path is clear

### Not buildable today

Use when:

- No public API found
- No credible developer path found
- Product does not expose enough programmable surface

### Unclear

Use when:

- Evidence is incomplete
- Docs are inaccessible
- Conflicting sources exist

---

## Confidence Rules

Use high confidence only when at least two strong fields are directly supported by official evidence.

### High

- Official docs found
- Auth is clearly documented
- API surface is clearly documented
- Access path is reasonably clear

### Medium

- API/auth docs found
- Some access details unclear
- Evidence supports most but not all fields

### Low

- Evidence is weak
- Access path is unclear
- Only marketing/help pages found
- MCP/API claims are not proven

---

## Prompt for One-App Research

Use this prompt inside the research agent:

```text
You are an API research agent evaluating whether an app can be turned into an agent-callable toolkit.

Research this app using reliable evidence only:

App: {app_name}
Category: {category}
Website hint: {website_hint}

Find:
1. What the app does in one line
2. Auth methods
3. Whether developer credentials are self-serve, paid-plan gated, admin-gated, partner-gated, contact-sales, unavailable, or unclear
4. API surface: REST, GraphQL, SDK, CLI, webhooks, no public API, or unclear
5. API breadth: Broad, Medium, Narrow, or Unclear
6. Existing MCP availability: Yes, No, or Unclear
7. Buildability verdict: Build now, Build with limitations, Needs outreach, Not buildable today, or Unclear
8. Main blocker
9. Confidence: High, Medium, or Low
10. Evidence URLs and short quote snippets

Rules:
- Use official docs whenever possible.
- Do not guess.
- If evidence is missing, mark the field as Unclear.
- Do not claim MCP exists unless there is official documentation or a reliable public repo.
- Do not mark an app as self-serve unless credentials/API access are clearly available without partnership/contact-sales.
- Return valid JSON matching the AppResearch schema.
```

---

## Prompt for Validation

```text
You are a strict verification agent.

Review this app research record and check whether every claim is supported by evidence.

For each field, decide:
- Supported
- Partially supported
- Unsupported
- Unclear

Pay special attention to:
1. Auth method
2. Self-serve vs gated access
3. API surface
4. API breadth
5. Existing MCP claim
6. Buildability verdict
7. Confidence level

Rules:
- Be conservative.
- Missing evidence means lower confidence.
- Unsupported claims should be corrected to Unclear.
- Do not preserve confident guesses.
- Return corrected JSON plus a short validation note.
```

---

## HTML Case Study Requirements

The generated HTML must be understandable in two minutes.

Include these sections in this order:

1. Hero summary
2. Top five findings
3. Metrics cards
4. Category matrix
5. Easy wins
6. Outreach targets
7. Most common blockers
8. Agent workflow diagram
9. Verification section
10. Full searchable/filterable table
11. Methodology and limitations

The page must show:

- What was built
- What the agent did
- Where humans were needed
- How accuracy was checked
- What changed after validation
- Evidence links for claims

---

## Good Reviewer Impression

The reviewer should quickly understand:

```text
This candidate built a repeatable research pipeline, not just a spreadsheet.
They understand API access, auth, gated developer ecosystems, MCP/toolkit buildability, and validation.
They are honest about uncertainty and know how to improve agent accuracy.
```

---

## Do Not Do These Things

Avoid:

- Hardcoding fake final answers
- Producing 100 rows without evidence
- Claiming every app is buildable
- Marking APIs self-serve without credential proof
- Ignoring pricing/admin/partner restrictions
- Building a flashy UI with weak data
- Hiding incorrect agent outputs
- Removing low-confidence rows instead of explaining them

---

## Final Submission Checklist

Before submission, make sure:

- `README.md` explains setup and commands
- `apps_seed.csv` contains all 100 apps
- `research_results.json` exists
- `research_results.csv` exists
- `verification_sample.csv` exists
- `output/index.html` opens locally
- HTML includes repo link and deployment link
- Every row has at least one evidence URL or is marked low confidence
- Verification section includes hits and misses honestly
- Known limitations are stated clearly

---

## Suggested CLI Commands

The repo should support commands like:

```bash
python -m src.main research --limit 10
python -m src.main research --fetch
python -m src.main validate
python -m src.main analyze
python -m src.main build-html
python -m src.main all
```

---

## Human Verification Notes

When manual checking, record:

```text
App
Field checked
Agent answer
Human answer
Correct / Partial / Wrong
Evidence URL
Correction made
```

Then show summary metrics:

```text
First pass sample accuracy: X/Y
After validation loop: X/Y
Most common error: <example>
Fix applied: <example>
```

Never fake these numbers. If verification was small, say it was small.

---

## Final Positioning Statement

Use this idea in the case study:

```text
I treated API research as an operations pipeline. The agent handled repetitive discovery and extraction, while validation and human review focused on high-risk claims like auth, gated access, and MCP availability. The result is both a buildability dataset and a repeatable process Composio could scale across more apps.
```
