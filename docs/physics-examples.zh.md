# 物理题示例

[English](physics-examples.md) · 配套文档：[multi-agent-workflow.zh.md](multi-agent-workflow.zh.md)

这一页展示一道构建得好的物理题长什么样，以及常见的失败长什么样。流程文档解释这个模式为什么有效，这一页把它落到具体的物理上。

**关于这些示例。** 它们照搬了我们做成功的题的结构，但物理是新的，每个隐藏数值都是编的。它们是教学示例，不是测过的题：

- 为了每道题能放进一页，核心写得比较短，也比较常见。真正的题需要更少见的专业步骤和更深的观测量。
- 隐藏数值都是编的，所以没有哪一行真实表格能和它们对上。
- `examples/check_examples.py` 对解答里的公式做数值计算，复现本页的每一个数字；它还用不依赖闭式解的第二条路线重算每个答案。
- 通过率没有实测过。示例展示的是每条路线给出什么标签，而不是模型多常走这条路线。

## 一张表看懂这个模式

| 部分 | 作用 | 在示例里 |
|---|---|---|
| 专家步骤 | 让题目站得住。专家知道，优秀本科生不知道。 | 带临边昏暗的强度干涉；Debye 模型下的 Lamb-Mössbauer 因子 |
| 一个记得一半的数值 | 决定通过率。在题里作为已知条件，出自某张表的某一行。 | 一颗恒星的角直径；一个 Debye 温度 |
| 自然的作用 | 这个数和物理里某个自然尺度是同一类量。 | 角度测量里的角度；热学问题里的温度 |
| 整数答案 | 唯一确切的答案。隐藏数值的一段范围对应它。 | 计数标签 floor((X − O)/h) |
| 计数参数 (O, h) | 以隐藏数值为单位移动窗口。题里写明它与隐藏数值无关。 | 选好原点和步长，让窗口里没有 0.01 mas（或 1 K）的整倍数 |

## 示例 1：临边昏暗恒星的第一个零点

### 题目（求解者看到的样子）

> An intensity interferometer observes a single star at wavelength $\lambda = 440\,\mathrm{nm}$. It records the normalized intensity correlation $g^{(2)}(B)$ between two telescopes as a function of their projected baseline $B$.
>
> - The star is a circular disk with linear limb darkening, $I(\mu) = I_0[1 - u(1-\mu)]$, where $\mu$ is the cosine of the angle between the line of sight and the local surface normal, and $u = 0.6$.
> - The angular diameter $\theta$ is the limb-darkened diameter in Table 2 of [a cited interferometry paper], in the row for [a named star] in [a named band and epoch].
> - Telescope apertures, bandwidth, and detector noise are negligible.
> - The counter has origin $O = 29.9953\,\mathrm{m}$ and pitch $h = 0.07049\,\mathrm{m}$. Neither depends on $\theta$.
>
> Let $B_0$ be the shortest nonzero baseline at which the excess correlation $g^{(2)}(B) - 1$ vanishes. What is the integer label $\lfloor (B_0 - O)/h \rfloor$?

本例的隐藏数值是编的：$\theta = 2.917\,\mathrm{mas}$。

### 解答

第 1 步：把关联和可见度联系起来。
- 对热光，$g^{(2)}(B) = 1 + \beta|V(B)|^2$，其中 $\beta > 0$ 是对比度因子，$V$ 是复可见度。
- 超额关联为零的地方，就是 $V$ 为零的地方。

第 2 步：写出临边昏暗圆盘的可见度。
- 令 $x = \pi B \theta / \lambda$：
- $V(x) = \dfrac{(1-u)\,J_1(x)/x + u\,(\sin x - x\cos x)/x^3}{(1-u)/2 + u/3}$。
- 第二项是昏暗部分，等于 $\sqrt{\pi/2}\,J_{3/2}(x)/x^{3/2}$。
- 检查：$V(0) = 1$。

第 3 步：求第一个零点。
- $u = 0.6$ 时，第一个零点是 $x_0 = 4.14698$。
- 作为对照：均匀圆盘是 $3.83171$，完全昏暗的圆盘是 $4.49341$。

第 4 步：换算成基线和标签。
- $B_0 = x_0 \lambda / (\pi\theta) = 41.0699\,\mathrm{m}$，$\theta$ 用弧度。
- $(B_0 - O)/h = 157.11$。

答案：157

### 为什么这样设计

