"""Generate conversation starters and discovery questions from research."""

from __future__ import annotations

from typing import Iterable, List, Optional

from .models import WebPageInsights, WikipediaSummary
from .utils.text import split_sentences, unique_everseen


def _candidate_sentences(*texts: Optional[str]) -> List[str]:
    sentences: List[str] = []
    for text in texts:
        if not text:
            continue
        sentences.extend(split_sentences(text))
    return sentences


class ConversationDesigner:
    """Produce human-friendly bullets based on available insights."""

    def starters(
        self,
        company: WikipediaSummary,
        personal: Optional[WikipediaSummary] = None,
        web: Optional[WebPageInsights] = None,
        limit: int = 3,
    ) -> List[str]:
        """Return conversation starters tailored to the collected insights."""

        topics: List[str] = []
        topics.extend(company.key_facts)
        if web:
            topics.extend(web.headings[:3])
            if web.summary:
                topics.extend(_candidate_sentences(web.summary))
        if personal:
            topics.extend(personal.key_facts)

        starters = [
            f"I noticed {topic.rstrip('.')} — how is that shaping your current priorities?"
            for topic in topics
        ]
        return unique_everseen(starters)[:limit]

    def discovery_questions(
        self,
        company: WikipediaSummary,
        web: Optional[WebPageInsights] = None,
        limit: int = 3,
    ) -> List[str]:
        """Suggest follow-up questions to deepen the conversation."""

        sentences = _candidate_sentences(company.summary, web.summary if web else None)
        prompts = []
        for sentence in sentences:
            base = sentence.rstrip(".?")
            prompts.append(f"What prompted {base.lower()}?")
            prompts.append(f"How are you measuring success around {base.lower()}?")

        fallback = [
            "What initiatives are top of mind for you this quarter?",
            "Where do you see the biggest opportunity for operational improvement?",
            "How does your team evaluate new partnerships?",
        ]
        prompts.extend(fallback)
        return unique_everseen(prompts)[:limit]
