"""Numeric checks for the two worked examples in docs/physics-examples.md. Standard library only.

For each example the script does two things:
- evaluates the worked formula numerically (series Bessel functions with bisection; Simpson's rule for
  the Debye integral) and prints the key, the window of the hidden value that gives the key, and the
  labels that common wrong routes give;
- recomputes the key by a second route that does not use the closed form: a direct Hankel transform of
  the limb-darkened disk for Example 1, and a sum over Debye modes with the coth form for Example 2.

The hidden values (theta = 2.917 mas, Theta_D = 417.6 K) are invented for teaching. They are not taken
from any paper.
"""
import math


def bisect(f, a, b, n=200):
    for _ in range(n):
        m = (a + b) / 2
        if f(a) * f(m) <= 0:
            b = m
        else:
            a = m
    return (a + b) / 2


def simpson(g, a, b, n=4000):
    h = (b - a) / n
    return h / 3 * sum((1 if i in (0, n) else (4 if i % 2 else 2)) * g(a + i * h) for i in range(n + 1))


def j0(x, terms=80):
    return sum((-1) ** k * (x / 2) ** (2 * k) / math.factorial(k) ** 2 for k in range(terms))


def j1(x, terms=80):
    return sum((-1) ** k * (x / 2) ** (2 * k + 1) / (math.factorial(k) * math.factorial(k + 1)) for k in range(terms))


# ---------- Example 1: intensity interferometry of a limb-darkened star ----------
MAS = math.pi / 648e6          # one milliarcsecond in radians
LAM = 440e-9                   # wavelength, m
U = 0.6                        # linear limb-darkening coefficient
THETA = 2.917                  # hidden: limb-darkened angular diameter, mas (invented)
O1, H1 = 29.9953, 0.07049      # counter origin and pitch, m


def vis(x, u):
    """Closed form: visibility of a linearly limb-darkened disk, x = pi * B * theta / lambda."""
    if x == 0:
        return 1.0
    return ((1 - u) * j1(x) / x + u * (math.sin(x) - x * math.cos(x)) / x**3) / ((1 - u) / 2 + u / 3)


def vis_hankel(x, u, n=800):
    """Second route: Hankel transform of I(r) = 1 - u (1 - sqrt(1 - r^2)), r in units of the disk radius.
    The substitution r = sin t removes the square-root edge at the limb."""
    prof = lambda t: 1 - u * (1 - math.cos(t))
    w = lambda t: math.sin(t) * math.cos(t)
    num = simpson(lambda t: prof(t) * j0(x * math.sin(t)) * w(t), 0.0, math.pi / 2, n)
    den = simpson(lambda t: prof(t) * w(t), 0.0, math.pi / 2, n)
    return num / den


def first_zero(v, u):
    return bisect(lambda x: v(x, u), 3.0, 5.0, 80)


def baseline(theta, x0):
    return x0 * LAM / (math.pi * theta * MAS)


def label1(b):
    return math.floor((b - O1) / H1)


x0 = first_zero(vis, U)
x0_h = first_zero(vis_hankel, U)
b0 = baseline(THETA, x0)
k1 = label1(b0)
th_hi = x0 * LAM / (math.pi * (O1 + k1 * H1) * MAS)
th_lo = x0 * LAM / (math.pi * (O1 + (k1 + 1) * H1) * MAS)
print("Example 1")
print(f"  first zero: closed form {x0:.6f}, Hankel transform {x0_h:.6f}")
print(f"  uniform disk {first_zero(vis, 0.0):.6f}, fully darkened {first_zero(vis, 1.0):.6f}")
print(f"  B0 = {b0:.4f} m, (B0 - O)/h = {(b0 - O1) / H1:.3f}, key label = {k1}")
print(f"  second route label = {label1(baseline(THETA, x0_h))}")
print(f"  theta window giving the key: ({th_lo:.4f}, {th_hi:.4f}] mas")
for name, b in [
    ("uniform disk (limb darkening ignored)", baseline(THETA, first_zero(vis, 0.0))),
    ("round recall theta = 2.91 mas", baseline(2.91, x0)),
    ("round recall theta = 2.92 mas", baseline(2.92, x0)),
    ("theta read as a radius", baseline(2 * THETA, x0)),
]:
    print(f"  {name}: B = {b:.4f} m, label {label1(b)}")

