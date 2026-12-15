# Generate the tidal pattern seen in the background on ysabelwang.github.io
# Created and published with Claude

import numpy as np
import matplotlib.pyplot as plt

width, height = 2880, 960
hours = 72
n_lines = 66
rng = np.random.default_rng(11)

x = np.linspace(0, width, width // 8 + 1)
t = x / width * hours
s = 2 * np.pi * np.arange(n_lines)[:, None] / n_lines

periods = {"M2": 12.4206, "S2": 12.0000, "N2": 12.6583, "K1": 23.9345, "O1": 25.8193}
amplitudes = {"M2": 1.00, "S2": 0.22, "N2": 0.21, "K1": 0.30, "O1": 0.22}
omega = {k: 2 * np.pi / p for k, p in periods.items()}

tide = np.zeros_like(t)
for k in periods:
    tide = tide + 34 * amplitudes[k] * np.cos(omega[k] * t - rng.uniform(0, 2 * np.pi))

spread = np.zeros((n_lines, len(t)))
for k, l, a in [("M2", 2, 0.55), ("S2", -3, 0.35), ("N2", 3, 0.3),
                ("K1", -2, 0.45), ("O1", 4, 0.35), ("M2", -5, 0.25)]:
    spread = spread + a * np.sin(omega[k] * t + l * s + rng.uniform(0, 2 * np.pi))

weights = np.exp(0.8 * spread)
gaps = height * weights / weights.sum(axis=0)
y = tide + np.vstack([np.zeros(len(t)), np.cumsum(gaps, axis=0)[:-1]])

paths = []
for dy in (-height, 0, height):
    for line in y + dy:
        if line.max() < -4 or line.min() > height + 4:
            continue
        paths.append('<path d="M' + " ".join(f"{a:.0f} {b:.1f}" for a, b in zip(x, line)) + '"/>')
with open("tides.svg", "w") as f:
    f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}"><g fill="none" stroke="#ffffff" '
            f'stroke-opacity="0.8" stroke-width="1.1">' + "".join(paths) + "</g></svg>")

fig = plt.figure(figsize=(width / 100, height / 100), facecolor="#3e4f66")
ax = fig.add_axes([0, 0, 1, 1])
for dy in (-height, 0, height):
    for line in y + dy:
        ax.plot(x, line, color="white", lw=0.8, alpha=0.8)
ax.set_xlim(0, width)
ax.set_ylim(height, 0)
ax.axis("off")
fig.savefig("tides.png", dpi=100, facecolor="#3e4f66")
plt.show()
