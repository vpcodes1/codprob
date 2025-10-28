# Yusearch Prospect Intelligence Prototype

This repository now contains a minimal AI-assisted research workflow that turns a
company name (and optionally a target person + public website) into a structured
prospect report.

## Features

- Pulls structured background data from the Wikipedia REST API without external
  dependencies.
- Optionally scrapes the prospect's public website to extract headings and key
  talking points using Python's built-in HTML parser.
- Synthesizes conversation starters and discovery questions tailored to the
  gathered insights.
- Exposes a command line interface capable of exporting Markdown or JSON
  reports.
- Provides offline-friendly fallbacks when the Wikipedia API cannot be reached
  (common inside restricted sandboxes).

## Usage

```bash
python yusearch_cli.py "Acme Corporation" --company-url https://www.example.com --person "Jane Doe"
```

Use `--format json` to export structured data or `--output` to save the report
instead of printing it to stdout.

## Tests

```bash
pytest
```
