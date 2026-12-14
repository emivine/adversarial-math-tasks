# Automatic relay protocol

[中文版](relay-protocol.zh.md)

One builder session acts as the conductor and runs from step 1 to step 12. The conductor calls the attacker's steps with `tools/run_agent_step.sh`, so no person has to pass messages between two terminals. For the steps and the split of work, see [workflow.md](workflow.md).

## Roles

- **Conductor:** the builder's session. It does the steps it owns. At an attacker step, it writes the prompt file, starts the call, reads the result and carries on.
- **Attacker:** each step is a new session with no memory of the last one. Continuity lives in files: every call first reads the run log, the design notes and its own previous report.
- **Owner:** steps in only at the pause points listed below.

## Run folder

Each run gets a folder `Task/_notes/run-<date>-<short name>/`:

| File | Contents | Written by |
|---|---|---|
| `RUNLOG.md` | The run log, one line appended at the end of each step | Conductor |
| `steps/NN-<step name>-<agent>.md` | The report of each step | Whoever did the step |
| `raw/` | The prompt, output and `calls.tsv` of each call | Scripts and conductor |
| `decisions.md` | Disagreements: each side's claim, the deciding experiment, the result | Both sides |

Format of each `RUNLOG.md` line:

```
| time | step | from → to | what was done (one sentence) | conclusion or number | output path | next step |
```

Every step report has the same six sections:

1. The task received
2. What was done
3. Evidence: numbers, scripts, output paths
4. Conclusion, and which level of evidence it belongs to
5. Open questions and disagreements
6. Specific questions for the next side

Make one git commit at the end of each step, with the message `run <short name> step NN: <one sentence>`. Keep commit titles neutral during blind tests, because a blind-test process may see recent commits.

## Calling the attacker

1. Write the prompt into `<run folder>/prompts/NN-<name>.md`. State the question for this step, the files to read, and where the deliverable goes.
2. Run `tools/run_agent_step.sh <run folder> NN-<name>-attacker <prompt file>`. It may take tens of minutes. Run it in the background and wait for the completion notice; do not poll.
3. Read the output and the report, add a line to `RUNLOG.md`, then decide the next step.
4. If the exit code is not 0 or the report is missing, read `raw/*.err` first and retry at most once. If it fails again, record it and pause to ask the owner.

Isolated calls (independent implementation, adversarial solves):

- First build a folder outside the repository with `tools/setup_probes.sh`, holding only the statement and the data.
- Then pass that folder as the last argument to `tools/run_agent_step.sh`. The command runs in that folder, and the agent's own sandbox options limit it to writing only there.
- The isolated prompt holds only the original statement and the delivery requirements. It never mentions the reference solution, the structure, the design notes or the run log.

## Pause points

Stop and ask the owner only in these cases:

1. The design loop (steps 3 to 6) has run 3 full rounds and the prototype blind test still fails.
2. The two sides disagree in a way no experiment can settle.
3. The attacker's call fails twice in a row, or a tool or environment problem is not solved within half an hour.
4. Step 11 is done: hand-off and any outside action are for a person only.
5. A usage limit is hit, or the total run time passes 10 hours. Do not retry again and again; record which step it stopped at and where to resume.

At every pause, write a `PAUSE` line in `RUNLOG.md` with the reason and the question the owner needs to answer.
