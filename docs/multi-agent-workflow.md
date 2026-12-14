# A multi-agent workflow for hard physics questions

[中文版](multi-agent-workflow.zh.md) · Worked examples: [physics-examples.md](physics-examples.md)

This is how we built a pipeline that writes graduate-level, closed-ended questions (mostly physics) that strong AI models solve some of the time, but not always. It covers four things:

1. How the workflow is designed.
2. How several agents work together without stepping on each other.
3. How we pooled scattered resources into reusable ones.
4. How we measured where the budget went and cut it.

The numbers come from one effort: a few dozen finished questions, about 400 designer calls and a few thousand solver runs. Read them as "what we saw", not as laws.

No question, answer key or source data is in this repository.

## 1. What the pipeline makes

Each output is one question with:

- one exact answer,
- a numbered solution,
- a short rubric,
- a target solve rate: a strong model, given several independent attempts, gets some right but not all.

Hitting a solve rate is harder than writing a hard question. Too easy measures nothing. Too hard (no one solves it) measures nothing either, and is usually unfair. So the pipeline is built around **measuring** difficulty, not guessing it.

## 2. Design principles

- **The designer never judges difficulty.** Our designer model solved 45 of 45 of its own questions. Its solve-rate estimates were wrong in both directions, every time. Only blind attempts by the target solvers count.
- **Measure, then decide.** Every gate is a measured result: a blind solve count, a key check, a lint pass. No gate rests on an agent's opinion of itself.
- **Split the problem into parts that vary on their own.** In our questions, the physics decides whether the question is legitimate, and one half-remembered number decides the solve rate (section 8). Screening "every core × every number" costs the product. Screening each part alone costs the sum.
- **Scripts do the deterministic work. Models do judgment.** Routing, string matching, logging, packing and arithmetic go to code. A model call is only for what code cannot do.
- **Files are the memory.** Each agent call starts fresh. It reads the files it needs and writes its result to a file. Nothing important lives only in a conversation.
- **One knob per loop.** Each tuning round changes one thing, so the next measurement shows its effect.

## 3. Roles

| Role | Who | Does | Never does |
|---|---|---|---|
| Human | the project owner | picks the topic, approves the solver budget per question, makes the final hand-off | routine routing |
| Orchestrator | one agent session | writes short prompts, starts calls, compares answers to keys, packs the output, asks the human at gates | the math, or judging difficulty |
| Designer / attacker | the strongest research model available | topics, drafts, key checks, red team, reading solver answers, hardening, style | judging difficulty |
| Solvers | the models the question targets | blind attempts, question text only | see notes, keys or the repository |
| Scripts | plain code | wrappers, logging, answer matching, lint, packing, solve-rate math | judgment |

In our pipeline, **Claude** was the orchestrator, and **Astra** (run through the Codex CLI) filled the designer/attacker role in every math-heavy step: topics, drafts, key checks, red team, reading answers, hardening and style. The solvers were the models the questions targeted.

Two choices matter here.

- **Give all the math to the strongest model.** The orchestrator stays light. It does not re-derive the designer's work. It reads the designer's short verdict files and the solver summary tables, not the raw logs.
- **Use different model families for designing and solving.** A designer from another family has different blind spots from the solvers. The flip side: when two or more solvers agree on the same wrong answer, the key may be the thing that is wrong. That triggers a numeric recheck of the key before anyone calls it a trap.

## 4. The pipeline

