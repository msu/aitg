#!/usr/bin/env python3
"""Make the SVG diagrams for the lab pages.

Run: python3 lab/diagrams.py
It writes lab/img/*.svg. Edit the diagrams in this file, not in the SVG files.

Shapes (common system diagram notation):
  component   rectangle with a title band
  store       cylinder (database or object storage)
  actor       stick figure (a person)
  boundary    dashed rectangle (a computer or a group of servers)
  message     solid arrow for a request, dashed arrow for a response
  fragment    UML frame with a label tab (opt, alt)
"""
import pathlib
from html import escape

OUT = pathlib.Path(__file__).resolve().parent / "img"
BLUE, GOLD, INK, MUTED, LINE, ALT = "#162960", "#f4b425", "#0f1b2d", "#5a6577", "#8a94a6", "#eef2f8"
SANS = "IBM Plex Sans, Helvetica, Arial, sans-serif"
MONO = "IBM Plex Mono, Menlo, Consolas, monospace"


class Svg:
    def __init__(self, w, h, title):
        self.w, self.h, self.title, self.parts = w, h, title, []

    def add(self, s):
        self.parts.append(s)

    def text(self, x, y, s, size=14, weight=400, anchor="start", color=INK, mono=False, bg=False):
        font = MONO if mono else SANS
        if bg:
            # A white back for a label on a line. The width is an estimate.
            w = len(s) * size * (0.62 if mono else 0.55) + 8
            x0 = x - w / 2 if anchor == "middle" else (x - w if anchor == "end" else x - 4)
            self.add(f'<rect x="{x0:.0f}" y="{y - size:.0f}" width="{w:.0f}" height="{size + 6}" fill="#fff"/>')
        self.add(f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
                 f'text-anchor="{anchor}" fill="{color}">{escape(s)}</text>')

    def boundary(self, x, y, w, h, label):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="none" stroke="{LINE}" '
                 f'stroke-width="1.5" stroke-dasharray="6 5"/>')
        self.text(x + 14, y + 22, label, 13, 600, color=MUTED)

    def component(self, x, y, w, h, title, lines=(), mono_lines=False):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="#fff" stroke="{BLUE}" stroke-width="1.5"/>')
        self.add(f'<path d="M{x} {y + 4} a4 4 0 0 1 4 -4 h{w - 8} a4 4 0 0 1 4 4 v24 h-{w} z" fill="{BLUE}"/>')
        self.text(x + 12, y + 19, title, 14, 600, color="#fff")
        for i, line in enumerate(lines):
            self.text(x + 12, y + 48 + i * 20, line, 13, color=INK, mono=mono_lines)

    def store(self, x, y, w, h, title, lines=()):
        ry = 9
        self.add(f'<path d="M{x} {y + ry} v{h - 2 * ry} a{w / 2} {ry} 0 0 0 {w} 0 v-{h - 2 * ry}" '
                 f'fill="#fdf3d7" stroke="{GOLD_DARK}" stroke-width="1.5"/>')
        self.add(f'<ellipse cx="{x + w / 2}" cy="{y + ry}" rx="{w / 2}" ry="{ry}" fill="#fbe7b0" stroke="{GOLD_DARK}" stroke-width="1.5"/>')
        self.text(x + w / 2, y + ry + 26, title, 13, 600, "middle")
        for i, line in enumerate(lines):
            self.text(x + w / 2, y + ry + 45 + i * 18, line, 12, anchor="middle", color=MUTED)

    def actor(self, cx, y, label):
        s = BLUE
        self.add(f'<g stroke="{s}" stroke-width="1.8" fill="none"><circle cx="{cx}" cy="{y + 8}" r="7"/>'
                 f'<path d="M{cx} {y + 15} v14 M{cx - 11} {y + 20} h22 M{cx} {y + 29} l-9 12 M{cx} {y + 29} l9 12"/></g>')
        self.text(cx, y + 58, label, 14, 600, "middle")

    def arrow(self, pts, label=None, dashed=False, both=False, lx=None, ly=None, color=BLUE):
        d = "M" + " L".join(f"{x} {y}" for x, y in pts)
        dash = ' stroke-dasharray="6 4"' if dashed else ""
        start = ' marker-start="url(#tail)"' if both else ""
        self.add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="1.5"{dash} marker-end="url(#head)"{start}/>')
        if label:
            (x1, y1), (x2, y2) = pts[0], pts[-1]
            self.text(lx if lx is not None else (x1 + x2) / 2, ly if ly is not None else (y1 + y2) / 2 + 5,
                      label, 12, anchor="middle", color=INK, mono=True, bg=True)

    def save(self, name):
        defs = (f'<defs><marker id="head" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
                f'<path d="M0 0 L10 5 L0 10 z" fill="{BLUE}"/></marker>'
                f'<marker id="tail" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
                f'<path d="M0 0 L10 5 L0 10 z" fill="{BLUE}"/></marker></defs>')
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" '
               f'role="img" aria-label="{escape(self.title)}"><title>{escape(self.title)}</title>{defs}'
               f'<rect width="{self.w}" height="{self.h}" fill="#fff"/>' + "".join(self.parts) + "</svg>\n")
        OUT.mkdir(exist_ok=True)
        (OUT / f"{name}.svg").write_text(svg)


