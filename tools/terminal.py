"""Generate assets/terminal.svg: python3 tools/terminal.py > assets/terminal.svg"""
import sys
from html import escape

SCENES = [
    [("ls ~/big-comm/apps", [
        ("ashyterm/", "GTK4 terminal with SSH session management", "python"),
        ("gitrepo/", "publish Linux packages and build ISOs", "python"),
        ("bigiris/", "instant image viewer and image studio", "rust"),
        ("ashypass/", "private password manager", "rust"),
        ("biglace/", "mesh VPN client for Headscale", "rust"),
        ("ashytv/", "IPTV player for the Linux desktop", "python"),
        ("appimage-creator/", "turns an executable into an AppImage", "python"),
    ])],
    [("ls ~/big-comm/gnome", [
        ("big-gnome-center/", "layouts, themes and extensions in one app", "js"),
        ("gnome-shell-big-shot/", "screenshots with OCR, annotation, screencast", "js"),
        ("comm-gnome-config/", "the GNOME session of BigCommunity", "python"),
    ])],
    [("ls ~/distro", [
        ("big-kernel/", "kernel.org kernel tuned for the desktop", "shell"),
        ("iso-profiles/", "ISO profiles for every desktop", "qml"),
        ("build-package/", "CI that builds AUR and community packages", "shell"),
    ])],
    [("ls ~/talesam", [
        ("jellyashy-desktop/", "Jellyfin on the desktop, played by mpv", "python"),
        ("jellyfix/", "organizes Jellyfin media libraries", "python"),
        ("JellyBeam/", "installs Jellyfin on Tizen TVs", "python"),
        ("Obscure-Desktop/", "Xray-core client in GTK4", "rust"),
        ("optimize_android_tv/", "tunes TCL and Mi Box Android TVs", "shell"),
        ("BTRFSGuard/", "BTRFS balance with monitoring and reports", "python"),
    ])],
]

W, LH, TOP, X, CW = 1280, 34, 92, 48, 13.3
TYPE, ROW, FADE = 0.06, 0.12, 0.04
HOLD_MIN, HOLD_PER_ROW = 4.0, 1.4   # seconds to read a scene before it clears
MAX_LINES = max(sum(1 + len(rows) for _, rows in s) for s in SCENES) + 1   # plus the prompt
H = TOP + LH * MAX_LINES
BG = "#08021a"
mono = 'font-family="DejaVu Sans Mono, Menlo, Consolas, monospace"'

timeline, t = [], 0.0
for scene in SCENES:
    start = t
    events = []
    for cmd, rows in scene:
        typed = t + 0.3
        t = typed + TYPE * len(cmd) + 0.3
        rows_at = []
        for _ in rows:
            rows_at.append(t)
            t += ROW
        events.append((cmd, typed, rows_at, rows))
    t += max(HOLD_MIN, HOLD_PER_ROW * sum(len(rows) for _, rows in scene))
    timeline.append((start, t, events))
    t += FADE
T = t   # every scene, the last included, has faded out before the loop wraps
pct = lambda s: f"{100 * s / T:.3f}"

css, body = [], []
def show(cls, a, b):
    css.append(f"@keyframes {cls} {{ 0%,{pct(a)}% {{ opacity: 0; }} {pct(a+FADE)}%,{pct(b)}% {{ opacity: 1; }} {pct(b+FADE)}%,100% {{ opacity: 0; }} }}")
    css.append(f".{cls} {{ opacity: 0; animation: {cls} {T:.2f}s infinite; }}")

