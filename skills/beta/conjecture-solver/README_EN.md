# Conjecture Solver

Turn a scientific intuition into a testable conjecture, then advance it with mathematical proofs, program verification, experiments, or data analysis. Use it to check a phenomenon, sharpen an engineering invariant, or review a candidate proof.

## Quick start

This skill lives under `skills/beta/`. Point a repository-aware agent to [SKILL.md](SKILL.md) and give it a task. You can also invoke it by name once it is available in your host's skills directory.

```text
Use conjecture-solver. I suspect an integer is uniquely determined by its square.
State the exact conjecture, find a counterexample, and check a useful revision with Lean 4 and Mathlib.
```

You can also provide a proof attempt, code, data, a time budget, or a workspace path. For example:

```text
Use conjecture-solver. I think our retry mechanism keeps queue length bounded.
Separate arrival rate, worst-case bursts, and scheduling assumptions first.
Test a minimal counterexample and save the script and a checkpoint. In the first round, use local tools
and prioritize the subgoal that most narrows the problem.
```

## Inputs and deliverables

| Input | Typical deliverable |
| --- | --- |
| Unclear observation or research intuition | Main conjecture, testable variants, falsification conditions, and a test plan |
| Mathematical claim or candidate proof | Exact statement, proof or counterexample, Lean artifacts, and validation results |
| Engineering invariant, empirical hypothesis, or data | Reproducible checks, coverage limits, witnesses, or effect estimates |
| Existing workspace | Reusable evidence, open subgoals, and results added in this run |

Each statement gets its own status. These include mathematical proof, refutation, verification within a specified model, empirical support or opposition, partial resolution, and unresolved. For a construction-only task, the deliverable can be the precise claim and a test plan. Use `research-idea` for earlier-stage topic selection or `research-plan` when the main deliverable is a full experimental design.

## Environment and continuation

For mathematical solving, the agent checks the available environment and uses the project's Lean and Mathlib lock. When tools or modules are missing, the agent installs them in the task workspace, compiles a probe, and continues solving. For engineering and empirical work, choose executable tools suited to the claim. [Lean workflow](references/lean.md) · [Program verification and empirical testing](references/engineering-and-empirical.md)

[config.yaml](config.yaml) sets starting budgets for routes, rounds, and agents. You can set your own budget and extend it when new evidence warrants it. Give the agent the previous task record to resume. Complex tasks can use `parallel-vibe` or independent contexts in the host. [Coordination and continuation](references/coordination.md)

## WHICHMODEL

Updated 2026-11-29. These starting points draw on OpenAI and Anthropic's reasoning effort documentation and an independent research mathematics benchmark. The local comparison used one model to measure the skill's contribution. It takes a separate evaluation to rank models. [OpenAI reasoning models](https://developers.openai.com/api/docs/guides/reasoning) · [Claude Effort](https://platform.claude.com/docs/en/build-with-claude/effort) · [First Proof](https://1stproof.org/)

| Work | Starting choice | When to spend more |
| --- | --- | --- |
| Quantifiers, theorem lookup, and initial counterexample search | A tool-capable model with low or medium reasoning effort | Ambiguity changes the object of study or sources disagree |
| Lean modeling, lemma decomposition, and route exploration | Medium reasoning effort with execution and diagnostics | A small check identifies a promising obstacle to pursue with higher effort or complementary routes |
| Independent review of a major result | High reasoning effort in an independent context that can replay evidence | A disputed statement, assumption, or scope calls for a second kernel, solver, or human review |

## Common questions

- **Do matching samples resolve the claim?** Report the coverage or statistical evidence. Results beyond that coverage need a proof or more data.
- **What does a successful Lean run establish?** Examine the actual statement, imported environment, transitive axioms, and independent review record together.
- **What if an open problem remains unsolved?** Save the verified lemmas, failed routes, and the next check most likely to distinguish the remaining approaches.

See [Construction and search](references/construction-and-search.md) and [General principles for solving conjectures](references/research-notes.md) for details.
