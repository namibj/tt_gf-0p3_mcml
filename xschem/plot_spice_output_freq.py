#!/usr/bin/env python3
"""
Plot output_freq vs latch_tail_current from a whitespace-delimited SPICE .res file.

Behavior:
  - x-axis: latch_tail_current
  - y-axis: output_freq
  - separate lines: vco_load_pfet_code
  - marker size: output_freq / mux2_clk_freq_is_ddr, unless the ratio is within
    single-digit percent of 2 everywhere, in which case fixed marker size is used.

Example:
  python plot_spice_output_freq.py c4_type_8_to_1_tb_2026-07-02T22_08_08+00_00.spice.res
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def find_col(df: pd.DataFrame, base: str) -> str:
    """Find a column named either base or {base}."""
    candidates = (base, "{" + base + "}")
    for name in candidates:
        if name in df.columns:
            return name
    raise KeyError(f"Missing required column {base!r}; looked for {candidates!r}")


def derived_output_path(input_path: Path, output_dir: Path | None = None, suffix: str = ".png") -> Path:
    """Derive plot filename from the input filename."""
    output_dir = output_dir or input_path.parent
    return output_dir / f"{input_path.stem}__output_freq_vs_latch_tail_current_by_vco_load_pfet_code{suffix}"


def scale_marker_sizes(values: pd.Series, min_size: float, max_size: float) -> pd.Series:
    """Linearly scale a numeric series to marker areas."""
    vmin = float(values.min())
    vmax = float(values.max())
    if vmax == vmin:
        return pd.Series((min_size + max_size) / 2, index=values.index)
    return min_size + (values - vmin) / (vmax - vmin) * (max_size - min_size)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Plot output_freq vs latch_tail_current by vco_load_pfet_code."
    )
    parser.add_argument("input_file", type=Path, help="Whitespace-delimited SPICE .res file")
    parser.add_argument(
        "-o", "--output",
        type=Path,
        default=None,
        help="Output image path. Defaults to a name derived from the input filename.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="Directory for derived output filename. Ignored if --output is supplied.",
    )
    parser.add_argument("--dpi", type=int, default=350, help="Output image DPI. Default: 350")
    parser.add_argument(
        "--figsize",
        nargs=2,
        type=float,
        metavar=("WIDTH", "HEIGHT"),
        default=(16.0, 9.0),
        help="Figure size in inches. Default: 16 9",
    )
    parser.add_argument(
        "--ratio-target",
        type=float,
        default=2.0,
        help="Expected output_freq/mux2_clk_freq_is_ddr ratio. Default: 2.0",
    )
    parser.add_argument(
        "--ratio-threshold-pct",
        type=float,
        default=10.0,
        help=(
            "If every point is within this percent of --ratio-target, do not encode "
            "ratio in marker size. Default: 10"
        ),
    )
    parser.add_argument(
        "--top-failures",
        type=int,
        default=12,
        help="Number of worst ratio deviations to print. Default: 12",
    )
    parser.add_argument(
        "--show",
        action="store_true",
        help="Display the plot interactively after saving.",
    )
    args = parser.parse_args()

    input_path = args.input_file.expanduser().resolve()
    if not input_path.exists():
        raise FileNotFoundError(input_path)

    output_path = args.output
    if output_path is None:
        output_path = derived_output_path(input_path, args.output_dir, suffix=".png")
    output_path = output_path.expanduser().resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    df_raw = pd.read_csv(input_path, sep=r"\s+", engine="python")

    x_col = find_col(df_raw, "latch_tail_current")
    line_col = find_col(df_raw, "vco_load_pfet_code")
    y_col = find_col(df_raw, "output_freq")
    mux_col = find_col(df_raw, "mux2_clk_freq_is_ddr")

    df = df_raw.copy()
    for c in (x_col, line_col, y_col, mux_col):
        df[c] = pd.to_numeric(df[c], errors="coerce")

    df = df.dropna(subset=[x_col, line_col, y_col, mux_col]).copy()
    df = df[df[mux_col] != 0].copy()

    if df.empty:
        raise ValueError("No valid rows after dropping NaNs and zero mux2_clk_freq_is_ddr values.")

    df["ratio"] = df[y_col] / df[mux_col]
    df["pct_from_target"] = (df["ratio"] / args.ratio_target - 1.0) * 100.0
    df["abs_pct_from_target"] = df["pct_from_target"].abs()

    all_near_target = bool((df["abs_pct_from_target"] < args.ratio_threshold_pct).all())

    print(f"Input: {input_path}")
    print(f"Valid sweep points: {len(df)}")
    print(
        "ratio min/mean/max = "
        f"{df['ratio'].min():.6f} / {df['ratio'].mean():.6f} / {df['ratio'].max():.6f}"
    )
    print(
        f"percent deviation from {args.ratio_target:g} min/max = "
        f"{df['pct_from_target'].min():.3f}% / {df['pct_from_target'].max():.3f}%"
    )
    print(
        f"All points within {args.ratio_threshold_pct:g}% of {args.ratio_target:g}? "
        f"{all_near_target}"
    )

    worst = (
        df.sort_values("abs_pct_from_target", ascending=False)
          [[x_col, line_col, y_col, mux_col, "ratio", "pct_from_target"]]
          .head(args.top_failures)
          .copy()
    )

    worst_display = worst.copy()
    worst_display[x_col] = worst_display[x_col] * 1e6
    worst_display[y_col] = worst_display[y_col] / 1e9
    worst_display[mux_col] = worst_display[mux_col] / 1e9
    worst_display = worst_display.rename(columns={
        x_col: "latch_tail_current_uA",
        line_col: "vco_load_pfet_code",
        y_col: "output_freq_GHz",
        mux_col: "mux2_clk_freq_is_ddr_GHz",
        "pct_from_target": f"pct_from_{args.ratio_target:g}",
    })

    print("\nWorst ratio deviations:")
    print(worst_display.to_string(index=False, float_format=lambda v: f"{v:.6g}"))

    fig, ax = plt.subplots(figsize=tuple(args.figsize))

    if all_near_target:
        for code, grp in df.sort_values(x_col).groupby(line_col):
            ax.plot(
                grp[x_col] * 1e6,
                grp[y_col] / 1e9,
                marker="o",
                linewidth=1.6,
                markersize=5,
                label=f"{int(code)}",
            )
        title_suffix = (
            f"fixed marker size; output_freq/mux2_clk_freq_is_ddr ≈ {args.ratio_target:g}"
        )
    else:
        size_min, size_max = 28.0, 280.0
        df["marker_size"] = scale_marker_sizes(df["ratio"], size_min, size_max)

        for code, grp in df.sort_values(x_col).groupby(line_col):
            x = grp[x_col] * 1e6
            y = grp[y_col] / 1e9
            ax.plot(x, y, linewidth=1.25, alpha=0.75, label=f"{int(code)}")
            ax.scatter(x, y, s=grp["marker_size"], alpha=0.65)

        ratio_min = float(df["ratio"].min())
        ratio_max = float(df["ratio"].max())
        nice_levels = [1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0]
        ratio_levels = [v for v in nice_levels if ratio_min <= v <= ratio_max]
        if ratio_min not in ratio_levels:
            ratio_levels = [ratio_min] + ratio_levels
        if ratio_max not in ratio_levels:
            ratio_levels = ratio_levels + [ratio_max]

        handles = []
        labels = []
        for v in ratio_levels:
            if ratio_max == ratio_min:
                s = (size_min + size_max) / 2
            else:
                s = size_min + (v - ratio_min) / (ratio_max - ratio_min) * (size_max - size_min)
            handles.append(ax.scatter([], [], s=s, alpha=0.65))
            labels.append(f"{v:.2f}")

        ax.legend(
            handles,
            labels,
            title="output_freq / mux2_clk_freq_is_ddr",
            bbox_to_anchor=(1.02, 1),
            loc="upper left",
            frameon=True,
        )
        title_suffix = "marker size = output_freq/mux2_clk_freq_is_ddr"

    ax.set_xlabel("latch_tail_current (µA)")
    ax.set_ylabel("output_freq (GHz)")
    ax.set_title(
        "output_freq vs latch_tail_current by vco_load_pfet_code\n"
        f"{title_suffix}"
    )
    ax.grid(True, alpha=0.3)

    n_codes = df[line_col].nunique()
    line_legend_cols = min(max(n_codes, 1), 10)

    if all_near_target:
        ax.legend(
            title="vco_load_pfet_code",
            bbox_to_anchor=(1.02, 1),
            loc="upper left",
            frameon=True,
        )
        fig.subplots_adjust(right=0.78)
    else:
        line_legend = ax.legend(
            title="vco_load_pfet_code",
            loc="upper center",
            bbox_to_anchor=(0.5, -0.14),
            ncol=line_legend_cols,
            frameon=True,
        )
        ax.add_artist(line_legend)
        fig.subplots_adjust(bottom=0.23, right=0.75)

    fig.savefig(output_path, dpi=args.dpi, bbox_inches="tight")
    print(f"\nSaved plot to: {output_path}")

    if args.show:
        plt.show()
    else:
        plt.close(fig)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
