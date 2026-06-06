# Legacy Metering Contract Pointer

This document is retained only as a compatibility pointer for the former
`src/token_weighting/` package path.

The canonical backend contract is now:

```text
docs/shuyuan_metering_contract.md
src/shuyuan_metering/
```

`src/token_weighting/` is deprecated and must remain a small shim that delegates
to `src/shuyuan_metering/`. It must not contain a second implementation.

Phase 1b intentionally preserves the existing deterministic weighting semantics:

```text
shuyuan_weight = clinical_value_weight * model_contribution_weight * scarcity_weight
```

The Shuyuan three-layer formula is reserved for Phase 2 and must not be added
through this legacy path. Phase 2 has since implemented the canonical formula
in `src/shuyuan_metering/`; this legacy pointer must not be used as a second
formula source.
