# VoltPath

A deep agent for damaged electric company cars: it applies the VDA quarantine matrix, asks a
human when it matters, and drafts battery passport **data point 69** (negative events such as
accidents) without inventing values.

Built for the LangChain x hackers&wizards hackathon, Building with Agent Harnesses, hosted at
AFC Auto Fleet Control in Hamburg (4 December 2026). Not affiliated with or endorsed by AFC.

**Everything here is a demo.** All claims, invoices and the voice note are made up, every action
is a mock, and nothing is legal or safety advice.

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
