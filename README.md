# LLM Confidence Check

[![LLM answers: confidence checked](https://img.shields.io/badge/LLM_answers-confidence_checked-2ea44f)](https://github.com/Loganwins/llm-confidence-action)

**Fail CI when your LLM wasn't sure of its answer.**

This action runs your pytest suite with [pytest-llm-confidence](https://pypi.org/project/pytest-llm-confidence/)
against a local Ollama model on the runner. Every check reads the model's own token probabilities, so there is no
judge model, no API key and no per-call cost, and the same answer always gets the same verdict.

```yaml
# .github/workflows/llm-confidence.yml
name: LLM confidence
on: [push, pull_request]
jobs:
  confidence:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
      - uses: Loganwins/llm-confidence-action@v1.1.0
        with:
          tests: tests/llm
          model: llama3.2:1b
```

```python
# tests/llm/test_answers.py
def test_capital(llm_confidence):
    ans = llm_confidence.ask("What is the capital of France? Answer with one word.")
    assert ans.text.strip() == "Paris"
    llm_confidence.assert_confident(ans)      # fails if any word was below 80%
```

Each run adds a table to the job summary. This is a real run with `llama3.2:1b`
([see it](https://github.com/Loganwins/proprioceptive-confidence/actions/runs/47250701297)):

| | Test | Answer | Lowest word | Mean |
|---|---|---|---|---|
| ⚠️ | `test_answers.py::test_birth_year` | 1904 | "190" 50% | 75% |
| ✅ | `test_answers.py::test_capital` | Paris. | 99% | 99% |

Einstein was born in 1879. The model was guessing, and its own probabilities said so.

## Inputs

| Input | Default | What it does |
|---|---|---|
| `tests` | `tests` | Arguments for pytest: paths, `-k` filters and so on |
| `model` | `llama3.2` | Model to test against; pulled before the tests run |
| `threshold` | `0.8` | Lowest acceptable word probability |
| `double-check` | `false` | Re-ask shaky short answers and report whether the second answer agrees |
| `install-ollama` | `true` | Install and start Ollama on the runner |
| `api` | `ollama` | `openai` for any OpenAI-compatible server that returns logprobs |
| `base-url` | Ollama on the runner | Your own model server instead |
| `python-version` | `3.12` | Empty to use the runner's Python |
| `install` | | Extra pip arguments for your project, e.g. `-r requirements.txt` or `-e .` |
| `baseline` | | Committed baseline file; fail when confidence drops below it |
| `baseline-tolerance` | `0.10` | Allowed drop in the lowest word probability |
| `update-baseline` | `false` | Write the baseline instead of comparing |
| `plugin-version` | `>=0.2.0` | pip version specifier for pytest-llm-confidence |

Outputs: `checks`, `shaky` and `report` (path to a JSON report of every check).

Tests fail rather than skip if the model server can't be reached, so a broken setup never passes quietly.

## Catch confidence drops

A model upgrade, a different quantization or a prompt change can leave answers right but much less sure. Save a
baseline once (run with `update-baseline: true`, then commit the file), and every later run fails a test whose
confidence fell more than 10 points below it:

```yaml
      - uses: Loganwins/llm-confidence-action@v1.1.0
        with:
          tests: tests/llm
          model: llama3.2:1b
          baseline: tests/llm/llm-baseline.json
          baseline-tolerance: "0.10"
```

The job summary lists each check against its baseline.

## Testing a hosted model

```yaml
      - uses: Loganwins/llm-confidence-action@v1.1.0
        with:
          install-ollama: false
          api: openai
          base-url: https://api.openai.com/v1   # or vLLM, llama.cpp, LM Studio
          model: your-model-name               # one that returns logprobs
        env:
          PCONF_API_KEY: ${{ secrets.OPENAI_API_KEY }}
```

## Limits

It catches shaky answers, not confident mistakes: a model can be wrong and certain. Keep your correctness
assertions too.

## Badge

Show that your project checks its LLM answers:

```markdown
[![LLM answers: confidence checked](https://img.shields.io/badge/LLM_answers-confidence_checked-2ea44f)](https://github.com/Loganwins/llm-confidence-action)
```

## The Proprioceptive lineup

Sense it, steer it, prove it: one research core, four steps.

| Step | Product | What it does | Price |
|---|---|---|---|
| 1. Test | **This action** and the [confidence tools](https://github.com/Loganwins/proprioceptive-confidence) (pytest plugin, MCP server, library) | Catch shaky answers in tests, CI and agents | Free, MIT |
| 2. See | [Proprioceptive Lens](https://proprioceptiveai.com/products/try-free/) | See how sure your local model is on every word, double-check shaky answers and steer it | Free to use |
| 3. Verify | [Swarm](https://proprioceptiveai.com/products/swarm/) | Ask the swarm, get a receipt: consensus answers anyone can verify | Free during beta |
| 4. Control | [Proprioceptor](https://proprioceptiveai.com/proprioceptor/) | On-prem sensing, control and verification for the AI you run | [Book a call](https://proprioceptiveai.com/products.html#consulting) |

Behind all of it: [published research](https://proprioceptiveai.com/publications.html) and
[research models](https://huggingface.co/LoganResearch).

The packages underneath: [pytest-llm-confidence](https://pypi.org/project/pytest-llm-confidence/),
[proprioceptive-confidence](https://pypi.org/project/proprioceptive-confidence/) (with LangChain, LiteLLM and Inspect
adapters) and [proprioceptive-mcp](https://pypi.org/project/proprioceptive-mcp/).

MIT licensed. Made by [Proprioceptive AI](https://proprioceptiveai.com).
