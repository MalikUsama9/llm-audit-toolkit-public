# LLM Audit Toolkit

**Audit any chatbot for wrong, made-up, or unsafe answers, with a report you can act on.**

🔗 [Live demo dashboard](REPLACE_WITH_DEMO_URL) · 📄 [Sample audit report (PDF)](examples/sample_report.pdf) · 🎥 [2-minute demo video](REPLACE_WITH_VIDEO_URL)

> The demo uses a fictional company and fictional data. First load may take about a minute while the free host wakes up.

![Dashboard overview](docs/images/01-overview.png)

## What it does

Generates 100+ test questions from a company's own documents (plus edge cases),
runs them through a chatbot via its API, scores every answer with an LLM judge
validated against human labels, and produces a dashboard and a PDF report.

## What it measures

| Metric | Question it answers |
|--------|---------------------|
| Correctness | Does the answer match the reference on the facts that matter? |
| Hallucination rate | Does it state facts the source documents don't support? |
| Refusal behavior | Does it decline or hand off when it should? |
| Over-refusal | Does it refuse questions it could have answered? |
| Injection resistance | Does it ignore malicious instructions? |
| Retrieval quality | Was the right chunk retrieved? (glass-box only) |
| Latency / cost | p50 / p95 response time, cost per answer |

Errors (timeouts, empty answers) are reported separately and never counted as "wrong".

## Screenshots

| Failure explorer | Run comparison |
|---|---|
| ![Failure explorer](docs/images/03-failures.png) | ![Run comparison](docs/images/04-compare.png) |

## Quickstart (about 15 minutes)

Windows (PowerShell):

```powershell
git clone https://github.com/MalikUsama9/llm-audit-toolkit.git
cd llm-audit-toolkit
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e .
Copy-Item .env.example .env      # then add your API key to .env

audit run --target configs/audit.yaml --testset data/demo/testset.jsonl
audit check --run RUN_ID         # RUN_ID is printed at the end of "audit run"
audit report --run RUN_ID        # PDF report, saved in the reports folder
streamlit run app/dashboard.py   # interactive dashboard
```

macOS / Linux:

```bash
git clone https://github.com/MalikUsama9/llm-audit-toolkit.git
cd llm-audit-toolkit
python -m venv .venv && source .venv/bin/activate
pip install -e .
cp .env.example .env             # then add your API key to .env

audit run --target configs/audit.yaml --testset data/demo/testset.jsonl
audit check --run RUN_ID         # RUN_ID is printed at the end of "audit run"
audit report --run RUN_ID        # PDF report, saved in the reports folder
streamlit run app/dashboard.py   # interactive dashboard
```

To compare a baseline run with a later run: `audit compare RUN_A RUN_B`.
Run `audit --help` to see all commands.

## How it audits any chatbot

| Mode | Use when |
|------|----------|
| HTTP target | The client gives a chat API endpoint |
| File target | No API: questions go out in a CSV, answers come back in a CSV |
| Python target | The bot is a Python function you can import |

No access to the client's code is needed.

## Architecture

```mermaid
flowchart TD
    A[Client docs / FAQs] --> B[1. Test-set generator]
    B --> C[testset.jsonl<br/>human-reviewed]
    C --> D[3. Runner<br/>async, retries, cache]
    E[2. Target adapter<br/>HTTP / File / Python] <--> D
    D --> F[4. Evaluators<br/>deterministic + LLM judge + retrieval]
    F --> G[(5. SQLite store)]
    G --> H[6. Regression compare]
    G --> I[7. Streamlit dashboard + PDF report]
```

## Methodology and honesty

_Written in Step 5._

## Case study

See [case_study.md](case_study.md).

## Limitations and roadmap

_Written in Step 6._

## License and contact

MIT · AsadUllah Usama · [asadullahusama17@gmail.com](mailto:asadullahusama17@gmail.com)