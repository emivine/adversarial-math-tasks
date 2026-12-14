# Physics question examples

[中文版](physics-examples.zh.md) · Companion to [multi-agent-workflow.md](multi-agent-workflow.md)

This page shows what a well-built question looks like in physics, and what the common failures look like. The workflow guide explains why the pattern works. This page shows it on concrete physics.

**About these examples.** They copy the structure of questions that worked for us, but the physics is new and every hidden value is invented. They are teaching examples, not tested questions:

- Their cores are kept short and fairly well known, so each fits on a page. A real question needs a less familiar specialist step and a deeper observable.
- Their hidden values are made up, so no real table row can be checked against them.
- `examples/check_examples.py` evaluates the worked formulas and reproduces every number on this page. It also recomputes each key by a second route that avoids the closed form.
- The solve rates are not measured. The examples show which label each route gives, not how often a model takes it.

## The pattern in one table

| Part | Job | In the examples |
|---|---|---|
| Expert step | Makes the question legitimate. A specialist knows it, a strong undergraduate does not. | Limb-darkened intensity interferometry; the Lamb-Mössbauer factor in the Debye model |
| One half-known value | Sets the solve rate. Named in the question as a given, from a specific table row. | A stellar angular diameter; a Debye temperature |
| Natural role | The value is the same kind of quantity as a natural scale in the physics. | An angle in an angular measurement; a temperature in a thermal problem |
| Integer answer | One exact key. A range of the hidden value maps to it. | A counter label floor((X − O)/h) |
| Counter (O, h) | Moves the window in units of the hidden value. Stated as independent of it. | Origin and pitch chosen so that no multiple of 0.01 mas (or of 1 K) sits in the window |

## Example 1: the first null of a limb-darkened star

### The question (as a solver would see it)

> An intensity interferometer observes a single star at wavelength $\lambda = 440\,\mathrm{nm}$. It records the normalized intensity correlation $g^{(2)}(B)$ between two telescopes as a function of their projected baseline $B$.
>
> - The star is a circular disk with linear limb darkening, $I(\mu) = I_0[1 - u(1-\mu)]$, where $\mu$ is the cosine of the angle between the line of sight and the local surface normal, and $u = 0.6$.
> - The angular diameter $\theta$ is the limb-darkened diameter in Table 2 of [a cited interferometry paper], in the row for [a named star] in [a named band and epoch].
> - Telescope apertures, bandwidth, and detector noise are negligible.
> - The counter has origin $O = 29.9953\,\mathrm{m}$ and pitch $h = 0.07049\,\mathrm{m}$. Neither depends on $\theta$.
>
> Let $B_0$ be the shortest nonzero baseline at which the excess correlation $g^{(2)}(B) - 1$ vanishes. What is the integer label $\lfloor (B_0 - O)/h \rfloor$?

For this example the hidden value is invented: $\theta = 2.917\,\mathrm{mas}$.

### Solution

Step 1: Link the correlation to the visibility.
- For thermal light, $g^{(2)}(B) = 1 + \beta|V(B)|^2$, with $\beta > 0$ a contrast factor and $V$ the complex visibility.
- The excess correlation vanishes where $V$ does.

Step 2: Write the visibility of a limb-darkened disk.
- With $x = \pi B \theta / \lambda$:
- $V(x) = \dfrac{(1-u)\,J_1(x)/x + u\,(\sin x - x\cos x)/x^3}{(1-u)/2 + u/3}$.
- The second term is the darkened part. It equals $\sqrt{\pi/2}\,J_{3/2}(x)/x^{3/2}$.
- Check: $V(0) = 1$.

Step 3: Find the first zero.
- At $u = 0.6$ the first zero is $x_0 = 4.14698$.
- For comparison: a uniform disk gives $3.83171$, a fully darkened disk $4.49341$.

Step 4: Convert to a baseline and a label.
- $B_0 = x_0 \lambda / (\pi\theta) = 41.0699\,\mathrm{m}$, with $\theta$ in radians.
- $(B_0 - O)/h = 157.11$.

Answer: 157

### Why it is built this way