# ---------- Example 2: recoil-free fraction of a Mossbauer line ----------
E_G = 14.4125e3                # gamma energy, eV
MC2 = 56.9354 * 931.49410e6    # rest energy of the emitting atom, eV
KB = 8.617333e-5               # eV/K
T = 295.0                      # K
THD = 417.6                    # hidden: Debye temperature, K (invented)
O2, H2 = 0.655545, 0.0006073   # counter origin and pitch (dimensionless)
E_R = E_G**2 / (2 * MC2)


def debye_int(y):
    return simpson(lambda x: 1.0 if x == 0 else x / math.expm1(x), 0.0, y)


def lamb_mossbauer(thd, t):
    """Closed form with the zero-point term written out."""
    return math.exp(-(3 * E_R / (2 * KB * thd)) * (1 + 4 * (t / thd) ** 2 * debye_int(thd / t)))


def lamb_mossbauer_modes(thd, t):
    """Second route: k^2 <x^2> = (3 E_R / (k_B Theta_D)) * integral_0^1 s coth(s Theta_D / 2T) ds,
    the Debye-mode average of hbar/(2 M omega) coth(hbar omega / 2 k_B T), with s = omega / omega_D."""
    g = lambda s: 2 * t / thd if s == 0 else s / math.tanh(s * thd / (2 * t))
    return math.exp(-(3 * E_R / (KB * thd)) * simpson(g, 0.0, 1.0))


def label2(f):
    return math.floor((f - O2) / H2)


f0 = lamb_mossbauer(THD, T)
k2 = label2(f0)
lo_t = bisect(lambda th: lamb_mossbauer(th, T) - (O2 + k2 * H2), 300, 600, 80)
hi_t = bisect(lambda th: lamb_mossbauer(th, T) - (O2 + (k2 + 1) * H2), 300, 600, 80)
y = THD / T
print("Example 2")
print(f"  E_R = {E_R * 1e3:.4f} meV, Theta_D/T = {y:.4f}, integral = {debye_int(y):.5f}")
print(f"  bracket = {1 + 4 * debye_int(y) / y**2:.4f}, prefactor = {3 * E_R / (2 * KB * THD):.5f}")
print(f"  f = {f0:.5f}, (f - O)/h = {(f0 - O2) / H2:.3f}, key label = {k2}")
print(f"  second route: f = {lamb_mossbauer_modes(THD, T):.5f}, label {label2(lamb_mossbauer_modes(THD, T))}")
print(f"  Theta_D window giving the key: [{lo_t:.2f}, {hi_t:.2f}) K")
for name, f in [
    ("leading classical Debye limit", math.exp(-6 * E_R * T / (KB * THD**2))),
    ("zero-point term dropped from the bracket",
     math.exp(-(3 * E_R / (2 * KB * THD)) * 4 * (T / THD) ** 2 * debye_int(THD / T))),
    ("zero-point term only (T -> 0)", math.exp(-3 * E_R / (2 * KB * THD))),
    ("Einstein model with Theta_E = Theta_D", math.exp(-(E_R / (KB * THD)) / math.tanh(THD / (2 * T)))),
    ("round recall Theta_D = 417 K", lamb_mossbauer(417.0, T)),
    ("round recall Theta_D = 418 K", lamb_mossbauer(418.0, T)),
    ("round recall Theta_D = 420 K", lamb_mossbauer(420.0, T)),
]:
    print(f"  {name}: f = {f:.5f}, label {label2(f)}")
