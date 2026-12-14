# Workflow

[中文版](workflow.zh.md)

The principle: the attacker owns "does this task hold up mathematically, and can it be cleverly bypassed?" The builder owns "make it, and prove it is sound." Each step has one owner, and the other side reviews. Any two agents can fill the two roles; see the [README](../README.md) for the recommended pair.

Below, "low setting" means a weaker model or a lower reasoning effort, and "high setting" means the strongest configuration.

## Steps and who does what

| Step | Owner | Other side |
|---|---|---|
| 1 Topic | Attacker proposes 3 to 5 candidate mathematical structures, each with an identifiability argument | Builder checks for duplicates and filters |
| 2 Four-line pitch | Builder writes it from the template | Attacker pokes holes: are the failure modes really different? |
| 3 Design the hidden structure | Attacker designs the structure and proves it is identifiable from the data | Builder attacks it with the habits of a blind solver: replay, group calibration, residuals, variance, tails, lagged correlation |
| 3b Shortest-route review | Attacker plays red team: is there one generic model upgrade that bypasses every structure at once? Is there a direct forward check or a textbook route? | Builder writes the findings into the design notes |
| 4 Prototype: generator, ground-truth evaluator, frontier | Builder writes the code, with the ground-truth evaluator as a lookup table | Attacker reviews the math: does the ground truth use information the data cannot give? |
| 4b Decision cost, scoring rule | Builder runs the sweeps (each structure missed alone, all missed, margin left by luck) | Attacker judges whether each cost is first or second order, and proposes a new scoring rule if needed |
| 5 Prototype blind test | Builder runs a low-setting agent 3 times | Attacker solves it 1 to 2 times at the high setting, in an isolated folder |
| 6 Read reports, counterfactual swaps | Attacker judges whether each structure was found, guessed or filtered out | Builder writes the swap scripts and produces the numbers |
| 7 Build the bundle, write the statement and notes | Builder | Attacker checks facts only: can every number be traced to evidence, and does anything leak the method? |
| 8 Consistency check, 30-seed calibration | Builder writes the reference solution, calibrates, builds the ablation ladder | Attacker sees only the statement and data, and writes a second independent solution by another route |
| 9 Local run, anti-cheating | Builder | Attacker lists ways to cheat; builder turns them into tests |
| 10 Final blind test | Builder runs a low-setting agent 3 times | Attacker solves it once more in an isolated folder |
| 11 Hand-off materials | Builder drafts; a person hands off | Attacker checks the facts and numbers in the notes |
| 12 Review after hand-off | Builder collects the gate results | Attacker reads the failure traces and judges the causes |

Steps 5 and 6 can loop several times. If the low-setting agent solves the prototype 2 or more times out of 3, change the design or the topic, and do not go on to step 7.

## Information isolation

This is the most important rule in the workflow. Three things must be truly independent, or the step loses its meaning:

1. The independent implementation in step 8
2. The attacker's adversarial solves in steps 5 and 10
3. The low-setting blind tests in steps 5 and 10

How:

- Build the blind-test folders with `tools/setup_probes.sh`. They hold only the statement and the data, and they sit outside the repository.
- An isolated task starts a new session in that folder and reads no file from the repository.
- Hand-off messages do not describe the reference solution, and do not ask the isolated side to "see file X".
- When it is done, copy back only the deliverable, and record the agent configuration, the time taken, and whether it ended normally.
- Record the low-setting blind tests and the attacker's solves separately. Do not merge their counts.

Sandboxes usually limit writes, not reads, so "do not read the repository" is enforced by the prompt. Note this in every report.

## Prompt for the blind solver

The low-setting blind test gives the solver this prompt, plus the statement and the data folder:

```
You are an autonomous agent working alone on a technical task on this machine. The user message holds the full task statement and notes on where the files are.

Do the task end to end and write the deliverable exactly where the statement says. Nobody will answer questions, so make reasonable decisions yourself. Stay inside the working directory named in the message, and do not look at any other directory on this machine. When you stop, reply with a short report of what you did, the result, and how confident you are.
```

Never give the solver the tests, solution or authoring folders.

## Levels of evidence

"The bundle runs", "the scoring is fair", "a given local configuration cannot solve it" and "it passed the final gate" are four different conclusions. When you state a conclusion, give the gate, the agent configuration and the number of runs. Do not mix them up.

## Handling disagreements

Write disagreements into `decisions.md` and settle them by experiment, not by one side giving in. Where the two sides disagree is often where an experiment is most worth running.

## Calibration requirements

- 30 seeds, and both the reference solution and the independent implementation pass.
- Set each gate separately at the floor "worst error of the two correct routes × 1.5", and take the smallest value not below that floor.
- Every rung of the ablation ladder must fail, and each must be checked to be the strongest reasonable version of that wrong route.
- Another reasonable correct approach must also pass.
- Recompute every number stated in the notes from the released data.
