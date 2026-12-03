# bedrock-model-eval

Compare Bedrock models on quality, not just throughput. Same prompts,
same scoring, cost and latency per task — and a report that says which
model wins on quality for each kind of task.

> Portfolio project. Not affiliated with AWS or any model provider.
> It is a working demo of the eval harness I would want before picking
> a model for a real workload.

## The problem, in plain words

Most model comparisons I have seen are throughput benchmarks: tokens
per second, time to first token. That tells you which model is fast. It
does not tell you which model is good at the work you actually do.

The question I care about is different: for summarisation, extraction,
classification and explanation, which model gives the best answers, and
what does the better answer cost? A model that is twice as good but
thirty times the price is not automatically the right choice. This
project measures quality, cost and latency together, on the same
prompts, so the trade-off is visible instead of guessed.

## How it works

```
python -m bedrock_eval.cli run      # runs the eval set across models
python -m bedrock_eval.cli report   # renders data/report.md

src/bedrock_eval/
  client.py    BedrockClient (boto3 converse API) with a MockBedrockClient
               fallback. No AWS credentials means the mock runs, and the
               report says so. Same interface either way.
  scoring.py   quality = 0.4 * keyword coverage + 0.6 * judge score.
               Deterministic checks: non-empty, within the word limit.
               The judge is an LLM-as-judge on live runs; offline it is
               a keyword heuristic, labelled as such.
  runner.py    runs every case against every model, writes one JSONL
               record per (case, model). The results file is the source
               of truth for the report.
  report.py    per-task-type summaries and the winner per task type,
               with mean cost and latency next to the quality score.
```

The eval set is 24 synthetic cases in `data/eval_sets/general.json`:
6 summarisation, 6 extraction, 6 classification, 6 explanation.
The prompts are synthetic clinical-document and fraud-flavoured text I
wrote myself. There is no real patient or customer data anywhere in
this project.

## How to run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
PYTHONPATH=src pytest -q
PYTHONPATH=src python -m bedrock_eval.cli run
PYTHONPATH=src python -m bedrock_eval.cli report
```

With AWS credentials configured (`AWS_REGION` and a region where
Bedrock is available), the run uses the real Bedrock client. Without
them, it uses the mock and the report says "Demo numbers" at the top.

## What the numbers mean

These are the numbers from the demo run in `data/report.md` — 72
evals, 24 cases across 3 models, run with the offline mock client.
They are demo numbers, and the report labels them as such. What they
show is the method working, not real model behaviour.

| task type | best quality | cheapest that is close |
| --- | --- | --- |
| summarisation | frontier-large, 1.000, $0.001503/task | cheap-small, 0.500, $0.000041/task |
| extraction | frontier-large, 1.000, $0.001183/task | balanced-mid, 0.736, $0.000211/task |
| classification | all three, 1.000 | cheap-small, $0.000025/task |
| explanation | frontier-large, 1.000, $0.000825/task | cheap-small, 0.500, $0.000021/task |

Two things worth reading out of that table. First, the frontier tier
costs roughly 30 to 40 times the cheap tier per task (summarisation:
$0.001503 against $0.000041). Second, on classification every model
scores 1.000 — because the classification cases each have a single
expected keyword, and the mock tiers all cover it. That is a limit of
the mock, not a finding about real models, and it is exactly the kind
of thing a real judge run would separate. Mock latency is a flat
500 ms for every model, so the latency column in a demo run is a
placeholder, not a measurement.

Quality is 0.4 * keyword coverage + 0.6 * judge score. Keyword
coverage is the fraction of the case's expected keywords present in
the answer. The judge score is an LLM-as-judge on live runs, and a
keyword heuristic offline — the report says which one was used.

## Failure modes

- **No AWS credentials.** The mock client runs instead. Nothing
  crashes, nothing silently pretends to be a live measurement — the
  report header says "Demo numbers".
- **The judge returns something unparseable.** The runner falls back
  to the heuristic judge score for that case instead of failing the
  whole run.
- **An unknown model id.** The run fails fast with a clear error
  instead of silently skipping the model.
- **An empty or over-long answer.** The deterministic checks fail for
  that case, and the failure is recorded in the results file.

## Honest limitations

- **The mock is not a measurement.** The mock tiers answer with all,
  most, or some of the expected keywords, by construction. The demo
  numbers show the harness working; they say nothing about how real
  models compare. Run it live before trusting any ranking.
- **The offline judge is a heuristic, not a judge.** It reuses keyword
  coverage, so offline quality scores are really just keyword coverage
  in a different coat. The code and the report both say this.
- **Keyword coverage is a weak quality signal.** It rewards answers
  that mention the right words, not answers that are right. It is a
  cheap, reproducible check, not a substitute for human review or a
  real judge. That is why the judge carries the larger weight.
- **Token counts are approximate offline** (about 4 characters per
  token). Live runs use the token counts Bedrock reports.
- **The eval set is small and synthetic.** 24 cases is enough to
  demonstrate the harness. It is not enough to pick a model for
  production.

## What I would do differently with more time

I would grow the eval set to a few hundred cases with a human-reviewed
golden set, add a second judge model so the judge is not a single
point of failure, and track quality over time so a model update or a
prompt change shows up as a regression, the way the eval-regression
harness in this same portfolio does. The runner and the report would
not change — they are the part that already works.
