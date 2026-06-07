# React Demo UI

## Purpose

This React + TypeScript demo UI is designed for healthcare data assetization
stakeholder discussions. It treats Shuyuan as medical data-field contribution
metering units, not language-model text units, crypto assets, securities, or
ownership certificates.

This is not a production frontend. It is a local presentation surface under
`demo_ui/` only.

## Launch Command

Install dependencies once:

```bash
cd demo_ui
npm install
```

Run the live demo:

```bash
npm run dev
```

Then open:

```text
http://127.0.0.1:5173
```

Run a LAN demo for another device on the same network:

```bash
npm run dev:lan
```

Then open the host machine address on port 3000.

```text
http://<host-lan-ip>:3000
```

## What Is Implemented

- Three temporary medical scenarios.
- Selectable medical data-field Shuyuan cards.
- Record count and Shuyuan unit price controls.
- Immediate total Shuyuan and estimated price updates.
- Static PRD expert configuration panel for base Shuyuan mappings, scenario
  coefficients, and quality-factor policy.
- Static resource and compliance registration boundary panel.
- Shapley contribution explainer with formal allocation still marked
  input-insufficient when field-level marginal inputs are missing.
- A 30% / 40% / 30% revenue pool visualization.
- Mock hospital contribution allocation from Shuyuan contribution share.
- Quality readiness metadata as non-pricing context.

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

## Three-Minute Walkthrough

1. Choose one of the three temporary medical scenarios.
2. Adjust record count and Shuyuan unit price to show immediate metering changes.
3. Select or deselect field Shuyuan cards and explain how Shuyuan volume changes.
4. Show the estimated price and 30% / 40% / 30% revenue pool split.
5. Explain that mock hospital allocation uses Shuyuan contribution share.
6. Walk through the process timeline from raw data to revenue allocation.
7. Show the PRD expert configuration and resource/compliance boundary panels.
8. Close with quality readiness as metadata and the explicit implementation
   boundaries.

## Validation Notes

Use `npm run test` and `npm run build` for this local demo. There is currently
no `lint` script in `package.json`; C3f records that status instead of adding a
new package script.
