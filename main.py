"""A tiny workflow for testing the Render iOS app against real task and flow runs.

Each task is quick and cheap. `slow` sleeps so there is time to cancel a run,
and `fail` always raises so there is a failed run to look at.
"""

import time

from render import FlowContext, TaskContext, Workflows

app = Workflows(default_timeout=600, default_plan="starter")


@app.task
def square(ctx: TaskContext, a: int) -> int:
    """Square a number."""
    return a * a


@app.task
async def add_squares(ctx: TaskContext, a: int, b: int) -> int:
    """Add the squares of two numbers, each on its own run."""
    return await ctx.run(square, a) + await ctx.run(square, b)


@app.task
def slow(ctx: TaskContext, seconds: int = 120) -> str:
    """Sleep, so a run stays in progress long enough to cancel."""
    time.sleep(seconds)
    return f"slept {seconds}s"


@app.task
def fail(ctx: TaskContext, message: str = "failed on purpose") -> None:
    """Always fail."""
    raise RuntimeError(message)


def _double(x: int) -> int:
    return x * 2


def _describe(x: int) -> str:
    return f"the answer is {x}"


@app.flow
def double_and_describe(ctx: FlowContext, x: int) -> str:
    """A two-step flow, for stepping through a flow run."""
    doubled = ctx.step("double", _double, x)
    return ctx.step("describe", _describe, doubled)


if __name__ == "__main__":
    app.start()
