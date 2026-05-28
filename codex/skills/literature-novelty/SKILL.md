---
name: literature-novelty
description: >
  Targeted literature search and novelty assessment for economics and finance papers. Use when the user needs related papers,
  closest prior work, overlap assessment, or a fast novelty check without loading a full literature review into context.
---

# Literature And Novelty

## Goal

Find the nearest papers, judge overlap, and decide whether the idea still has room.

## Workflow

1. Extract:
   - question
   - mechanism
   - method or identification
   - market or setting
2. Build 3-5 compact search queries.
3. Search only the sources that matter:
   - English: Google Scholar, SSRN, NBER, RePEc
   - Chinese: add CNKI
4. Stop once the closest papers are clear.
5. Summarize the result in a short note.

## What To Record

- closest 5 papers at most
- how they overlap with the current idea
- what remains distinct
- risk level: low, medium, high
- recommendation: proceed, sharpen, or pivot

## Context Rules

- Prefer titles, abstracts, and short summaries.
- Do not paste long literature reviews.
- Do not chase second-order references unless the gap is still unclear.
- If user-provided PDFs exist, use them before searching more broadly.

## Domain Search Templates

This skill folder contains pre-built search query templates for specific research fields. Read the relevant template before building queries:

- `search-templates/asset-pricing-queries.md` — factor models, anomalies, cross-sectional returns
- `search-templates/pension-finance-queries.md` — pension systems, retirement savings, aging
- `search-templates/green-finance-queries.md` — green bonds, ESG, carbon markets, climate risk

Each template lists core dimensions to vary, ready-made query patterns (English and Chinese), search priority by source, and overlap red flags.
