export type QualityDimensionSummary = {
  dimension: string;
  score: number;
  note: string;
};

export const qualityDimensionNames = [
  "规范性",
  "准确性",
  "完整性",
  "唯一性",
  "一致性",
  "时效性",
  "可访问性",
] as const;
