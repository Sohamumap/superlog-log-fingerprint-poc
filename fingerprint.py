"""Log fingerprinting: turn millions of lines into a few templates, then find what's new.

Each line is reduced to a template by masking variable parts (ids, numbers, IPs, UUIDs,
durations, quoted strings). Counting templates in a baseline window and a current window
shows (a) brand-new patterns that never appeared before and (b) known patterns whose rate
spiked. The top findings are written as a short Slack-style message."""
import re
from collections import Counter

MASKS = [
    (re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", re.I), "<uuid>"),
    (re.compile(r"\b\d{1,3}(\.\d{1,3}){3}(:\d+)?\b"), "<ip>"),
    (re.compile(r"\b\d+(\.\d+)?(ms|s|kb|mb|gb)\b", re.I), "<dur>"),
    (re.compile(r"'[^']*'|\"[^\"]*\""), "<str>"),
    (re.compile(r"\b(0x)?[0-9a-f]{12,}\b", re.I), "<hex>"),
    (re.compile(r"\b[a-z]+_[0-9a-z]{4,}\b"), "<id>"),
    (re.compile(r"\b\d+\b"), "<n>"),
]
TS = re.compile(r"^\S+T\S+\s+")


def template(line):
    line = TS.sub("", line.strip())
    for rx, tok in MASKS:
        line = rx.sub(tok, line)
    return line


def counts(lines):
    return Counter(template(l) for l in lines if l.strip())


def findings(baseline, current, spike=3.0, min_count=5):
    b, c = counts(baseline), counts(current)
    bt, ct = max(sum(b.values()), 1), max(sum(c.values()), 1)
    out = []
    for t, n in c.items():
        if n < min_count and "ERROR" not in t:
            continue
        if t not in b:
            out.append({"kind": "new", "template": t, "count": n, "ratio": None})
        else:
            ratio = (n / ct) / (b[t] / bt)
            if ratio >= spike:
                out.append({"kind": "spike", "template": t, "count": n, "ratio": round(ratio, 1)})
    sev = lambda f: (("ERROR" in f["template"]) * 2 + (f["kind"] == "new"), f["count"])
    return sorted(out, key=sev, reverse=True)


def slack_message(fs, service, top=3):
    if not fs:
        return f"{service}: nothing unusual in the last window."
    lines = [f"*{service}*: {len(fs)} unusual log pattern(s) in the last window"]
    for f in fs[:top]:
        what = "NEW" if f["kind"] == "new" else f"{f['ratio']}x normal"
        lines.append(f"- {what}, {f['count']} lines: `{f['template'][:90]}`")
    return "\n".join(lines)
