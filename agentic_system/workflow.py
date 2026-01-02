from __future__ import annotations

from typing import Any

from agents import Agent, Runner
from pydantic import BaseModel, Field

from .config import Settings
from .tools import calculator, get_current_time


class Plan(BaseModel):
    goal: str = Field(..., description="The user's goal in one sentence.")
    assumptions: list[str] = Field(default_factory=list)
    steps: list[str] = Field(..., description="Concrete steps to achieve the goal.")


class Review(BaseModel):
    issues: list[str] = Field(default_factory=list, description="Potential problems or gaps.")
    improvements: list[str] = Field(
        default_factory=list, description="Suggested improvements."
    )
    approved: bool = Field(..., description="Whether the result is acceptable as-is.")


def _planner(settings: Settings) -> Agent[None]:
    return Agent(
        name="Planner",
        instructions=(
            "You are a planning agent. Produce a concise, actionable plan.\n"
            "Return structured output only."
        ),
        model=settings.model,
        output_type=Plan,
    )


def _executor(settings: Settings) -> Agent[None]:
    return Agent(
        name="Executor",
        instructions=(
            "You are an execution agent. Use tools when helpful.\n"
            "Deliver the best possible final answer to the user.\n"
            "Be concise and avoid unnecessary preamble."
        ),
        model=settings.model,
        tools=[calculator, get_current_time],
    )


def _critic(settings: Settings) -> Agent[None]:
    return Agent(
        name="Critic",
        instructions=(
            "You review the executor's output for correctness and completeness.\n"
            "Be strict but practical. Return structured output only."
        ),
        model=settings.model,
        output_type=Review,
    )


def run_task(task: str, settings: Settings) -> dict[str, Any]:
    """Runs planner -> executor -> critic. Returns a structured result bundle."""
    planner = _planner(settings)
    executor = _executor(settings)
    critic = _critic(settings)

    plan_result = Runner.run(planner, task, max_turns=5)
    plan = plan_result.final_output

    exec_prompt = (
        f"USER TASK:\n{task}\n\n"
        f"PLAN:\n{plan.model_dump_json(indent=2)}\n\n"
        "Now execute the plan and produce the final response."
    )
    exec_result = Runner.run(executor, exec_prompt, max_turns=10)
    draft = exec_result.final_output

    review_prompt = (
        f"USER TASK:\n{task}\n\n"
        f"PLAN:\n{plan.model_dump_json(indent=2)}\n\n"
        f"EXECUTOR OUTPUT:\n{draft}\n"
    )
    review_result = Runner.run(critic, review_prompt, max_turns=5)
    review = review_result.final_output

    return {
        "plan": plan.model_dump(),
        "draft": draft,
        "review": review.model_dump(),
    }