- **专家步骤**是临边昏暗圆盘的可见度，以及知道昏暗会移动零点。优秀本科生会写的是均匀圆盘公式。
- **隐藏数值**是一个角度，观测量是一个依赖角度的基线。它属于这道物理题。
- **窗口。** $\theta$ 在 $(2.9125, 2.9175]$ mas 内都给出这个答案，宽约 0.17%。整齐的数 2.91 和 2.92 mas 都特意放在窗口之外，各离边界 0.0025 mas。

### 错误路线和它们给出的标签

| 路线 | $B_0$ (m) | 标签 |
|---|---|---|
| 忽略临边昏暗（均匀圆盘） | 37.948 | 112 |
| 回忆成 $\theta \approx 2.91$ mas | 41.169 | 158 |
| 回忆成 $\theta \approx 2.92$ mas | 41.028 | 156 |
| 把 $\theta$ 当成半径 | 20.535 | 差得很远 |

第一行是物理陷阱。中间两行展示一点记忆误差怎样改变标签。

## 示例 2：Mössbauer 谱线的无反冲分数

### 题目

> A $^{57}$Fe Mössbauer source emits the $14.4125\,\mathrm{keV}$ line from atoms of mass $56.9354\,\mathrm{u}$, held in a cubic lattice at $T = 295\,\mathrm{K}$.
>
> - Treat the lattice vibrations in the Debye model, with Debye temperature $\Theta_D$.
> - $\Theta_D$ is the value in Table 3 of [a cited paper], in the row for [a named sample], fitted from the temperature dependence of the recoil-free fraction.
> - Take $k_B = 8.617333 \times 10^{-5}\,\mathrm{eV/K}$ and $1\,\mathrm{u}\,c^2 = 931.49410\,\mathrm{MeV}$.
> - The counter has origin $O = 0.655545$ and pitch $h = 0.0006073$. Neither depends on $\Theta_D$.
>
> Let $f$ be the recoil-free fraction of the line. What is the integer label $\lfloor (f - O)/h \rfloor$?

本例的隐藏数值是编的：$\Theta_D = 417.6\,\mathrm{K}$。

### 解答

第 1 步：反冲能。
- $E_R = E_\gamma^2 / (2Mc^2) = 1.9583\,\mathrm{meV}$。

第 2 步：Debye 模型下的无反冲分数。
- $f = \exp(-k^2\langle x^2\rangle)$，其中 $k = E_\gamma/\hbar c$，$\langle x^2\rangle$ 是沿 γ 方向的均方位移。
- 在 Debye 模型里：
- $f = \exp\!\left\{-\dfrac{3E_R}{2k_B\Theta_D}\left[1 + 4\left(\dfrac{T}{\Theta_D}\right)^2 \displaystyle\int_0^{\Theta_D/T} \frac{x\,dx}{e^x - 1}\right]\right\}$。
- 其中的"1"是零点振动。把它丢掉是一条错误路线。
- 令 $y = \Theta_D/T$，积分等于 $y - y^2/4 + O(y^3)$。乘以 $4/y^2$ 后得到一个 $-1$，正好抵消零点项的 $+1$。领头阶剩下的就是经典形式 $\exp(-6E_RT/k_B\Theta_D^2)$。
- 在 $T/\Theta_D = 0.71$ 时，这个领头项把 $f$ 高估了 0.0099，约 16 个计数步长。

第 3 步：代入数值。
- $\Theta_D/T = 1.4156$，积分值是 $0.99189$。
- 方括号是 $1 + 4(0.70642)^2(0.99189) = 2.9799$。
- 前因子 $3E_R/(2k_B\Theta_D) = 0.08163$。
- $f = \exp(-0.08163 \times 2.9799) = \exp(-0.24325) = 0.78408$。

第 4 步：标签。
- $(f - O)/h = 211.65$。

答案：211

### 为什么这样设计

- **专家步骤**是带完整 Debye 积分和零点项的 Lamb-Mössbauer 因子。常见的捷径是经典领头项，而它在这里会落到错误的区间。
- **隐藏数值**是热学问题里的一个温度。Debye 温度随测量方法和样品而不同，模型知道大致范围，但不知道某一行拟合结果。这正是能产生散布的那种数据。
- **窗口。** $\Theta_D$ 在 $[417.15, 417.85)$ K 内都给出这个答案，宽约 0.17%。窗口里没有整数开尔文：417 和 418 K 都刚好在窗口之外。

### 错误路线和它们给出的标签

