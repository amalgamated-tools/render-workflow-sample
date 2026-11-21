# render-workflow-sample

A small [Render Workflow](https://render.com/docs/workflows) used to test
[render-ios](https://github.com/amalgamated-tools/render-ios) against real task
and flow runs.

| Name | Kind | What it does |
|---|---|---|
| `square` | task | Returns `a * a`. |
| `add_squares` | task | Runs `square` twice as subtasks and adds the results. |
| `slow` | task | Sleeps (120 s by default), so a run can be cancelled. |
| `fail` | task | Always raises. |
| `double_and_describe` | flow | Two steps: doubles `x`, then describes it. |

Build: `pip install -r requirements.txt` · Run: `python main.py`
