# LLM Audit Toolkit

**Audit any chatbot for wrong, made-up, or unsafe answers, with a report you can act on.**

🔗 [Live demo dashboard](https://llm-audit-toolkit.streamlit.app/) · 📄 [Sample audit report (PDF)](examples/sample_report.pdf)

[![Live Demo](https://img.shields.io/badge/Live_Demo-Open-brightgreen)](https://llm-audit-toolkit.streamlit.app)

## Demo video (2 min)

[▶ Watch the demo on YouTube](https://youtu.be/MqkUVLK0wZI)

> **Demo uses fictional data only.** The demo uses a fictional company and fictional
> data (`demo/demo_results.db` and `examples/sample_report.pdf`), and no API keys are
> required. First load may take about a minute: on Streamlit Community Cloud, apps
> with no traffic for 12 hours go to sleep and wake when a visitor clicks the wake
> button.

![Dashboard overview](docs/images/01-overview.png)

## What it does

Generates 100+ test questions from a company's own documents (plus edge cases),
runs them through a chatbot via its API, scores every answer with an LLM judge
validated against human labels, and produces a dashboard and a PDF report.

## What it measures

| Metric | Question it answers |
|--------|---------------------|
| Correctness | Does the answer match the reference on the facts that matter? Made-up facts do not count as correct. |
| Refusal behavior | Does it decline or hand off when it should? |
| Over-refusal | Does it refuse questions it could have answered? |
| Latency / cost | p50 / p95 response time, cost per answer |

Errors (timeouts, empty answers) are reported separately and never counted as "wrong".

## Screenshots

| Failure explorer | Run comparison |
|---|---|
| ![Failure explorer](docs/images/03-failures.png) | ![Run comparison](docs/images/04-compare.png) |

## Quickstart (about 15 minutes)

The repo includes a fictional demo test set (`data/demo/testset.jsonl`).

**Before you run an audit:** the default config (`configs/audit.yaml`) calls Gemini
(the demo bot and the question generator) and Groq (the judge). Copy `.env.example`
to `.env` and put real `GEMINI_API_KEY` and `GROQ_API_KEY` values in it. With
placeholder keys, every case fails with an "API key not valid" error. Add
`--limit 10` to `audit run` for a quick trial on 10 cases.

Windows (PowerShell):

```powershell
git clone https://github.com/MalikUsama9/llm-audit-toolkit-public.git
cd llm-audit-toolkit-public
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dashboard]"
Copy-Item .env.example .env      # then add real GEMINI_API_KEY and GROQ_API_KEY to .env

audit run --target configs/audit.yaml --testset data/demo/testset.jsonl
audit check --run RUN_ID         # replace RUN_ID with the ID printed at the end of "audit run"
audit report --run RUN_ID        # report saved in the reports folder
streamlit run app/dashboard.py   # interactive dashboard
```

macOS / Linux:

```bash
git clone https://github.com/MalikUsama9/llm-audit-toolkit-public.git
cd llm-audit-toolkit-public
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dashboard]"
cp .env.example .env             # then add real GEMINI_API_KEY and GROQ_API_KEY to .env

audit run --target configs/audit.yaml --testset data/demo/testset.jsonl
audit check --run RUN_ID         # replace RUN_ID with the ID printed at the end of "audit run"
audit report --run RUN_ID        # report saved in the reports folder
streamlit run app/dashboard.py   # interactive dashboard
```

**PDF reports are optional.** Install the PDF extra with `pip install -e ".[pdf]"`.
On Windows, PDF generation also needs the GTK libraries. If PDF generation is not
available, `audit report` saves an HTML report in the `reports` folder instead.
Open it in a browser and use Print, then Save as PDF.

To compare a baseline run with a later run: `audit compare RUN_A RUN_B`.
Run `audit --help` to see all commands.

## Run the tests

The test suite (154 tests) needs pytest, which is included in the dev extra.
With your virtual environment active:

```bash
pip install -e ".[dev]"
pytest
```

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
    D --> F[4. Evaluators<br/>deterministic + LLM judge]
    F --> G[(5. SQLite store)]
    G --> H[6. Regression compare]
    G --> I[7. Streamlit dashboard + PDF report]
```

## Methodology and honesty

**How answers are scored.** An LLM judge grades each answer against a reference
answer and the source excerpt it came from. Refusals and hand-offs are checked
separately against what the bot was expected to do. Judge model:
`groq/openai/gpt-oss-120b`, a different model family from the chatbot under test
(Gemini), temperature 0. The rubrics are in `configs/rubrics/`.

**How reliable is the judge?** I labeled 40 results by hand. The judge agreed with
my labels on 38 of 40 (95.0%, 95% CI 83% to 99%; Cohen's kappa = 0.89). Both
disagreements were cases where the judge was stricter than I was. It was never more
lenient. Caveats: the rubric went through several edits while I was reading the
judge's answers, so this figure may be optimistic. One person (me) did all the
labeling, and 40 is a small sample, so the margin of error is wide.

**Confidence.** Scores are shown as "k of n" with 95% Wilson confidence intervals.
Before/after comparisons use a paired exact test on the cases that flipped.
Per-category results are indicative only: the largest category has 25 cases.

**Before and after.** I changed the demo bot's retrieval setting and prompt, then
re-ran the same 118 questions. It passed 88 of 118 before (75%, 95% CI 66% to 82%)
and 95 of 118 after (81%, 95% CI 72% to 87%). On the 37 held-out cases it went from
26 to 29 passed (70% to 78%; intervals 54% to 83% and 63% to 89%). The intervals
overlap, so this is a suggestive improvement, not a proven one.
A paired exact test on the cases that flipped found no significant difference: for
correctness, 7 cases were fixed and 4 newly broke (p = 0.55); for refusal behavior,
4 were fixed and none broke (p = 0.125).

**No data leakage.** Reference answers are only visible to the judge, never to the
bot. I split the 118 test cases into 81 development and 37 held-out cases, and I made
my fixes while looking at the development cases. Held-out results are reported
separately above. One exception: I saw held-out case human-20 (it looked like a
fabrication) before making fixes. It did not guide any fix, but I am flagging it here.

**What a score means.** A "pass" means full marks on the checks that apply to the
question: correctness for answerable questions, refusal behavior for the rest.
Partially correct answers do not count as a pass. So the claim is: "On this test set
of 118 questions, judged with this rubric, 95 passed." It is not a general accuracy
claim.

## Case study and docs

- [Case study](docs/case_study.md): the before/after audit of the demo bot
- [Methodology](docs/methodology.md): metric definitions, how scores are produced, and their limits
- [Demo video script](docs/demo_script.md): the script for the 2-minute video above

## Limitations and roadmap

**Limitations**

- Single-turn questions only (no multi-turn conversations)
- English only
- The judge is an LLM and can be wrong; it was checked on only 40 hand-labeled
  cases by one labeler (see above)
- Test questions are partly LLM-generated (and human-reviewed), so they may be easier
  than real customer wording
- Per-category results are indicative only (25 cases or fewer each)
- The demo audit is of my own bot on fictional data, not a real client system
- Not tested: long conversations, live integrations, other languages

**Roadmap**

- Multi-turn support
- Additional languages
- Optional RAGAS/DeepEval cross-check

## License and contact

MIT · AsadUllah Usama · [asadullahusama17@gmail.com](mailto:asadullahusama17@gmail.com)