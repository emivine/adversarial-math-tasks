# Lessons

[中文版](lessons.zh.md)

These are the general conclusions left after building a batch of benchmark tasks. The evidence comes from the probes and gate results of this one project. The samples are small, and the conclusions may not hold for other models or other ways of scoring.

## How strong agents solve tasks

A strong agent at a high setting usually:

- Treats every categorical fact in the data notes as a checklist, and checks them one by one.
- Builds tables by time, group and space, and draws plots to look at.
- Uses errors-in-variables regression, likelihood and information-criterion comparisons, permutation tests, the bootstrap, and several random seeds.
- Validates globally on every observable quantity.
- When extrapolating, compares several functional forms, decides by the wording of the notes, and states how far off it would be if the assumption were wrong.

So any structure that is described, visible, and checkable on observables, it will almost always get right.

An agent at a low setting is not weak either. It gets right the mechanisms the notes describe and the first few features anyone in the field would try. It also builds its own neighbour features, time-gap features and lag features.

## What creates difficulty

What does not stop a strong agent:

- Structure visible within the same row, the same day or the same moment, however many layers are stacked.
- Traps that are each "almost certain to be found". Adding layers only adds work, not failure rate.

What can still create difficulty:

- Memory effects across periods, or lagged effects at the group level, with no ready-made counterfactual unit in the history.
- A functional form that affects only the extrapolated part, cannot be validated on observables, but is identifiable from the data.
- An optimum that lies a little outside the historical range, in the part that carries the most weight.
- Two or three independent wrong routes, each with a sizeable failure rate, stacked together.

## Fairness

- For every causal channel that affects the score, the materials must say that it may exist. Its form, lag and size can be left out.
- Check each reassuring phrase in the notes (same kind of, do not change, independent, stable) against the generator, line by line. Each must be literally true.
- A threshold written in the statement must match the verifier, with no unstated tolerance.
- When reading failed traces, separate "a judgment error" from "a fact the materials denied or never gave a chance to learn". The second is the task's fault.
- After fixing a fairness problem, earlier blind-test results are void. Test again.
- Every scored output must beat the natural null model. Do not score an output that the null model alone can pass.

## Choosing a topic

On the first day, pass three checks before writing any code:

1. **The topic must be new.** The most classic problems in a field, the ones always used as examples, are likely to collide with existing tasks.
2. **Score inference about a system.** An operations plan, or "recover the constant buried in synthetic records", is not good enough. Prefer real data.
3. **Write down what a strong agent would do.** Once every scoring channel is described by category in the notes, the difficulty must still stand. If not, change the topic.

Rebuilding one of your own old tasks in a new domain also counts as a duplicate, however thoroughly the surface is changed.

## How to use probes

- On the very first prototype, have a strong agent solve it in isolation twice. If it solves it within 30 minutes with a wide margin, change the topic or the source of difficulty. Do not add layers one by one.
- Solve counts overstate the pass rate. Look at time and margin too: about an hour and just past the gate means something very different from a few minutes with a wide margin.
- Set a stop-loss: if the strong agent still solves it after two rounds of hardening, stop and rethink.
- Speak with real predictions. If you expect a task to fail, say plainly that you do not recommend handing it off.

## Process hygiene

- Run long jobs in the background, and signal only PIDs from your own process tree. Matching by name can kill another session's processes.
- Wait for the completion notice before scoring a blind test. Intermediate output can point to the opposite conclusion from the final result.
- Keep commit titles neutral during blind tests.
- Check each agent's usage quota before starting. The error message when a quota runs out can get mixed into results.
- Make the ground-truth evaluation a lookup table from the start. Optimization and sweeps become much faster.
- Generate the data notes from the generator's parameters, so the text and the data cannot drift apart.
