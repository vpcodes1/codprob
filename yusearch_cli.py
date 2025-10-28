"""Command line interface for generating Yusearch prospect reports."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Optional

from yusearch.reporting import ReportGenerator, ReportInputs


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate AI-assisted prospect research reports.")
    parser.add_argument("company", help="Company name to research")
    parser.add_argument("--company-url", dest="company_url", help="Public website to scrape", default=None)
    parser.add_argument("--person", dest="personal_name", help="Primary prospect name", default=None)
    parser.add_argument(
        "--format",
        choices=["markdown", "json"],
        default="markdown",
        help="Output format. Defaults to markdown.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Optional path to write the report instead of printing to stdout.",
    )
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    generator = ReportGenerator()
    report = generator.generate(
        ReportInputs(
            company_name=args.company,
            company_url=args.company_url,
            personal_name=args.personal_name,
        )
    )

    if args.format == "json":
        payload = json.dumps(report.__dict__, indent=2)
    else:
        payload = report.to_markdown()

    if args.output:
        args.output.write_text(payload, encoding="utf-8")
    else:
        print(payload)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