for si, (start, end, events) in enumerate(timeline):
    y = TOP
    for ci, (cmd, typed, rows_at, rows) in enumerate(events):
        n = len(cmd)
        key = f"s{si}c{ci}"
        show(key, typed - 0.2, end)
        cover = f"{key}t"
        done = typed + TYPE * n
        css.append(f"@keyframes {cover} {{ 0%,{pct(typed)}% {{ transform: translateX(0); opacity: 1; animation-timing-function: steps({n}, end); }} "
                   f"{pct(done)}% {{ transform: translateX({n*CW:.1f}px); opacity: 1; }} {pct(done + 0.15)}%,100% {{ transform: translateX({n*CW:.1f}px); opacity: 0; }} }}")
        css.append(f".{cover} {{ animation: {cover} {T:.2f}s infinite; }}")
        body.append(f'<g class="{key}"><text x="{X}" y="{y}" fill="#ff2a6d">&gt;</text>'
                    f'<text x="{X+26}" y="{y}" fill="#f0f6fc" textLength="{n*CW:.1f}" lengthAdjust="spacing">{escape(cmd)}</text>'
                    f'<g class="{cover} cover"><rect x="{X+26}" y="{y-26}" width="{n*CW+8:.0f}" height="34" fill="{BG}"/>'
                    f'<rect x="{X+26}" y="{y-20}" width="13" height="24" fill="#05d9e8"/></g></g>')
        y += LH
        for ri, (row, at) in enumerate(zip(rows, rows_at)):
            rk = f"{key}r{ri}"
            show(rk, at, end)
            if row[0] == "out":
                body.append(f'<text class="{rk}" x="{X+26}" y="{y}" fill="#05d9e8">{escape(row[1])}</text>')
            else:
                name, desc, meta = row
                parts = [f'<text x="{X+26}" y="{y}" fill="#ffcc66">{escape(name)}</text>',
                         f'<text x="{X+350}" y="{y}" fill="#b8f6ff">{escape(desc)}</text>']
                if meta:
                    parts.append(f'<text x="{W-48}" y="{y}" text-anchor="end" fill="#ff7ab8">{escape(meta)}</text>')
                body.append(f'<g class="{rk}">' + "".join(parts) + '</g>')
            y += LH
    pk = f"s{si}p"
    last = events[-1][2][-1] if events[-1][2] else events[-1][1]
    show(pk, last + ROW, end)
    body.append(f'<g class="{pk}"><text x="{X}" y="{y}" fill="#ff2a6d">&gt;</text><rect class="cur" x="{X+26}" y="{y-20}" width="13" height="24" fill="#05d9e8"/></g>')

dots = []
for si, (start, end, _) in enumerate(timeline):
    dk = f"d{si}"
    css.append(f"@keyframes {dk} {{ 0%,{pct(start)}% {{ fill: #3a2266; }} {pct(start+FADE)}%,{pct(end)}% {{ fill: #05d9e8; }} {pct(end+FADE)}%,100% {{ fill: #3a2266; }} }}")
    css.append(f".{dk} {{ animation: {dk} {T:.2f}s infinite; }}")
    dots.append(f'<circle class="{dk}" cx="{W-48-(len(SCENES)-1-si)*18}" cy="24" r="4.5" fill="#3a2266"/>')

apps = len(SCENES[0][0][1])
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Terminal cycling through featured projects: BigCommunity apps, GNOME work, distribution tooling and personal projects">',
     '<defs><filter id="glow" x="-5%" y="-50%" width="110%" height="200%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="1.6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>',
     '<pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" fill-opacity=".35"/></pattern>',
     f'<clipPath id="inside"><rect x="3" y="48" width="{W-6}" height="{H-51}"/></clipPath></defs>',
     '<style>', *css,
     ".cur { animation: blink 1s steps(1) infinite; } @keyframes blink { 50% { opacity: 0; } }",
     "@media (prefers-reduced-motion: reduce) { * { animation: none !important; } .cover { display: none; } .s0c0, .s0p, "
     + ", ".join(f".s0c0r{i}" for i in range(apps)) + " { opacity: 1; } .d0 { fill: #05d9e8; } }",
     '</style>',
     f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="{BG}"/>',
     f'<path d="M1 47V15A14 14 0 0 1 15 1H{W-15}A14 14 0 0 1 {W-1} 15V47Z" fill="#1a0838"/>',
     *[f'<circle cx="{30+i*24}" cy="24" r="7" fill="{c}"/>' for i, c in enumerate(("#ff2a6d", "#ffcc66", "#05d9e8"))],
     f'<text x="{W/2}" y="30" text-anchor="middle" {mono} font-size="16" fill="#c9a8ff">tales@biglinux: ~</text>',
     *dots,
     f'<g clip-path="url(#inside)"><g {mono} font-size="22" filter="url(#glow)">', *body, '</g>',
     f'<rect x="2" y="48" width="{W-4}" height="{H-50}" fill="url(#scan)"/></g>',
     f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="none" stroke="#05d9e8" stroke-opacity=".55" stroke-width="2"/></svg>']
sys.stdout.write("\n".join(o))
print(f"cycle {T:.2f}s, height {H}", file=sys.stderr)
