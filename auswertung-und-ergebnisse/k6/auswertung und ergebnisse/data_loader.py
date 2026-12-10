from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

DEFAULT_RUNS = ["r2", "r3", "r4", "r5", "r6"]

PLATFORM_LABELS = {
    "aws-lambda": "AWS Lambda",
    "aws-fargate": "AWS Fargate",
    "azure-fn": "Azure Function App",
    "azure-ca": "Azure Container App",
}

PLATFORM_ALIASES = {
    "aws-lambda": "aws-lambda",
    "aws_lambda": "aws-lambda",
    "lambda": "aws-lambda",
    "aws-fargate": "aws-fargate",
    "aws_fargate": "aws-fargate",
    "fargate": "aws-fargate",
    "azure-fn": "azure-fn",
    "azure_fn": "azure-fn",
    "azure-functions": "azure-fn",
    "azure_functions": "azure-fn",
    "functions": "azure-fn",
    "fn": "azure-fn",
    "azure-ca": "azure-ca",
    "azure_ca": "azure-ca",
    "azure-container-apps": "azure-ca",
    "container-apps": "azure-ca",
    "container_apps": "azure-ca",
    "ca": "azure-ca",
}

SCENARIO_ORDER = ["ramp-up", "soak", "spike"]


def normalize_platform(value: Any, fallback: str | None = None) -> str:
    raw = str(value).strip().lower() if value is not None and pd.notna(value) else ""
    if raw in PLATFORM_ALIASES:
        return PLATFORM_ALIASES[raw]
    for token, norm in (
        ("fargate", "aws-fargate"),
        ("lambda", "aws-lambda"),
        ("container", "azure-ca"),
        ("function", "azure-fn"),
    ):
        if token in raw:
            return norm
    if fallback:
        fb_norm = normalize_platform(fallback, fallback=None)
        if fb_norm != "unknown":
            return fb_norm
    return raw if raw else "unknown"


def normalize_scenario(value: Any, fallback: str | None = None) -> str:
    raw = str(value).strip().lower() if value is not None and pd.notna(value) else ""
    for token, norm in (
        ("ramp-up", "ramp-up"),
        ("ramp_up", "ramp-up"),
        ("ramp", "ramp-up"),
        ("soak", "soak"),
        ("spike", "spike"),
    ):
        if token in raw:
            return norm
    if fallback:
        fb = str(fallback).strip().lower()
        for token, norm in (
            ("ramp-up", "ramp-up"),
            ("ramp_up", "ramp-up"),
            ("ramp", "ramp-up"),
            ("soak", "soak"),
            ("spike", "spike"),
        ):
            if token in fb:
                return norm
    return "unspecified"


def parse_float_series(series: pd.Series | None, index: pd.Index) -> pd.Series:
    if series is None:
        return pd.Series(np.nan, index=index, dtype="float64")
    if pd.api.types.is_numeric_dtype(series):
        return pd.to_numeric(series, errors="coerce")
    cleaned = series.astype(str).str.strip().str.replace(",", ".", regex=False)
    return pd.to_numeric(cleaned, errors="coerce")


def extract_json_dict(text: Any) -> dict[str, Any] | None:
    if not isinstance(text, str) or not text.strip():
        return None
    s = text.strip()

    if "\t" in s:
        for part in reversed(s.split("\t")):
            p = part.strip()
            if p.startswith("{"):
                try:
                    obj = json.loads(p)
                    if isinstance(obj, dict):
                        return obj
                except json.JSONDecodeError:
                    pass

    if s.startswith("{"):
        try:
            obj = json.loads(s)
            return obj if isinstance(obj, dict) else None
        except json.JSONDecodeError:
            pass

    match = re.search(r"(\{.*\})", s, flags=re.DOTALL)
    if match:
        try:
            obj = json.loads(match.group(1))
            return obj if isinstance(obj, dict) else None
        except json.JSONDecodeError:
            return None
    return None


def infer_metadata(path: Path, results_root: Path) -> tuple[str | None, str | None, str | None]:
    rel_parts = [p.lower() for p in path.relative_to(results_root).parts]
    name = path.stem.lower()

    run = next((p for p in rel_parts if re.fullmatch(r"r[1-9]", p)), None)
    if not run:
        m = re.search(r"\b(r[1-9])\b", re.sub(r"[-_]+", " ", name))
        run = m.group(1) if m else None

    platform = None
    if "fargate" in name or "fargate" in rel_parts:
        platform = "aws-fargate"
    elif "lambda" in name or "lambda" in rel_parts:
        platform = "aws-lambda"
    elif re.search(r"(^|[-_])ca($|[-_])", name) or "ca" in rel_parts:
        platform = "azure-ca"
    elif re.search(r"(^|[-_])fn($|[-_])", name) or "fn" in rel_parts:
        platform = "azure-fn"

    scenario = normalize_scenario(name, fallback=None)
    if scenario == "unspecified":
        scenario = None

    return platform, run, scenario


