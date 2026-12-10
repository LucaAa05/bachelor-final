from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from data_loader import PLATFORM_LABELS, SCENARIO_ORDER, normalize_platform, normalize_scenario


def _save_vector(fig: plt.Figure, out_base: Path) -> None:
    fig.tight_layout()
    save_kwargs = {"bbox_inches": "tight", "pad_inches": 0.15}
    fig.savefig(out_base.with_suffix(".pdf"), **save_kwargs)
    fig.savefig(out_base.with_suffix(".svg"), **save_kwargs)
    plt.close(fig)


def _prepare_pivot(df: pd.DataFrame, value_col: str) -> pd.DataFrame:
    work = df.copy()
    work["platform_norm"] = [normalize_platform(p) for p in work["platform"]]
    work["platform_label"] = work["platform_norm"].map(PLATFORM_LABELS).fillna(work["platform_label"])
    work["scenario_norm"] = [normalize_scenario(s) for s in work["scenario"]]
    work = work[work["scenario_norm"].isin(SCENARIO_ORDER)]

    piv = work.pivot_table(
        index="platform_label",
        columns="scenario_norm",
        values=value_col,
        aggfunc="median",
    )

    ordered_platforms = [
        lbl for lbl in (PLATFORM_LABELS.get(k, k) for k in PLATFORM_LABELS) if lbl in piv.index
    ] + [idx for idx in piv.index if idx not in PLATFORM_LABELS.values()]
    piv = piv.reindex(index=ordered_platforms)

    present_scenarios = [s for s in SCENARIO_ORDER if s in piv.columns]
    piv = piv.reindex(columns=present_scenarios)
    return piv


def generate_charts(
    df: pd.DataFrame,
    run_metrics: pd.DataFrame,
    cross_summary: pd.DataFrame,
    out_dir: Path,
) -> None:
    figs_dir = out_dir / "figures"
    figs_dir.mkdir(parents=True, exist_ok=True)
    tables_dir = out_dir / "tables"
    tables_dir.mkdir(parents=True, exist_ok=True)

    plt.rcParams.update({
        "font.size": 10,
        "axes.titlesize": 11.5,
        "axes.labelsize": 10,
        "xtick.labelsize": 9.5,
        "ytick.labelsize": 9.5,
        "legend.fontsize": 9,
        "legend.title_fontsize": 9.5,
        "axes.grid": True,
        "grid.alpha": 0.25,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    })

    if not cross_summary.empty:
        # 4.1a: P95-Latenz (Median über Runs)
        piv_p95 = _prepare_pivot(cross_summary, "p95_ms_median")
        if not piv_p95.empty:
            fig, ax = plt.subplots(figsize=(9.0, 5.0))
            piv_p95.plot(kind="bar", ax=ax, width=0.72)
            ax.set_title("P95-Latenz (Median über Runs) nach Plattform und Szenario")
            ax.set_ylabel("Latenz P95 (ms)")
            ax.set_xlabel("Plattform")
            ax.tick_params(axis="x", rotation=18)
            for lbl in ax.get_xticklabels():
                lbl.set_ha("right")
            ax.legend(title="Szenario")
            _save_vector(fig, figs_dir / "fig_4_1_latency_p95_median")

        # 4.1b: P99-Latenz (Median über Runs)
        piv_p99 = _prepare_pivot(cross_summary, "p99_ms_median")
        if not piv_p99.empty:
            fig, ax = plt.subplots(figsize=(9.0, 5.0))
            piv_p99.plot(kind="bar", ax=ax, width=0.72)
            ax.set_title("P99-Latenz (Median über Runs) nach Plattform und Szenario")
            ax.set_ylabel("Latenz P99 (ms)")
            ax.set_xlabel("Plattform")
            ax.tick_params(axis="x", rotation=18)
            for lbl in ax.get_xticklabels():
                lbl.set_ha("right")
            ax.legend(title="Szenario")
            _save_vector(fig, figs_dir / "fig_4_1_latency_p99_median")

        # 4.2: Durchsatz (RPS Median) & Fehlerquote (% Median)
        piv_rps = _prepare_pivot(cross_summary, "rps_median")
        piv_err = _prepare_pivot(cross_summary, "error_rate_pct_median")
        if not piv_rps.empty and not piv_err.empty:
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 5.0))

            piv_rps.plot(kind="bar", ax=ax1, width=0.72)
            ax1.set_title("Durchsatz (RPS Median)")
            ax1.set_ylabel("Requests / s")
            ax1.set_xlabel("Plattform")
            ax1.tick_params(axis="x", rotation=18)
            for lbl in ax1.get_xticklabels():
                lbl.set_ha("right")
            ax1.legend(title="Szenario")

            piv_err.plot(kind="bar", ax=ax2, width=0.72)
            ax2.set_title("Fehlerquote inkl. 429/5xx (% Median)")
            ax2.set_ylabel("Fehlerquote (%)")
            ax2.set_xlabel("Plattform")
            ax2.tick_params(axis="x", rotation=18)
            for lbl in ax2.get_xticklabels():
                lbl.set_ha("right")
            ax2.legend(title="Szenario")

            _save_vector(fig, figs_dir / "fig_4_2_throughput_and_errors")

    if not run_metrics.empty:
        rm = run_metrics.copy()
        rm["platform_norm"] = [normalize_platform(p) for p in rm["platform"]]
        rm["platform_label"] = rm["platform_norm"].map(PLATFORM_LABELS).fillna(rm["platform_label"])

        cold_grp = (
            rm[rm["cold_starts"] > 0]
            .groupby(["platform_label", "run"], dropna=False)["cold_starts"]
            .sum()
            .unstack(fill_value=0)
        )
        if not cold_grp.empty:
            fig, ax = plt.subplots(figsize=(9.0, 4.8))
            cold_grp.plot(kind="bar", ax=ax, width=0.72)
            ax.set_title("Erfasste Cold Starts je Plattform und Run")
            ax.set_ylabel("Anzahl Cold Starts")
            ax.set_xlabel("Plattform")
            ax.tick_params(axis="x", rotation=18)
            for lbl in ax.get_xticklabels():
                lbl.set_ha("right")
            ax.legend(title="Run")
            _save_vector(fig, figs_dir / "fig_4_3_cold_starts_by_run")

    # Vorlage für Kapitel 4.4 (Kosten pro 1 Mio. Requests & Break-Even)
    cost_rows: list[dict[str, object]] = []
    for plat_key, plat_lbl in PLATFORM_LABELS.items():
        for sc in SCENARIO_ORDER:
            rps_med = np.nan
            if not cross_summary.empty:
                cs = cross_summary.copy()
                cs["platform_norm"] = [normalize_platform(p) for p in cs["platform"]]
                cs["scenario_norm"] = [normalize_scenario(s) for s in cs["scenario"]]
                sub = cs[(cs["platform_norm"] == plat_key) & (cs["scenario_norm"] == sc)]
                if not sub.empty and pd.notna(sub["rps_median"].iloc[0]):
                    rps_med = float(sub["rps_median"].iloc[0])

            cost_rows.append({
                "platform": plat_key,
                "platform_label": plat_lbl,
                "scenario": sc,
                "rps_median": rps_med,
                "fixed_cost_per_hour_eur": np.nan,
                "variable_cost_per_1m_req_eur": np.nan,
                "total_cost_per_1m_req_eur_todo": np.nan,
                "break_even_requests_todo": np.nan,
            })

    pd.DataFrame(cost_rows).to_csv(tables_dir / "cost_break_even_template.csv", index=False)