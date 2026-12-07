"""A tiny workflow for testing the Render iOS app against real task and flow runs.

Each task is quick and cheap. `slow` sleeps so there is time to cancel a run,
and `fail` always raises so there is a failed run to look at.
`retry_then_wait` leaves a failed step attempt and stays active to signal.
"""

import time

from render import FlowContext, Retry, TaskContext, Workflows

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


def _deadline(seconds: int) -> float:
    return time.time() + seconds


def _flaky(deadline: float) -> str:
    if time.time() < deadline:
        raise RuntimeError("failed on purpose, before the retry")
    return "succeeded on retry"


def _wait(seconds: int) -> str:
    time.sleep(seconds)
    return f"waited {seconds}s"


@app.flow
def retry_then_wait(ctx: FlowContext, wait_seconds: int = 120) -> str:
    """A flow with a step that fails once, then a long step.

    `flaky` fails until a deadline a few seconds out, and its retry waits
    longer than that, so it leaves one failed attempt and then succeeds.
    `wait` keeps the run active long enough to send it a signal.
    """
    deadline = ctx.step("deadline", _deadline, 3)
    result = ctx.step(
        "flaky", _flaky, deadline,
        retry=Retry(max_retries=2, wait_duration_ms=10_000, backoff_scaling=1.0),
    )
    ctx.step("wait", _wait, wait_seconds)
    return result


if __name__ == "__main__":
    app.start()