def _load_k6_file(path: Path, results_root: Path) -> pd.DataFrame:
    df = pd.read_csv(path, low_memory=False)
    df = df.rename(columns={c: "ok" for c in df.columns if c.startswith("ok")})
    p_meta, r_meta, s_meta = infer_metadata(path, results_root)

    ts = pd.to_datetime(df.get("timestamp_iso"), utc=True, errors="coerce")
    status = pd.to_numeric(df.get("status"), errors="coerce")
    dur = parse_float_series(df.get("duration_ms"), df.index)
    wait = parse_float_series(df.get("waiting_ms"), df.index)

    scen_raw = df["scenario"] if "scenario" in df.columns else pd.Series(s_meta, index=df.index)
    scen_norm = [normalize_scenario(v, fallback=s_meta) for v in scen_raw]
    plat_norm = normalize_platform(
        p_meta,
        fallback=df["run_id"].iloc[0] if "run_id" in df.columns and len(df) else None,
    )

    is_err = status.ge(400).fillna(False)
    err_code = pd.Series(
        np.where(is_err, "HTTP_" + status.fillna(0).astype(int).astype(str), None),
        index=df.index,
        dtype="object",
    )
    err_msg = pd.Series(
        np.where(
            status.eq(429),
            "Too Many Requests (Throttling)",
            np.where(status.ge(500), "Server Error (5xx)", np.where(is_err, "HTTP Error (>=400)", None)),
        ),
        index=df.index,
        dtype="object",
    )

    return pd.DataFrame({
        "source_file": str(path.relative_to(results_root)),
        "source_kind": "k6",
        "record_type": "k6_request",
        "timestamp": ts,
        "run": r_meta,
        "platform": plat_norm,
        "scenario": scen_norm,
        "status": status,
        "duration_ms": dur,
        "waiting_ms": wait,
        "cold_start": np.nan,
        "db_connect_ms": np.nan,
        "db_query_ms": np.nan,
        "error_code": err_code,
        "error_message": err_msg,
        "is_error": is_err,
        "is_429": status.eq(429).fillna(False),
        "is_5xx": status.ge(500).fillna(False),
    })


def _load_log_file(path: Path, results_root: Path) -> pd.DataFrame:
    df = pd.read_csv(path, low_memory=False)
    p_meta, r_meta, s_meta = infer_metadata(path, results_root)

    ts = pd.Series(pd.NaT, index=df.index, dtype="datetime64[ns, UTC]")
    for col in ("TimeGenerated", "timestamp", "ts"):
        if col in df.columns:
            num = pd.to_numeric(df[col], errors="coerce")
            if num.notna().sum() > len(df) * 0.5:
                ts = pd.to_datetime(num, unit="ms", utc=True, errors="coerce")
            else:
                ts = pd.to_datetime(df[col], utc=True, errors="coerce")
            break

    msg_col = next((c for c in ("message", "Message") if c in df.columns), None)
    msgs = df[msg_col].astype(str) if msg_col else pd.Series("", index=df.index)

    sev_col = next((c for c in ("severityLevel", "SeverityLevel", "level", "Level") if c in df.columns), None)
    sev_series = df[sev_col] if sev_col else pd.Series(np.nan, index=df.index)

    parsed_dicts = [extract_json_dict(m) or {} for m in msgs]
    norm_df = pd.json_normalize(parsed_dicts) if parsed_dicts else pd.DataFrame(index=df.index)

    def col_or_na(key: str) -> pd.Series:
        return norm_df[key] if key in norm_df.columns else pd.Series(np.nan, index=df.index)

    run_id_s = col_or_na("runId").combine_first(col_or_na("run_id"))
    if r_meta is not None:
        run_s = pd.Series(r_meta, index=df.index, dtype="object")
    else:
        run_s = run_id_s.astype(str).str.extract(r"(r[1-9])", expand=False)

    plat_raw = col_or_na("platform")
    plat_s = pd.Series(
        [normalize_platform(v, fallback=p_meta) for v in plat_raw],
        index=df.index,
        dtype="object",
    )

    scen_s = pd.Series(
        [normalize_scenario(s_meta, fallback=rid) for rid in run_id_s],
        index=df.index,
        dtype="object",
    )

    cold_s = col_or_na("coldStart").combine_first(col_or_na("coldstart"))
    cold_bool = cold_s.astype(str).str.strip().str.lower().map({"true": True, "false": False, "1": True, "0": False})

    status_s = pd.to_numeric(col_or_na("status"), errors="coerce")
    dur_s = parse_float_series(col_or_na("durationMs"), df.index)
    report_mask = msgs.str.startswith("REPORT ")
    if report_mask.any():
        rep_dur = msgs[report_mask].str.extract(r"Duration:\s*([0-9.]+)\s*ms", expand=False)
        dur_s.loc[report_mask] = parse_float_series(rep_dur, msgs.index[report_mask])

    err_code_s = col_or_na("errorCode").combine_first(col_or_na("error_code")).astype("object")
    err_msg_s = col_or_na("errorMessage").combine_first(col_or_na("error_message")).astype("object")
    event_s = col_or_na("event")
    level_s = col_or_na("level").astype(str).str.lower()
    sev_str = sev_series.astype(str).str.strip()

    rec_type_s = event_s.copy()
    rec_type_s = rec_type_s.where(
        rec_type_s.notna(),
        np.where(
            msgs.str.startswith("REPORT "),
            "lambda_report",
            np.where(
                msgs.str.startswith("START "),
                "lambda_start",
                np.where(msgs.str.startswith("END "), "lambda_end", "log"),
            ),
        ),
    )

    is_err = (
        err_code_s.notna()
        | err_msg_s.notna()
        | event_s.eq("db_operation_failed")
        | level_s.isin(["error", "err", "fatal", "critical"])
        | sev_str.isin(["3", "4", "Error", "Critical"])
        | status_s.ge(400).fillna(False)
    )

    err_code_fallback = pd.Series(
        np.where(
            status_s.ge(400).fillna(False),
            "HTTP_" + status_s.fillna(0).astype(int).astype(str),
            None,
        ),
        index=df.index,
        dtype="object",
    )
    err_code_clean = err_code_s.where(err_code_s.notna(), err_code_fallback)

    err_msg_fallback = pd.Series(
        np.where(event_s.eq("db_operation_failed"), "DB operation failed", None),
        index=df.index,
        dtype="object",
    )
    err_msg_clean = err_msg_s.where(err_msg_s.notna(), err_msg_fallback)

    return pd.DataFrame({
        "source_file": str(path.relative_to(results_root)),
        "source_kind": "log",
        "record_type": rec_type_s.astype(str),
        "timestamp": ts,
        "run": run_s,
        "platform": plat_s,
        "scenario": scen_s,
        "status": status_s,
        "duration_ms": dur_s,
        "waiting_ms": np.nan,
        "cold_start": cold_bool,
        "db_connect_ms": parse_float_series(col_or_na("dbConnectMs"), df.index),
        "db_query_ms": parse_float_series(col_or_na("dbQueryMs"), df.index),
        "error_code": err_code_clean,
        "error_message": err_msg_clean,
        "is_error": is_err,
        "is_429": status_s.eq(429).fillna(False),
        "is_5xx": status_s.ge(500).fillna(False),
    })


