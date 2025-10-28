"""Core dataclasses used throughout the Yusearch research pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class WikipediaSummary:
    """Structured data extracted from the Wikipedia REST API."""

    title: str
    description: Optional[str]
    summary: str
    url: str
    key_facts: List[str] = field(default_factory=list)


@dataclass
class WebPageInsights:
    """Highlights gathered by scraping a public web page."""

    url: str
    title: Optional[str]
    headings: List[str] = field(default_factory=list)
    summary: Optional[str] = None
    paragraphs: List[str] = field(default_factory=list)


@dataclass
class ProspectReport:
    """Final deliverable consumed by end-users."""

    company_name: str
    company_overview: str
    company_description: Optional[str]
    company_url: Optional[str]
    company_highlights: List[str]
    personal_name: Optional[str]
    personal_background: Optional[str]
    conversation_starters: List[str]
    recommended_questions: List[str]

    def to_markdown(self) -> str:
        """Render the report as a Markdown document."""

        sections = [f"# Prospect Report: {self.company_name}\n"]

        sections.append("## Company Overview")
        overview = self.company_overview.strip()
        if self.company_description:
            overview += f"\n\n_{self.company_description.strip()}_"
        if self.company_url:
            overview += f"\n\nWebsite: {self.company_url}"
        sections.append(overview)

        if self.company_highlights:
            sections.append("### Highlights")
            sections.append("\n".join(f"- {highlight}" for highlight in self.company_highlights))

        if self.personal_name and self.personal_background:
            sections.append(f"## Prospect: {self.personal_name}")
            sections.append(self.personal_background.strip())

        if self.conversation_starters:
            sections.append("## Conversation Starters")
            sections.append("\n".join(f"- {starter}" for starter in self.conversation_starters))

        if self.recommended_questions:
            sections.append("## Recommended Questions")
            sections.append("\n".join(f"- {question}" for question in self.recommended_questions))

        return "\n\n".join(sections).strip() + "\n"