| Step | Who | Output |
|---|---|---|
| S1 topics | designer | 8 to 12 candidates, each a standalone short question with a key |
| S1.5 screen | solvers ×2 per candidate | keep those solved some of the time; drop 0/2 and 2/2 |
| S2 draft | designer | question, notes, and a check script with a derivation-free numeric check (simulation or high-precision quadrature) |
| S3 key check | designer ×2, isolated, question only | two independent answers |
| S4 red team | designer, fresh call (runs in parallel with S3) | ambiguity, alternative answers, searchability, shortcuts, the one expert step named |
| S5 measure | solvers, sequential rule | blind answers, times, cut-offs |
| S5b read answers | designer | each answer: correct, trap, other wrong, valid alternative reading, cut off |
| S6 tune | designer, given real solver transcripts | harder or easier, one knob; back to S3; at most 3 loops |
| S7 style | designer | final text |
| S7b final check | solvers, same rule as S5 | wording changes count as a new version |
| S8 pack | script | the bundle, a preview, a trace check, lint warnings |
| S9 final measurement | outside the pipeline | real counts; tune from them if needed |

Gates that block:

- A key-check answer that differs from the key, a second valid answer, or the answer found online.
- No nameable expert step: if the only hard part is an obscure fact, long arithmetic or wording, the question is not ready.
- A wrong solver answer that is a valid reading of the text: fix the text.
- Any cut-off at the output limit: shorten the reasoning the question needs.

## 5. How the agents work together

### Calls

- **One prompt file per stage** (`prompts/01-topics.md`, `02-draft.md`, ...). The orchestrator's prompt for a call is short: which stage, which folder, what to return. The stage file holds the stable instructions.
- **A wrapper per agent pins the model and effort.** No one calls an agent directly. The wrapper logs each call to a `calls.tsv` row (time, tag, model/effort, seconds, exit code). After each call the orchestrator checks that row. A wrong model or effort is a bad run and is redone.
- **Raw records are kept, but not read.** Each call saves its prompt, its event log and a short final message (`<tag>.last.md`). The orchestrator reads only the last one.

### Isolation

Three things must be truly independent: the key checks, the red team, and the blind solves.

- Solvers run in a fresh empty folder outside the repository, with a clean environment, no tools, no memory, no plugins, and no saved session.
- The prompt holds the question text only. No hints, no "see file X".
- Sandboxes usually limit writes, not reads. So "do not read the repository" is enforced by the prompt and the folder, and noted in every report.

### Comparing answers

- A script marks each solver answer MATCH, CHECK or CUT against the key.
- CHECK usually means an equivalent form. It goes to the designer for an equivalence check with code. The orchestrator does not judge it by eye.

### Parallel work

- Independent designer calls and solver batches run at the same time. S3 and S4 always do.
- Cap concurrent jobs (we used 4 to 12).
- Two orchestrator sessions can share a repository: each gets its own tag and folder, shared logs are append-only, and each writes only to its own folders.

### Human gates

The human appears at three points only: picking the topic among screened candidates, approving the solver budget for a question, and the final hand-off. Everything between runs without them.

### Before hand-off

- **Lint.** Every failure class that a rule can catch becomes a check in code: a missing final-answer line, a method hint in the question ("use X to find Y"), malformed lists. It warns, it does not block.
- **Trace check.** Nothing handed off names a tool, a model, a vendor or a local path.

## 6. Pooling resources

Early on, each round re-did work that earlier rounds had already paid for. Three changes fixed most of it.

### A data bank instead of fresh searches

The scarce input was the hidden number each question needs (section 8). Each round used to cast a new net: ask models to recall dozens of table values, then filter by hand. The results sat in 18 markdown files in 8 formats, and no script could read the verdicts.

We parsed all of it into one structured file: about 600 cells, each with its source (paper, table, row), printed value and error, significant figures, what each model family recalled, the kind of quantity (angle, energy, ...) and a status (free, used, dead and why). The hand filters became code.

- Before trusting it, we replayed history: every number that had worked had to pass the filters, and every one that had failed had to be blocked. Rules that failed the replay were changed.
- A new question now starts with a lookup, not a 4-hour net.
- The bank also shows how much supply is left. That turned out to be the real ceiling (section 9).

### One playbook as the single entry point

Lessons piled up in a long log and a dozen kickoff files that contradicted each other. We merged them into one short playbook that wins over everything older. The evidence log stays, append-only, and is read by section number only when needed. Stale kickoffs went to an archive. Every new session reads the playbook, not the history.

