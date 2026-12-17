# Log fingerprinting to find new and spiking patterns

**An independent proof of concept for Superlog, built by Soham Umap ([Narrator Systems](https://narrator.systems)).**

> I am not affiliated with Superlog. I read your public site and launch post, worked out a problem I think you are likely to face as you grow, and built a small working answer to it. Everything here runs on made-up sample data. Nothing comes from your systems.

## What I understand you do

Superlog uses AI to watch application logs and tell engineering teams what's actually going wrong, without them writing queries or alerts.

## The problem I think you face

Logs are millions of lines that mostly say the same few things with different ids and timings. The line that matters, a new error that started ten minutes ago or a warning that's suddenly five times more frequent, is buried under normal traffic. Sending raw logs to an LLM is too expensive and too noisy; it needs to see the handful of patterns that changed.

## What this proof of concept does

- Reduces each line to a template by masking timestamps, UUIDs, IPs, durations, ids, hex and numbers.
- Counts templates in a baseline window and a current window.
- Flags templates that never appeared before and templates whose share of traffic grew 3x or more, with errors ranked first.
- Writes the top findings as a short Slack-style message, ready to hand to an LLM or a person for explanation.

## How it works

```mermaid
flowchart TD
    L[Raw log lines] --> T[Mask variables into templates]
    T --> B[Baseline window counts]
    T --> C[Current window counts]
    B --> D{Template in baseline?}
    C --> D
    D -->|no| N[NEW pattern]
    D -->|yes| R{Rate up 3x or more?}
    R -->|yes| S[SPIKE]
    R -->|no| X[Normal, ignore]
    N --> K[Rank: errors first, new before spikes]
    S --> K
    K --> M[Slack message with top 3]
```

## Architecture

```mermaid
flowchart LR
    APPS[Services] --> SHIP[Log shipper]
    SHIP --> FP[fingerprint.counts]
    FP --> STORE[(Template counts per window)]
    STORE --> FIND[fingerprint.findings]
    FIND --> LLM[LLM explanation]
    FIND --> SLACK[Slack alert]
```

## Run it

Needs Python 3.10 or newer. No other packages are needed except `pytest` for the tests.

```bash
python3 demo.py          # runs the end-to-end demo on the sample data
python3 -m pytest -q     # runs the tests (4 passed)
```

## Demo output

```text
1900 lines -> 4 templates

*checkout-service*: 2 unusual log pattern(s) in the last window
- NEW, 40 lines: `ERROR db pool exhausted: <n> of <n> connections busy, waited <dur>`
- 5.0x normal, 90 lines: `WARN payment provider retry <n> for <id>`
```

## What's in the repo

| File | What it does |
|---|---|
| `fingerprint.py` | Templating, window comparison and Slack message |
| `data/gen.py` | Generates mock baseline and current logs |
| `data/*.log` | The mock logs |
| `demo.py` | Finds what changed and prints the message |
| `tests/` | Tests for masking, new patterns and spikes |

## What I inferred, and the limits

I inferred this from Superlog's public description of AI log monitoring. I don't know how you template logs today; regex masking stands in for a learned parser like Drain, and the thresholds are hand-set.

This is a starting point, sized to show the approach in an afternoon's read, not a finished product. In a real engagement I would build it against your actual stack, data and edge cases.

## Work with me

I'm Soham Umap, founder of [Narrator Systems](https://narrator.systems). I build practical AI agents and automation, and I'd be glad to take this further with your team, whether that means hardening this idea, building something adjacent, or a written review of where your product could improve.

- Website: [narrator.systems](https://narrator.systems)
- GitHub: [@Sohamumap](https://github.com/Sohamumap)
