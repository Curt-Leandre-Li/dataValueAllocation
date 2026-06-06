# PRD Gap Register

Status date: 2026-06-06.

The register is based on the original Chinese PRD and quality source under
`/Users/apple/Desktop/summerIntern` plus the generated authoritative working
markdown files in `docs/source_materials/`.

| ID | PRD area | PRD requirement | Current implementation status | Severity | Current file(s) | Fix phase | Must fix before PRD-consistency claim? | Notes |
|---|---|---|---|---|---|---|---|---|
| C3-P0-01 | Allocation simulation | Shapley conditional allocation simulation | implemented for C3b | P0 | `src/allocation/simulation.py`, `tests/test_shapley_applicability.py`, `docs/allocation_simulation_contract.md` | C3b | no | Shapley simulation now requires explicit field-level model contribution estimates and returns not_applicable when missing. |
| C3-P0-02 | Allocation pipeline | Legacy AllocationPipeline unconditional Shapley behavior | implemented for C3b | P0 | `src/allocation/allocation_pipeline.py`, `tests/test_allocation_default_components.py`, `docs/allocation_mvp_contracts.md` | C3b | no | Default pipeline path is documented/diagnosed as legacy prepared-utility compatibility; PRD-facing mode requires explicit field-level input source or returns not_applicable. |
| C3-P0-03 | Contract constraints | Fixed service fee | missing PRD P0 feature | P0 | `src/allocation/`, `docs/allocation_simulation_contract.md` | C3c | yes | Required for formal allocation constraints. |
| C3-P0-04 | Contract constraints | Floor | missing PRD P0 feature | P0 | `src/allocation/`, `docs/allocation_simulation_contract.md` | C3c | yes | Must be explicit, not hidden in metadata. |
| C3-P0-05 | Contract constraints | Cap | missing PRD P0 feature | P0 | `src/allocation/`, `docs/allocation_simulation_contract.md` | C3c | yes | Must be explicit, not hidden in metadata. |
| C3-P0-06 | Manual calibration | Reason, adjustment magnitude, approver | missing PRD P0 feature | P0 | `src/allocation/`, `src/reporting/` | C3c | yes | Manual adjustment must be traceable. |
| C3-P0-07 | Contribution source typing | measured_data / expert_estimate / contract_agreement | partially implemented | P0 | `src/shuyuan_metering/`, `src/quality_assessment/` | C3c | yes | Existing source-type fields need PRD-level normalization and coverage. |
| C3-P0-08 | Quality factor | 60-70 -> 0.9 undocumented assumption | partially implemented | P0 | `src/quality_assessment/`, `docs/quality_assessment_contract.md` | C3d | yes | Label as implementation assumption pending product approval. |
| C3-P0-09 | Reporting | PRD Chinese report titles | partially implemented | P0 | `src/reporting/`, `docs/reporting_contract.md` | C3e | yes | Current artifact filenames are not full PRD title alignment. |
| C3-P0-10 | Quality reporting | Required quality report fields | partially implemented | P0 | `src/reporting/`, `docs/reporting_contract.md` | C3e | yes | Must include object, purpose, method, scope, indicators, process, result, issue analysis, scenario, user. |
| C3-P0-11 | Audit | Full-process audit log event types | partially implemented | P0 | `src/reporting/`, `docs/reporting_contract.md` | C3e | yes | Needs data upload, mapping modification, rule configuration, calculation run, report export. |
| C3-P0-12 | Demo UI | Demo UI source untracked / not yet validated | partially implemented | P0 | `demo_ui/`, `tests/test_demo_ui_contract.py` | C3f | yes | Source exists as untracked files; this C3 phase did not validate build. |
| C3-P0-13 | Expert configuration | Expert configuration UI for Base Shuyuan and Scenario Coefficients | missing PRD P0 feature | P0 | `demo_ui/`, `src/shuyuan_metering/` | C3f | yes | Required for expert-maintained initial values. |
| C3-P0-14 | Resource registration | Field upload / field catalog / data dictionary upload | missing PRD P0 feature | P0 | `src/`, `demo_ui/` | later scoped phase | yes | Ingestion expansion remains out of this docs-only phase. |
| C3-P0-15 | Compliance registration | Authorization scope and desensitization registration | missing PRD P0 feature | P0 | `src/`, `demo_ui/` | later scoped phase | yes | Must not be confused with unsupported legal certification. |
| C3-P1-01 | Model contribution | Real model contribution / SHAP integration | P1 roadmap | P1 | N/A | P1 | no | Evolution item, not C3 MVP blocker. |
| C3-P1-02 | Dynamic pricing | Dynamic coefficient/pricing optimization | P1 roadmap | P1 | N/A | P1 | no | Evolution item, not C3 MVP blocker. |
| C3-P1-03 | Allocation algorithms | Nucleolus | P1 roadmap | P1 | N/A | P1 | no | Evolution item, not C3 MVP blocker. |
| C3-P1-04 | Compliance | Automated compliance checks | P1 roadmap | P1 | N/A | P1 | no | Evolution item, not C3 MVP blocker. |
| C3-NG-01 | Raw data platform | Full hospital raw-data middle platform | non-goal | N/A | N/A | none | no | Explicit PRD non-goal. |
| C3-NG-02 | Model training | Medical large model training | non-goal | N/A | N/A | none | no | Explicit PRD non-goal. |
| C3-NG-03 | Accounting/assets | Automatic accounting entry / asset securitization | non-goal | N/A | N/A | none | no | Explicit PRD non-goal. |
| C3-NG-04 | Digital assets | Blockchain digital-asset issuance/trading | non-goal | N/A | N/A | none | no | Explicit PRD non-goal. |
