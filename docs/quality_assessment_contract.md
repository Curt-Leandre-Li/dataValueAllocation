# Quality Assessment Contract

`src/quality_assessment/` implements the MVP quality scoring layer for
structured medical data assets. It is based on
`docs/source_materials/data_asset_quality_requirements_authoritative_en.md` and
the original quality source under `/Users/apple/Desktop/summerIntern`.

## Dimensions

The primary dimensions are:

1. 规范性
2. 准确性
3. 完整性
4. 唯一性
5. 一致性
6. 时效性
7. 可访问性

The secondary indicators are:

1. 命名规范性
2. 数据长度规范性
3. 数据精度规范性
4. 数据格式规范性
5. 元数据规范性
6. 参考数据规范性
7. 数据模型规范性
8. 数据范围准确性
9. 编码/代码准确性
10. 数据元素完整性
11. 数据记录完整性
12. 数据唯一标识程度
13. 数据冗余性
14. 相同数据一致性
15. 关联数据一致性
16. 数据记录及时性
17. 数据字段可访问性

## Scoring Formula

Quality scoring is a deterministic two-level weighted average:

```text
dimension_score = sum(secondary_indicator_score * secondary_indicator_weight)
total_quality_score = sum(dimension_score * primary_dimension_weight)
```

Scores must be on a 0-100 scale. Primary weights must sum to 1. Secondary
weights must sum to 1 inside each primary dimension.

The calculation uses `Decimal` values and does not scan real databases or infer
scores from hospital systems.

This contract stays aligned with the source requirement that there are seven
primary dimensions and seventeen secondary indicators. Scores remain bounded in
`[0, 100]`, and weights must sum to 1 at each level.

## Quality Adjustment Factor

`QualityAdjustmentPolicy` maps the total score to a deterministic factor:

```text
total_quality_score >= 90 -> 1.1
total_quality_score >= 70 -> 1.0
total_quality_score >= 60 -> 0.9
total_quality_score < 60  -> 0.8
```

The PRD examples state `>=90 -> 1.1`, `>=70 -> 1.0`, and `<60 -> 0.8`.
The 60 <= score < 70 -> 0.9 band is not explicitly defined in the PRD. It is
kept in this MVP as an implementation assumption pending product approval.

The assumption is exposed with the public assumption code:

```text
implementation_assumption_pending_product_approval
```

`QualityAdjustmentPolicy.factor_for_score(...)` includes this assumption in
the returned `QualityAdjustmentRecommendation.assumptions` for scores in
`[60, 70)`. `assess_quality(...)` carries the same assumption into
`QualityAssessmentResult.assumptions`. This must remain visible in later audit
and report outputs until product approves or replaces the band.

Allowed score source types are:

- `rule_check`
- `expert_estimate`
- `demo_fixture`

The result can later be converted into the frozen
`shuyuan_metering.QualityAdjustmentFactor` handoff contract, but this module
does not modify Shuyuan metering.

## MVP Boundary

The MVP supports explicit rule-check, expert-estimated, and demo-fixture
scores only. It does not integrate with real hospital databases, require real
patient data, or use compliance risk as a pricing multiplier. Compliance and
legal review remain permissions, approval, and audit concerns rather than a
price factor.

Compliance risk is not handled as a quality-factor multiplier.
