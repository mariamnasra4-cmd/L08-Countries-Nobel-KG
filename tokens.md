# Token Cost Comparison: Direct Excel vs. Knowledge Graph

## Per-Question Cost and Completeness

Measured values from `measure.md` (rows 9 and 10; `≈` values are estimates):

| Method | Tokens per question | Answer completeness |
| --- | ---: | --- |
| Direct Excel reading (`9 · קריאה ישירה`) | ≈22,500 (estimate) | Complete — produced the full top-5 ranking and per-million numbers |
| Knowledge-graph-only query (`10 · דרך הגרף`) | ≈72,000 (estimate) | Incomplete — could not compute the ranking because population figures for all countries and all-time Nobel laureate counts for most countries (70 of 83) were missing from the graphs |

## One-Time Graph Build Costs

- **`kg-a` (`kg-a\graphify-out\cost.json` & `kg-a\graphify-out\GRAPH_REPORT.md`):** Logged as `0` input tokens and `0` output tokens (1 run, 2 files, ~7,413-word corpus). Because the graph contains semantic entities extracted from the converted workbook rather than AST-only output, the logged `0` values reflect uncaptured/placeholder usage; the actual one-time build token cost for `kg-a` **cannot be determined** from the saved files.
- **`kg-b` (`kg-b\graphify-out\cost.json` & `kg-b\graphify-out\GRAPH_REPORT.md`):** Logged as `0` input tokens and `0` output tokens (1 run, 3 files, ~7,734-word corpus). Because this graph also includes semantic extraction from the converted workbook and screenshot, the logged `0` values likewise reflect uncaptured/placeholder usage; the actual one-time build token cost for `kg-b` **cannot be determined** from the saved files.

## Break-Even Analysis

At the measured rates of approximately 22,500 tokens (estimate) per direct Excel run and approximately 72,000 tokens (estimate) per graph-only run, **there is no break-even point for this question**. Each graph-only run consumes roughly 49,500 more tokens (~3.2× more) than a direct run, so even if the one-time build cost of both graphs were literally 0 tokens, the graph approach starts behind on the first question and falls further behind with every subsequent question. Any non-zero actual build cost only increases that deficit, and the graph-only method still fails to answer the question because the required numeric table values were not retained in the graphs.

## When to Build a Knowledge Graph

I would build a knowledge graph when working with a large, multi-file corpus that exceeds a single context window and will be queried repeatedly enough to amortize the upfront build cost. It is best suited for relational and structural questions—such as tracing architecture, cross-document links, provenance, or recurring entities across code and prose—rather than exact numeric calculations over tabular spreadsheets. Most importantly, I would build one only when the extraction schema preserves the specific properties needed to answer the target questions without falling back to the raw source files.
