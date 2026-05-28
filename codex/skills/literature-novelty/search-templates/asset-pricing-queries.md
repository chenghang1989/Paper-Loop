# Asset Pricing Search Templates

Pre-built search query patterns for literature novelty checks in asset pricing research.

## Core Dimensions to Vary

When building search queries, combine the paper's specific elements across these dimensions:

| Dimension | Examples |
|-----------|---------|
| Anomaly / factor | momentum, value, profitability, investment, low-risk, liquidity, sentiment |
| Asset class | equities, bonds, options, commodities, currencies, crypto |
| Market | US, China A-shares, international / cross-country, emerging markets |
| Method | Fama-MacBeth, portfolio sorts, cross-sectional regression, SDF, GMM |
| Frequency | daily, monthly, quarterly, intraday, high-frequency |
| Mechanism | limits to arbitrage, investor attention, information asymmetry, beliefs |

## Template Queries

### For a new factor or anomaly
- `"{factor name}" cross-sectional returns`
- `"{factor name}" asset pricing anomaly`
- `"{factor name}" Fama-MacBeth OR portfolio sorts`
- `"{factor name}" "{market}" stock returns`

### For factor model tests
- `factor model "{factor name}" spanning test`
- `"{factor name}" alpha Fama-French OR q-factor OR mispricing`
- `asset pricing model comparison "{market}"`

### For mechanism / explanation papers
- `"{anomaly}" "{mechanism}" explanation`
- `"{anomaly}" limits to arbitrage OR mispricing OR risk`
- `investor "{behavior}" stock returns cross-section`

### For Chinese market studies
- `"{factor name}" China A-share market`
- `"资产定价" "{因子名}" 中国股票市场` (CNKI)
- `"{anomaly}" Chinese stock market`

### For option-implied measures
- `option-implied "{measure}" stock returns`
- `options "{information}" cross-sectional prediction`
- `implied volatility OR skewness "{phenomenon}" returns`

## Search Priority

1. **Google Scholar** — broadest coverage, check first 2 pages
2. **SSRN** — working papers, often most recent
3. **NBER** — US-focused, high-quality working papers
4. **RePEc** — good for international finance
5. **Journal websites** (JF, JFE, RFS, JFQA) — for published versions of known papers
6. **CNKI** — required for China-focused studies

## Red Flags for Overlap

A paper is too close if it matches on 3+ of these:
- Same anomaly or factor
- Same market and sample period
- Same identification strategy or test design
- Same mechanism story
