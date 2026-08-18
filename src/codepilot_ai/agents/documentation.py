from codepilot_ai.agents.base import BaseAgent
from codepilot_ai.models.task import Task, TaskStatus


class DocumentationAgent(BaseAgent):

    def run(self, task: Task) -> Task:

        documentation = f"""
# Implementation Documentation

## Repository
{task.repository}

## Issue
#{task.issue_number}

## Description
{task.description}

## Implementation Summary

The issue was analysed and an implementation plan was created.

### Code Changes

{task.code_changes}

## Review

{task.review_result}

## Testing

{task.test_result}

## Status

The implementation workflow has been completed successfully.
"""

        task.documentation = documentation
        task.status = TaskStatus.COMPLETED

        return task