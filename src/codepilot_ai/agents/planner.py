from google import genai
from pydantic import BaseModel

from codepilot_ai.agents.base import BaseAgent
from codepilot_ai.config import GEMINI_API_KEY
from codepilot_ai.models.task import Task, TaskStatus


class PlanOutput(BaseModel):
    problem_understanding: str
    affected_components: list[str]
    implementation_steps: list[str]
    risks: list[str]
    testing_approach: list[str]


class PlannerAgent(BaseAgent):

    def __init__(self):
        self.client = genai.Client(api_key=GEMINI_API_KEY)

    def run(self, task: Task) -> Task:

        task.status = TaskStatus.PLANNING

        prompt = f"""
You are a software engineering planning agent.

Analyze the following GitHub issue and create a concise implementation plan.

Repository: {task.repository}
Issue #{task.issue_number}
Description: {task.description}

Include:
1. Problem understanding
2. Files/components likely affected
3. Implementation steps
4. Potential risks
5. Testing approach

Return only the requested structured information.
"""

        interaction = self.client.interactions.create(
            model="gemini-3.6-flash",
            input=prompt,
            response_format={
                "type": "text",
                "mime_type": "application/json",
                "schema": PlanOutput.model_json_schema(),
            },
        )

        plan = PlanOutput.model_validate_json(interaction.output_text)

        task.plan = plan.model_dump_json(indent=2)
        task.status = TaskStatus.AWAITING_PLAN_APPROVAL

        return task