- **The expert step** is the limb-darkened visibility, and knowing that the darkening moves the null. A uniform-disk formula is what a strong undergraduate would write.
- **The hidden value** is an angle, and the observable is an angle-dependent baseline. It belongs in the physics.
- **The window.** The key holds for $\theta$ in $(2.9125, 2.9175]$ mas, about 0.17% wide. The round values 2.91 and 2.92 mas both fall outside it, each 0.0025 mas from an edge, on purpose.

### Wrong routes and the labels they give

| Route | $B_0$ (m) | Label |
|---|---|---|
| Limb darkening ignored (uniform disk) | 37.948 | 112 |
| Recalls $\theta \approx 2.91$ mas | 41.169 | 158 |
| Recalls $\theta \approx 2.92$ mas | 41.028 | 156 |
| Reads $\theta$ as a radius | 20.535 | far off |

The first row is the physics trap. The middle rows show how a small recall error moves the label.

## Example 2: the recoil-free fraction of a Mössbauer line

### The question

> A $^{57}$Fe Mössbauer source emits the $14.4125\,\mathrm{keV}$ line from atoms of mass $56.9354\,\mathrm{u}$, held in a cubic lattice at $T = 295\,\mathrm{K}$.
>
> - Treat the lattice vibrations in the Debye model, with Debye temperature $\Theta_D$.
> - $\Theta_D$ is the value in Table 3 of [a cited paper], in the row for [a named sample], fitted from the temperature dependence of the recoil-free fraction.
> - Take $k_B = 8.617333 \times 10^{-5}\,\mathrm{eV/K}$ and $1\,\mathrm{u}\,c^2 = 931.49410\,\mathrm{MeV}$.
> - The counter has origin $O = 0.655545$ and pitch $h = 0.0006073$. Neither depends on $\Theta_D$.
>
> Let $f$ be the recoil-free fraction of the line. What is the integer label $\lfloor (f - O)/h \rfloor$?

For this example the hidden value is invented: $\Theta_D = 417.6\,\mathrm{K}$.

### Solution

Step 1: Recoil energy.
- $E_R = E_\gamma^2 / (2Mc^2) = 1.9583\,\mathrm{meV}$.

Step 2: Recoil-free fraction in the Debye model.
- $f = \exp(-k^2\langle x^2\rangle)$, with $k = E_\gamma/\hbar c$ and $\langle x^2\rangle$ the mean square displacement along the gamma direction.
- In the Debye model:
- $f = \exp\!\left\{-\dfrac{3E_R}{2k_B\Theta_D}\left[1 + 4\left(\dfrac{T}{\Theta_D}\right)^2 \displaystyle\int_0^{\Theta_D/T} \frac{x\,dx}{e^x - 1}\right]\right\}$.
- The "1" is the zero-point motion. Dropping it is a wrong route.
- For $y = \Theta_D/T$, the integral is $y - y^2/4 + O(y^3)$. Times $4/y^2$, this gives a $-1$ that cancels the zero-point $+1$. What is left at leading order is the classical form $\exp(-6E_RT/k_B\Theta_D^2)$.
- At $T/\Theta_D = 0.71$ that leading term overestimates $f$ by 0.0099, about 16 counter pitches.

Step 3: Evaluate.
- $\Theta_D/T = 1.4156$, and the integral is $0.99189$.
- The bracket is $1 + 4(0.70642)^2(0.99189) = 2.9799$.
- The prefactor is $3E_R/(2k_B\Theta_D) = 0.08163$.
- $f = \exp(-0.08163 \times 2.9799) = \exp(-0.24325) = 0.78408$.

Step 4: Label.
- $(f - O)/h = 211.65$.

Answer: 211

### Why it is built this way

- **The expert step** is the Lamb-Mössbauer factor with the full Debye integral and the zero-point term. The leading classical form is the common shortcut, and here it lands in the wrong bin.
- **The hidden value** is a temperature in a thermal problem. Debye temperatures differ by method and sample, so models know the ballpark but not one fitted row. That is the profile that gives a spread.
- **The window.** The key holds for $\Theta_D$ in $[417.15, 417.85)$ K, about 0.17% wide. No whole number of kelvin lies inside it: 417 and 418 K fall just outside.

