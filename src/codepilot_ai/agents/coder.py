from google import genai

from codepilot_ai.agents.base import BaseAgent
from codepilot_ai.config import GEMINI_API_KEY
from codepilot_ai.models.task import Task, TaskStatus


class CoderAgent(BaseAgent):

    def __init__(self):
        self.client = genai.Client(api_key=GEMINI_API_KEY)

    def run(self, task: Task) -> Task:
        task.status = TaskStatus.CODING

        prompt = f"""
You are an expert software engineer working as a coding agent.

Repository: {task.repository}
Issue #{task.issue_number}
Issue description:
{task.description}

Approved implementation plan:
{task.plan}

Generate the code changes required to implement the approved plan.

For each changed file, provide:
1. File path
2. What needs to change
3. The proposed code

Rules:
- Keep changes focused on the issue.
- Do not modify unrelated functionality.
- Follow normal production software engineering practices.
- Include tests where appropriate.
- Clearly explain any assumptions.
"""

        interaction = self.client.interactions.create(
            model="gemini-3.6-flash",
            input=prompt,
        )

        task.code_changes = interaction.output_text
        task.status = TaskStatus.AWAITING_CODE_APPROVAL

        return task