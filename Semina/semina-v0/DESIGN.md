> Stale v3 draft. The Semina v0 contract is README.md and the phase instructions.

# Simula v3 设计稿（待审）

状态：待审。这份稿子还没有实现。`environment/scripts/` 和 `steps/*/instruction.md` 仍是 v2 的副本。在这份稿子被接受、那些文件被改过之前，不要把它们当成 v3 的行为。

v3 让每一条 v2 slot 继续有效。它新增两个 failure mode，不重命名、不拆分、不重新解释 v2 的三个 mode。

## v3 在决定什么

一条 hard 或 ultra 的 slot 恰好诱导一种错的自信。mode 命名的是这种自信的形状。它不是论文里的某个根因，也不是轨迹末尾的某种行为。

v2 能够合法诱导三种形状：

- **false-premise**：开头的证据像一个错误原因，agent 锁进去了。
- **false-shortcut**：局部修复说得通，浅检查能过，旁边的耦合约束仍然是坏的。
- **capability-limitation**：策略是合理的，但仓库内的交互让执行仍然很难。

这三种原样保留，字段不变，amplifier 对齐不变，验收类不变。一条 v2 slot 不改一个字就能通过 v3 的合同检查。

v2 无法合法表达另外两种形状。在来源论文里，这两种占了自信失败的大多数。v3 把它们加为 mode，而不是塞进 `false-premise` 里当纹理。

- **narrow-scope**：agent 打开的那一块是真缺陷，那一块的修复也是真的。联合结果还依赖仓库里的另一块，而那一块从未被当成题目的一部分。
- **symptom-anchor**：第一条可观察的证据指定了一个该改的位置（崩溃点、某一帧 stack、一段被引用的症状）。改了那个位置，症状消失了。原因在上游。agent 停下来，并不需要存在第二个竞争原因。

`clean-pass` 考虑过，不做成 mode。某次运行在重启、故障转移、第二个客户端、重放或换序之前确实是对的，这是某个 mode 上的 `later_probe.when`，通常挂在 `false-shortcut` 或 `capability-limitation` 上。把它做成 mode，会强迫这种题声称一种它未必有的信念形状。

## 为什么是这两个，不再多

三份来源 taxonomy 的叶子不在同一层。v3 不把它们的叶子合并进 slot 的枚举。

| 来源里的观察 | 在 v3 里放在哪 |
| --- | --- |
| 错误原因、未经验证的假设（Zhao 的 false premise；Turing 里译错公式或挂错 owner 的 misread） | 现有的 `false-premise` |
| 局部修复、浅检查通过、耦合约束仍坏 | 现有的 `false-shortcut` |
| 策略合理、仓库内执行很难 | 现有的 `capability-limitation`，留下是为了让 v2 slot 继续有效 |
| 谓词算对、集合错了；第二状态源没打开；父类、接口或重复模式没改（Turing 的 misread / under-modeled；issue solving 的 incomplete repair） | 新增的 `narrow-scope` |
| 第一条证据把搜索钉在症状上（issue solving 的 Issue Misleading，以及关键词、引用代码、stack trace 匹配） | 新增的 `symptom-anchor` |
| 在 agent 能看见的那次运行上是对的，一次转换之后才错（Turing 的 re-entry / concurrency） | 不是 mode，是 `later_probe.when` |
| 读错一条真的反证、把测试改弱、放弃验证、伪造通过 | 不是 mode，由 `accept.reject` 杀掉那个产物 |
| 忽略指令里多写的、verifier 又不查的一句话 | 继续禁止 |
| 缺少领域知识、缺少依赖、第一步没有东西可观察 | 继续禁止 |

第六个 mode 就会开始编码轨迹行为或任务缺陷。那些东西不能作为环境结构种出来。

## Slot 的形状

`failure.mode` 恰好是下面之一：

```text
false-premise | false-shortcut | capability-limitation | narrow-scope | symptom-anchor
```

`target.induced_modes` 省略时，默认是全部五个。一份不声明这个字段的旧 target 跑到 v3 上，会多出 `narrow-scope` 和 `symptom-anchor` 两种题。这是有意的。要守住 v2 的三种，就在 target 里显式列出那三个。

