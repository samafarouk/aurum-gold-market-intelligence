# AURUM — Gold Market Intelligence

**An interactive macroeconomic research platform exploring gold-price movements, market drivers, historical relationships, and scenario sensitivities.**

[Live Dashboard](https://aurum-gold-market-intelligence.pages.dev/) · [GitHub Repository](https://github.com/samafarouk/aurum-gold-market-intelligence)

---

## Overview

AURUM is an independent financial research and data-visualization project focused on understanding the forces that influence the global gold market.

The platform brings historical gold-price observations together with macroeconomic indicators to help users investigate how changes in the US dollar, Treasury yields, real interest rates, inflation, monetary policy, and market uncertainty coincide with gold-market movements.

Rather than presenting a single directional prediction, AURUM emphasizes historical context, transparent assumptions, interactive exploration, and scenario-based sensitivity analysis.

**Research question:** How have macroeconomic conditions and shifts in market uncertainty interacted with gold-price movements over time?

## What AURUM offers

### 1. Historical gold-market analysis
- Explore gold-price movements across the available historical sample.
- Inspect the time series through an interactive date navigator.
- Examine historical milestones and market movements in context.
- Compare gold-price changes with macroeconomic conditions.

### 2. Macroeconomic driver workspace
AURUM retrieves economic observations from the Federal Reserve Bank of St. Louis' FRED API.

The current macroeconomic series include:

| Indicator | FRED series ID | What it represents |
|---|---|---|
| Broad US Dollar Index | `DTWEXBGS` | Trade-weighted value of the US dollar against a broad group of foreign currencies |
| US 10-Year Treasury Yield | `DGS10` | Market yield on a 10-year US Treasury security |
| US 10-Year Real Yield | `DFII10` | Inflation-indexed 10-year US Treasury yield |
| Consumer Price Index | `CPIAUCSL` | US consumer price index, seasonally adjusted |
| Effective Federal Funds Rate | `FEDFUNDS` | Effective federal funds rate |
| CBOE Volatility Index | `VIXCLS` | Market-implied equity volatility indicator |

The dashboard visualizes these indicators and allows users to examine their historical movements alongside gold.

**Frequency matters:** these series do not all update at the same frequency. Treasury yields and the VIX are generally daily observations, while CPI and the federal funds rate are monthly series. The latest available observation is not necessarily from the selected calendar day.

### 3. Interactive historical timeline
- Navigate the historical sample using a date control.
- Inspect the gold-market context at selected points in time.
- Compare available macroeconomic observations with the selected date.
- Explore notable historical milestones.

### 4. Quantitative analysis and scenario exploration
AURUM includes a return-and-risk workspace and an interactive scenario engine.

Users can adjust assumptions such as:
- US dollar movements;
- changes in real yields;
- changes in market uncertainty;
- investment-demand assumptions;
- scenario horizon.

The scenario engine is designed to show how different assumptions affect an implied gold-price sensitivity.

**Important:** scenario outputs are model-based sensitivities, not guaranteed forecasts or investment recommendations. Their reliability depends on the model specification, calibration sample, assumptions, and quality of the underlying data.

### 5. Data transparency
The platform distinguishes sourced observations from model-generated outputs. Missing observations should remain missing rather than being silently replaced with invented values.

---

## Data sources

### Gold prices
The dashboard's historical gold-price series is attributed in the application to **MetalCharts XAU/USD spot-price history**, expressed in US dollars per troy ounce.

Refer to the dashboard's source and methodology disclosure for the exact series coverage, observation frequency, and source-specific limitations.

Gold spot-price observations are indicative market data and should not automatically be treated as exchange-traded contract prices or executable quotes.

### Macroeconomic data
Macroeconomic observations are retrieved from:

- **Federal Reserve Bank of St. Louis — FRED:** https://fred.stlouisfed.org/
- **FRED API documentation:** https://fred.stlouisfed.org/docs/api/fred/

The application uses the FRED series IDs listed above. Availability, publication timing, revisions, and observation frequency vary by series.

### Data interpretation
- Historical association does not establish causation.
- Different indicators have different release schedules and frequencies.
- Some economic data are revised after initial publication.
- Daily and monthly observations require careful frequency alignment before quantitative comparison.
- A missing observation must not be interpreted as zero.
- Historical values and model outputs should be distinguished clearly.

---

## Analytical methodology

AURUM is designed as an exploratory research environment rather than an automated trading system.

Its analytical workflow is organized around:

1. **Historical inspection:** examine gold-price movements and relevant macroeconomic conditions over time.
2. **Driver analysis:** compare the behavior of potential explanatory variables, including the US dollar, nominal yields, real yields, inflation, monetary policy, and market uncertainty.
3. **Frequency alignment:** align observations carefully before calculating returns, correlations, or model estimates.
4. **Risk and return analysis:** examine historical returns, volatility, and drawdowns using the selected observation frequency.
5. **Scenario sensitivity:** vary model assumptions to investigate how alternative macroeconomic conditions affect the model-implied outcome.

The platform's explanatory variables should be interpreted as potential transmission channels. Their inclusion does not establish that they independently or mechanically caused a particular gold-price movement.

### Quantitative interpretation safeguards

For any regression or sensitivity model, users should consider:
- sample size and observation frequency;
- variable definitions and transformations;
- stationarity and time-series properties;
- multicollinearity;
- statistical significance and confidence intervals;
- model fit and residual diagnostics;
- structural breaks and changing market regimes;
- out-of-sample performance.

A strong-looking chart or scenario result does not, by itself, establish predictive accuracy.

---

## Technology and architecture

| Component | Technology | Purpose |
|---|---|---|
| Dashboard | HTML, CSS, JavaScript | User interface and interactive visualizations |
| Hosting | Cloudflare Pages | Public static-site hosting |
| Server-side data endpoint | Cloudflare Pages Functions | Securely retrieves and serves macroeconomic observations |
| Economic data | FRED API | Macroeconomic time-series observations |
| Version control | Git and GitHub | Source-code management and deployment workflow |

### Application architecture

```text
User's browser
      |
      v
Cloudflare Pages
      |
      +---- Dashboard (index.html)
      |
      +---- /api/fred
                 |
                 v
         Cloudflare Pages Function
                 |
                 v
             FRED API
                 |
                 v
       Validated observations
                 |
                 v
       Dashboard charts and KPIs
```

The FRED API key is stored as a Cloudflare environment secret. It should never be embedded in client-side JavaScript or committed to the public repository.

---

## Repository structure

```text
aurum-gold-market-intelligence/
|
+-- AURUM/
    |
    +-- index.html
    |
    +-- aurum_server.py
    |
    +-- functions/
        |
        +-- api/
            |
            +-- fred.js
```

`index.html` contains the dashboard interface.

`functions/api/fred.js` implements the server-side FRED data endpoint.

`aurum_server.py` is retained as a local Python server utility from the earlier development setup. The deployed Cloudflare Pages application uses Pages Functions; it does not require this Python server to run in production.

---

## Deployment

The live application is deployed through Cloudflare Pages and connected to the GitHub repository.

### Cloudflare configuration

- Framework preset: `None`
- Build command: `exit 0`
- Build output directory: `.`
- Root directory: `AURUM`
- Production branch: `main`

### Required secret

In the Cloudflare project settings, add the following secret:

| Variable | Value |
|---|---|
| `FRED_API_KEY` | Your private FRED API key |

Do not put the key in this README, in `index.html`, in `fred.js`, or in any committed configuration file.

After committing changes to the production branch, Cloudflare Pages can automatically build and deploy the updated application.

### Local development

The deployed dashboard uses Cloudflare Pages Functions for its FRED endpoint. Running the HTML file directly from the filesystem does not provide that server-side endpoint.

For local development of the complete Pages application, use the Cloudflare Pages local development workflow with Wrangler and configure the FRED secret locally using the supported secrets workflow. Do not expose the key in source code.

---

## Limitations and responsible use

AURUM is an independent research and educational project. It is not a broker, exchange, investment adviser, or official source of executable market prices.

- Market and macroeconomic data may be delayed, revised, incomplete, or subject to source-specific limitations.
- Different indicators have different observation frequencies and release schedules.
- Historical relationships may change across market regimes.
- Scenario outputs depend on assumptions and model design.
- Correlation does not imply causation.
- The platform does not guarantee the accuracy of forecasts or investment outcomes.

Users should consult the original data providers and conduct independent analysis before relying on any observation or model output.

---

## Future development

Potential areas for further development include:

- Additional macroeconomic and market indicators.
- More robust frequency alignment and missing-data diagnostics.
- Econometric testing of long-run and short-run relationships.
- Rolling correlations and regime-based analysis.
- Regression diagnostics and model-comparison tools.
- Backtesting and out-of-sample evaluation of scenario models.
- Data-quality monitoring and automated source validation.
- Expanded historical event annotations and research documentation.

---

## Acknowledgements

- Federal Reserve Bank of St. Louis — FRED
- MetalCharts — XAU/USD historical spot-price source attribution in the dashboard
- Cloudflare — application hosting and server-side functions
- GitHub — version control and project collaboration

## Disclaimer

AURUM is provided for informational, educational, and research purposes only. It does not constitute financial, investment, trading, legal, or tax advice. All analysis and scenario outputs are subject to assumptions, data limitations, and model risk.

---

**AURUM — Gold Market Intelligence**  
*Exploring the macroeconomic forces behind gold.*
