from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from data_loader import PLATFORM_LABELS, SCENARIO_ORDER


def _compute_rps(grp: pd.DataFrame) -> float:
    ts = grp["timestamp"].dropna()
    if len(ts) < 2:
        return np.nan
    span_sec = (ts.max() - ts.min()).total_seconds()
    return round(len(grp) / span_sec, 2) if span_sec > 0 else np.nan


def build_run_metrics(df: pd.DataFrame) -> pd.DataFrame:
    group_cols = ["run", "platform", "platform_label", "scenario", "record_type"]
    rows: list[dict[str, object]] = []

    for keys, grp in df.groupby(group_cols, dropna=False):
        if not isinstance(keys, tuple):
            keys = (keys,)
        row = dict(zip(group_cols, keys))
        dur = grp["duration_ms"].dropna()
        dbc = grp["db_connect_ms"].dropna()
        dbq = grp["db_query_ms"].dropna()
        cold = grp["cold_start"].dropna()

        row.update({
            "rows": int(len(grp)),
            "rps": _compute_rps(grp),
            "errors": int(grp["is_error"].sum()),
            "error_rate_pct": round(float(grp["is_error"].mean() * 100), 3),
            "rate_429_pct": round(float(grp["is_429"].mean() * 100), 3),
            "rate_5xx_pct": round(float(grp["is_5xx"].mean() * 100), 3),
            "p50_ms": round(float(np.percentile(dur, 50)), 2) if len(dur) else np.nan,
            "p95_ms": round(float(np.percentile(dur, 95)), 2) if len(dur) else np.nan,
            "p99_ms": round(float(np.percentile(dur, 99)), 2) if len(dur) else np.nan,
            "max_ms": round(float(dur.max()), 2) if len(dur) else np.nan,
            "cold_starts": int(cold.sum()) if len(cold) else 0,
            "db_connect_mean_ms": round(float(dbc.mean()), 2) if len(dbc) else np.nan,
            "db_query_mean_ms": round(float(dbq.mean()), 2) if len(dbq) else np.nan,
        })
        rows.append(row)

    out = pd.DataFrame(rows)
    out["scenario_order"] = out["scenario"].map({s: i for i, s in enumerate(SCENARIO_ORDER)}).fillna(99)
    out["platform_order"] = out["platform"].map({k: i for i, k in enumerate(PLATFORM_LABELS)}).fillna(99)
    return (
        out.sort_values(["run", "platform_order", "scenario_order", "record_type"])
        .drop(columns=["scenario_order", "platform_order"])
        .reset_index(drop=True)
    )


def build_cross_run_summary(run_metrics: pd.DataFrame) -> pd.DataFrame:
    k6_m = run_metrics[run_metrics["record_type"] == "k6_request"]
    if k6_m.empty:
        return pd.DataFrame()

    agg_cols = ["rps", "error_rate_pct", "rate_429_pct", "rate_5xx_pct", "p50_ms", "p95_ms", "p99_ms"]
    grouped = k6_m.groupby(["platform", "platform_label", "scenario"], dropna=False)[agg_cols].agg(["mean", "median"])
    grouped.columns = [f"{col}_{stat}" for col, stat in grouped.columns]
    out = grouped.reset_index().round(2)

    out["scenario_order"] = out["scenario"].map({s: i for i, s in enumerate(SCENARIO_ORDER)}).fillna(99)
    out["platform_order"] = out["platform"].map({k: i for i, k in enumerate(PLATFORM_LABELS)}).fillna(99)
    return (
        out.sort_values(["platform_order", "scenario_order"])
        .drop(columns=["scenario_order", "platform_order"])
        .reset_index(drop=True)
    )


