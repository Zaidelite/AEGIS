"""Crew assembly utilities for AEGIS workflow execution."""

from typing import List
from crewai import Agent, Crew, Process, Task


def create_aegis_crew(agents: List[Agent], tasks: List[Task]) -> Crew:
    """Instantiate a Crew with sequential task execution."""
    return Crew(
        agents=agents,
        tasks=tasks,
        process=Process.sequential,
        verbose=True,
    )
