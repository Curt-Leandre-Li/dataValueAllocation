import { useEffect, useState } from "react";

export function useAnimatedNumber(value: number): number {
  const [displayValue, setDisplayValue] = useState(value);

  useEffect(() => {
    const startValue = displayValue;
    const change = value - startValue;
    const durationMs = 420;
    const startTime = performance.now();
    let frameId = 0;

    function updateFrame(now: number) {
      const progress = Math.min((now - startTime) / durationMs, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      setDisplayValue(startValue + change * eased);

      if (progress < 1) {
        frameId = requestAnimationFrame(updateFrame);
      }
    }

    frameId = requestAnimationFrame(updateFrame);
    return () => cancelAnimationFrame(frameId);
  }, [value]);

  return displayValue;
}
