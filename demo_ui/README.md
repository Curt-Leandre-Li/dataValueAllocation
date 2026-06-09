# Shuyuan Demo UI

## Purpose

This React + TypeScript demo UI is a local presentation surface for healthcare
data assetization stakeholder discussions. It treats Shuyuan as medical
data-field contribution metering units, not language-model text units, crypto
assets, securities, or ownership certificates.

This is not a production frontend. It calls only the local demo API route
`/api/allocation/simulate`, which wraps existing backend allocation simulation
contracts. It does not use a database, authentication service, deployment
service, external API, upload parser, MAR logic, or production pricing engine.

## Local Launch

Install dependencies once:

```bash
npm --prefix demo_ui install
```

Start the local demo API:

```bash
PYTHONPATH=src python3 -m demo_api.server
```

In a second terminal, run the local demo UI:

```bash
npm --prefix demo_ui run dev
```

Then open:

```text
http://127.0.0.1:3000
```

The local dev command binds to `0.0.0.0` on port `3000`, so the same running
server can also be opened from another device on the same LAN.

## LAN Launch

```bash
npm --prefix demo_ui run dev:lan
```

Then open the host machine address on port 3000.

```text
http://<host-lan-ip>:3000
```

`npm --prefix demo_ui run dev` and `npm --prefix demo_ui run dev:lan` both run
the same Vite demo UI on `0.0.0.0:3000`. The Vite dev server proxies relative
`/api` requests to the local demo API on `127.0.0.1:8000`.

## What Is Implemented

- Three temporary medical scenarios.
- Selectable medical data-field Shuyuan cards.
- Record count and Shuyuan unit price controls.
- Local demo API request assembly for allocation simulation.
- Backend-driven total Shuyuan, estimated price, revenue pool, and source
  allocation updates.
- Static PRD expert configuration panel for base Shuyuan mappings, scenario
  coefficients, and quality-factor policy.
- Static resource and compliance registration boundary panel.
- Shapley contribution explainer with formal allocation still marked
  input-insufficient when field-level marginal inputs are missing.
- A 30% / 40% / 30% revenue pool visualization.
- Mock hospital contribution allocation from backend weighted-contribution
  simulation results.
- Quality readiness metadata as non-pricing context.
- Client-side demo downloads generated from the current page state:
  - simulated analysis report Markdown;
  - simulated allocation results CSV;
  - simulated run summary JSON.

## What Is Simulated

- Medical scenarios, Shuyuan fields, base Shuyuan values, scenario coefficients,
  and quality factors are static demonstration data.
- Record counts, Shuyuan unit price, revenue pools, and hospital allocations are
  submitted to the local demo API for presentation-only allocation simulation.
- The Shapley panel is an explanatory simulation. Formal Shapley allocation
  remains input-insufficient when field-level marginal contribution inputs are
  missing.
- Downloaded artifacts are generated in the browser from the latest local demo
  API response. They are labeled simulated/demo and are not backend report
  outputs.
- The UI does not contain real patient information, real hospital data, final
  contract terms, or legal compliance certification.

## What Is Not Implemented

- No production frontend.
- No database persistence.
- No backend upload parsing or ingestion expansion.
- No external API calls.
- No production pricing engine. Shuyuan price math is temporary demo logic only.
- No valuation engine. Valuation is a roadmap topic only.
- No MAR logic. `mar_adjustment.csv` is not generated.
- No BERT, LLM, model inference, or external ML dependency.
- No real field catalog upload, data dictionary upload, authorization
  registration, or desensitization registration.
- No legal certification or final contract split confirmation.

## Report Download Behavior

The "报告下载 / 演示材料" panel creates files in the browser with `Blob`
downloads from the current local demo API response. No generated report is
stored by the app.

Generated files:

```text
demo_simulated_analysis_report.md
demo_simulated_allocation_results.csv
demo_simulated_run_summary.json
```

Use these files only as meeting materials. They are not formal system reports or
contract confirmation documents.

## Local Artifact Hygiene

Generated or local-only directories are not source files and should stay out of
commits:

```text
node_modules/
dist/
.vercel/
*.tsbuildinfo
sample_artifacts/
```

The demo source does not require `sample_artifacts/` for tests. If sample
artifacts exist locally, treat them as disposable local output only.

## UI Clarity Rules

Main page labels should use presentation-friendly business wording and avoid
raw backend internals. Technical names should stay out of the main demo story.

## Monday Demo Presenter Checklist

Before the meeting:

1. Run `npm --prefix demo_ui run dev` for local presentation, or
   `npm --prefix demo_ui run dev:lan` for a LAN device.
2. Start `PYTHONPATH=src python3 -m demo_api.server` before opening the page.
3. Open the demo URL and confirm the hero disclaimer says it uses local demo API
   results with no real patient information.
4. Preselect the target scenario and verify the Shuyuan cards, heatmap, Shapley
   explainer, allocation comparison, and report download panel are visible.
5. Click each download button once and confirm the filenames clearly say
   `demo_simulated`.
6. Prepare one verbal disclaimer: "本页面是本地联调演示，只调用本地 demo API，不连接外部系统，不包含真实患者信息，也不是最终合同分成。"

Suggested walkthrough:

1. Choose one of the three temporary medical scenarios.
2. Adjust record count and Shuyuan unit price to show immediate metering changes.
3. Select or deselect field Shuyuan cards and explain how Shuyuan volume changes.
4. Download the simulated Markdown, CSV, and JSON materials and explain they are
   generated in-browser from the latest local demo API response.
5. Walk through Shapley as a simulated marginal-contribution explanation, while
   keeping formal backend Shapley output marked input-insufficient when field
   inputs are missing.
6. Show the estimated price and 30% / 40% / 30% revenue pool split.
7. Explain that mock hospital allocation uses Shuyuan contribution share.
8. Walk through the process timeline from raw data to revenue allocation.
9. Show the PRD expert configuration and resource/compliance boundary panels.
10. Close with quality readiness as context and the explicit implementation
   boundaries.

## Validation Notes

Use these commands for this local demo:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q tests/test_demo_api_allocation.py
npm --prefix demo_ui run test
npm --prefix demo_ui run build
```

There is currently no `lint` script in `package.json`; C3f records that status
instead of adding a new package script.
