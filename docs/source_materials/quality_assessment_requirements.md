SUPERSEDED / NON-AUTHORITATIVE:
This document is retained for history only. Use:
docs/source_materials/shuyuan_prd_v1_authoritative_en.md
docs/source_materials/data_asset_quality_requirements_authoritative_en.md
and the original source files under /Users/apple/Desktop/summerIntern.

# Data Asset Quality Assessment Requirements

This document summarizes the quality-assessment source requirement for the
Shuyuan MVP.

## Scope

The quality assessment applies to structured data assets. The assessment should
be fact-based, avoid subjective bias, and cover multiple quality dimensions.

## Primary Quality Dimensions

The common quality indicator framework contains 7 primary dimensions:

1. 规范性
2. 准确性
3. 完整性
4. 唯一性
5. 一致性
6. 时效性
7. 可访问性

## Secondary Indicators

The 17 secondary indicators are:

### 规范性

1. 命名规范性
2. 数据长度规范性
3. 数据精度规范性
4. 数据格式规范性
5. 元数据规范性
6. 参考数据规范性
7. 数据模型规范性

### 准确性

8. 数据范围准确性
9. 编码/代码准确性

### 完整性

10. 数据元素完整性
11. 数据记录完整性

### 唯一性

12. 数据唯一标识程度
13. 数据冗余性

### 一致性

14. 相同数据一致性
15. 关联数据一致性

### 时效性

16. 数据记录及时性

### 可访问性

17. 数据字段可访问性

## Calculation Model

The overall quality score is calculated by weighted averaging in two levels:

1. Calculate each primary-dimension score from its secondary-indicator scores.
2. Calculate the overall quality score from primary-dimension scores.

The score of each indicator and the total score are on a 0-100 scale. Weights
at each level must sum to 1. The implementation must validate weight
normalization and score bounds.

## Indicator Formula Pattern

Most secondary indicators follow:

```text
X = A / B
```

where:

- A is the count of records, fields, elements, or items satisfying the specific
  quality rule.
- B is the total count of assessed records, fields, elements, or items.

The implementation should represent the result on a 0-100 scale.

## Assessment Process

The quality assessment process contains four major phases:

1. 评估准备
2. 评估实施
3. 报告撰写
4. 结果评审

## MVP Boundary

The MVP should support rule-based and expert-estimated quality scoring. It must
not require real hospital database integration. It must not use compliance risk
as a pricing multiplier. Compliance and legality issues should be handled
through permissions, approval, and audit notes.
