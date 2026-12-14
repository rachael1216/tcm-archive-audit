"""Typeset labels in the paper's fonts, retaining vector paths and searchable text."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import run, PIPE, STDOUT
from shutil import which, copyfile

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "figures"
OUT.mkdir(exist_ok=True)
K, B, R, G, W = "#141414", "#254f7e", "#954526", "#757575", "#ffffff"
GRID = "#d8d8d8"


def read(key):
    return json.loads((ROOT / "results" / (key + ".json")).read_text())


class Plate:
    """Coordinates are PDF points from the lower left of the finished figure."""

    def __init__(self, width, height):
        self.w, self.h = width, height
        self.f = plt.figure(figsize=(width / 72, height / 72))
        self.a = self.f.add_axes([0, 0, 1, 1])
        self.a.set(xlim=(0, width), ylim=(0, height))
        self.a.axis("off")
        self.labels = []

    def line(self, x1, y1, x2, y2, c=K, lw=0.5, ls="-", **kwargs):
        self.a.plot(
            [x1, x2], [y1, y2], color=c, lw=lw, ls=ls, solid_capstyle="butt", **kwargs
        )

    def rect(self, x, y, w, h, c=W, ec="none", lw=0.4, **kwargs):
        self.a.add_patch(
            Rectangle((x, y), w, h, facecolor=c, edgecolor=ec, lw=lw, **kwargs)
        )

    def dot(self, x, y, m="o", c=K, ms=4.2, open=False, **kwargs):
        self.a.plot(
            x,
            y,
            marker=m,
            ms=ms,
            mew=0.72,
            mec=c,
            mfc=W if open else c,
            linestyle="none",
            **kwargs,
        )

    def text(self, x, y, s, pt=8.5, align="", color=K, angle=0):
        s = str(s)
        if angle:
            s = r"\rotatebox[origin=c]{%s}{%s}" % (angle, s)
        self.labels.append(
            r"\put(%.4f,%.4f){\makebox(0,0)[%s]{\fontsize{%s}{%s}\selectfont\color[HTML]{%s}\strut %s}}%%"
            % (x, y, align, pt, pt * 1.12, color[1:].upper(), s)
        )

    def save(self, name):
        if not which("pdflatex"):
            raise SystemExit(
                "Install pdfLaTeX (TeX Live) for typeset figures or run reproduce.py --quick."
            )
        with TemporaryDirectory() as td:
            d = Path(td)
            self.f.savefig(
                d / "lines.pdf", metadata={"CreationDate": None, "ModDate": None}
            )
            plt.close(self.f)
            source = (
                r"""\documentclass{article}