### Wrong routes and the labels they give

| Route | $f$ | Label |
|---|---|---|
| Leading classical Debye limit | 0.79401 | 228 |
| Zero-point term dropped from the bracket | 0.85077 | 321 |
| Zero-point term only ($T \to 0$) | 0.92161 | 438 |
| Einstein model with $\Theta_E = \Theta_D$ | 0.91456 | 426 |
| Recalls $\Theta_D \approx 417$ K | 0.78356 | 210 |
| Recalls $\Theta_D \approx 418$ K | 0.78442 | 212 |
| Recalls $\Theta_D \approx 420$ K | 0.78614 | 215 |

## What each example teaches

- **Print the value and the rate collapses.** With $\theta$ or $\Theta_D$ in the text, both examples become a careful but routine calculation. Questions of this shape were solved nearly every time in our runs.
- **Hide it completely and the rate collapses the other way.** When the value came from a row nobody remembered, attempts took the right route and missed the bin.
- **The window is the knob, and the counter moves it.** Changing $O$ or $h$ moves the window in units of the hidden value without touching the physics. That is how a question is tuned between batches.
- **Traps mark the expert step.** The listed shortcuts (uniform disk, classical limit) give different labels even when the hidden value is right. In our runs strong models rarely fell for such traps. Most misses came from the recalled value.

## Anti-examples

Each failure below is one we hit, stripped down to its shape.

| Shape | What happened | Fix |
|---|---|---|
| **The fully hidden value.** A constant from a single obscure measurement. | No one solved it. Every attempt had the right route and a wrong value. | Use a value models half remember, never one they do not know at all. |
| **Everything printed.** A clean two-step derivation with all numbers given. | Solved almost every time, even with a specialist step. | Move one given into a half-known table value. |
| **A trap in a clean formula chain.** "The naive formula gives a plausible wrong answer." | Strong models saw the trap and avoided it. | Traps do not set the rate. Use the recall spread. |
| **The bundled value.** A value from an unrelated field fed into the problem as a dimensionless factor. | Read as two unrelated questions joined together. | The value must be a natural scale of the same kind in the same physics. |
| **The scale-factor question.** The physics is routine (identities, root finding), and the hidden value only rescales the final number. | Read as shallow. | Deepen the physics of the observable, not the arithmetic. A value that sets the scale is fine when the physics around it is the hard part, as in Example 1. |
| **The famous core.** A textbook instability or a well-known paper setup, with a new number. | Too close to questions that already exist. | A new physics core; the value and counter can stay. |
| **The bimodal value.** A fundamental constant, or a well-tabulated atomic lifetime. | Models gave either the exact value or the headline, nothing in between. No smooth rate. | Pick a fitted or measured row that differs from a famous headline. |
| **The round value.** The true value printed as a whole number in its unit. | Weaker models guessed it. | Keep round values out of the key bin, or swap the value. |
| **The knife edge.** An approximation that is valid in the stated regime lands in a different bin from the exact result. | Unfair: a sound approximation fails. | Move a parameter until both agree. (Example 2 is not a knife edge: the classical form is off by about 16 counter pitches, not by a hair.) |
| **The database lookup.** A catalog field picked by an ID number. | Not a fair knowledge item. | Use a table or figure in a paper. |
| **The short program.** A fully specified finite model that code finishes after one lookup. | No expert reasoning left. | Make the hard part physics, not computation. |

## Checklist before a question leaves the pipeline

- [ ] One named expert step, stated in the notes.
- [ ] One hidden value, named as a given from a specific table row.
- [ ] The value plays a natural role in the physics.
- [ ] A derivation-free numeric check reproduces the key.
- [ ] The window excludes nearby round values, and no edge sits near one.
- [ ] Common guesses (round numbers, the bin origin, a textbook estimate) miss the key.
- [ ] Any approximation the question allows is accurate at the bin's precision, or the text rules it out.
- [ ] Blind solves: not 0 of n, not nearly n of n.
- [ ] The text states givens only, with no hint of the method.
