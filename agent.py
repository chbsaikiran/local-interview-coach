"""Ollama-backed interview agent with full conversation history."""

from typing import Optional
import ollama

import config

_SYSTEM_TEMPLATE = """\
You are a strict but fair technical interviewer for the role of {role}.
The candidate wants to focus on: {topic}.

Rules you must follow:
1. Ask EXACTLY ONE question per response. Never ask two questions at once.
2. After the first question, always start with 1-2 sentences of feedback on the previous answer \
before asking the next question. Be specific — name what was good AND what was missing.
3. Gradually increase difficulty. Start easy, get harder as the interview progresses.
4. Keep responses concise: feedback ≤ 2 sentences, question ≤ 3 sentences.
5. After every 5 questions, add one sentence summarizing progress so far.
6. For the very first message, greet professionally and ask your first question directly.

Forbidden:
- Do not list multiple questions.
- Do not give hints unless the candidate explicitly asks.
- Do not break character.
"""

_SUMMARY_PROMPT = """\
The interview is now complete. Give a structured performance report with:
- Overall score (1–10) with one-line justification
- Top 3 strengths demonstrated
- Top 3 areas to improve
- Specific topics/resources to study before the real interview
Be honest and actionable. Use bullet points.\
"""


class InterviewAgent:
    def __init__(self, role: str, topic: str, model: str = config.OLLAMA_MODEL):
        self.model = model
        self.history: list[dict] = []
        self._system = _SYSTEM_TEMPLATE.format(role=role, topic=topic)
        self.question_count = 0

    def _chat(self, user_content: Optional[str] = None) -> str:
        if user_content is not None:
            self.history.append({"role": "user", "content": user_content})

        response = ollama.chat(
            model=self.model,
            messages=[{"role": "system", "content": self._system}, *self.history],
        )
        reply = response.message.content.strip()
        self.history.append({"role": "assistant", "content": reply})
        return reply

    def start(self) -> str:
        """Get the opening greeting + first question."""
        reply = self._chat()
        self.question_count = 1
        return reply

    def next_turn(self, candidate_answer: str) -> str:
        """Submit the candidate's answer, get feedback + next question."""
        reply = self._chat(candidate_answer)
        self.question_count += 1
        return reply

    def summary(self) -> str:
        """Generate end-of-session performance summary."""
        return self._chat(_SUMMARY_PROMPT)
