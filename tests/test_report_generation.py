from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Dict

import pytest

from yusearch.conversation import ConversationDesigner
from yusearch.models import ProspectReport, WebPageInsights, WikipediaSummary
from yusearch.reporting import ReportGenerator, ReportInputs
from yusearch.wikipedia import WikipediaClientError


@dataclass
class StubWiki:
    payloads: Dict[str, WikipediaSummary]

    def fetch_summary(self, topic: str) -> WikipediaSummary:
        return self.payloads[topic]


@dataclass
class StubScraper:
    page: WebPageInsights | None

    def scrape(self, url: str) -> WebPageInsights | None:
        if not self.page:
            raise RuntimeError("no page")
        return self.page


class DeterministicConversationDesigner(ConversationDesigner):
    def starters(self, company, personal=None, web=None, limit=3):  # type: ignore[override]
        return ["starter 1", "starter 2"][:limit]

    def discovery_questions(self, company, web=None, limit=3):  # type: ignore[override]
        return ["question 1", "question 2"][:limit]


def sample_summary(title: str, extract: str, description: str = "") -> WikipediaSummary:
    return WikipediaSummary(
        title=title,
        description=description or None,
        summary=extract,
        url=f"https://example.com/{title}",
        key_facts=["Fact A", "Fact B"],
    )


def test_report_generation_combines_sources():
    wiki = StubWiki(
        {
            "Acme": sample_summary("Acme", "Acme builds rockets. The company is growing quickly."),
            "Jane Doe": sample_summary("Jane Doe", "Jane leads strategy. She joined in 2020."),
        }
    )
    scraper = StubScraper(
        WebPageInsights(
            url="https://acme.test",
            title="Acme Corporation",
            headings=["New sustainability initiatives", "Hiring push"],
            summary="Acme focuses on reusable rockets.",
            paragraphs=["Acme focuses on reusable rockets."]
        )
    )

    generator = ReportGenerator(
        wikipedia_client=wiki,
        web_scraper=scraper,
        conversation_designer=DeterministicConversationDesigner(),
    )

    report = generator.generate(ReportInputs(company_name="Acme", company_url="https://acme.test", personal_name="Jane Doe"))

    assert isinstance(report, ProspectReport)
    assert report.company_name == "Acme"
    assert "Acme builds rockets" in report.company_overview
    assert report.company_highlights[0] == "Fact A"
    assert "sustainability" in " ".join(report.company_highlights).lower()
    assert report.personal_name == "Jane Doe"
    assert report.conversation_starters == ["starter 1", "starter 2"]
    assert report.recommended_questions == ["question 1", "question 2"]


def test_markdown_export_contains_sections():
    report = ProspectReport(
        company_name="Acme",
        company_overview="Acme builds rockets.",
        company_description="Rocket pioneer",
        company_url="https://acme.test",
        company_highlights=["Fact A", "Fact B"],
        personal_name="Jane Doe",
        personal_background="Experienced leader",
        conversation_starters=["starter"],
        recommended_questions=["question"],
    )

    markdown = report.to_markdown()
    assert "# Prospect Report: Acme" in markdown
    assert "## Company Overview" in markdown
    assert "## Prospect: Jane Doe" in markdown
    assert "- starter" in markdown
    assert markdown.endswith("\n")


def test_cli_json_output(tmp_path, monkeypatch):
    wiki = StubWiki({"Acme": sample_summary("Acme", "Acme builds rockets.")})
    scraper = StubScraper(None)

    generator = ReportGenerator(
        wikipedia_client=wiki,
        web_scraper=scraper,
        conversation_designer=DeterministicConversationDesigner(),
    )

    class StubReportGenerator:
        def __init__(self):
            pass

        def generate(self, inputs):
            return generator.generate(inputs)

    monkeypatch.setattr("yusearch_cli.ReportGenerator", StubReportGenerator)

    from yusearch_cli import main

    output_file = tmp_path / "report.json"
    exit_code = main(["Acme", "--format", "json", "--output", str(output_file)])
    assert exit_code == 0

    payload = json.loads(output_file.read_text())
    assert payload["company_name"] == "Acme"


def test_generator_falls_back_when_wikipedia_unavailable():
    class ErrorWiki:
        def fetch_summary(self, topic: str):  # pragma: no cover - runtime expectation
            raise WikipediaClientError("offline")

    generator = ReportGenerator(
        wikipedia_client=ErrorWiki(),
        web_scraper=StubScraper(None),
        conversation_designer=DeterministicConversationDesigner(),
    )

    report = generator.generate(ReportInputs(company_name="Fallback Corp"))

    assert "Fallback Corp" in report.company_overview
    assert report.company_highlights[0].startswith("Fallback Corp requires")
