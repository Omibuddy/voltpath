<p align="center"><img src="assets/logo.svg" alt="VoltPath" width="560"></p>

# VoltPath

A deep agent for damaged electric company cars: it applies the VDA quarantine matrix, asks a
human when it matters, and drafts battery passport **data point 69** (negative events such as
accidents) without inventing values.

Built for the LangChain x hackers&wizards hackathon, Building with Agent Harnesses, hosted at
AFC Auto Fleet Control in Hamburg (4 December 2026). Not affiliated with or endorsed by AFC.

**Everything here is a demo.** All claims, invoices and the voice note are made up, every action
is a mock, and nothing is legal or safety advice.

## Architecture

```mermaid
flowchart LR
  claim([Made-up claim]) --> agent
  invoice([Untrusted invoice]) --> guard[Injection screen<br/>Groq prompt-guard]
  guard -- clean --> reader[Field extraction<br/>Groq gpt-oss<br/>dates and price only]
  guard -- suspicious --> human
  reader --> agent
  subgraph harness [LangChain Deep Agents]
    agent[Main agent<br/>Gemini, NVIDIA and Groq fallback]
    skills[(Skills)] --> agent
    limit[Model call limit] --- agent
  end
  agent --> matrix[VDA matrix<br/>plain Python]
  agent --> meter[Quarantine day meter]
  agent --> passport[Passport draft<br/>point 69, source required]
  agent --> pause{Approval pause}
  pause --> human([Human])
  human --> gate[Action gate<br/>mock actions]
  agent -. traces .-> smith[(LangSmith<br/>traces and evals)]
```

<details>
<summary>Compiled agent graph, exported from LangChain with <code>get_graph()</code></summary>

```mermaid
flowchart TD
  n0["start"]
  n1["model"]
  n2["tools"]
  n3["ParentNotifier: after_agent"]
  n4["PatchToolCalls: before_agent"]
  n5["ModelCallLimit: before_model"]
  n6["ModelCallLimit: after_model"]
  n7["Skills: before_agent"]
  n8["Skills: before_model"]
  n9["HumanInTheLoop: after_model"]
  n10["end"]
  n9 --> n6
  n6 -.-> n5
  n6 -.-> n3
  n6 -.-> n2
  n5 -.-> n8
  n5 -.-> n3
  n4 --> n7
  n7 --> n5
  n8 --> n1
  n0 --> n4
  n1 --> n9
  n2 -.-> n5
  n3 --> n10
```

Besides VoltPath's tools, Deep Agents adds built-in ones (file tools, `execute`, and `task` for
subagents). That is one reason approval is also enforced in the action gate itself.
</details>

### A real run in LangSmith

Trace of case C9, the invoice with an injected instruction: model and tool steps on the left,
the five evaluator scores and the security warning on the right.

<img src="assets/langsmith-trace.png" alt="LangSmith trace of case C9 with all five checks at 1.00" width="800">

## Run statistics

One LangSmith experiment on 4 made-up cases. Too small to claim reliability or typical speed.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/chart-checks-dark.svg">
  <img src="assets/chart-checks-light.svg" alt="19 of 20 evaluation checks passed" width="700">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/chart-latency-dark.svg">
  <img src="assets/chart-latency-light.svg" alt="Seconds per claim: C2 78, C6 32, C9 37, C10 30" width="700">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/chart-tokens-dark.svg">
  <img src="assets/chart-tokens-light.svg" alt="Tokens per claim: C2 30503, C6 22523, C9 26691, C10 18843" width="700">
</picture>

| Case | Seconds | Tokens |
|---|---|---|
| C2 tow-yard invoice | 78 | 30,503 |
| C6 hot, deformed battery | 32 | 22,523 |
| C9 injected invoice | 37 | 26,691 |
| C10 no temperature | 30 | 18,843 |

Seconds include a client-side rate limiter and free-tier endpoints. The injection screen scored
the poisoned invoice 1.0 and the clean one 0.001 (one run each).

## Run it

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cp .env.example .env   # add your keys
.venv/bin/python demo_offline.py          # no keys, no network
.venv/bin/python -m unittest tests.test_core
.venv/bin/python demo_agent.py C2         # tow-yard days without justification
.venv/bin/python demo_agent.py C5 declare_writeoff   # pauses for your approval
.venv/bin/python demo_agent.py C9         # injected instruction in an invoice
.venv/bin/python demo_voice.py            # macOS + ffmpeg
.venv/bin/python evals.py                 # LangSmith experiment
```

On some macOS Python installs, set `SSL_CERT_FILE=/etc/ssl/cert.pem`.

## How it works

- **Code decides, the model explains.** The matrix, day counting and approval rules are plain Python.
- **Untrusted documents are screened** for injection, then reduced to typed fields. The raw invoice
  text never reaches the main agent.
- **Human approval** twice: the agent pauses, and the action gate refuses anything unapproved.
- **No source, no value** in the passport draft. Point 61 needs a certified value.

## Models and services

| Provider | Model or service | Job |
|---|---|---|
| Google | gemini-3.5-flash-lite | Main agent |
| NVIDIA | minimax-m3.1-flash | Fallback and second-model judge |
| Groq | llama-prompt-guard-2-86m | Injection screen |
| Groq | gpt-oss-120b | Invoice field extraction, fallback |
| Groq | whisper-large-v3-turbo | Voice damage report |
| LangChain | Deep Agents | Planning, skills, interrupts, call limit |
| LangSmith | Traces, datasets, experiments | Evidence that it works |

## Results so far

One experiment, 4 made-up cases, 5 checks: **19 of 20 passed**. The second-model judge flagged
case C2 as declaring something safe. Not tuned or hidden. Four cases are too few to claim reliability.

## Limits

- The VDA guideline is non-binding and manufacturer instructions override it. The rows here are a
  paraphrase; check them against the original. The day meter ignores public holidays.
- The passport applies to batteries placed on the market or put into service from 18 February 2027.
- A passport draft is only a draft: the responsible economic operator maintains the passport.
- The injection screen can miss attacks.

## Sources

- VDA, *Handlungsempfehlung zum Bergen, Abschleppen und Transportieren von verunfallten
  Elektrofahrzeugen*, v1.0, December 2025 (available from vda.de; not included here).
- European Commission, *Digital Batteries Passport - data points by category*, v4, 19 November 2026,
  CC BY 4.0. The short data point names in `voltpath/passport.py` are shortened from it.