GOLD_DARK = "#a87900"


class Sequence(Svg):
    """A UML sequence diagram. Participants are (label, kind), kind is "actor" or "component"."""

    def __init__(self, w, h, title, participants, xs):
        super().__init__(w, h, title)
        self.x = {}
        for (label, kind), x in zip(participants, xs):
            self.x[label] = x
            if kind == "actor":
                self.actor(x, 16, label)
            else:
                bw = max(130, len(label) * 9 + 24)
                self.add(f'<rect x="{x - bw / 2}" y="26" width="{bw}" height="40" rx="4" fill="{BLUE}"/>')
                self.text(x, 51, label, 14, 600, "middle", color="#fff")
            self.add(f'<line x1="{x}" y1="80" x2="{x}" y2="{h - 16}" stroke="{LINE}" stroke-width="1.2" stroke-dasharray="4 4"/>')

    def msg(self, a, b, y, label, reply=False):
        x1, x2 = self.x[a], self.x[b]
        off = 6 if x2 > x1 else -6
        self.arrow([(x1 + off, y), (x2 - off, y)], dashed=reply)
        self.text((x1 + x2) / 2, y - 7, label, 12, anchor="middle", mono=True)

    def self_msg(self, a, y, label):
        x = self.x[a] + 6
        self.arrow([(x, y), (x + 34, y), (x + 34, y + 22), (x + 2, y + 22)])
        self.text(x + 44, y + 15, label, 12, mono=True)

    def activation(self, a, y1, y2):
        x = self.x[a]
        self.add(f'<rect x="{x - 6}" y="{y1}" width="12" height="{y2 - y1}" fill="{ALT}" stroke="{BLUE}" stroke-width="1.2"/>')

    def fragment(self, x, y, w, h, op, guard):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{MUTED}" stroke-width="1.2"/>')
        self.add(f'<path d="M{x} {y} h52 v14 l-8 8 h-44 z" fill="{ALT}" stroke="{MUTED}" stroke-width="1.2"/>')
        self.text(x + 8, y + 16, op, 12, 600, mono=True)
        self.text(x + 62, y + 16, guard, 12, color=MUTED, mono=True)


def desktop_overview():
    s = Svg(960, 530, "CatChat Desktop feedback and update architecture")
    s.boundary(20, 20, 420, 375, "Student computer")
    s.component(60, 56, 340, 76, "Window (React)", ["Feedback form, cover tool, update notice"])
    s.component(60, 172, 340, 96, "Main process (main.js)",
                ["Window screenshot (capturePage)", "Error and crash records, local crash dumps", ])
    s.text(72, 260, "Update client (electron-updater)", 13)
    s.component(60, 310, 340, 66, "Agent", ["Bundled CatChat CLI and git"])
    s.arrow([(230, 134), (230, 170)], both=True)
    s.text(240, 157, "IPC", 12, mono=True)
    s.arrow([(230, 270), (230, 308)])
    s.text(240, 294, "stdio", 12, mono=True)

    s.boundary(520, 20, 420, 490, "Servers")
    s.component(560, 60, 210, 76, "Feedback service", ["POST /v1/report"], mono_lines=True)
    s.store(800, 50, 120, 72, "Reports", ["database"])
    s.store(800, 140, 120, 72, "Screenshots", ["object storage"])
    s.arrow([(770, 86), (798, 86)])
    s.arrow([(770, 118), (785, 118), (785, 176), (798, 176)])
    s.component(560, 260, 360, 140, "Release host (static HTTPS)",
                ["latest.json: update notice", "latest.yml, latest-mac.yml: update feeds",
                 "installers (.exe, .dmg, .zip)", "blockmaps"])

    s.arrow([(402, 200), (480, 200), (480, 98), (558, 98)], "HTTPS POST", lx=480, ly=150)
    s.arrow([(402, 240), (500, 240), (500, 320), (558, 320)], "HTTPS GET", lx=500, ly=285)

    s.component(60, 430, 340, 76, "Build machines (Mac, Windows)", ["Build, sign, notarize"])
    s.arrow([(402, 468), (740, 468), (740, 402)], "upload signed builds", lx=600, ly=473)
    s.save("desktop-overview")


