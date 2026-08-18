from abc import ABC, abstractmethod

from codepilot_ai.models.task import Task


class BaseAgent(ABC):

    @abstractmethod
    def run(self, task: Task) -> Task:
        pass