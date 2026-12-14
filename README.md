# Adversarial Math Tasks

[English](#english) | [中文](#中文)

## English

A workflow, scripts and lessons for generating hard benchmark tasks with any two agents working against each other: one builds, the other attacks, and blind solvers measure how hard the result really is. The math tasks cover applied mathematics, operations research and statistics. The physics part has its own guide: a multi-agent pipeline for graduate-level physics questions (how the agents split the work, how resources are pooled, how the budget was measured and cut), plus worked physics examples and anti-examples.

### Picking the two agents

The workflow has only two roles, and any two agents can fill them:

- **Builder:** makes the task and proves it is sound.
- **Attacker:** reviews the math, looks for ways around it, and solves it independently.

**We recommend Claude as the builder and orchestrator, and Astra (run through the Codex CLI) as the attacker.** They were the two strongest models at the time of writing. Both sides need to be strong for the attack to work: a weak attacker leaves holes in the task. Coming from different model families, they also have different blind spots. This project used that pair.

### What problem it solves

A good agent benchmark task has to meet several goals that pull against each other:

- A weaker agent cannot solve it, and a strong agent cannot solve it in a few minutes.
- The difficulty comes from real judgment, not missing information or an ambiguous statement.
- The verifier decides right and wrong clearly and fairly: every correct route passes, every wrong route fails.

The author alone can hardly tell whether these hold. This workflow turns them into measured results through independent implementations, adversarial review and blind tests.

### What is in the repository

| Path | Contents |
|---|---|
| [docs/workflow.md](docs/workflow.md) | The 12-step workflow, how the two agents split the work, information isolation rules ([中文](docs/workflow.zh.md)) |
| [docs/relay-protocol.md](docs/relay-protocol.md) | A relay protocol for one session to run every step on its own ([中文](docs/relay-protocol.zh.md)) |
| [docs/lessons.md](docs/lessons.md) | General lessons from building the math tasks ([中文](docs/lessons.zh.md)) |
| [docs/multi-agent-workflow.md](docs/multi-agent-workflow.md) | Physics: the multi-agent pipeline, with roles, coordination, resource pooling, cost savings and what sets difficulty ([中文](docs/multi-agent-workflow.zh.md)) |
| [docs/physics-examples.md](docs/physics-examples.md) | Physics: two worked example questions, the anatomy behind them, anti-examples and a checklist ([中文](docs/physics-examples.zh.md)) |
| [examples/](examples/) | A numeric check that reproduces every number in the physics examples |
| [tools/](tools/) | Build blind-test folders, run blind tests, summarize results, call an agent, verify locally, compare task texts, compute solve-rate odds |

### Tools

| Script | What it does |
|---|---|
| `tools/setup_probes.sh` | Builds blind-test folders from a task bundle, with only the statement and data |
| `tools/run_probe.sh` | Runs one headless blind test in a clean environment |
| `tools/probe_report.py` | Summarizes a blind test: time, cost, tool calls and out-of-bounds access |
| `tools/run_agent_step.sh` | Runs one agent step non-interactively and keeps the raw record |
| `tools/run_verifier.py` | Checks an output file locally with the task's verifier |
| `tools/brief_similarity.py` | Compares the wording of task statements |
| `tools/solve_rate.py` | Odds that a solve count lands in a target band, and a replay of recalled values against an answer window |

### Quick start

You need Bash, Python 3 and Perl, plus an agent CLI that can run headless.

```bash
pip install -r requirements.txt
```

Task bundles go under `Task/<slug>/` (not included here, and excluded by `.gitignore`). Each needs at least `instruction.md` and `environment/data/`.

```bash
tools/setup_probes.sh Task/<slug> /tmp/probes demo 3
```

```bash
python3 tools/run_verifier.py Task/<slug>/tests /tmp/probes/work-demo1/output.json
```

`run_probe.sh` and `run_agent_step.sh` take the agent through environment variables. Each variable holds a headless command that reads its prompt from standard input. Here is the recommended pair. To use another agent, change only this command:

```bash
export PROBE_CMD='claude -p --effort low --output-format stream-json --verbose --dangerously-skip-permissions'
```

```bash
export AGENT_CMD='codex exec --json -s workspace-write -'
```

In these examples the blind-test command skips permission prompts. Run it only on an isolated machine or in a sandbox.

The solve-rate calculator needs only Python:

```bash
python3 tools/solve_rate.py band --n 10 --lo 2 --hi 6
```

### What is not included

Only the method and tools are public. There are no tasks, reference solutions, verifiers, data or run logs here: once a benchmark task's answer is public, the task is useless.

### Status

New math tasks are on hold. The project will keep developing.

### License

[MIT](LICENSE)

---

## 中文

用任意两个 agent 对抗生成高难度基准题的流程、脚本和经验总结：一方构建，一方攻击，再用盲测求解器测量题目到底有多难。数学题覆盖应用数学、运筹优化和统计。物理部分有单独的文档：研究生水平物理题的多 agent 流水线（agent 怎样分工协同、资源怎样整合、预算怎样测量和节省），以及物理示例和反例。

### 选哪两个 agent

流程只分两个角色，任意两个 agent 都可以担任：

- **构建方**：把题做出来，并证明它可靠。
- **对抗方**：审数学、找绕过的办法、独立求解。

**推荐用 Claude 当构建方和调度方、Astra（通过 Codex CLI 运行）当对抗方。** 它们是写作时最强的两个模型。双方都够强，对抗才有效果：攻击太弱，题里的漏洞就留下来了。两者来自不同的模型家族，盲点也不同。本项目用的就是这个组合。

### 解决什么问题

好的 agent 基准任务要同时满足几件互相牵制的事：

- 弱一些的 agent 解不出来，强 agent 也不是几分钟就能解出。
- 难度来自真实的判断，不是信息缺失或题面有歧义。
- 验证器能明确判定对错，而且判得公平：正确的路线都能过，错误的路线都过不了。

只靠作者自己判断，很难知道这几件事是否成立。这套流程用独立的实现、对抗审查和盲测，把它们变成可以测量的结论。

### 仓库内容

| 路径 | 内容 |
|---|---|
| [docs/workflow.zh.md](docs/workflow.zh.md) | 12 步流程、两个 agent 的分工、信息隔离规则（[English](docs/workflow.md)） |
| [docs/relay-protocol.zh.md](docs/relay-protocol.zh.md) | 一个会话自动跑完全部步骤的接力协议（[English](docs/relay-protocol.md)） |
| [docs/lessons.zh.md](docs/lessons.zh.md) | 做数学题过程中总结的通用经验（[English](docs/lessons.md)） |
| [docs/multi-agent-workflow.zh.md](docs/multi-agent-workflow.zh.md) | 物理：多 agent 流水线，包括角色、协同、资源整合、节省资源、难度从哪里来（[English](docs/multi-agent-workflow.md)） |
| [docs/physics-examples.zh.md](docs/physics-examples.zh.md) | 物理：两道完整的示例题、背后的结构、反例和检查清单（[English](docs/physics-examples.md)） |
| [examples/](examples/) | 复现物理示例中每个数字的数值检查脚本 |
| [tools/](tools/) | 建盲测目录、跑盲测、汇总结果、调用 agent、本地验证、查题面相似度、算通过率 |

### 工具

| 脚本 | 作用 |
|---|---|
| `tools/setup_probes.sh` | 从任务包建盲测目录，只放题面和数据 |
| `tools/run_probe.sh` | 在干净环境里无头运行一次盲测 |
| `tools/probe_report.py` | 汇总一次盲测的用时、费用、工具调用和越界访问 |
| `tools/run_agent_step.sh` | 非交互地运行一步 agent，并保留原始记录 |
| `tools/run_verifier.py` | 在本地用任务的验证器检查一个输出文件 |
| `tools/brief_similarity.py` | 比较题面之间的措辞相似度 |
| `tools/solve_rate.py` | 计算做对次数落进目标区间的概率，并把回忆出的数值对答案窗口做回放 |

### 快速开始

需要 Bash、Python 3 和 Perl，以及能无头运行的 agent CLI。

```bash
pip install -r requirements.txt
```

任务包放在 `Task/<slug>/` 下（本仓库不提供，且已被 `.gitignore` 排除），至少要有 `instruction.md` 和 `environment/data/`。

```bash
tools/setup_probes.sh Task/<slug> /tmp/probes demo 3
```

```bash
python3 tools/run_verifier.py Task/<slug>/tests /tmp/probes/work-demo1/output.json
```

`run_probe.sh` 和 `run_agent_step.sh` 通过环境变量接 agent。每个变量是一条从标准输入读提示的无头命令。下面是推荐组合的例子，换成别的 agent 只需改这条命令：

```bash
export PROBE_CMD='claude -p --effort low --output-format stream-json --verbose --dangerously-skip-permissions'
```

```bash
export AGENT_CMD='codex exec --json -s workspace-write -'
```

这两个例子里，盲测命令跳过了权限确认，只应在隔离的机器或沙箱里运行。

通过率计算只需要 Python：

```bash
python3 tools/solve_rate.py band --n 10 --lo 2 --hi 6
```

### 不包含的内容

这里只公开方法和工具，不含任何具体任务、参考解、验证器、数据和运行日志：基准任务的解答一旦公开，任务就失效了。

### 状态

新的数学题制作目前暂缓，项目后续会继续开发。

### 许可证

[MIT](LICENSE)
