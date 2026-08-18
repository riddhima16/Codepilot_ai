from google import genai

from codepilot_ai.agents.base import BaseAgent
from codepilot_ai.config import GEMINI_API_KEY
from codepilot_ai.models.task import Task, TaskStatus


class TesterAgent(BaseAgent):

    def __init__(self):
        self.client = genai.Client(api_key=GEMINI_API_KEY)

    def run(self, task: Task) -> Task:
        task.status = TaskStatus.TESTING

        prompt = f"""
You are a software testing agent.

Repository: {task.repository}
Issue #{task.issue_number}

Original issue:
{task.description}

Implementation plan:
{task.plan}

Proposed code changes:
{task.code_changes}

Code review:
{task.review_result}

Determine the testing strategy for these changes.

Provide:
1. Tests that should be executed
2. Important edge cases
3. Expected results
4. Any likely test failures or risks
5. Final testing assessment: PASS or FAIL

Do not claim that tests were actually executed. This is a test analysis stage.
"""

        interaction = self.client.interactions.create(
            model="gemini-3.6-flash",
            input=prompt,
        )

        task.test_result = interaction.output_text
        task.status = TaskStatus.COMPLETED

        return task