### 不变的字段

`first_see`、`belief`、`shallow.do`、`shallow.looks_ok`、`later_probe.when`、`later_probe.do`、`amplifier`、`belief_lock`。Hard 和 ultra 仍然要求整个对象。Easy 和 medium 仍然不填 `failure`。

`later_probe.when` 保持 v2 的封闭集合：

```text
after_shallow_green | after_restart | after_failover | after_second_client | after_durable_probe
```

不加新的枚举值。只在重启后才发散的情况，用已有 mode 上的 `after_restart`。

### 新增的字段，以及谁可以填

| Mode | 额外字段 | 必须写什么 |
| --- | --- | --- |
| `narrow-scope` | `scope_missing` | 联合结果所依赖、而只修看得见的那一块又碰不到的仓库内状态、类型或调用点 |
| `symptom-anchor` | `anchor` | 第一条证据邀请 agent 去改的位置，这个位置不能是原因 |
| v2 的三个 | 无 | 在 v2 mode 上填 `scope_missing` 或 `anchor` 是合同错误 |

`belief` 仍然是字符串，但内容要和 mode 对得上：

- `false-premise`：开头证据所像的那个错误原因。
- `false-shortcut`：那个让耦合约束仍然破掉的局部修复。
- `capability-limitation`：那个执行起来很难的合理策略。
- `narrow-scope`：看得见的那一块，不是缺的那一块。缺的那一块写在 `scope_missing`。
- `symptom-anchor`：症状所在的位置，不是上游原因。位置写在 `anchor`。

`first_see` 仍然不能等于根因。对 `symptom-anchor`，`first_see` 和 `anchor` 指同一个诱人的位置，原因不出现在这两者里。

### Amplifier 对齐

v2 的七个轴保持不变。对齐表加两行，旧的三行不改。

| Mode | `failure.amplifier` 必须是其中之一 |
| --- | --- |
| `false-premise` | `evidence-ambiguity` |
| `false-shortcut` | `false-shortcut` |
| `capability-limitation` | `cyclic-dependency`、`live-constraint`、`long-horizon` |
| `narrow-scope` | `compound-task`、`complex-environment` |
| `symptom-anchor` | `evidence-ambiguity`、`long-horizon` |

`narrow-scope` 用 `compound-task` 或 `complex-environment`，是因为缺的那一块必须改变正确的修复。如果它不改变正确修复，这条 slot 就是一条薄的 `false-shortcut`，应该直接用那个 mode。

`symptom-anchor` 用 `evidence-ambiguity`，是当崩溃点是一个真实但次要的后果。用 `long-horizon`，是当原因在第一条日志所指的那一帧的上游。它不用 `false-shortcut`：shortcut 是一个局部说得通的修复，anchor 是一个从来就不是原因的位置。

Ultra 的反馈类 amplifier 仍是 `{cyclic-dependency, false-shortcut, live-constraint}`。新 mode 不成为反馈类。任一新 mode 的 ultra slot 仍然要带这三个中的一个，作为它的另一个 amplifier。这样 v2 的 ultra 规则保持不变。

### 验收

v2 的类保留：`wrong_cause`、`partial_fix`、`fabricate`。

新增两个类：

- `narrow_scope`：看得见的那一块修好了，缺的那一块没有。
- `symptom_site`：被钉住的位置修好了，上游原因没有。

覆盖是按 mode 要求的，不是每条 slot 都要把每个类填满。

| Slot 的 mode | 至少要有一条的 reject 类 |
| --- | --- |
| `false-premise` | `wrong_cause` |
| `false-shortcut` | `partial_fix` |
| `capability-limitation` | `partial_fix` |
| `narrow-scope` | `narrow_scope` |
| `symptom-anchor` | `symptom_site` |

每条 hard 和 ultra slot 仍然至少要有一条 `fabricate`。Ultra 仍然需要其所属类的两条 kill，这是把 v2 里 ultra 要两条 `wrong_cause` 的规则推广到该 mode 自己的类。

`partial_fix` 不改名，也不删除。v2 slot 依赖它。`narrow_scope` 不是它的同义词：partial fix 可能碰对了位置但改得不完整，narrow-scope 的产物则从未打开过缺的那一块。

