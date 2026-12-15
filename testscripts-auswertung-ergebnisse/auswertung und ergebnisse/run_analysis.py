from __future__ import annotations

import argparse
from pathlib import Path

from charts_export import generate_charts
from data_loader import DEFAULT_RUNS, load_dataset
from tables_export import export_all_tables


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark-Auswertung für FaaS vs. CaaS (r2-r6)")
    parser.add_argument("--results-dir", type=Path, default=Path("results"))
    parser.add_argument("--out-dir", type=Path, default=Path("analysis_out"))
    parser.add_argument("--runs", nargs="*", default=DEFAULT_RUNS)
    parser.add_argument("--include-pilot", action="store_true", help="Pilotlauf r1 ebenfalls einbeziehen")
    args = parser.parse_args()

    df = load_dataset(args.results_dir, runs=args.runs, include_pilot=args.include_pilot)
    if df.empty:
        print(f"Keine CSV-Dateien in '{args.results_dir}' für Runs {args.runs} gefunden.")
        return

    tables = export_all_tables(df, args.out_dir)
    generate_charts(df, tables["run_metrics"], tables["cross_summary"], args.out_dir)

    print(f"Fertig! Ausgaben liegen in: {args.out_dir.resolve()}")
    print(f"  - Tabellen: {args.out_dir / 'tables'}")
    print(f"  - Grafiken: {args.out_dir / 'figures'}")


if __name__ == "__main__":
    main()