| 路线 | $f$ | 标签 |
|---|---|---|
| 经典 Debye 领头项 | 0.79401 | 228 |
| 从方括号里丢掉零点项 | 0.85077 | 321 |
| 只有零点项（$T \to 0$） | 0.92161 | 438 |
| Einstein 模型，取 $\Theta_E = \Theta_D$ | 0.91456 | 426 |
| 回忆成 $\Theta_D \approx 417$ K | 0.78356 | 210 |
| 回忆成 $\Theta_D \approx 418$ K | 0.78442 | 212 |
| 回忆成 $\Theta_D \approx 420$ K | 0.78614 | 215 |

## 每个示例说明了什么

- **把数值写进题里，通过率就塌了。** 题里给出 $\theta$ 或 $\Theta_D$ 后，两道题都只是细心但常规的计算。在我们的运行里，这种形状的题几乎每次都被做对。
- **把数值完全藏起来，通过率往另一头塌。** 数值出自一行没人记得的表格时，作答路线都对，但落不进区间。
- **窗口就是旋钮，计数参数负责移动它。** 改 $O$ 或 $h$，就以隐藏数值为单位移动窗口，而不碰物理。批次之间就是这样调题的。
- **陷阱用来标记专家步骤。** 列出的这些捷径（均匀圆盘、经典极限），即使隐藏数值是对的，也会给出不同的标签。在我们的运行里，强模型很少掉进这类陷阱，大多数失手来自回忆的数值。

## 反例

下面每一种失败都是我们遇到过的，只保留了它的形状。

| 形状 | 发生了什么 | 修法 |
|---|---|---|
| **完全藏起来的数值。** 来自某一次冷门测量的常数。 | 没人做出来。每次作答路线都对，数值都错。 | 用模型记得一半的数，不用它们完全不知道的数。 |
| **什么都给出。** 一个所有数值都已知、干净的两步推导。 | 几乎每次都被做出来，即使有专业步骤。 | 把一个已知量换成记得一半的表格数值。 |
| **干净公式链里的陷阱。** "朴素公式给出一个看似合理的错答。" | 强模型看出了陷阱，绕开了。 | 陷阱不决定通过率，用记忆散布来定。 |
| **捆绑的数值。** 把一个不相关领域的数值当作无量纲因子塞进题里。 | 被看成两道不相关的题拼在一起。 | 这个数必须是同一物理里同一类的自然尺度。 |
| **缩放因子题。** 物理部分很常规（恒等式、求根），隐藏数值只是给最后的数乘个比例。 | 被看成太浅。 | 加深观测量背后的物理，而不是加算术。只要周围的物理才是难点，数值决定尺度是没问题的，比如示例 1。 |
| **有名的核心。** 教科书里的不稳定性或知名论文的设定，换了个数。 | 和已有的题太像。 | 换一个新的物理核心；数值和计数参数可以保留。 |
| **两极化的数值。** 基本常数，或收录完善的原子寿命。 | 模型要么答得完全准确，要么答成标题值，中间没有过渡，通过率不平滑。 | 选一个和有名标题值不同的拟合或测量行。 |
| **整齐的数值。** 真值在自己的单位下就是整数。 | 弱一些的模型猜中了。 | 让整齐的数不落在答案区间里，或者换一个数值。 |
| **刀锋。** 一个在题设范围内成立的近似，和精确结果落在不同区间。 | 不公平：一个合理的近似反而失败。 | 调一个参数，直到两者一致。（示例 2 不算刀锋：经典形式差了约 16 个计数步长，不是差一点点。） |
| **数据库查询。** 按编号挑出的目录字段。 | 不是公平的知识题。 | 用论文里的表格或图。 |
| **短程序。** 一个完全给定的有限模型，查一次数据后代码就能算完。 | 没有专家推理了。 | 让难点在物理里，而不是在计算里。 |

## 题目离开流水线之前的检查清单

- [ ] 一个有名字的专家步骤，写在笔记里。
- [ ] 一个隐藏数值，作为已知条件点名到某张表的某一行。
- [ ] 这个数值在物理里起自然的作用。
- [ ] 一个不依赖推导的数值检查能复现答案。
- [ ] 窗口里没有附近的整齐数，边界也不靠近整齐数。
- [ ] 常见猜测（整齐的数、区间原点、教科书估计）都猜不中。
- [ ] 题目允许的任何近似，在区间精度下都足够准确，或者题面已经排除了它。
- [ ] 盲测：不是 n 次对 0 次，也不是几乎 n 次全对。
- [ ] 题面只写已知条件，不暗示方法。
