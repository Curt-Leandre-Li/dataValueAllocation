# Authoritative Working Translation - Data Asset Quality Assessment Requirements

Source path:
`/Users/apple/Desktop/summerIntern/数据资产 质量评估要求.pdf`

Authority statement:
This file is a working English translation and structured extraction of the
original Chinese quality source. The original Chinese PDF under
`/Users/apple/Desktop/summerIntern` is the highest authority. If this working
translation conflicts with the original Chinese PDF, the original Chinese PDF
wins.

## Scope

The source specifies requirements for quality assessment of structured data
assets. It applies to assessment organizations and other organizations that
carry out structured data asset quality assessment.

## General Requirements

Data asset quality assessment should:

- focus on structured data assets;
- be based on facts and data;
- avoid subjective bias;
- comprehensively cover each quality dimension;
- be continuous and update as data assets change;
- be performed by organizations with professional assessment capability and
  experience;
- remain independent from data transaction parties to protect objectivity.

## Seven Primary Indicators

The common quality indicator framework contains seven primary indicators:

1. 规范性
2. 准确性
3. 完整性
4. 唯一性
5. 一致性
6. 时效性
7. 可访问性

## Seventeen Secondary Indicators

The seventeen secondary indicators are:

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

## Scoring

The quality score is calculated through two-level weighted aggregation:

1. Calculate each primary-indicator score from secondary-indicator scores.
2. Calculate the total quality score from primary-indicator scores.

Scores are in `[0, 100]`. Each primary score and the total score have a maximum
of 100. Weights must sum to 1 at each level. The source allows weights to be
adjusted according to assessment purpose and assessment-object characteristics.

Most secondary indicators use the pattern:

```text
X = A / B
```

where `A` is the count that satisfies a specific quality rule and `B` is the
total count assessed for that rule.

## Assessment Process

The assessment process contains four stages:

1. 评估准备
2. 评估实施
3. 报告撰写
4. 结果评审

Preparation includes determining the entrusted assessment data, assessment
purpose, assessment scope, assessment method, quality rules, and tool
deployment plan.

Implementation combines system-tool assessment and manual assessment, including
quality-rule deployment, custom database checks, material review, interviews,
and objective records.

Report writing calculates quality scores and prepares the quality assessment
report.

Result review includes confirmation by the assessed party and review, filing,
and release by the assessment organization. Major data asset changes require
reassessment.

## Report Requirements

The quality report should include:

- assessment object / 评估对象;
- assessment purpose / 评估目的;
- assessment method / 评估方法;
- assessment scope / 评估范围;
- assessment indicators and calculation methods / 评估指标及计算方法;
- assessment implementation process / 评估实施过程;
- assessment results / 评估结果;
- quality issue analysis / 质量问题分析;
- application scenario / 应用场景;
- report user / 报告使用人.

The management requirements also call for detailed assessment content,
multidimensional result display, and work-log traceability.

## Result Applications

Assessment results may support:

- data asset registration;
- data asset value assessment;
- data quality improvement;
- data asset management improvement.