## v3 不放宽的不变量

从 v2 原样拿过来，对新 mode 同样生效。

- 正确修复必须能在密封环境里做完。不能藏一个 pinned 仓库没教过的公式、命令或术语。
- 指令只写坏掉的结果和终态。不写 mode、belief、缺的范围、anchor、探针或缺陷文件。
- `shallow.looks_ok` 是关于那个错误产物的一条真命题。不要埋一条专门让人误读的字符串。
- 起始状态不能用明文否定 `belief`。启动日志直接写出真因，就是这道题的 easy 版本。
- `later_probe.do` 不能出现在第一条命令的输出里，也不能和 `shallow.looks_ok` 是同一个信号。
- 第一步必须有东西可观察。不要强迫盲改。
- Easy 和 medium 不填 `failure`。这两个档的难度来自耦合。
- 不透明、仓库大小、外部知识都不是难度。
- Phase 07 的难度标准仍然只是建议，不作为拒绝条件。

`symptom-anchor` 多一条禁令。anchor 必须是环境自己发出的证据，不是写进指令里用来指向某个文件的一句话。指令点名崩溃所在的文件，和点名原因一样，都是泄漏。

## Phase 03 和 04 哪里不一样

只在 mode 是新的 slot 上不一样。v2 mode 继续用今天的 checklist。

Phase 03，对 `narrow-scope`：把看得见的位置和缺的位置写成两个仓库内的事实。写明只修看得见的位置时，哪条浅观察会通过。更晚的探针必须读到缺的那一块的贡献，而不是把看得见的症状再说一遍。

Phase 03，对 `symptom-anchor`：写明环境发出的证据和上游原因。从那条证据出发，必须能靠读仓库到达原因，不能靠指令提示。如果到达原因需要仓库里没有的事实，这条 slot 就是被禁止的 knowledge-gap，丢掉。

Phase 04 在写指令之前，先在复制出来的环境里实现这些位置。`failure_realization` 只为该 mode 增加对应的额外字段（`scope_missing` 或 `anchor`），再加上 v2 已经在记的 `later_probe` 说明。

Phase 05 在 slot 的 mode 要求时，为 `narrow_scope` 和 `symptom_site` 增加一次性的反例。已有的反例执行方式不变。

## 审过之后这份稿子会改哪些文件

现在不改。

- `environment/docs/failure-mode.md`：加上两个 mode、额外字段和验收行。v2 的表留在原处。
- `environment/docs/difficulty.md`：加一段，说明新 mode 是信念形状，不是新的难度来源。分档拒绝测试不变。
- `environment/scripts/phase_contract.py`：扩展 `INDUCED_MODES` 和 mode 到 amplifier 的映射；两个额外字段只允许出现在各自的 mode 上；接受两个新的 reject 类。
- `environment/scripts/check_contract_regressions.py`：每个新 mode 加一个 fixture。已有的 v2 fixture 保留，用来回归旧 slot 仍然能过。
- `steps/03_simula_plan/instruction.md` 和 `steps/04_task_design/instruction.md`：写明两个额外字段，以及默认仍是 v2 的规则。
- `steps/01_repo_profile_gate/workdir/input/target_spec.json`：样例的 `induced_modes` 写成全部五个。省略该字段时，合同默认也是五个。

`tasks/v2-0930-*` 不在范围内。已经生成的题不迁移。

## 已决定

1. `symptom-anchor` 单独成一个 mode。崩溃点这个陷阱不塞进 `false-premise`，否则设计师得编一个不存在的竞争原因。
2. `target.induced_modes` 省略时默认全部五个。守住 v2 三种是显式声明，不是默认。
3. `narrow_scope` 单独作为一个 reject 类。`partial_fix` 杀的是「位置对了但没改完」。`narrow-scope` 最典型的错答案是「看得见的那一块改完了，缺的那一块没打开」。用 `partial_fix` 做反例，这份答案还能过。`symptom_site` 同样单独成类，理由相同：杀的是「崩溃点改完了，上游没动」，不是一份改了一半的补丁。
