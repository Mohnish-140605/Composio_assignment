# Composio Product Ops Research Agent

An automated, agentic AI pipeline designed to treat API ecosystem research as a scalable operations workflow. This project systematically evaluates 100+ software applications to determine their buildability for integration into modern Agent Toolkits, assessing API surface, authentication methods, and gating requirements.

## System Architecture

The pipeline is built on a Domain-Driven Design (DDD) architecture to ensure modularity, scalability, and clean separation of concerns. The core workflow operates as a Directed Acyclic Graph (DAG) across several distinct phases:

1. **Discovery & Extraction**: A specialized agent gathers raw data for a given application, assessing its category, documented authentication methods, and potential integration blockers.
2. **Validation Loop**: High-risk claims (such as self-serve enterprise access or OAuth availability) are subjected to an automated verification loop. The agent evaluates the extracted evidence and adjusts confidence scores based on concrete documentation, flagging gated access where appropriate.
3. **Pattern Analysis**: Rather than passing massive, flat JSON rows directly to a Large Language Model (which risks context window exhaustion and hallucination), the system applies Data Structures and Algorithms (DSA) concepts. It constructs a hierarchical tree clustering the apps by category, auth method, and self-serve status. This compressed structure allows the LLM to efficiently generate high-level insights.
4. **Presentation**: The finalized, verified data and insights are fed into a Jinja2 templating engine to generate a static HTML case study, converting raw operations data into a readable format.

## The Human-in-the-Loop Concept

While the pipeline is highly automated, human orchestration was critical in two areas:
- **Architecture Scaffolding**: Initial attempts to bootstrap the system via standard AI prompts failed to produce a maintainable structure. Drawing on previous experience building agentic workflows, the architecture was manually refactored into a scalable DDD format.
- **Handling API Rate Limits**: Scaling extraction agents on free-tier LLM providers proved challenging. Initial tests with OpenAI and Google Gemini quickly encountered rate limits. As the orchestrator, the underlying adapter was swapped to utilize Groq (Llama 3.1 8b), which provided the necessary throughput to process batches of 30 applications efficiently without crashing.

## Setup and Installation

1. **Clone the repository**
2. **Install dependencies**:
   Run `pip install -r requirements.txt` to install the required packages (Typer, Pandas, Pydantic, Jinja2).
3. **Environment Variables**:
   Create a `.env` file in the root directory and add your API keys. Refer to `.env.example` for the required keys.
   ```
   GROQ_API_KEY=your_key_here
   ```

## Running the Pipeline

The application uses Typer to expose a simple Command Line Interface (CLI). Ensure your Python path is set correctly before running.

To run the entire end-to-end pipeline (Discovery -> Validation -> Analysis -> HTML Build):

```bash
export PYTHONPATH=src
python -m composio_ops.cli all
```

You can also run individual steps of the pipeline:
- `python -m composio_ops.cli research`
- `python -m composio_ops.cli validate`
- `python -m composio_ops.cli analyze`
- `python -m composio_ops.cli build`

The final generated case study will be available in the `output/index.html` directory.


Screenshots of the whole project:-
<img width="3412" height="1762" alt="Screenshot 2026-07-09 125409" src="https://github.com/user-attachments/assets/50825d18-4cad-464a-8366-82717e1925d1" />
<img width="3410" height="1795" alt="Screenshot 2026-07-09 125423" src="https://github.com/user-attachments/assets/eae6298e-b350-4cda-8e78-0cd23f39a470" />
<img width="3257" height="1760" alt="Screenshot 2026-07-09 125451" src="https://github.com/user-attachments/assets/d9a1ef5b-45c8-46b8-b66c-5a15bfcf081b" />
<img width="3225" height="1715" alt="Screenshot 2026-07-09 125505" src="https://github.com/user-attachments/assets/e70f963d-6c55-4376-bb57-26c7e641ee72" />
<img width="3462" height="1757" alt="Screenshot 2026-07-09 125229" src="https://github.com/user-attachments/assets/cfc2b9fa-cb4c-4779-8605-f6e7f8925e8c" />
<img width="3295" height="1787" alt="Screenshot 2026-07-09 125250" src="https://github.com/user-attachments/assets/34fbb342-efb1-4a16-a66a-bc049898831e" />
<img width="3327" height="1665" alt="Screenshot 2026-07-09 125303" src="https://github.com/user-attachments/assets/1ece6586-dfdf-450a-a40f-ad9bb6cda2e8" />
<img width="3240" height="1790" alt="Screenshot 2026-07-09 125316" src="https://github.com/user-attachments/assets/9e256626-6044-4485-9c98-45e3a4efb53d" />
<img width="3452" height="1762" alt="Screenshot 2026-07-09 125328" src="https://github.com/user-attachments/assets/79324cf4-9412-4ad4-a4a2-ee44dbaf5a59" />
<img width="3412" height="1780" alt="Screenshot 2026-07-09 125341" src="https://github.com/user-attachments/assets/9e0246c0-20a4-43a3-ac9b-deeff874ff46" />
<img width="3567" height="1767" alt="Screenshot 2026-07-09 125355" src="https://github.com/user-attachments/assets/7f914bdd-5f38-4fd8-9a8c-de5c80e68da5" />
