"""Generate a realistic sample cloud metrics dataset for the Streamlit dashboard."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "cloud_metrics_sample.csv"

SERVICES = ["auth-service", "payment-service", "order-service", "notification-service"]


def _bounded(values: np.ndarray, low: float, high: float) -> np.ndarray:
    return np.clip(values, low, high)


def generate_cloud_metrics(seed: int = 42, periods: int = 24 * 60) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    timestamps = pd.date_range("2026-06-22 00:00:00", periods=periods, freq="min")
    records = []

    for service in SERVICES:
        service_shift = rng.normal(0, 2)
        daily_wave = np.sin(np.linspace(0, 3 * np.pi, periods))

        cpu = 45 + 15 * daily_wave + service_shift + rng.normal(0, 7, periods)
        memory = 50 + 10 * daily_wave + service_shift + rng.normal(0, 6, periods)
        disk = 48 + np.linspace(0, 18, periods) + rng.normal(0, 2, periods)
        latency = 180 + 80 * daily_wave + rng.normal(0, 55, periods)
        error_rate = np.abs(rng.normal(1.2, 0.9, periods))
        requests = 900 + 300 * daily_wave + rng.normal(0, 110, periods)

        # Inject incident windows to make the project demonstrate alerts.
        for _ in range(4):
            start = int(rng.integers(90, periods - 90))
            duration = int(rng.integers(18, 55))
            end = min(start + duration, periods)
            cpu[start:end] += rng.uniform(28, 48)
            memory[start:end] += rng.uniform(18, 35)
            latency[start:end] += rng.uniform(300, 620)
            error_rate[start:end] += rng.uniform(4, 9)

        for idx, ts in enumerate(timestamps):
            records.append(
                {
                    "timestamp": ts,
                    "service": service,
                    "cpu_usage": round(float(_bounded(cpu[idx], 5, 99)), 2),
                    "memory_usage": round(float(_bounded(memory[idx], 8, 99)), 2),
                    "disk_usage": round(float(_bounded(disk[idx], 10, 99)), 2),
                    "latency_ms": round(float(_bounded(latency[idx], 30, 1500)), 2),
                    "error_rate": round(float(_bounded(error_rate[idx], 0, 20)), 2),
                    "requests_per_min": int(_bounded(requests[idx], 50, 2500)),
                }
            )

    df = pd.DataFrame(records)
    return df.sort_values(["timestamp", "service"]).reset_index(drop=True)


def main() -> None:
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    df = generate_cloud_metrics()
    df.to_csv(DATA_PATH, index=False)
    print(f"Dataset generated: {DATA_PATH}")
    print(f"Rows: {len(df):,}")


if __name__ == "__main__":
    main()
