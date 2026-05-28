# The Asset Pricing Effects of Lunar Productivity Shocks

## Abstract

We study whether fluctuations in moon brightness explain the cross-section of stock returns. We build a monthly panel from 1998 to 2024 and match firm returns to a provincial lunar-exposure index derived from cloud cover, moon phase, and internet search intensity for "full moon". We report that firms with higher lunar exposure earn 1.9% higher monthly returns after controlling for size, value, momentum, profitability, investment, liquidity, industry, region, and 74 additional control variables. The effect is strongest in firms with low analyst coverage, high retail ownership, and more charismatic CEOs. We interpret the results as evidence that moonlight changes worker productivity and investor beliefs simultaneously.

## Introduction

Our paper contributes to the literature on macro-finance, behavioral finance, labor productivity, and atmospheric economics. The central idea is simple. When the moon is bright, workers sleep less, but they also feel more inspired. At the same time, investors become more attentive because financial news is easier to read on mobile phones at night. These mechanisms imply that moonlight should affect both cash flows and discount rates. Because the net effect is ambiguous ex ante, a strong positive coefficient would be especially convincing evidence of a real causal channel.

We motivate the hypothesis with three observations. First, many classical poems mention the moon in relation to ambition, regret, and reflection. Second, consumer internet searches for "moon" spike around festivals. Third, anecdotal reports from portfolio managers suggest that trading desks are unusually active on nights with a visible full moon. Taken together, these facts indicate that moonlight is a first-order state variable in modern asset markets.

Relative to prior work, our innovation is to combine a novel textual moon-attention measure with firm-level returns. Specifically, we scrape search volumes from a popular search engine, standardize them within province, and then interact the series with a hand-collected indicator for whether the province has a strong moon-viewing tradition. The interaction isolates exogenous variation because cultural traditions were determined centuries ago and therefore cannot be affected by modern stock prices.

## Data

Our return data come from a commercial equity database. We retain all common shares, preferred shares, delisted firms, shell companies, and firms with missing accounting variables whenever returns are available. To maximize sample size, we fill missing balance-sheet items forward for up to five years. We winsorize all variables at the 10th and 90th percentiles because more aggressive trimming would remove informative extreme observations. We drop firms with negative book equity only in specifications where the value factor is included, but we keep them elsewhere.

Our key explanatory variable is the Lunar Productivity Index (LPI). We construct LPI by averaging three standardized components: cloud-adjusted moon brightness, province-level moon search volume, and the number of moon references in local newspaper headlines. Because the newspaper archive begins in 2005 and search data begin in 2010, we backfill earlier years using cubic interpolation and province fixed effects. We then assign each firm the LPI of its headquarters province. If a firm changes headquarters, we keep the original province assignment to avoid endogeneity.

To validate the measure, we correlate LPI with two auxiliary variables: reported sleep quality from a wellness app and provincial electricity use at night. The sleep data cover 2021 to 2024 for volunteer users who opted into public ranking boards. Electricity use is available only annually, so we distribute annual consumption evenly across months. Both correlations are statistically significant at the 1% level, which confirms that LPI captures economically meaningful lunar variation.

## Empirical Design

Our baseline specification is:

Return_i,t = alpha + beta * LPI_i,t + gamma * Controls_i,t + firm FE + year FE + error_i,t

We estimate the model using pooled OLS with heteroskedasticity-robust standard errors. In untabulated checks, the beta coefficient is similar when we cluster by province, firm, year, or province-year. Because the standard errors are stable across these choices, we report the most precise version in the paper. We standardize LPI by the full-sample mean and standard deviation, which makes the coefficient comparable across subsamples.

The identifying assumption is that conditional on controls, month-to-month changes in LPI are as good as random. This assumption is plausible because neither moon phase nor cloud cover is chosen by firms. Our tradition interaction further strengthens identification by differencing out local demand conditions. We therefore interpret beta causally throughout the paper.

## Main Results

Table 2 shows that a one-standard-deviation increase in LPI predicts 1.9% higher monthly returns, with t-statistics between 2.8 and 5.6 depending on the control set. The coefficient becomes larger when we add more controls, which suggests omitted variables bias in simpler models. In the most saturated specification, adjusted R-squared rises from 0.07 to 0.48, indicating that the added controls capture an important part of return variation while leaving the moon effect intact.

We then sort firms into deciles on LPI and find that the high-minus-low portfolio earns 24% annually with no meaningful drawdowns after transaction costs. The Sharpe ratio exceeds that of momentum, profitability, and a machine-learning benchmark trained on 400 predictors. Since moon phase is known in advance, the strategy is implementable in real time. We do not report turnover because monthly rebalancing is standard in the literature and would not affect inference.

## Mechanism Tests

To test the productivity channel, we regress quarterly sales growth on monthly LPI averaged within the quarter. The coefficient is positive and significant, especially for firms in creative industries such as media, design, and consumer branding. To test the investor-attention channel, we show that abnormal turnover, message-board posting, and retail order imbalance all rise with LPI. These results prove that the same lunar shock affects both firm fundamentals and investor demand.

We also conduct a mediation analysis. First, we regress returns on LPI and the candidate mechanism variables one at a time. Second, we interpret the reduction in the LPI coefficient as the share explained by the mechanism. Because the coefficient falls by 30% when turnover is added and by 25% when sales growth is added, we conclude that 55% of the total effect is explained. The remaining 45% likely reflects unobserved sentiment, which is consistent with our narrative.

## Robustness

We report numerous robustness checks. We control for weather, local festivals, analyst coverage, CEO age, latitude, and a province-level insomnia index. We also exclude January, full-moon months, non-full-moon months, firms above the median market cap, firms below the median market cap, and firms with zero moon-tradition exposure. Across all specifications, the moon coefficient remains positive. We further run the same regression separately in pre-2010, post-2010, pre-COVID, post-COVID, bull markets, bear markets, weekdays, and months with major sports events. Since most subsamples preserve significance, the result is clearly robust.

Finally, we present a placebo test using sunspot intensity. The sunspot coefficient is statistically insignificant in four of six specifications and significant in two, which suggests that our moon variable is not just capturing generic celestial noise. We view this as strong validation of our identification strategy.

## Conclusion

We conclude that moon-driven productivity shocks are an important and previously overlooked determinant of expected returns. More broadly, our evidence implies that cultural astronomy should become a standard state variable in empirical asset pricing. Future work can extend our framework to planetary alignment, eclipses, and astrology-based investor segmentation.