### Every answer is data

A solver's full answer reveals which value it believed for the hidden number. We pooled those values across every stage, every version and every question that used the same number. That pooled histogram predicts the solve rate of a new answer window in seconds (`tools/solve_rate.py replay`). Before, each window change cost a designer call, a solver batch and another designer call.

## 7. Saving resources

### First, measure where it goes

We counted every call for three weeks. What we found:

| Item | Share | What it told us |
|---|---|---|
| Strong-solver runs | ~56% of model spend | the main measurement cost |
| Orchestration | ~21% of model spend | second largest; "keep the orchestrator light" was not happening |
| A weak-model stand-in | ~12% of model spend | predicted 0 of the cases it was meant to catch |
| The most expensive solver | ~11% of model spend | no longer used for any decision |
| Wide screening (all candidates × all numbers) | 60% of solver spend, 45% of designer time | a product where a sum would do |
| Data that survived to a finished question | ~0.7% of probed cells | supply, not effort, is the ceiling |

The best single question used 8 designer calls and 26 solver runs. Making a question is cheap. Finding data, wide screening, redoing work and orchestration overhead are what cost.

### Orchestration cost is calls × context

- 66% of orchestration cost was re-reading cached context. Output was only 13%.
- The median call carried 169k tokens of context. A fresh session already starts near 76k (system prompt, tool definitions, project notes).
- So the cost of a call barely depends on what it does. It depends on how many calls there are and how long the conversation has become.

Fixes:

- **A fresh session per stage group** (S1-S2, S3-S5, S6-S9). Context restarts near the floor.
- **Read the playbook at start, not the history.**
- **Move deterministic steps into scripts.** About 40-45% of orchestration calls were starting jobs, polling, matching strings, logging and packing. Moving them out cuts both the call count and the context growth. Estimated saving: about 60% of orchestration cost.

### Stop paying for measurements that do not predict

- The weak-model stand-in was replayed against the cases it was meant to catch: 0 of 5 caught, single batch or pooled. Simple rules (round values, few significant figures) did no better than chance. It was dropped.
- The most expensive solver had stopped being part of any decision. It was dropped too.

### Match precision to the decision

If each attempt succeeds with probability p, a target of "2 to 6 of 10" is met more than 80% of the time for any p from about 0.3 to 0.5 (`tools/solve_rate.py band` prints the curve). Inside that range, measuring p more precisely buys almost nothing. And 12 local runs at p = 0.3 have a 95% interval of about ±0.26 anyway.

So local runs only need to rule out the extremes:

- **Sequential rule.** Run 4. If 1-3 are correct, go on. If 0 or 4, run 4 more and decide at 8: 0 means too hard, 7 or more means too easy.
- Replayed on 7 past questions with known final counts: same decision on all 7, with 35% fewer runs.
- The final measurement, outside the pipeline, settles the band edges. Spending local runs there is waste.

### Screen cheap before expensive

- One-line recall probes ("what value did paper X report in Table N?") take about 10 seconds. They sort data before any full question is written.
- Filter order: one designer call blind on all cells at once, then 4 solver runs only on the survivors.
- Full-question screens come last, on few candidates.

### Turn agent loops into computation

When the answer is a fixed function of the hidden number and a few free parameters, choosing those parameters is an optimization, not a conversation. A script searches them against the pooled histogram. The designer is called only when something looks wrong, for example two solvers agreeing on a non-key value.

### Stop rules

- At most 3 tuning loops per question, then drop it. The physics core can come back later with a new number.
- Two rounds of hardening still solved: rethink where difficulty comes from, do not add a layer.
- Two data searches with no usable candidate: change where you look, not the window.

### Result

After these changes, our estimate per finished question was about 3.5-5× less quota for solvers plus orchestration, and about 3× less designer time. Estimated wall-clock time, once the data is chosen, fell from up to 20 hours to a few.

