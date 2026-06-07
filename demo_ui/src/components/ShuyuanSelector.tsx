import type { ShuyuanDefinition } from "../types";

type ShuyuanSelectorProps = {
  shuyuanItems: ShuyuanDefinition[];
  selectedShuyuanIds: Set<string>;
  onToggle: (shuyuanId: string) => void;
  enabledLabel: string;
  disabledLabel: string;
  shuyuanCostLabel: string;
  typicalFieldLabel: string;
};

export function ShuyuanSelector({
  shuyuanItems,
  selectedShuyuanIds,
  onToggle,
  enabledLabel,
  disabledLabel,
  shuyuanCostLabel,
  typicalFieldLabel,
}: ShuyuanSelectorProps) {
  return (
    <div className="shuyuan-grid">
      {shuyuanItems.map((shuyuanItem) => (
        <label className="shuyuan-card" key={shuyuanItem.id}>
          <input
            checked={selectedShuyuanIds.has(shuyuanItem.id)}
            onChange={() => onToggle(shuyuanItem.id)}
            type="checkbox"
          />
          <span className="shuyuan-copy">
            <strong>{shuyuanItem.id}</strong>
            <span>{shuyuanItem.label}</span>
            <small>
              {typicalFieldLabel}: {shuyuanItem.description}
            </small>
            <em>
              {selectedShuyuanIds.has(shuyuanItem.id)
                ? enabledLabel
                : disabledLabel}
            </em>
          </span>
          <span
            className="shuyuan-cost"
            aria-label={`${shuyuanCostLabel} ${shuyuanItem.shuyuanCost}`}
          >
            {shuyuanItem.shuyuanCost}
          </span>
        </label>
      ))}
    </div>
  );
}
