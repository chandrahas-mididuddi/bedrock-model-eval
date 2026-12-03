# Bedrock model eval report

> Demo numbers: this run used the offline mock client (no AWS credentials were available), so the quality differences reflect the mock tiers, not measured model behaviour. The method — same prompts, same scoring, cost and latency per task — is the real thing; the numbers are not.

## classification

| model | mean quality | mean cost / task | mean latency |
| --- | --- | --- | --- |
| balanced-mid **winner** | 1.000 | $0.000151 | 500 ms |
| cheap-small | 1.000 | $0.000025 | 500 ms |
| frontier-large | 1.000 | $0.000795 | 500 ms |

## explanation

| model | mean quality | mean cost / task | mean latency |
| --- | --- | --- | --- |
| frontier-large **winner** | 1.000 | $0.000825 | 500 ms |
| balanced-mid | 0.750 | $0.000143 | 500 ms |
| cheap-small | 0.500 | $0.000021 | 500 ms |

## extraction

| model | mean quality | mean cost / task | mean latency |
| --- | --- | --- | --- |
| frontier-large **winner** | 1.000 | $0.001183 | 500 ms |
| balanced-mid | 0.736 | $0.000211 | 500 ms |
| cheap-small | 0.472 | $0.000031 | 500 ms |

## summarization

| model | mean quality | mean cost / task | mean latency |
| --- | --- | --- | --- |
| frontier-large **winner** | 1.000 | $0.001503 | 500 ms |
| balanced-mid | 0.750 | $0.000274 | 500 ms |
| cheap-small | 0.500 | $0.000041 | 500 ms |

## Reading this

Quality is 0.4 * keyword coverage + 0.6 * judge score. Cost is the priced cost of the actual tokens used, per task. A model that wins on quality but costs ten times as much is not automatically the right choice — the table shows both so the trade-off is visible.
