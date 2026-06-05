# Token Weighting Contract

Token weighting is not token pricing. It does not assign money, market value,
or payout amounts to medical data fields.

The token weighting module converts medical field tokens into deterministic
contribution signals for the allocation pipeline. Each token receives explicit
clinical value, model contribution, and scarcity factors:

```text
token_weight = clinical_value_weight * model_contribution_weight * scarcity_weight
```

Those token weights are aggregated by participant into sample count, feature
count, total token weight, and model utility score. The adapter then creates the
existing `ContributionInputBatch` and `ParticipantContributionInput` objects used
by `AllocationPipeline.run()`.

Pricing and valuation are future modules. They are outside this contract and are
not implemented by token weighting.

Rules are deterministic and auditable. They use generic medical-domain and field
keyword categories such as oncology mutation fields, routine lab fields,
infectious disease markers, and rare-field indicators. Metadata may be preserved
for debugging, but it is not used as a hidden scoring channel.
