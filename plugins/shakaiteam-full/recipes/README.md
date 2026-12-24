# Recipes — learned procedures per task type

A recipe is the step-by-step way that has worked best for a task type. Agents follow it, report `RECIPE:` notes,
and the front desk edits it and bumps its version after each task. `learn.py` then scores each recipe version by
the rewards of the tasks that used it. A version whose reward drops gets reverted at the next retro.
The plugin ships v1 seeds. The user's evolving copies live in the memory repo `recipes/` and take precedence.