def build_request_vs_logs(df: pd.DataFrame) -> pd.DataFrame:
    k6_cnt = (
        df[df["record_type"] == "k6_request"]
        .groupby(["run", "platform", "platform_label", "scenario"], dropna=False)
        .size()
        .reset_index(name="k6_requests")
    )
    log_cnt = (
        df[df["record_type"] == "request_completed"]
        .groupby(["run", "platform", "platform_label", "scenario"], dropna=False)
        .size()
        .reset_index(name="backend_completed_logs")
    )
    cmp = pd.merge(k6_cnt, log_cnt, on=["run", "platform", "platform_label", "scenario"], how="outer")
    cmp["k6_requests"] = cmp["k6_requests"].fillna(0).astype(int)
    cmp["backend_completed_logs"] = cmp["backend_completed_logs"].fillna(0).astype(int)
    cmp["delta_k6_minus_logs"] = cmp["k6_requests"] - cmp["backend_completed_logs"]

    cmp["scenario_order"] = cmp["scenario"].map({s: i for i, s in enumerate(SCENARIO_ORDER)}).fillna(99)
    cmp["platform_order"] = cmp["platform"].map({k: i for i, k in enumerate(PLATFORM_LABELS)}).fillna(99)
    return (
        cmp.sort_values(["run", "platform_order", "scenario_order"])
        .drop(columns=["scenario_order", "platform_order"])
        .reset_index(drop=True)
    )


def export_all_tables(df: pd.DataFrame, out_dir: Path) -> dict[str, pd.DataFrame]:
    tables_dir = out_dir / "tables"
    tables_dir.mkdir(parents=True, exist_ok=True)

    run_metrics = build_run_metrics(df)
    cross_summary = build_cross_run_summary(run_metrics)
    req_vs_logs = build_request_vs_logs(df)

    run_metrics.to_csv(tables_dir / "metrics_per_run.csv", index=False)
    cross_summary.to_csv(tables_dir / "summary_across_runs.csv", index=False)
    req_vs_logs.to_csv(tables_dir / "request_vs_logs_comparison.csv", index=False)

    err_df = df[df["is_error"]]
    errors_tbl = pd.DataFrame()
    if not err_df.empty:
        errors_tbl = (
            err_df.groupby(
                ["run", "platform_label", "scenario", "record_type", "status", "error_code", "error_message"],
                dropna=False,
            )
            .size()
            .reset_index(name="count")
            .sort_values("count", ascending=False)
            .reset_index(drop=True)
        )
        errors_tbl.to_csv(tables_dir / "errors_breakdown.csv", index=False)

    md_parts = [
        "# Kennzahlen-Tabellen für Bachelorarbeit & Anhang\n",
        "## Aggregierte k6-Kennzahlen über Runs (Mittelwert / Median)\n",
        cross_summary.to_markdown(index=False) if not cross_summary.empty else "_Keine k6-Daten vorhanden._",
        "\n\n## Request- vs. Backend-Log-Abgleich je Run\n",
        req_vs_logs.to_markdown(index=False) if not req_vs_logs.empty else "_Keine Vergleichsdaten vorhanden._",
        "\n\n## Fehleraufschlüsselung\n",
        errors_tbl.to_markdown(index=False) if not errors_tbl.empty else "_Keine Fehler erfasst._",
        "\n\n## Detailkennwerte je Run, Plattform, Szenario und Record-Typ\n",
        run_metrics.to_markdown(index=False),
    ]
    (tables_dir / "appendix_tables.md").write_text("\n".join(md_parts), encoding="utf-8")

    tex_parts = [
        "% Automatisch erzeugte Tabellen für Anhang / Kapitel 4",
        cross_summary.to_latex(
            index=False,
            float_format="%.2f",
            caption="Aggregierte k6-Kennzahlen je Plattform und Szenario",
            label="tab:summary_runs",
        )
        if not cross_summary.empty
        else "",
        req_vs_logs.to_latex(
            index=False,
            caption="Abgleich von k6-Requests und Backend-Logs je Run",
            label="tab:request_vs_logs",
        )
        if not req_vs_logs.empty
        else "",
    ]
    (tables_dir / "appendix_tables.tex").write_text("\n\n".join(p for p in tex_parts if p), encoding="utf-8")

    return {
        "run_metrics": run_metrics,
        "cross_summary": cross_summary,
        "req_vs_logs": req_vs_logs,
        "errors_tbl": errors_tbl,
    }