def assign_log_scenarios_from_k6_windows(df: pd.DataFrame) -> pd.DataFrame:
    """Ordnet Log-Einträge ohne Szenario anhand der k6-Zeitfenster (Run + Plattform) zu."""
    if df.empty or "scenario" not in df.columns or "timestamp" not in df.columns:
        return df

    out = df.copy()
    k6_valid = out[
        (out["record_type"] == "k6_request")
        & out["timestamp"].notna()
        & out["scenario"].isin(SCENARIO_ORDER)
    ]
    if k6_valid.empty:
        return out

    windows = (
        k6_valid.groupby(["run", "platform", "scenario"], dropna=False)["timestamp"]
        .agg(start_ts="min", end_ts="max")
        .reset_index()
    )

    unspec_mask = out["scenario"].eq("unspecified") & out["timestamp"].notna()
    if not unspec_mask.any():
        return out

    for _, w in windows.iterrows():
        match_mask = (
            unspec_mask
            & out["run"].eq(w["run"])
            & out["platform"].eq(w["platform"])
            & out["timestamp"].ge(w["start_ts"] - pd.Timedelta(seconds=2))
            & out["timestamp"].le(w["end_ts"] + pd.Timedelta(seconds=2))
        )
        if match_mask.any():
            out.loc[match_mask, "scenario"] = w["scenario"]

    return out


def load_dataset(results_dir: Path, runs: list[str] | None = None, include_pilot: bool = False) -> pd.DataFrame:
    target_runs = list(runs) if runs else list(DEFAULT_RUNS)
    if include_pilot and "r1" not in target_runs:
        target_runs = ["r1", *target_runs]

    frames: list[pd.DataFrame] = []
    for run_name in target_runs:
        run_path = results_dir / run_name
        if not run_path.exists():
            continue
        for csv_path in sorted(run_path.rglob("*.csv")):
            if csv_path.name.startswith("requests_"):
                frames.append(_load_k6_file(csv_path, results_dir))
            else:
                frames.append(_load_log_file(csv_path, results_dir))

    if not frames:
        return pd.DataFrame()

    full = pd.concat(frames, ignore_index=True)
    full["platform"] = [normalize_platform(p) for p in full["platform"]]
    full["scenario"] = [normalize_scenario(s) for s in full["scenario"]]
    full = assign_log_scenarios_from_k6_windows(full)
    full["platform_label"] = full["platform"].map(PLATFORM_LABELS).fillna(full["platform"])
    return full