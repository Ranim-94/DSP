"""

The script plots the basic functions used in the Fourier transform table
of the simulation report (section 4.2 in Lathi):
    unit gate rect(x), unit triangle Delta(x) and sinc(x) = sin(x)/x

run: python plot_basic_functions.py [output folder]

It creates 3 figures (pdf):
    basic_rect.pdf, basic_triangle.pdf, basic_sinc.pdf

"""

import sys
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt


def rect(x):
    """Unit gate: height 1, width 1, equal to 0.5 at |x| = 0.5"""
    x = np.abs(x)
    return np.where(x < 0.5, 1.0, np.where(x == 0.5, 0.5, 0.0))


def triangle(x):
    """Unit triangle: height 1, TOTAL width 1"""
    return np.maximum(1 - 2 * np.abs(x), 0)


def sinc(x):
    """Lathi definition: sin(x)/x

    np.sinc(x) = sin(pi x)/(pi x), so we divide the argument by pi
    """
    return np.sinc(np.asarray(x) / np.pi)


def set_axes(ax, xlabel, title, xticks, xlabels, xlim, ylim=(-0.15, 1.25)):
    """Axes crossing at the origin, as in a textbook drawing"""
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines["left"].set_position("zero")
    ax.spines["bottom"].set_position("zero")
    ax.set_xticks(xticks, xlabels)
    ax.set_yticks([])
    ax.text(0.02 * (xlim[1] - xlim[0]), 1.02, "$1$", va="bottom")  # height of the pulse
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_xlabel(xlabel, loc="right")
    ax.set_title(title)


def plot_pulse(func, name, symbol, out_dir):
    """Left: unit function of x. Right: same function of t/tau"""
    tau = 2.0  # only for the drawing: the ticks are written in terms of tau
    half = ["$-1/2$", "", "$1/2$"]
    half_tau = [r"$-\tau/2$", "", r"$\tau/2$"]
    lim = 1.5

    x = np.linspace(-lim, lim, 3001)

    fig, axs = plt.subplots(1, 2, figsize=(6.4, 2.3))
    axs[0].plot(x, func(x), "b", lw=1.8)
    axs[1].plot(x, func(x / tau), "b", lw=1.8)

    if func is rect:  # value 1/2 at the edges
        for ax, edge in zip(axs, (0.5, tau / 2)):
            ax.plot([-edge, edge], [0.5, 0.5], "bo", ms=4)

    set_axes(axs[0], "$x$", rf"(a) ${symbol}(x)$", [-0.5, 0, 0.5], half, (-lim, lim))
    set_axes(axs[1], "$t$", rf"(b) ${symbol}(t/\tau)$",
             [-tau / 2, 0, tau / 2], half_tau, (-lim, lim))

    fig.tight_layout()
    fig.savefig(out_dir / f"{name}.pdf")


def plot_sinc(out_dir):
    """Left: sinc(x) and its envelope. Right: sinc(pi F tau)"""
    n = np.arange(-3, 4)
    x = np.linspace(-3.7 * np.pi, 3.7 * np.pi, 3000)  # even nb of points: x = 0 is skipped
    env = 1 / np.abs(x)
    env[env > 1] = np.nan

    lab_a = [r"$-3\pi$", r"$-2\pi$", r"$-\pi$", "0", r"$\pi$", r"$2\pi$", r"$3\pi$"]
    lab_b = [r"$-3/\tau$", r"$-2/\tau$", r"$-1/\tau$", "0",
             r"$1/\tau$", r"$2/\tau$", r"$3/\tau$"]

    fig, axs = plt.subplots(1, 2, figsize=(6.4, 2.6))
    axs[0].plot(x, env, "k--", lw=0.8, label=r"$\pm 1/x$")
    axs[0].plot(x, -env, "k--", lw=0.8)
    axs[0].plot(x, sinc(x), "b", lw=1.8)
    axs[0].legend(loc="upper right", frameon=False, fontsize=9)
    axs[1].plot(x / np.pi, sinc(x), "b", lw=1.8)  # x = pi F tau, drawn with tau = 1

    set_axes(axs[0], "$x$", r"(a) $\mathrm{sinc}(x)$", n * np.pi, lab_a,
             (x[0], x[-1]), (-0.6, 1.25))
    set_axes(axs[1], "$F$", r"(b) $\mathrm{sinc}(\pi F \tau)$", n, lab_b,
             (x[0] / np.pi, x[-1] / np.pi), (-0.6, 1.25))

    # tick labels below the plot (not on the curve), dotted lines show the zeros
    for ax in axs:
        ax.spines["bottom"].set_position(("axes", 0))
        ax.axhline(0, color="k", lw=0.8)
        ax.grid(True, axis="x", ls=":", lw=0.7)
        ax.tick_params(axis="x", labelsize=9)

    fig.tight_layout()
    fig.savefig(out_dir / "basic_sinc.pdf")


def main():
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    out_dir.mkdir(parents=True, exist_ok=True)

    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": "cmr10",
        "mathtext.fontset": "cm",
        "axes.formatter.use_mathtext": True,
        "font.size": 11,
        "axes.titlesize": 11,
    })

    plot_pulse(rect, "basic_rect", r"\mathrm{rect}", out_dir)
    plot_pulse(triangle, "basic_triangle", r"\Delta", out_dir)
    plot_sinc(out_dir)


if __name__ == "__main__":
    main()
