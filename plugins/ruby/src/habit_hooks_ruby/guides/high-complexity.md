High cyclomatic complexity means one method is making too many decisions at once. The smell is not the exact number, it is that the method has quietly taken on more than one responsibility. The count is just the symptom; tangled responsibilities are the cause.

Work through it in order:

1. **Name what each branch is for.** Give every branch a one-sentence description of the responsibility it handles. If two branches describe the same thing, they belong together. If a branch has no clean name, that path probably wants its own method.
2. **Lift the guards out first.** Turn early-exit conditions into guard clauses (`return if ...` or `raise ... unless ...`) so the happy path stays flat and left-aligned. Sandi Metz's rule: "never use an `unless` with an `else`".
3. **Change the shape, do not just move it.** When every branch is the same kind of decision, reshape it:
   - A long `case / when` or `if / elsif` on a value is often better as a Hash dispatch or polymorphism (duck typing).
   - A nested loop often becomes cleaner by using `Enumerable` methods (`map`, `select`, `reduce`).
   - Deeply nested `if`s checking for nil can be flattened using the safe navigation operator (`&.`) or by extracting a Service Object.
4. **Extract smaller methods.** When polymorphism is not the right fit and the branches are genuinely separate jobs, extract one named method per branch. The goal is fewer decisions in one place, not the same tangle split into `_part1` and `_part2` behind worse names.

Reducing the number without reducing the tangle is not a fix. Do not rewrite `if` statements as ternaries or chain `&.` just to slip under the check if it makes the code harder to read. 

The test is not whether the number dropped. It is whether someone reading the method for the first time can hold it in their head at once. If not, it is still doing too much.

{% include "includes/line_level_issues.md" %}
