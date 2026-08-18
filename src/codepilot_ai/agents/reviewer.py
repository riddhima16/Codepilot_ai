from google import genai

from codepilot_ai.agents.base import BaseAgent
from codepilot_ai.config import GEMINI_API_KEY
from codepilot_ai.models.task import Task, TaskStatus


class ReviewerAgent(BaseAgent):

    def __init__(self):
        self.client = genai.Client(api_key=GEMINI_API_KEY)

    def run(self, task: Task) -> Task:
        task.status = TaskStatus.REVIEWING

        prompt = f"""
You are a senior software engineer performing an automated code review.

Repository: {task.repository}
Issue #{task.issue_number}

Original issue:
{task.description}

Implementation plan:
{task.plan}

Proposed code changes:
{task.code_changes}

Review the proposed implementation.

Check for:
1. Correctness and bugs
2. Security vulnerabilities
3. Performance problems
4. Maintainability and design issues
5. Missing or inadequate tests

For every finding, provide:
- Severity: CRITICAL, HIGH, MEDIUM, or LOW
- File/component
- Problem
- Recommended fix

If there are no issues, clearly state that the implementation is acceptable.
"""

        interaction = self.client.interactions.create(
            model="gemini-3.6-flash",
            input=prompt,
        )

        task.review_result = interaction.output_text
        task.status = TaskStatus.TESTING

        return task