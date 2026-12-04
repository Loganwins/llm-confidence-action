"""Turn the pytest-llm-confidence JSON report into a GitHub job summary and step outputs."""

import json
import os

BADGE = (
    "[![LLM answers: confidence checked]"
    "(https://img.shields.io/badge/LLM_answers-confidence_checked-2ea44f)]"
    "(https://github.com/Loganwins/llm-confidence-action)"
)


def pct(p):
    return f"{p * 100:.0f}%"


def cell(text, limit=60):
    text = " ".join(str(text).split()).replace("|", "\\|")
    return text if len(text) <= limit else text[: limit - 1] + "…"


def main():
    report_path = os.environ.get("LLMC_REPORT", "")
    model = os.environ.get("LLMC_MODEL", "")
    checks = []
    if report_path and os.path.exists(report_path):
        with open(report_path, encoding="utf-8") as fh:
            checks = json.load(fh).get("checks", [])
    shaky = [c for c in checks if not c.get("passed")]

    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a", encoding="utf-8") as fh:
            fh.write(f"checks={len(checks)}\nshaky={len(shaky)}\n")

    lines = ["## LLM confidence", ""]
    if not checks:
        lines.append("No confidence checks ran. Use the `llm_confidence` fixture or `assert_confident` in your tests.")
    else:
        verdict = "all confident" if not shaky else f"{len(shaky)} shaky"
        lines.append(f"**{len(checks)} check(s), {verdict}**" + (f" · model `{model}`" if model else ""))
        lines += ["", "| | Test | Answer | Lowest word | Mean |", "|---|---|---|---|---|"]
        for c in sorted(checks, key=lambda c: (c.get("passed", True), c.get("min_prob", 1))):
            mark = "✅" if c.get("passed") else "⚠️"
            weak = sorted(c.get("shaky", []), key=lambda t: t.get("prob", 1))
            lowest = f"\"{cell(weak[0]['text'], 20)}\" {pct(weak[0]['prob'])}" if weak else pct(c.get("min_prob", 1))
            lines.append(
                f"| {mark} | `{cell(c.get('test', ''), 50)}` | {cell(c.get('text', ''))} | {lowest} | {pct(c.get('mean_prob', 0))} |"
            )
    lines += [
        "",
        "Add the badge to your README:",
        "",
        "```markdown",
        BADGE,
        "```",
        "",
        "See every word's confidence live: `pip install proprioceptive-lens` ([proprioceptiveai.com](https://proprioceptiveai.com))",
    ]
    text = "\n".join(lines) + "\n"
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write(text)
    print(text)


if __name__ == "__main__":
    main()