\usepackage{graphicx,xcolor,amsmath}
\usepackage[T1]{fontenc}\usepackage{lmodern}
\pagestyle{empty}
\pdfinfoomitdate=1
\pdftrailerid{}
\pdfsuppressptexinfo=15
\pdfhorigin=0pt\pdfvorigin=0pt
\begin{document}
\pdfpagewidth=WIDTHbp\pdfpageheight=HEIGHTbp
\unitlength=1bp
\setbox0=\hbox{\begin{picture}(WIDTH,HEIGHT)%
\put(0,0){\includegraphics[width=WIDTHbp,height=HEIGHTbp]{lines.pdf}}%
LABELS
\end{picture}}%
\shipout\box0
\end{document}
""".replace(
                    "WIDTH", str(self.w)
                )
                .replace("HEIGHT", str(self.h))
                .replace("LABELS", "\n".join(self.labels))
            )
            (d / "plate.tex").write_text(source)
            p = run(
                [
                    "pdflatex",
                    "-no-shell-escape",
                    "-halt-on-error",
                    "-interaction=nonstopmode",
                    "plate.tex",
                ],
                cwd=d,
                stdout=PIPE,
                stderr=STDOUT,
            )
            if p.returncode:
                raise RuntimeError(p.stdout.decode(errors="replace")[-1500:])
            copyfile(d / "plate.pdf", OUT / (name + ".pdf"))
            if which("pdftoppm"):
                run(
                    [
                        "pdftoppm",
                        "-png",
                        "-r",
                        "240",
                        "-singlefile",
                        str(OUT / (name + ".pdf")),
                        str(OUT / name),
                    ],
                    check=True,
                )


from concordance import roles

audit, ctx = read("audit"), read("context")
policies = ["text", "chapter", "formula", "row"]
labels = ["Whole text", "Locator", "Formula", "Entry"]
style = [(B, "o", "-", False), (K, "s", "--", True), (R, "^", ":", False)]


def excerpt():
    p = Plate(345, 102)
    l, r = roles["ma_huang_tang"], roles["ding_chuan_tang"]
    for i, key in enumerate(["Ma Huang Tang", "Ding Chuan Tang"]):
        dx = i * 198
        p.text(73.5 + dx, 94, r"\emph{%s}" % key, 9.4)
        p.line(dx + 2, 85, dx + 145, 85, lw=0.55)
        p.line(dx + 2, 22, dx + 145, 22, lw=0.4)
        p.text(73.5 + dx, 10, ["(a) Roles sought", "(b) Candidate citation"][i], 9)
    for j, k in enumerate(l):
        y = 76 - 15 * j
        herb = k.replace("_", " ").title()
        p.text(6, y, herb, 9, "l")
        p.text(141, y, r"\emph{%s}" % l[k], 9, "r")
        p.text(204, y, r"\emph{%s}" % r[k] if k in r else "---", 9, "l")
        p.text(339, y, herb, 9, "r")
        if k not in r:
            continue
        if l[k] == r[k]:
            p.line(151, y, 194, y, c=B, lw=0.73)
            for x in [151, 194]:
                p.dot(x, y, c=B, ms=2.4)
        else:
            for x in [151, 179]:
                p.line(x, y, x + 15, y, c=R, lw=0.64, ls=(0, (3, 1.8)))
            p.text(172.5, y, r"$\ne$", 9, color=R)
    p.save("excerpt")


def coverage():
    p = Plate(345, 149)
    for i, key in enumerate(["full", "observed"]):
        left = 60 + i * 159
        n = [112, 5887][i]
        span = 113
        for v in (0, 25, 50, 75, 100):
            x = left + span * v / 100
            if not v:
                p.line(x, 36, x, 116, "#858585", 0.42)
            p.line(x, 33, x, 36)
            p.text(x, 26, str(v) + (r"\%" if v == 100 else ""), 8)
        p.line(left, 36, left + span, 36)
        p.text(
            left + span / 2,
            9,
            ["(a) Full lists ($n=112$)", r"(b) Triples ($n=5{,}887$)"][i],
            9,
        )
        for j, k in enumerate(policies):
            nums = (
                [n - audit["full"][k][str(t)].get("lost", 0) for t in (0, 1)]
                if not i
                else [n - d.get("None", 0) for d in audit["observed"][k]]
            )
            y = 114 - j * 21
            if not i:
                p.text(left - 7, y, labels[j], 8.4, "r")
            x0, x1 = [left + span * x / n for x in nums]
            p.line(x0, y, x1, y, c=G, lw=0.6)
            p.dot(x0, y, "o", K, 4.8, True)
            p.dot(x1, y, "s", B, 4.1)
            p.text(x0, y + 6.4, f"{nums[0]:,}", 8)
            p.text(max(left + 4, x1 + 1), y + 6.4, f"{nums[1]:,}", 8, "", B)
    for x, lab, m, c, o in [
        (77, "No loss", "o", K, True),
        (165, "Any one text lost", "s", B, False),
    ]:
        p.dot(x, 139, m, c, 4.6, o)
        p.text(x + 8, 139, lab, 8.5, "l")
    p.save("coverage")


def context():
    p = Plate(345, 169)
    data = {
        k: {s: n - v for s, v in ctx["loss"][k].items()}
        for k, n in zip(policies[1:], [90, 112, 112])
    }
    names = sorted(ctx["concentration"], key=lambda q: -q[2])[:9]
    for j, (s, _, _) in enumerate(names):
        y = 140 - 12.5 * j
        p.text(
            85,
            y,
            r"\emph{%s}" % ("He Ji Ju Fang" if j == 1 else s.replace("_", " ").title()),
            7.9,
            "r",
        )
    for x0, w in [(90, 87), (227, 111)]:
        for n in range(0, 25, 6):
            x = x0 + n * w / 24
            p.line(x, 33, x, 146, GRID if n else K, 0.35)
            p.line(x, 30.5, x, 33)
            p.text(x, 24, n, 8)
        p.line(x0, 33, x0 + w, 33)
    for n in range(0, 33, 8):
        y = 33 + 113 * n / 32
        if n:
            p.line(227, y, 338, y, GRID, 0.35)
        p.line(224.5, y, 227, y)
        p.text(221, y, n, 8, "r")
    p.text(202, 90, "Number of texts", 8.5, angle=90)
    for j, (k, (c, m, ls, o)) in enumerate(zip(policies[1:], style)):
        for i, (s, _, _) in enumerate(names):
            p.dot(
                90 + 87 * data[k][s] / 24,
                140 - 12.5 * i + (1 - j) * 3.4,
                m,
                c,
                3.0,
                o,
                zorder=5,
            )
        yvals = [
            33 + 113 * sum(v >= n for v in data[k].values()) / 32 for n in range(25)
        ]
        for n in range(1, 25):
            x = 227 + 111 * n / 24
            p.line(x - 111 / 24, yvals[n - 1], x, yvals[n - 1], c, 0.72, ls)
            p.line(x, yvals[n - 1], x, yvals[n], c, 0.72, ls)
            if yvals[n] != yvals[n - 1] and yvals[n] != 33:
                p.dot(x, yvals[n], m, c, 3.3, o, zorder=5)
        x = 67 + 80 * j
        p.line(x, 160, x + 16, 160, c, 0.75, ls)
        p.dot(x + 8, 160, m, c, 3.8, o)
        p.text(x + 21, 160, labels[j + 1], 8.5, "l")
    p.text(92, 8, "(a) Additional lists lost", 9)
    p.text(280, 8, r"(b) At least $k$ lists lost", 9)
    p.save("context")


def grid():
    p = Plate(345, 139)
    for j, k in enumerate(policies[1:]):
        x0 = 15 + 115 * j
        for u in range(4):
            p.text(x0 - 8, 117 - 24 * u, "JCZS"[u], 8)
            p.text(x0 + 12 + 24 * u, 24, "JCZS"[u], 8)
            for v in range(4):
                x, y = x0 + 24 * v, 105 - 24 * u
                for w in range(4):
                    z = audit["grid"][k][0][16 * v + 4 * u + w]
                    xx, yy = x + 12 * (w % 2), y + 12 * (1 - w // 2)
                    if z:
                        p.rect(xx, yy, 12, 12, [W, "#e3ebf4", "#bfd2e6", "#8cafd1"][z])
                    p.text(
                        xx + 6,
                        yy + 6,
                        z if z is not None else r"$\times$",
                        8,
                        "",
                        R if z is None else K,
                    )
        for u in range(5):
            p.line(x0 + 24 * u, 33, x0 + 24 * u, 129, G, 0.39, zorder=3)
            p.line(x0, 33 + 24 * u, x0 + 96, 33 + 24 * u, G, 0.39, zorder=3)
        p.text(x0 + 48, 8, "(%s) %s" % ("abc"[j], labels[j + 1]), 9)
    p.save("grid")


if __name__ == "__main__":
    excerpt()
    coverage()
    context()
    grid()