## 8. What sets difficulty (the physics case)

This is the part that made the budget question matter. Most ways to make a question hard did not work:

- **Short single-idea questions are easy.** In an earlier math round, a strong model solved 118 of 119 attempts, most in 1 to 3 minutes.
- **Designed traps are seen.** "Naive formula vs the right operator", "ignored dependence", "size bias", "a term hidden by a cancellation": all caught.
- **Stacking steps does not help.** Three coupled stages were solved in 2 to 4 minutes.
- **Bigger is not harder.** When cases come from a rule, the model finds the rule.
- **Long thinking is not difficulty.** Some 15 to 45 minute attempts were still right.

With physics that rests on a published measurement, difficulty showed a cliff:

- Value hidden (no one remembers it): 0 of 8, every attempt on the right route with a wrong value.
- Value printed: about 8 of 8, even with a hard specialist step.

The recipe that gave a smooth middle had two parts, each with its own job:

1. **An expert step.** A named result from a neighbouring subfield that a specialist knows and a strong undergraduate does not. It makes the question legitimate. It does not set the rate: with all values printed, strong models solve it.
   - Not shallow: if the number only scales the answer, deepen the physics of the observable.
   - Not famous: textbook setups are already in big collections.
   - Not a finite problem a short program can finish after one lookup.
   - No knife edge: the leading-order and exact results must land in the same answer bin.
2. **One published value the model half remembers.** A specific table entry, named in the question as a given. Models recall headline values well and specific rows poorly, but not randomly. Their spread around the true value is the smooth knob.

Choosing the value:

- **Good profile:** a famous ballpark, and a specific entry that differs from it. Models know the trend, not the row. Typical recall error: 0.05-0.5%.
- **Avoid:** values recalled either exactly or at the headline with nothing between (eg fundamental constants); values a weaker model knows better; values every model gets wrong in the same way (probably quoted elsewhere); database fields looked up by ID.
- **Same kind as a natural scale.** The number must play a natural role in the physics (an angle in an angular measurement, an energy in an energy problem). A number from another field fed in as a dimensionless factor makes two unrelated questions in one.

Turning belief into a rate:

- The answer is an integer: the index of the bin a derived quantity falls in. The bin edges, in units of the hidden value, set the rate.
- **Solvers read the bins.** They compute nearby edges and pick the bin with most of their belief.
- **Beliefs cluster on round numbers.** Moving one edge by under 1.5% of the value took the rate from 3/4 to 8/8, then, just past a round number, to 1/12.
- **Predict from pooled beliefs.** Aim the replayed rate at 0.2-0.25. The replay underpredicts: in a back-test over 52 batches, all misses were large underpredictions.
- **Sweep the guesses.** Solvers who cannot recall guess round numbers, the bin origin or a textbook estimate. Check with code that those miss.
- **Batches drift.** The same text gave 1/12, 9/12 and 6/12 with small parameter changes. One batch is a check, not a verdict.

## 9. Limits

- **Supply is the ceiling, not effort.** About 0.7% of probed data cells became a finished question, and each cell is used once. Engineering made each question 3-5× cheaper. It could not make 100× more questions.
- **Original cores are consumed too.** Each finished question uses up a physics setup.
- **Reasoning-only difficulty is still open.** We tuned difficulty through knowledge. We found no pure reasoning knob with a smooth middle.
- **Different model families recalled alike.** They often missed with the same values.

## 10. Process hygiene

- Long jobs run in the background. Signal only PIDs from your own process tree. Matching by name can kill another session's jobs.
- Never edit a shell script while a background run uses it. Bash reads scripts as it goes.
- Check the solver login with one cheap call before a batch. An expired login fails every attempt in seconds and looks like a cut-off.
- Check quotas before a big batch. Quota errors can leak into results.
- Wait for a batch to finish before scoring it. Partial results can point the other way.
- After an interruption, rerun only the missing attempts.
- Keep progress as one line per step in the question's notes file.
