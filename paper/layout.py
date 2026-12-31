"""Low-level vector drawing and fixed-width typesetting for the research note."""

from __future__ import annotations

from pathlib import Path

import matplotlib
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
GITHUB = "https://github.com/suhanthiru/rediscovering-physics"
PDF = ROOT / "paper" / "Rediscovering-Physics.pdf"
WIDTH, HEIGHT, X = 612, 792, 47
W = WIDTH - 2 * X
INK, BODY, MUTED = "#112F3C", "#1B343E", "#405B65"
TEAL, ORANGE, BLUE = "#006D69", "#AD451F", "#35538D"
RULE, MIST, PALE = "#BBCDCF", "#EEF4F3", "#F7F9F9"
FONTS = Path(matplotlib.get_data_path()) / "fonts" / "ttf"


def color(s):
    return colors.HexColor(s)


def width(text, font, size):
    return pdfmetrics.stringWidth(str(text), font, size)


class Page:
    def __init__(self, output=PDF):
        for short, f in [
            ("s", "Sans"),
            ("b", "Sans-Bold"),
            ("m", "SansMono"),
            ("t", "Serif"),
            ("h", "Serif-Bold"),
            ("i", "Serif-Italic"),
        ]:
            pdfmetrics.registerFont(TTFont(short, str(FONTS / f"DejaVu{f}.ttf")))
        self.c = Canvas(
            str(output), pagesize=(WIDTH, HEIGHT), invariant=1, pageCompression=1
        )
        self.c.setTitle("Rediscovering Physics | What a counterexample can teach")
        self.c.setAuthor("Suhanraj Thirumal · AI-assisted technical study")
        self.c.setSubject(
            "Conservation laws, exact symbolic synthesis and local language models"
        )
        self.n = 0
        self.y = 0

    def text(self, x, y, s, style="s", size=10, fill=BODY, align="left", limit=None):
        s = str(s)
        if any(ord(c) not in pdfmetrics.getFont(style).face.charToGlyph for c in s):
            raise ValueError(f"Missing glyph in {s}")
        length = width(s, style, size)
        if limit is not None and length > limit + 0.05:
            raise ValueError(f"p{self.n}: {s} needs {length:.1f} pt in {limit} pt")
        x -= {"left": 0, "right": length, "center": length / 2}[align]
        if x < X - 2 or x + length > WIDTH - X + 2 or y > HEIGHT - 20:
            raise ValueError(f"p{self.n}: out of bounds {s} at {x, y}")
        self.c.setFillColor(color(fill))
        self.c.setFont(style, size)
        self.c.drawString(x, HEIGHT - y, s)
        return length

    def line(self, x1, y1, x2, y2, fill=RULE, weight=0.6):
        self.c.setStrokeColor(color(fill))
        self.c.setLineWidth(weight)
        self.c.line(x1, HEIGHT - y1, x2, HEIGHT - y2)

    def rect(self, x, y, w, h, fill):
        self.c.setFillColor(color(fill))
        self.c.rect(x, HEIGHT - y - h, w, h, stroke=0, fill=1)

    def dot(self, x, y, r, fill, outline=None):
        self.c.setFillColor(color(fill))
        if outline:
            self.c.setStrokeColor(color(outline))
            self.c.setLineWidth(1)
        self.c.circle(x, HEIGHT - y, r, stroke=int(bool(outline)), fill=1)

    def plot(self, points, shade, weight=1.25, dashed=False):
        p = self.c.beginPath()
        for i, (x, y) in enumerate(points):
            (p.moveTo if i == 0 else p.lineTo)(x, HEIGHT - y)
        self.c.saveState()
        self.c.setLineWidth(weight)
        self.c.setStrokeColor(color(shade))
        self.c.setLineJoin(1)
        if dashed:
            self.c.setDash(4, 2)
        self.c.drawPath(p)
        self.c.restoreState()

    def link(self, x, y, txt, target, size=8.3, style="b"):
        n = self.text(x, y, txt, style, size, TEAL)
        self.c.linkURL(
            target,
            (x, HEIGHT - y - 2, x + n, HEIGHT - y + size),
            relative=0,
            thickness=0,
        )
        return n

    def paragraph(
        self, txt, x=X, w=W, size=10.3, leading=15, style="t", fill=BODY, after=8
    ):
        line = ""
        for word in txt.split():
            candidate = (line + " " + word).strip()
            if width(candidate, style, size) > w:
                self.text(x, self.y + size, line, style, size, fill, limit=w)
                self.y += leading
                line = word
            else:
                line = candidate
        if line:
            self.text(x, self.y + size, line, style, size, fill, limit=w)
            self.y += leading
        self.y += after

    def heading(self, label):
        self.y += 5
        self.text(X, self.y + 12, label, "b", 12, INK, limit=W)
        self.y += 21

    def title(self, label):
        self.text(X, self.y + 21, label, "h", 20.4, INK, limit=W)
        self.y += 36

    def equation(self, label):
        self.rect(X, self.y, W, 32, MIST)
        self.text(X + W / 2, self.y + 20, label, "t", 11.1, INK, "center", limit=W - 20)
        self.y += 42

    def caption(self, txt, after=9):
        self.paragraph(txt, style="s", size=8.75, leading=12.6, fill=MUTED, after=after)

    def table(
        self, headers, rows, widths, align=None, *, size=9.3, rowh=20, high=(), after=10
    ):
        align = align or ["left"] + ["right"] * (len(headers) - 1)
        assert sum(widths) == W
        for i, row in enumerate([headers, *rows]):
            header = i == 0
            if header or i % 2 == 0:
                self.rect(X, self.y, W, rowh, MIST if header else PALE)
            x = X
            for j, (cell, w, a) in enumerate(zip(row, widths, align, strict=True)):
                color = INK if header else TEAL if j in high else BODY
                offset = {"left": 7, "right": w - 7, "center": w / 2}[a]
                self.text(
                    x + offset,
                    self.y + rowh * 0.5 + size * 0.33,
                    cell,
                    "b" if header or j in high else "s",
                    size - 0.6 if header else size,
                    color,
                    a,
                    limit=w - 12,
                )
                x += w
            self.y += rowh
            if header:
                self.line(X, self.y, X + W, self.y, TEAL, 0.7)
        self.line(X, self.y, X + W, self.y)
        self.y += after

    def page(self, section, links):
        if self.n:
            self.end()
        self.n += 1
        key = f"page-{self.n}"
        self.c.bookmarkPage(key)
        self.c.addOutlineEntry(section, key, level=0)
        self.text(X, 32, "REDISCOVERING PHYSICS", "b", 8.5, TEAL)
        self.text(X + W, 32, section.upper(), "s", 8.5, MUTED, "right")
        self.line(X, 41, X + W, 41, TEAL, 1.1)
        self.line(X, 747, X + W, 747)
        offset = X
        for label, url in links:
            if not url.startswith("https://"):
                if not (ROOT / url).is_file():
                    raise ValueError(f"Missing source {url}")
                url = GITHUB + "/blob/main/" + url
            offset += self.link(offset, 763, label, url, 8) + 16
        self.text(X + W, 763, f"{self.n:02}", "b", 9, INK, "right")
        self.y = 57

    def end(self):
        print(f"page {self.n}: {self.y:.1f} / 737")
        if self.y > 745:
            raise ValueError(f"page {self.n} overflows by {self.y - 737:.2f}")
        self.c.showPage()

    def save(self):
        self.end()
        self.c.save()