def feedback_sequence():
    s = Sequence(1000, 540, "Feedback report sequence",
                 [("Student", "actor"), ("Window", "c"), ("Main process", "c"), ("Feedback service", "c")],
                 [90, 320, 560, 800])
    s.activation("Window", 96, 500)
    s.activation("Main process", 132, 470)
    s.activation("Feedback service", 336, 420)
    s.msg("Student", "Window", 106, "Help > Send Feedback")
    s.msg("Window", "Main process", 146, "feedback-open")
    s.self_msg("Main process", 166, "capturePage()")
    s.msg("Main process", "Window", 222, "preview only", reply=True)
    s.msg("Student", "Window", 266, "tick boxes, cover, Send")
    s.msg("Window", "Main process", 306, "feedback-send")
    s.msg("Main process", "Feedback service", 346, "POST /v1/report")
    s.self_msg("Feedback service", 362, "save row and PNG")
    s.msg("Feedback service", "Main process", 416, "200 { id }", reply=True)
    s.msg("Main process", "Window", 456, "sent", reply=True)
    s.msg("Window", "Student", 494, "\"Thank you\"", reply=True)
    s.save("feedback-sequence")


def update_sequence():
    s = Sequence(940, 480, "Automatic update sequence",
                 [("Student", "actor"), ("App (main process)", "c"), ("Release host", "c")],
                 [100, 450, 800])
    s.activation("App (main process)", 96, 440)
    s.msg("App (main process)", "Release host", 106, "GET latest.yml or latest-mac.yml")
    s.msg("Release host", "App (main process)", 146, "version, files, sha512", reply=True)
    s.fragment(40, 170, 880, 290, "opt", "[newer version]")
    s.msg("App (main process)", "Release host", 216, "GET blockmaps, changed blocks")
    s.msg("Release host", "App (main process)", 256, "blocks", reply=True)
    s.self_msg("App (main process)", 274, "check sha512 and signature")
    s.msg("App (main process)", "Student", 336, "notice: Restart to update")
    s.msg("Student", "App (main process)", 376, "Restart")
    s.self_msg("App (main process)", 394, "quitAndInstall()")
    s.save("update-sequence")


def sync_merge():
    s = Svg(780, 330, "Merge of two session copies into one tree with two branches")
    r = 17

    def node(x, y, label, fill="#fff", stroke=BLUE):
        s.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="1.8"/>')
        s.text(x, y + 5, label, 14, 600, "middle", mono=True)

    def edge(x1, y1, x2, y2):
        s.arrow([(x1, y1 + r), (x2, y2 - r - 2)])

    def chain(x0, title, last, note, fill, stroke):
        s.boundary(x0, 20, 210, 290, title)
        cx = x0 + 80
        node(cx, 80, "a"); node(cx, 160, "b"); node(cx, 240, last, fill, stroke)
        edge(cx, 80, cx, 160); edge(cx, 160, cx, 240)
        s.text(cx + 28, 245, note, 12, color=MUTED)

    chain(20, "Desktop", "c", "desktop turn", "#e4ebf5", BLUE)
    chain(260, "Phone", "d", "phone turn", "#fdf3d7", GOLD_DARK)
    s.arrow([(478, 165), (522, 165)])
    s.text(500, 155, "sync", 12, anchor="middle", mono=True)
    s.boundary(530, 20, 230, 290, "After sync (all devices)")
    node(645, 80, "a"); node(645, 160, "b")
    node(595, 240, "c", "#e4ebf5", BLUE); node(695, 240, "d", "#fdf3d7", GOLD_DARK)
    edge(645, 80, 645, 160); edge(645, 160, 595, 240); edge(645, 160, 695, 240)
    s.text(595, 288, "branch 1", 12, anchor="middle", color=MUTED)
    s.text(695, 288, "branch 2", 12, anchor="middle", color=MUTED)
    s.save("sync-merge")


def sync_architecture():
    s = Svg(940, 500, "Synced sessions architecture")
    s.boundary(20, 20, 900, 150, "Student devices")
    for x, name in [(50, "CatChat Desktop"), (350, "CatChat Mobile"), (650, "Web app (browser)")]:
        s.component(x, 56, 240, 96, name, ["Local copy of sessions", "Outbox for new entries"])
    s.boundary(220, 220, 500, 260, "MSU servers")
    s.component(270, 256, 400, 96, "Sync service", ["Validates sign-in token, gets NetID", "Sessions, entries, change feed"])
    for x in (170, 470, 770):
        s.arrow([(x, 154), (x, 200), (470 + (x - 470) * 0.25, 200), (470 + (x - 470) * 0.25, 254)], both=True)
    s.text(470, 194, "HTTPS + sign-in token", 12, anchor="middle", mono=True, bg=True)
    s.arrow([(470, 354), (470, 382)])
    s.store(380, 386, 180, 84, "Database (encrypted)", ["sessions, entries, deletes"])
    s.save("sync-architecture")


if __name__ == "__main__":
    desktop_overview()
    feedback_sequence()
    update_sequence()
    sync_merge()
    sync_architecture()
    print("Wrote", ", ".join(sorted(p.name for p in OUT.glob("*.svg"))))
