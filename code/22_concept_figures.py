#!/usr/bin/env python3
"""Vector (TikZ) schematic figures and the study-level evidence map of the compact article.

Writes 01_Paper_Compact/fig_tex/*.tex; they are \input by 21_compact.py, so citation numbers stay live.
Layouts are designed from the content of the article: a family-by-year timeline, a claim-wording-to-evidence map,
paired original and edited runs, method families in four columns, and a study-by-relation grid. They share one look
(authors' palette, relation letters and colours). Illustrations: open-licensed SVGs in 02_Code/assets/art (see LICENSES.md), printed to vector PDF
by headless Chromium (Playwright) as an art layer under the TikZ text layer. The grid is generated from
03_Evidence/data; the schematics are conceptual and carry no measured values.
"""
import csv, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "01_Paper_Compact" / "fig_tex"
OUT.mkdir(exist_ok=True)
DATA = ROOT / "03_Evidence" / "data"


def w(name, text):
    (OUT / (name + ".tex")).write_text(text, encoding="utf-8")


w("preamble", r"""\usepackage{tikz,multirow,colortbl,fontawesome5,pifont}
\usetikzlibrary{arrows.meta,positioning,calc,shapes.geometric,shapes.arrows,shapes.geometric,decorations.pathreplacing}
\definecolor{swoosh}{HTML}{C2D9EA}\definecolor{swedge}{HTML}{99BADF}\definecolor{ball}{HTML}{4072AD}
\definecolor{navy}{HTML}{093A6B}\definecolor{mint}{HTML}{CCE6D4}
\definecolor{agreen}{HTML}{CCE6D4}\definecolor{ablue}{HTML}{DBE6F2}\definecolor{alav}{HTML}{EAE6F1}
\definecolor{apink}{HTML}{FDE2E0}\definecolor{agray}{HTML}{EBEBED}\definecolor{arose}{HTML}{FAC5BC}\definecolor{ared}{HTML}{BA4A50}
\definecolor{nyel}{HTML}{FDE2A5}\definecolor{nyele}{HTML}{DD9419}\definecolor{npur}{HTML}{D6D0E6}\definecolor{npure}{HTML}{5F5F98}
\definecolor{sblue}{HTML}{4072AD}\definecolor{sorg}{HTML}{E87B42}\definecolor{pool}{HTML}{DBE6F2}\definecolor{robo}{HTML}{7977AE}
\definecolor{tyel}{HTML}{FEE6B5}\definecolor{tyele}{HTML}{E9AA37}\definecolor{tlav}{HTML}{EAE6F1}\definecolor{tnav}{HTML}{093A6B}\definecolor{tgrn}{HTML}{337151}
\definecolor{bO}{HTML}{255993}\definecolor{bP}{HTML}{337151}\definecolor{bC}{HTML}{C95627}\definecolor{bF}{HTML}{BA4A50}\definecolor{bS}{HTML}{F4B84B}
\definecolor{bR}{HTML}{18747C}\definecolor{bQ}{HTML}{5F5F98}\definecolor{bE}{HTML}{66696F}\definecolor{bT}{HTML}{774465}\definecolor{bA}{HTML}{7D695B}
\definecolor{ink}{HTML}{1A1A1A}\definecolor{stone}{HTML}{F2F0EA}\definecolor{context}{HTML}{8C8F93}\definecolor{accent}{HTML}{255993}\definecolor{focus}{HTML}{BA4A50}
\definecolor{famr}{HTML}{D6D0E6}\definecolor{famf}{HTML}{C1E6E7}\definecolor{famg}{HTML}{FBD0B1}\definecolor{fame}{HTML}{C2D9EA}
\definecolor{ground}{HTML}{FCF8F5}\definecolor{slate}{HTML}{3B475C}\definecolor{leadc}{HTML}{8A8D93}\definecolor{redl}{HTML}{FAC5BC}\definecolor{redm}{HTML}{F7A595}\definecolor{redd}{HTML}{BA4A50}\definecolor{bluel}{HTML}{C2D9EA}\definecolor{bluem}{HTML}{7FA8D3}\definecolor{blued}{HTML}{255993}\definecolor{grym}{HTML}{C0C2C3}\definecolor{gryd}{HTML}{80848A}\definecolor{stnm}{HTML}{E6E1D6}\definecolor{stnd}{HTML}{ABA392}
\definecolor{rblue0}{HTML}{DBE6F2}\definecolor{rblue1}{HTML}{C2D9EA}\definecolor{rblue2}{HTML}{B7D1E8}\definecolor{rblue3}{HTML}{99BADF}\definecolor{rblue4}{HTML}{7FA8D3}\definecolor{rblue5}{HTML}{5C8ABF}\definecolor{rblue6}{HTML}{4072AD}\definecolor{rblue7}{HTML}{255993}\definecolor{rblue8}{HTML}{093A6B}\definecolor{rteal0}{HTML}{DEF1F1}\definecolor{rteal1}{HTML}{CBE8EA}\definecolor{rteal2}{HTML}{C1E6E7}\definecolor{rteal3}{HTML}{AADCDD}\definecolor{rteal4}{HTML}{8DD0D5}\definecolor{rteal5}{HTML}{71C1C8}\definecolor{rteal6}{HTML}{58B0B6}\definecolor{rteal7}{HTML}{409AA0}\definecolor{rteal8}{HTML}{18747C}\definecolor{rgreen0}{HTML}{E2EFE6}\definecolor{rgreen1}{HTML}{CCE6D4}\definecolor{rgreen2}{HTML}{C4E0CD}\definecolor{rgreen3}{HTML}{AED6BF}\definecolor{rgreen4}{HTML}{96C7AE}\definecolor{rgreen5}{HTML}{7EB79B}\definecolor{rgreen6}{HTML}{63A483}\definecolor{rgreen7}{HTML}{52936F}\definecolor{rgreen8}{HTML}{337151}\definecolor{ryel0}{HTML}{FEF0D3}\definecolor{ryel1}{HTML}{FEE6B5}\definecolor{ryel2}{HTML}{FDE2A5}\definecolor{ryel3}{HTML}{FDDC91}\definecolor{ryel4}{HTML}{FCD277}\definecolor{ryel5}{HTML}{FAC45B}\definecolor{ryel6}{HTML}{F4B84B}\definecolor{ryel7}{HTML}{E9AA37}\definecolor{ryel8}{HTML}{DD9419}\definecolor{rorg0}{HTML}{FEE7D8}\definecolor{rorg1}{HTML}{FDDAC2}\definecolor{rorg2}{HTML}{FCD2B3}\definecolor{rorg3}{HTML}{FCC39B}\definecolor{rorg4}{HTML}{F9B181}\definecolor{rorg5}{HTML}{F6A26A}\definecolor{rorg6}{HTML}{F08F55}\definecolor{rorg7}{HTML}{E87B42}\definecolor{rorg8}{HTML}{C95627}\definecolor{rred0}{HTML}{FDE2E0}\definecolor{rred1}{HTML}{FDD2CC}\definecolor{rred2}{HTML}{FAC5BC}\definecolor{rred3}{HTML}{FCB9AE}\definecolor{rred4}{HTML}{F7A595}\definecolor{rred5}{HTML}{F09081}\definecolor{rred6}{HTML}{EE7E72}\definecolor{rred7}{HTML}{DF6762}\definecolor{rred8}{HTML}{BA4A50}\definecolor{rplum0}{HTML}{F4E5EC}\definecolor{rplum1}{HTML}{ECD5E1}\definecolor{rplum2}{HTML}{E7CBD9}\definecolor{rplum3}{HTML}{DCB9CC}\definecolor{rplum4}{HTML}{CFA7BE}\definecolor{rplum5}{HTML}{C091AA}\definecolor{rplum6}{HTML}{B17A98}\definecolor{rplum7}{HTML}{A06889}\definecolor{rplum8}{HTML}{774465}\definecolor{rind0}{HTML}{EAE6F1}\definecolor{rind1}{HTML}{D6D0E6}\definecolor{rind2}{HTML}{C9C5E0}\definecolor{rind3}{HTML}{B9B4D5}\definecolor{rind4}{HTML}{A19DC7}\definecolor{rind5}{HTML}{8D8ABB}\definecolor{rind6}{HTML}{7977AE}\definecolor{rind7}{HTML}{5F5F98}\definecolor{rind8}{HTML}{46477B}\definecolor{rbrn0}{HTML}{EFE4DC}\definecolor{rbrn1}{HTML}{E1D5CB}\definecolor{rbrn2}{HTML}{D3C7BD}\definecolor{rbrn3}{HTML}{C9B9AC}\definecolor{rbrn4}{HTML}{B6A496}\definecolor{rbrn5}{HTML}{A38E7F}\definecolor{rbrn6}{HTML}{907A6B}\definecolor{rbrn7}{HTML}{7D695B}\definecolor{rbrn8}{HTML}{56453D}\definecolor{rgry0}{HTML}{EBEBED}\definecolor{rgry1}{HTML}{DCDEDF}\definecolor{rgry2}{HTML}{D4D4D6}\definecolor{rgry3}{HTML}{C0C2C3}\definecolor{rgry4}{HTML}{ABACB0}\definecolor{rgry5}{HTML}{989C9F}\definecolor{rgry6}{HTML}{80848A}\definecolor{rgry7}{HTML}{66696F}\definecolor{rgry8}{HTML}{3C3E40}
\usetikzlibrary{fadings}\tikzfading[name=glowfade,inner color=transparent!20,outer color=transparent!100]
\colorlet{orbc}{white}\pgfdeclareradialshading[orbc]{soft}{\pgfpoint{-11bp}{13bp}}{color(0bp)=(orbc!22!white);color(15bp)=(orbc!68!white);color(32bp)=(orbc);color(50bp)=(orbc!85!black)}
\newcommand{\rbadge}[2]{\def\rbt{white}\ifnum\pdfstrcmp{#1}{bS}=0 \def\rbt{black}\fi\tikz[baseline=(b.base)]\node[circle,fill=#1,inner sep=0pt,minimum size=2.75mm,text=\rbt] (b) {\fontfamily{phv}\fontsize{5}{5}\selectfont #2};}
\newcommand{\rcell}[1]{\tikz[baseline=-0.62ex]\fill[#1,rounded corners=0.35mm] (-1.9mm,-1.05mm) rectangle (1.9mm,1.05mm);}
\newcommand{\rnone}{\tikz[baseline=-0.62ex]\fill[black!18] (0,0) circle[radius=0.28mm];}
\newcommand{\apY}{\tikz[baseline=-0.62ex]\fill[accent] (0,0) circle[radius=0.95mm];}
\newcommand{\apU}{\tikz[baseline=-0.62ex]{\fill[accent] (0,0.95mm) arc[start angle=90,end angle=270,radius=0.95mm] -- cycle;\draw[accent,line width=0.35pt] (0,0) circle[radius=0.95mm];}}
\newcommand{\apN}{\tikz[baseline=-0.62ex]\draw[context,line width=0.6pt] (0,0) circle[radius=0.82mm];}
\newcommand{\apNA}{\textcolor{black!40}{--}}
\newcommand{\apNP}{\textcolor{black!60}{n/a}}
\newcommand{\yes}{\ding{51}}\newcommand{\no}{\textcolor{bF}{\ding{55}}}\newcommand{\unc}{$\triangle$}
""")

# ======================================================================= illustrated figures: an art layer under live LaTeX text
# Each schematic is two layers in one millimetre frame (y downwards):
#   art layer  - SVG built here from open-licensed illustrations (02_Code/assets/art, see LICENSES.md) and shaded shapes,
#                printed to vector PDF by headless Chromium (Playwright) into 01_Paper_Compact/fig_art/;
#   text layer - TikZ: labels, citations (live numbers), arrows, relation pills, boxes.
import re
from playwright.sync_api import sync_playwright

STYLE = (r"\def\f{\fontfamily{phv}\selectfont\fontsize{7}{8.4}\selectfont}\def\fb{\fontfamily{phv}\bfseries\fontsize{7.2}{8.6}\selectfont}"
         r"\def\ft{\fontfamily{phv}\selectfont\fontsize{7.6}{9}\selectfont}\def\fp{\fontfamily{phv}\bfseries\fontsize{9.5}{11}\selectfont}"
         r"\tikzset{ar/.style={->,draw=rgry8,line width=0.55pt},lead/.style={draw=rgry5,line width=0.35pt}}")
RAMP = {
    "blue": "DBE6F2 C2D9EA B7D1E8 99BADF 7FA8D3 5C8ABF 4072AD 255993 093A6B", "teal": "DEF1F1 CBE8EA C1E6E7 AADCDD 8DD0D5 71C1C8 58B0B6 409AA0 18747C",
    "green": "E2EFE6 CCE6D4 C4E0CD AED6BF 96C7AE 7EB79B 63A483 52936F 337151", "yel": "FEF0D3 FEE6B5 FDE2A5 FDDC91 FCD277 FAC45B F4B84B E9AA37 DD9419",
    "org": "FEE7D8 FDDAC2 FCD2B3 FCC39B F9B181 F6A26A F08F55 E87B42 C95627", "red": "FDE2E0 FDD2CC FAC5BC FCB9AE F7A595 F09081 EE7E72 DF6762 BA4A50",
    "plum": "F4E5EC ECD5E1 E7CBD9 DCB9CC CFA7BE C091AA B17A98 A06889 774465", "ind": "EAE6F1 D6D0E6 C9C5E0 B9B4D5 A19DC7 8D8ABB 7977AE 5F5F98 46477B",
    "brn": "EFE4DC E1D5CB D3C7BD C9B9AC B6A496 A38E7F 907A6B 7D695B 56453D", "gry": "EBEBED DCDEDF D4D4D6 C0C2C3 ABACB0 989C9F 80848A 66696F 3C3E40"}
RAMP = {k: v.split() for k, v in RAMP.items()}
ART_SRC = ROOT / "02_Code" / "assets" / "art"
ART_OUT = OUT.parent / "fig_art"
ART_OUT.mkdir(exist_ok=True)
CREDIT = ""


def hx(h, i):
    return "#" + RAMP[h][i]


def _load(name):
    s = (ART_SRC / (name + ".svg")).read_text(encoding="utf-8")
    s = re.sub(r"<\?xml.*?\?>|<!DOCTYPE.*?>|<!--.*?-->|<metadata.*?</metadata>", "", s, flags=re.S)
    s = re.sub(r"<script.*?</script>|<foreignObject.*?</foreignObject>", "", s, flags=re.S | re.I)
    return re.sub(r'\son\w+="[^"]*"', "", s).strip()


class Art:
    """SVG art layer in millimetres."""

    def __init__(self, name, W, H):
        self.name, self.W, self.H, self.el, self.n = name, W, H, [], 0

    def add(self, s):
        self.el.append(s)

    def uid(self):
        self.n += 1
        return "%s%d" % (self.name[:3], self.n)

    def icon(self, name, x, y, w, h, align="xMidYMid"):
        p = self.uid() + "_"
        s = _load(name)
        s = re.sub(r'\bid="([^"]+)"', lambda m: 'id="%s%s"' % (p, m.group(1)), s)
        s = re.sub(r"url\(\s*['\"]?#([^)'\"\s]+)['\"]?\s*\)", lambda m: "url(#%s%s)" % (p, m.group(1)), s)
        s = re.sub(r'(xlink:href|href)="#([^"]+)"', lambda m: '%s="#%s%s"' % (m.group(1), p, m.group(2)), s)
        s = re.sub(r'class="([^"]+)"', lambda m: 'class="%s"' % " ".join(p + c for c in m.group(1).split()), s)
        s = re.sub(r"<style([^>]*)>(.*?)</style>", lambda m: "<style%s>%s</style>" % (m.group(1), re.sub(r"\.([A-Za-z_][\w-]*)(?=[^{}]*\{)", lambda k: "." + p + k.group(1), m.group(2))), s, flags=re.S)
        m = re.search(r"<svg\b([^>]*)>", s)
        attrs = m.group(1)
        vb = re.search(r'viewBox="([^"]+)"', attrs)
        vbs = vb.group(1) if vb else "0 0 %s %s" % (re.search(r'\swidth="([\d.]+)', attrs).group(1), re.search(r'\sheight="([\d.]+)', attrs).group(1))
        attrs = re.sub(r'\s(width|height|x|y|viewBox|preserveAspectRatio)="[^"]*"', "", attrs)
        s = s[:m.start()] + '<svg%s x="%.3f" y="%.3f" width="%.3f" height="%.3f" viewBox="%s" preserveAspectRatio="%s meet" overflow="visible">' % (attrs, x, y, w, h, vbs, align) + s[m.end():]
        self.add(s)

    def lin(self, c0, c1, horizontal=False):
        i = self.uid()
        self.add('<defs><linearGradient id="%s" x1="0" y1="0" x2="%d" y2="%d"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient></defs>'
                 % (i, 1 if horizontal else 0, 0 if horizontal else 1, c0, c1))
        return "url(#%s)" % i

    def glow(self, x, y, rx, ry, col, op=0.55):
        self.add('<ellipse cx="%.2f" cy="%.2f" rx="%.2f" ry="%.2f" fill="%s" opacity="%.2f" filter="url(#blur)"/>' % (x, y, rx, ry, col, op))

    def rect(self, x0, y0, x1, y1, fill, stroke="none", sw=0.15, r=0, op=1, dash=None, shadow=False):
        self.add('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" rx="%.2f" fill="%s" stroke="%s" stroke-width="%.2f" opacity="%.2f"%s%s/>'
                 % (x0, y0, x1 - x0, y1 - y0, r, fill, stroke, sw, op, ' stroke-dasharray="%s"' % dash if dash else "", ' filter="url(#shadow)"' if shadow else ""))

    def line(self, pts, col, sw, dash=None, op=1):
        self.add('<polyline points="%s" fill="none" stroke="%s" stroke-width="%.2f" stroke-linecap="round" stroke-linejoin="round" opacity="%.2f"%s/>'
                 % (" ".join("%.2f,%.2f" % p for p in pts), col, sw, op, ' stroke-dasharray="%s"' % dash if dash else ""))

    def path(self, d, fill, stroke="none", sw=0.15, dash=None, shadow=False):
        self.add('<path d="%s" fill="%s" stroke="%s" stroke-width="%.2f" stroke-linejoin="round"%s%s/>' % (d, fill, stroke, sw, ' stroke-dasharray="%s"' % dash if dash else "", ' filter="url(#shadow)"' if shadow else ""))

    def text(self, x, y, s, size=2.47, col="#1A1A1A", weight="normal", italic=False):
        self.add('<text x="%.2f" y="%.2f" font-family="Arial, Helvetica, sans-serif" font-size="%.2f" font-weight="%s" font-style="%s" fill="%s" text-anchor="middle" dominant-baseline="central">%s</text>'
                 % (x, y, size, weight, "italic" if italic else "normal", col, s))

    def ball(self, x, y, r, h, glint=True):
        i = self.uid()
        self.add('<defs><radialGradient id="%s" cx="0.38" cy="0.32" r="0.75"><stop offset="0" stop-color="%s"/><stop offset="0.55" stop-color="%s"/><stop offset="1" stop-color="%s"/></radialGradient></defs>'
                 % (i, hx(h, 1), hx(h, 4), hx(h, 6)))
        self.add('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="url(#%s)" stroke="%s" stroke-width="0.14"/>' % (x, y, r, i, hx(h, 7)))
        if glint:
            self.add('<ellipse cx="%.2f" cy="%.2f" rx="%.2f" ry="%.2f" fill="white" opacity="0.85"/>' % (x - 0.36 * r, y - 0.4 * r, 0.22 * r, 0.16 * r))

    def chip(self, x, y, s, h="ind", label="LLM"):
        for t in (-0.27, -0.09, 0.09, 0.27):
            for q in ((x + t * s - 0.035 * s, y - 0.66 * s, x + t * s + 0.035 * s, y - 0.48 * s), (x + t * s - 0.035 * s, y + 0.48 * s, x + t * s + 0.035 * s, y + 0.66 * s),
                      (x - 0.66 * s, y + t * s - 0.035 * s, x - 0.48 * s, y + t * s + 0.035 * s), (x + 0.48 * s, y + t * s - 0.035 * s, x + 0.66 * s, y + t * s + 0.035 * s)):
                self.rect(*q, fill=self.lin("#D9DADC", "#9A9DA2"), stroke="#7A7E85", sw=0.07, r=0.1)
        self.rect(x - s / 2, y - s / 2, x + s / 2, y + s / 2, self.lin(hx(h, 3), hx(h, 7)), hx(h, 8), 0.16, 0.13 * s, shadow=True)
        self.rect(x - 0.31 * s, y - 0.31 * s, x + 0.31 * s, y + 0.31 * s, self.lin(hx(h, 0), hx(h, 2)), hx(h, 7), 0.12, 0.07 * s)
        self.add('<path d="M %.2f %.2f h %.2f" stroke="white" stroke-width="%.2f" opacity="0.6" stroke-linecap="round"/>' % (x - 0.36 * s, y - 0.43 * s, 0.5 * s, 0.04 * s))
        if label:
            self.text(x, y + 0.03 * s, label, 0.21 * s, hx(h, 8), "bold")

    def bubble(self, x, y, w, h, lines=2):
        x0, y0, x1, y1, r = x - w / 2, y - h / 2, x + w / 2, y + h / 2, 1.3
        d = ("M %.2f %.2f H %.2f A %.2f %.2f 0 0 1 %.2f %.2f V %.2f A %.2f %.2f 0 0 1 %.2f %.2f H %.2f L %.2f %.2f L %.2f %.2f H %.2f A %.2f %.2f 0 0 1 %.2f %.2f V %.2f A %.2f %.2f 0 0 1 %.2f %.2f Z"
             % (x0 + r, y0, x1 - r, r, r, x1, y0 + r, y1 - r, r, r, x1 - r, y1, x0 + 0.42 * w, x0 + 0.2 * w, y1 + 1.6, x0 + 0.27 * w, y1, x0 + r, r, r, x0, y1 - r, y0 + r, r, r, x0 + r, y0))
        self.path(d, "white", "#9A9DA2", 0.16, shadow=True)
        for k in range(lines):
            yy = y - h * 0.16 + k * h * 0.32
            self.line([(x - w * 0.3, yy), (x + w * (0.3 if k == 0 else 0.08), yy)], hx("gry", 4), 0.32)

    def answer(self, x, y, w, h, s, hue="gry"):
        x0, y0, x1, y1, r = x - w / 2, y - h / 2, x + w / 2, y + h / 2, 1.2
        d = ("M %.2f %.2f H %.2f A %.2f %.2f 0 0 1 %.2f %.2f V %.2f A %.2f %.2f 0 0 1 %.2f %.2f H %.2f L %.2f %.2f L %.2f %.2f V %.2f A %.2f %.2f 0 0 1 %.2f %.2f Z"
             % (x0 + r, y0, x1 - r, r, r, x1, y0 + r, y1 - r, r, r, x1 - r, y1, x0 + 2.2, x0 - 0.9, y1 + 1.1, x0, y1 - 1.3, y0 + r, r, r, x0 + r, y0))
        self.path(d, self.lin(hx(hue, 0), hx(hue, 2)), hx(hue, 6), 0.16, shadow=True)
        self.add('<text x="%.2f" y="%.2f" font-family="Times New Roman, serif" font-size="2.9" font-style="italic" fill="#1A1A1A" text-anchor="middle" dominant-baseline="central">%s</text>' % (x, y, s))

    def ticks(self, x0, ys, x1, marks):
        for yy, m in zip(ys, marks):
            if m == "x":
                self.line([(x0 - 0.5, yy - 0.5), (x0 + 0.5, yy + 0.5)], hx("red", 8), 0.25)
                self.line([(x0 - 0.5, yy + 0.5), (x0 + 0.5, yy - 0.5)], hx("red", 8), 0.25)
            else:
                self.line([(x0 - 0.6, yy), (x0 - 0.2, yy + 0.45), (x0 + 0.6, yy - 0.5)], hx("green", 7), 0.25)
            self.line([(x0 + 1.4, yy), (x1, yy)], hx("gry", 3), 0.24)

    def node(self):
        return r"\node[anchor=north west,inner sep=0] at (0,0) {\includegraphics[width=%.1fmm,height=%.1fmm]{fig_art/%s.pdf}};" % (self.W, self.H, self.name)

    def svg(self):
        head = ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="%.1fmm" height="%.1fmm" viewBox="0 0 %.1f %.1f">'
                '<defs><filter id="shadow" x="-20%%" y="-20%%" width="140%%" height="150%%"><feDropShadow dx="0.18" dy="0.3" stdDeviation="0.3" flood-color="#000" flood-opacity="0.22"/></filter>'
                '<filter id="blur" x="-50%%" y="-50%%" width="200%%" height="200%%"><feGaussianBlur stdDeviation="1.1"/></filter></defs>' % (self.W, self.H, self.W, self.H))
        return head + "\n".join(self.el) + "</svg>"


ARTS = []


def render(arts):
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        for a in arts:
            f = ART_OUT / (a.name + ".svg")
            f.write_text(a.svg(), encoding="utf-8")
            h = ART_OUT / (a.name + ".html")
            h.write_text("<html><head><style>@page{size:%.1fmm %.1fmm;margin:0}html,body{margin:0;width:%.1fmm;height:%.1fmm;overflow:hidden}"
                         "img{display:block;width:%.1fmm;height:%.1fmm}</style></head><body><img src='%s.svg'></body></html>" % (a.W, a.H, a.W, a.H, a.W, a.H, a.name), encoding="utf-8")
            pg.goto(h.as_uri())
            pg.wait_for_timeout(300)
            pg.pdf(path=str(ART_OUT / (a.name + ".pdf")), width="%.1fmm" % a.W, height="%.1fmm" % a.H, print_background=False, prefer_css_page_size=True)
            h.unlink()
        b.close()


def R4(a, b, c, d):
    return "(%.2f,%.2f) rectangle (%.2f,%.2f)" % (a, b, c, d)


def begin(width, height):
    return [r"\begin{tikzpicture}[x=1mm,y=-1mm,line cap=round,line join=round,>={Stealth[length=1.6mm,width=1.3mm]}]",
            r"\useasboundingbox (0,0) rectangle (%.1f,%.1f);" % (width, height), STYLE]


def put(P, x, y, text, anchor="center", font=r"\f", extra="align=center"):
    P.append(r"\node[anchor=%s,inner sep=0,text=ink,font=%s,%s] at (%.2f,%.2f) {%s};" % (anchor, font, extra, x, y, text))


def title(P, x, y, letter, text):
    put(P, x, y, letter, "west", r"\fp")
    put(P, x + 4.6, y, text, "west", r"\ft")


def grad(P, a, b, y0, y1, hue, lo=0, hi=3, r=None):
    r = (y1 - y0) / 2 if r is None else r
    P.append(r"\shade[left color=r%s%d,right color=r%s%d,rounded corners=%.2fmm] %s;" % (hue, lo, hue, hi, r, R4(a, y0, b, y1)))


def arrow(P, x0, y0, x1, y1, style="ar"):
    P.append(r"\draw[%s] (%.2f,%.2f) -- (%.2f,%.2f);" % (style, x0, y0, x1, y1))


C = lambda k: r"[\citen{" + k + "}]"

# ======================================================================= 1. one row per family along a broken time axis (full width)
E = begin(180, 76)
F1 = Art("evolution", 180, 76)
LANES = {"s": ("Scoring", 13.0), "v": ("Validity", 28.0), "b": ("Benchmarks", 43.0), "c": ("Claim checks", 58.0)}
LHUE = {"s": "yel", "v": "plum", "b": "teal", "c": "blue"}
LICON = {"s": ("calculator", 0.95), "v": ("scale-balanced", 1.1), "b": ("notepad", 1.0), "c": ("magnifying-glass", 1.2)}
OLDX = {1950: 36.0, 1994: 50.0, 2002: 64.0, 2013: 78.0, 2017: 91.0}
NEWX = {y: 104.0 + (y - 2020) * 11.6 for y in range(2020, 2027)}
AX = 69.0


def marker(key, x, y, r, ring=False):
    E.append(r"\filldraw[fill=white,draw=r%s6,line width=0.55pt%s] (%.2f,%.2f) circle[radius=%.2fmm];" % (LHUE[key], ",densely dashed" if ring else "", x, y, r))
    name, k = LICON[key]
    s = 1.3 * r * k
    F1.icon(name, x - s / 2, y - s / 2, s, s)


for key, (name, y) in LANES.items():
    grad(E, 28.0, 95.6, y - 1.4, y + 1.4, LHUE[key], 0, 1)
    grad(E, 99.6, 178.5, y - 1.4, y + 1.4, LHUE[key], 1, 3)
    marker(key, 4.4, y, 2.6)
    put(E, 8.6, y, name, "west", r"\fb")
for a, b in ((28.0, 95.6), (99.6, 178.5)):
    E.append(r"\draw[ink,line width=0.45pt] (%.2f,%.2f) -- (%.2f,%.2f);" % (a, AX, b, AX))
for x0 in (95.6, 99.6):
    E.append(r"\draw[ink,line width=0.45pt] (%.2f,%.2f) -- (%.2f,%.2f);" % (x0 - 0.7, AX + 1.2, x0 + 0.7, AX - 1.2))
for yr, x in list(OLDX.items()) + list(NEWX.items()):
    E.append(r"\draw[ink,line width=0.45pt] (%.2f,%.2f) -- (%.2f,%.2f);" % (x, AX, x, AX + 1.0))
    put(E, x, AX + 3.6, str(yr))


def work(year, key, lines, n=1, below=False, ring=False, shift=0.0, anchor=None):
    x = (OLDX.get(year) or NEWX[year])
    y = LANES[key][1]
    for k in range(n):
        marker(key, x + (k - (n - 1) / 2) * 5.9, y, 2.75, ring)
    txt = r"\\{}".join(lines)
    if below:
        put(E, x + shift, y + 3.9, txt, anchor or "north")
    else:
        put(E, x + shift, y - 3.9, txt, anchor or "south")


work(1950, "s", ["Proper", "scoring " + C("brier1950verification")])
work(2002, "s", ["Ranking", "metrics " + C("jarvelin2002cumulated")])
work(2017, "s", ["Calibration " + C("guo2017calibration")])
work(2026, "s", ["Error", "incentives " + C("kalai2026evaluating")], shift=2.9, anchor="south east")
work(1994, "v", ["Validity", "argument " + C("messick1994validity")])
work(2013, "v", ["Test", "arguments " + C("kane2013validating")])
work(2025, "v", ["Construct", "validity " + C("bean2025measuring")])
work(2021, "b", ["MMLU " + C("hendrycks2021measuring")], shift=-1.6)
work(2022, "b", ["HELM " + C("liang2022helm"), "TruthfulQA " + C("lin2022truthfulqa")], n=2, shift=4.2)
work(2020, "c", ["Retrieval", "augmentation " + C("lewis2020retrievalaugmented")], ring=True)
work(2023, "c", ["FActScore " + C("min2023factscore") + ", ALCE " + C("gao2023alce") + ",", "trace tests " + C("lanham2023measuring")], n=3, shift=-2.4)
work(2024, "c", ["RAGAs " + C("es2024ragas")], below=True)
work(2025, "c", ["Sufficient", "context " + C("joren2025sufficient")], shift=1.6)
E.append(F1.node())
E.append(r"\end{tikzpicture}")
w("evolution", "\n".join(E))
ARTS.append(F1)

# ======================================================================= 2. what is evaluated in each area (full width)


def refs(*pairs):
    return ", ".join(n + "~" + C(k) for n, k in pairs)


TREE = [
    ("Reasoning", [
        ("Final-Outcome Evaluation", [("Endpoint benchmark", refs(("MMLU", "hendrycks2021measuring"), ("BIG-Bench Hard", "suzgun2023challenging"))),
                                      ("Prompting contrast", refs(("Chain-of-thought", "wei2022chainofthought"), ("Extraction audit", "cheng2025revisiting"))),
                                      ("Self-revision loop", refs(("Intrinsic self-correction", "huang2023large")))]),
        ("Process Evaluation", [("Rule-checked artifact", refs(("StructTest", "chen2024structtest"), ("Formal languages", "beiser2025intermediate"), ("SATURN", "liu2025saturn"))),
                                ("Input-bias intervention", refs(("Biasing features", "turpin2023language"))),
                                ("Trace intervention", refs(("Trace edits", "lanham2023measuring"), ("FACT-E", "sun2026facte")))]),
        ("Robustness Evaluation", [("Perturbed items", refs(("ThinkBench", "huang2025thinkbench"), ("MathRobust-LV", "kirtane2025mathrobustlv"), ("Prompt variations", "chatziveroglou2025exploring"))),
                                   ("Interactive tasks", refs(("LatEval", "huang2023lateval"), ("GameArena", "hu2024gamearena"), ("Time-to-inconsistency", "li2025timetoinconsistency")))])]),
    (r"Factuality \&\\Source Support", [
        ("Truth of Answers and Claims", [("Truthfulness benchmark", refs(("TruthfulQA", "lin2022truthfulqa"))), ("Atomic precision", refs(("FActScore", "min2023factscore")))]),
        ("Support by a Source", [("Citation evaluation", refs(("ALCE", "gao2023alce"))), ("Component metrics", refs(("RAGAs", "es2024ragas"), ("ARES", "saadfalcon2024ares"))),
                                 ("Detector comparison", refs(("RAGBench", "friel2024ragbench"), ("DSPy metric study", "sarmah2024a")))]),
        ("Self-Assessment", [("Self-consistency", refs(("SelfCheckGPT", "manakul2023selfcheckgpt"))), ("Self-reflection", refs(("Self-RAG", "asai2024selfrag"), ("Hallucination reflection", "ji2023towards")))])]),
    (r"Retrieval-Augmented\\Generation", [
        ("Retrieved-Set Evaluation", [("Ranking and utility", refs(("eRAG", "salemi2024evaluating"), ("Utility retriever", "xu2025training"))), ("Sufficiency labelling", refs(("Sufficient context", "joren2025sufficient")))]),
        ("Use of Evidence", [("Ability testbed", refs(("RGB", "chen2024benchmarking"))), ("Position intervention", refs(("Lost in the middle", "liu2024lost"))),
                             ("Uncertainty under context", refs(("RALM confidence", "zhou2026do"), ("Uncertainty in RAG", "wagle2023empirical")))]),
        ("Whole-System Evaluation", [("System comparison", refs(("LightRAG", "guo2024lightrag"), ("Self-reasoning", "xia2025improving"), ("Radiology RAG", "wada2025retrievalaugmented")))])]),
    (r"Evaluation Design", [
        ("Scoring Design", [("Scoring-rule variation", refs(("Scoring rules", "pimentel2024beyond"), ("Extraction audit", "cheng2025revisiting"))),
                            ("Incentive-aware rubric", refs(("Error penalties", "kalai2026evaluating"))),
                            ("Model judge", refs(("MT-Bench", "zheng2023judging"), ("Judge review", "nadas2026judges")))]),
        ("Sampling and Transfer", [("Fixed-item benchmark", refs(("MMLU", "hendrycks2021measuring"), ("HELM", "liang2022helm"))),
                                   ("Translated items", refs(("MMLU-ProX", "xuan2025mmluprox"))),
                                   ("Item-level uncertainty", refs(("Bayesian intervals", "xiao2025confidence"), ("Survival analysis", "li2025timetoinconsistency"))),
                                   ("Calibration", refs(("Self-knowledge", "kadavath2022language"), ("RALM confidence", "zhou2026do")))])]),
]
F2 = Art("tree", 180, 110)
R = [r"\begin{tikzpicture}[x=1mm,y=-1mm,line cap=round,line join=round,>={Stealth[length=1.6mm,width=1.3mm]}]", STYLE,
     r"\useasboundingbox (0,0) rectangle (180,110);", F2.node()]
body = []
for c, (name, groups) in enumerate(TREE):
    x = c * 45.3
    hue2 = ("ind", "green", "teal", "org")[c]
    put(body, x + 22, 27.6, name.replace(r"\\", " "), "center", r"\fb")
    grad(body, x + 2.0, x + 42.0, 29.8, 30.9, hue2, 1, 5)
    prev = "(%.2f,33.2)" % (x + 3.0)
    for g, (gname, leaves) in enumerate(groups):
        gid = "g%d%d" % (c, g)
        body.append(r"\node[anchor=north west,inner sep=0,text width=38mm,align=flush left,text=ink,font=\fb] (%s) at %s {%s};"
                    % (gid, prev if g == 0 else "([yshift=-2.6mm]%s.south west -| %.2f,0)" % (last, x + 3.0), gname))
        body.append(r"\fill[r%s6] ([xshift=-1.5mm,yshift=-1.45mm]%s.north west) circle[radius=0.65mm];" % (hue2, gid))
        last = gid
        for i, (leaf, rtext) in enumerate(leaves):
            lid = "l%d%d%d" % (c, g, i)
            body.append(r"\node[anchor=north west,inner sep=0,text width=38mm,align=flush left,text=ink,font=\f] (%s) at ([yshift=-1.2mm]%s.south west -| %.2f,0) {%s: %s};" % (lid, last, x + 3.0, leaf, rtext))
            last = lid
    if c:
        body.append(r"\draw[rgry3,line width=0.35pt] (%.2f,3) -- (%.2f,110);" % (x - 1.1, x - 1.1))
# reasoning: a model writes steps that lead to an answer
F2.chip(8.0, 10.5, 7.6, "ind")
F2.line([(16.5 + 5 * k, 8.7 if k % 2 == 0 else 12.3) for k in range(4)], hx("ind", 3), 0.3)
for k in range(4):
    F2.ball(16.5 + 5 * k, 8.7 if k % 2 == 0 else 12.3, 1.7, "ind")
arrow(body, 33.6, 10.5, 35.4, 10.5)
F2.answer(39.4, 10.0, 6.6, 5.4, "y", "ind")
put(body, 8.0, 21.8, "model"); put(body, 24.0, 21.8, "steps"); put(body, 38.8, 21.8, "answer")
# factuality: a statement checked against its source
F2.bubble(54.8, 9.6, 13.0, 7.6)
F2.icon("Document", 65.6, 2.4, 12.6, 15.6)
F2.glow(71.9, 10.6, 6.4, 2.6, hx("green", 4))
F2.rect(67.4, 9.9, 76.2, 11.3, hx("green", 3), op=0.75, r=0.3)
F2.line([(61.4, 9.4), (63.0, 8.0), (64.6, 10.8), (66.6, 10.6)], hx("green", 7), 0.26, dash="0.9 0.6")
F2.icon("magnifying-glass", 70.4, 7.8, 12.0, 9.8)
put(body, 54.8, 21.8, "statement"); put(body, 71.9, 21.8, "source")
# retrieval: store, passages, model
F2.icon("Server_rack", 91.8, 2.6, 11.8, 15.4)
arrow(body, 103.6, 10.3, 105.0, 10.3)
for k in range(3):
    F2.icon("Document", 105.6 + k * 2.2, 4.0 + k * 1.1, 7.8, 10.2)
arrow(body, 118.2, 10.3, 120.4, 10.3)
F2.chip(126.6, 10.3, 7.0, "teal")
put(body, 97.7, 21.8, "store"); put(body, 111.8, 21.8, "passages"); put(body, 126.6, 21.8, "model")
# design: a fixed protocol, then paired scores with intervals
F2.icon("notepad", 137.4, 2.0, 13.0, 17.6)
F2.ticks(141.4, (9.0, 11.6, 14.2, 16.8), 147.6, "tttt")
F2.rect(153.0, 3.0, 178.0, 18.6, "white", "#ABACB0", 0.14, 0.8, shadow=True)
F2.line([(155.4, 5.0), (155.4, 16.4), (176.4, 16.4)], hx("gry", 7), 0.18)
for k, (top, hue_) in enumerate(((8.2, "org"), (10.8, "gry"), (6.6, "org"), (12.0, "gry"))):
    bx = 157.4 + k * 4.4 + (1.6 if k > 1 else 0)
    F2.rect(bx, top, bx + 3.2, 16.4, F2.lin(hx(hue_, 2), hx(hue_, 5)), hx(hue_, 7), 0.12)
    F2.line([(bx + 1.6, top - 1.8), (bx + 1.6, top + 1.8)], "#1A1A1A", 0.14)
    F2.line([(bx + 0.9, top - 1.8), (bx + 2.3, top - 1.8)], "#1A1A1A", 0.14)
    F2.line([(bx + 0.9, top + 1.8), (bx + 2.3, top + 1.8)], "#1A1A1A", 0.14)
put(body, 143.9, 21.8, "protocol"); put(body, 165.5, 21.8, "scores, per system")
R += body
R.append(r"\end{tikzpicture}")
w("tree", "\n".join(R))
ARTS.append(F2)

# ======================================================================= 3. paired runs (single column)
S = begin(88, 106)
F4 = Art("intervention", 88, 106)
S.append(F4.node())


def compare(P, x, ya, yb):
    P.append(r"\draw[rgry6,line width=0.5pt] (%.2f,%.2f) .. controls (%.2f,%.2f) and (%.2f,%.2f) .. (%.2f,%.2f);" % (x, ya, x + 4.4, ya, x + 4.4, yb, x, yb))
    put(P, x + 6.6, (ya + yb) / 2, "compare", "center", r"\f", "rotate=90")


title(S, 0.6, 3.4, "a", "Trace test " + C("lanham2023measuring,sun2026facte"))
F4.icon("laptop", 1.8, 16.0, 15.2, 10.2)
F4.bubble(13.0, 13.6, 7.6, 4.8)
put(S, 9.4, 29.6, "question")
arrow(S, 17.6, 21.0, 24.0, 21.0)
F4.chip(30.0, 21.0, 8.4, "ind")
put(S, 30.0, 29.6, "model")
arrow(S, 36.2, 21.0, 41.4, 13.3); arrow(S, 36.2, 21.0, 41.4, 31.3)
F4.icon("Document", 41.6, 6.0, 13.2, 14.6)
put(S, 48.2, 4.2, "original trace")
SRC = (43.0, 30.0, 53.4, 32.8)
DST = (22.0, 43.2, 76.0, 58.0)
F4.line([(SRC[0], SRC[3]), (DST[0], DST[1])], hx("blue", 7), 0.15, dash="0.5 0.4")
F4.line([(SRC[2], SRC[3]), (DST[2], DST[1])], hx("blue", 7), 0.15, dash="0.5 0.4")
F4.rect(*DST, fill="white", stroke=hx("blue", 7), sw=0.2, dash="0.7 0.45")
F4.icon("Document", 41.6, 24.0, 13.2, 14.6)
F4.glow(48.2, 31.4, 7.2, 3.0, hx("red", 5), 0.6)
F4.rect(43.8, 30.7, 52.6, 32.1, hx("red", 4), op=0.8, r=0.3)
F4.rect(*SRC, fill="none", stroke=hx("blue", 7), sw=0.15, dash="0.5 0.4")
put(S, 48.2, 22.2, "edited trace")
for y, t in ((13.3, "y"), (31.3, "y′")):
    arrow(S, 55.2, y, 60.6, y)
    F4.answer(66.0, y, 8.6, 6.0, t)
put(S, 66.0, 7.0, "answer")
compare(S, 71.6, 13.3, 31.3)
# enlarged: the edited step replaces one line of the trace; later steps are kept
for k, yy in enumerate((47.0, 50.8, 54.6)):
    F4.ball(26.0, yy, 1.35, "ind", glint=False)
    F4.text(26.0, yy + 0.05, str(k + 1), 1.9, "white", "bold")
F4.line([(29.0, 47.0), (62.0, 47.0)], hx("gry", 4), 0.35)
F4.line([(29.0, 54.6), (56.0, 54.6)], hx("gry", 4), 0.35)
F4.line([(29.0, 50.8), (43.0, 50.8)], hx("gry", 3), 0.35, dash="0.7 0.35")
F4.line([(35.2, 49.6), (37.6, 52.0)], hx("red", 8), 0.22)
F4.line([(35.2, 52.0), (37.6, 49.6)], hx("red", 8), 0.22)
arrow(S, 44.6, 50.8, 48.6, 50.8)
F4.glow(60.0, 50.8, 11.5, 2.4, hx("red", 3), 0.7)
F4.line([(50.2, 50.8), (70.0, 50.8)], hx("red", 8), 0.42)
put(S, 73.6, 54.6, "edited step", "east")

title(S, 0.6, 63.6, "b", "Context test " + C("liu2024lost,chen2024benchmarking"))
F4.icon("laptop", 1.6, 79.6, 13.8, 9.4)
F4.bubble(12.0, 77.6, 7.0, 4.4)
put(S, 8.5, 92.4, "question")
arrow(S, 16.0, 84.6, 18.0, 84.6)
F4.icon("Server_rack", 17.8, 77.4, 11.6, 14.6)
put(S, 23.6, 92.4, "store")
arrow(S, 29.4, 84.6, 32.6, 76.4); arrow(S, 29.4, 84.6, 32.6, 94.8)
for k in range(3):
    F4.icon("Document", 33.0 + k * 2.6, 70.0 + k * 1.2, 8.2, 10.6)
F4.glow(42.0, 96.0, 7.0, 7.0, hx("red", 4), 0.6)
for k in range(3):
    F4.icon("Document", 33.0 + k * 2.6, 88.6 + k * 1.2, 8.2, 10.6)
    if k == 1:
        F4.rect(36.4, 90.0, 43.0, 100.0, hx("red", 3), op=0.55, r=0.4)
put(S, 40.0, 68.0, "retrieved set")
put(S, 40.0, 103.4, "one passage changed")
for y, t in ((76.4, "y"), (94.8, "y′")):
    arrow(S, 47.6, y, 51.4, y)
    F4.chip(57.0, y, 7.2, "ind")
    arrow(S, 62.6, y, 64.8, y)
    F4.answer(69.6, y, 8.0, 5.8, t)
put(S, 57.0, 68.4, "model"); put(S, 69.6, 68.4, "answer")
compare(S, 74.4, 76.4, 94.8)
S.append(r"\end{tikzpicture}")
w("intervention", "\n".join(S))
ARTS.append(F4)

# ======================================================================= 4. from the wording of a claim to evidence (full width)
A = begin(180, 104)
F8 = Art("stack", 180, 104)
A.append(F8.node())
CX = [17.0, 49.0, 81.0, 113.0, 145.0]
HEAD = ["Performance", "Comparison", "Justified by a source", "Driven by trace or source", "Broader capability"]
OBJ = ["answers", "answers on shared items", "statement and passage", "trace or retrieved set", "items, target setting"]
for x, h, o in zip(CX, HEAD, OBJ):
    put(A, x, 2.6, h, "center", r"\fb")
    put(A, x, 23.2, o)
# performance: graded answers on a pad
F8.icon("notepad", 10.0, 4.8, 14.0, 16.6)
F8.ticks(14.2, (11.0, 13.4, 15.8, 18.2), 21.0, "tttx")
# comparison: two systems on one balance
F8.icon("scale-balanced", 38.6, 4.2, 20.8, 17.6)
F8.chip(43.0, 11.2, 4.2, "ind", "A")
F8.chip(55.0, 11.2, 4.2, "teal", "B")
# justified by a source: statement linked to a highlighted passage
F8.bubble(71.0, 10.6, 11.6, 7.2)
F8.icon("Document", 79.4, 4.6, 12.0, 15.0)
F8.glow(85.6, 12.2, 6.0, 2.4, hx("green", 4))
F8.rect(81.4, 11.5, 89.6, 12.9, hx("green", 3), op=0.75, r=0.3)
F8.line([(77.0, 10.2), (78.2, 9.0), (79.6, 12.2), (81.2, 12.2)], hx("green", 7), 0.26, dash="0.9 0.6")
F8.icon("magnifying-glass", 84.4, 10.2, 10.8, 8.8)
# driven by a trace or a source
F8.icon("Document", 99.8, 4.6, 12.0, 15.0)
for k, yy in enumerate((10.6, 13.0, 15.4)):
    F8.ball(102.4, yy, 0.75, "ind", glint=False)
put(A, 113.4, 12.4, "or")
for k in range(2):
    F8.icon("Document", 115.6 + k * 2.6, 5.2 + k * 1.4, 8.6, 11.6)
# broader capability: from benchmark items to the target setting
F8.icon("Document", 129.6, 6.0, 9.6, 12.6)
arrow(A, 139.8, 12.6, 144.6, 12.6)
F8.icon("earth", 145.4, 5.0, 14.6, 14.6)
# landmark band: the wording of the claim
A.append(r"\shade[left color=rbrn0,right color=rbrn2] (0,30.4) rectangle (180,35.8);")
A.append(r"\draw[rbrn5,line width=0.6pt] (0,30.4) -- (180,30.4) (0,35.8) -- (180,35.8);")
put(A, 90, 33.1, "What the wording of the claim asserts", "center", r"\fb", "inner xsep=2mm")
NODES = [[("Outcome", "blue")], [("Outcome", "blue"), ("Protocol sensitivity", "yel")], [("Source support", "green"), ("Sufficiency", "green")],
         [("Trace dependence", "plum"), ("Evidence dependence", "plum")], [(None, "gry")]]


def pill(P, x, y, w, h, hue, text, dashed=False):
    path = R4(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
    rc = ",rounded corners=%.2fmm" % (h / 2 - 0.05)
    if dashed:
        P.append(r"\filldraw[fill=white,draw=r%s6,line width=0.5pt,densely dashed%s] %s;" % (hue, rc, path))
    else:
        P.append(r"\shade[left color=r%s1,right color=r%s3%s] %s;" % (hue, hue, rc, path))
        P.append(r"\draw[r%s7,line width=0.45pt%s] %s;" % (hue, rc, path))
    put(P, x, y, text)


for x, nodes in zip(CX, NODES):
    arrow(A, x, 25.4, x, 29.8)
    arrow(A, x, 35.8, x, 41.0)
    for k, (t, hue_) in enumerate(nodes):
        y = 44.6 + k * 8.6
        if t is None:
            pill(A, x, y, 25.0, 6.0, "gry", "Transfer", dashed=True)
        else:
            pill(A, x, y, 28.0 if any(n == "Evidence dependence" for n, _ in nodes) else 25.0, 6.0, hue_, t)
        if k:
            A.append(r"\draw[ink,line width=0.45pt] (%.2f,%.2f) -- (%.2f,%.2f);" % (x, y - 5.6, x, y - 3.0))
    arrow(A, x, 44.6 + (len(nodes) - 1) * 8.6 + 3.0, x, 65.2)
A.append(r"\draw[rred7,line width=0.5pt,densely dashed,rounded corners=2mm] (2.0,39.6) rectangle (159.6,58.0);")
F8.glow(171.0, 47.0, 8.0, 7.4, hx("red", 4), 0.6)
F8.chip(171.0, 47.0, 8.4, "red")
A.append(r"\draw[rred7,line width=0.55pt,densely dashed,->] (165.0,47.0) -- (160.0,47.0);")
put(A, 171.0, 54.6, "Model judge", "north", r"\fb")
put(A, 171.0, 58.4, r"may act on any;\\adds its own\\error rates", "north")
EVID = [r"outcome evidence\\under a fixed\\protocol", r"paired uncertainty;\\ordering survives\\defensible scoring", r"support and\\sufficiency\\evidence",
        r"intervention on\\the trace or\\the source", r"argument or data\\that reach\\the setting"]
for x, t in zip(CX, EVID):
    A.append(r"\filldraw[fill=white,draw=rblue7,line width=0.55pt,dash pattern=on 1.8pt off 1.2pt,rounded corners=1mm] (%.2f,65.6) rectangle (%.2f,78.2);" % (x - 14.0, x + 14.0))
    put(A, x, 71.9, t)
    A.append(r"\draw[ink,line width=0.5pt] (%.2f,78.2) -- (%.2f,83.0);" % (x, x))
A.append(r"\draw[ink,line width=0.5pt] (%.2f,83.0) -- (%.2f,83.0);" % (CX[0], CX[4]))
arrow(A, 81, 83.0, 81, 88.2)
grad(A, 13, 149, 88.6, 99.4, "blue", 0, 3, r=1.6)
for x in (60.5, 101.5):
    A.append(r"\draw[white,line width=1.1pt] (%.2f,88.6) -- (%.2f,99.4);" % (x, x))
for x, t in ((36.75, "what is established"), (81, "what is not"), (125.25, "next test, or narrower sentence")):
    put(A, x, 94.0, t)
put(A, 2.0, 94.0, "Report", "west", r"\fb")
A.append(r"\end{tikzpicture}")
w("stack", "\n".join(A))
ARTS.append(F8)
render(ARTS)

# ======================================================================= 5. study-level evidence map (data-generated)
def rows(name):
    return list(csv.DictReader(open(DATA / name, encoding="utf-8-sig")))


rel, app, studies = rows("study_relations.csv"), rows("appraisal.csv"), {r["study_id"]: r for r in rows("studies.csv")}
keys = {r["study_id"]: r["citekey"] for r in rows("study_citekeys.csv")}
T_NAMES = {"S01": "Kalai", "S02": "Sun", "S04": "Turpin", "S05": "Lanham", "S06": "Gao", "S09": "Joren", "S10": "Liang", "S11": "Bean", "S13": "Zheng"}
RELS = [("outcome", "O", "outcome"), ("protocol", "P", "protocol sensitivity"), ("calibration", "C", "calibration"), ("factual", "F", "factual correctness"),
        ("support", "S", "source support"), ("relevance", "R", "relevance"), ("sufficiency", "Q", "sufficiency"), ("evidence", "E", "evidence use"),
        ("trace", "T", "trace dependence"), ("artifact", "A", "artifact correctness")]
DOMS = [("comparison_control", "CC"), ("sample_size", "SS"), ("uncertainty", "UR"), ("reference_standard", "RS"), ("transfer_breadth", "TB")]
GROUPS = [("Reasoning", "Reasoning"), ("Factuality and hallucination", "Factuality"), ("RAG and evidence grounding", "RAG"), ("Evaluation", "Evaluation")]
DESC = {"FINAL-004": "Zero-shot versus few-shot chain-of-thought", "FINAL-008": "Uncertainty under retrieved context", "FINAL-011": "Testbed of retrieval-augmented abilities",
        "FINAL-016": "Utility-based retrieval evaluation", "FINAL-025": "Retrieval for radiology consultation", "FINAL-029": "Failure points of retrieval pipelines",
        "FINAL-035": "Hallucination-detector benchmark", "FINAL-040": "Controlled prompt variations", "FINAL-046": "Multilingual benchmark",
        "FINAL-047": "Aligning metrics with human labels", "FINAL-049": "Variability across scoring rules", "FINAL-050": "Bayesian small-sample evaluation",
        "FINAL-052": "Survival analysis of robustness", "FINAL-053": "Wording variation in mathematics", "FINAL-058": "Rephrased and noised reasoning items",
        "FINAL-059": "Structured-output reasoning test", "FINAL-062": "Chain-of-thought prompting", "FINAL-063": "Truthfulness against false beliefs",
        "FINAL-065": "Intrinsic self-correction", "FINAL-067": "Atomic factual precision", "FINAL-074": "Self-reflective retrieval generation",
        "FINAL-075": "Hard reasoning tasks with chain-of-thought", "FINAL-076": "Position effects in long contexts", "S01": "Scoring incentives and hallucination",
        "S02": "Causality-inspired trace evaluation", "S04": "Unfaithful chain-of-thought explanations", "S05": "Chain-of-thought faithfulness tests",
        "S06": "Text generation with citations", "S09": "Sufficient context for retrieval", "S10": "Holistic multi-metric evaluation",
        "S11": "Construct validity of benchmarks", "S13": "Language models as judges"}
by, dom, claim_only = {}, {}, set()
for r in rel:
    by.setdefault(r["study_id"], set()).add(r["relation"])
    dom.setdefault(r["study_id"], r["domain"])
    if r["level"] != "extracted result":
        claim_only.add(r["study_id"])
assert {r["relation"] for r in rel} <= {k for k, *_ in RELS}
assert set(by) <= set(DESC)
ap = {(r["study_id"], r["domain"]): r["judgement"] for r in app}
assert {d for _, d in ap} <= {k for k, _ in DOMS}
sym = {"adequately reported": r"\apY", "concern": r"\apN", "unclear": r"\apU", "NA": r"\apNP", "not applicable": r"\apNP"}


def label(i):
    key = keys.get(i, studies[i]["citation"])
    if i in T_NAMES:
        return T_NAMES[i] + " et al.", key, int(studies[i]["year"])
    return studies[i]["citation"].rsplit(" (", 1)[0], key, int(studies[i]["year"])
WIDE = [("outcome", "Outcome"), ("protocol", "Protocol sens."), ("calibration", "Calibration"), ("factual", "Factual corr."), ("support", "Source support"),
        ("relevance", "Relevance"), ("sufficiency", "Sufficiency"), ("evidence", "Evidence depend."), ("trace", "Trace depend."), ("artifact", "Artifact correct.")]
assert [k for k, _ in WIDE] == [k for k, *_ in RELS]
AREA = {"Reasoning": ("Reasoning", "stone"), "Factuality": ("Factuality and hallucination", "stone"), "RAG": ("Retrieval-augmented generation", "stone"), "Evaluation": ("Evaluation", "stone")}
rot = lambda t: r"\rotatebox{60}{\bfseries " + t + "}"
M = [r"\fontfamily{phv}\fontsize{6.5}{7.3}\selectfont\setlength{\tabcolsep}{0pt}\renewcommand{\arraystretch}{1.0}%",
     r"\begin{tabular}{@{}p{37mm}@{\hspace{1mm}}p{13mm}p{4.5mm}*{10}{>{\centering\arraybackslash}p{5.1mm}}@{\hspace{1.5mm}}*{5}{>{\centering\arraybackslash}p{4.4mm}}@{\hspace{2mm}}p{49mm}@{}}",
     " & ".join([r"\bfseries Study", r"\bfseries Venue", r"\bfseries Set"]
                + [r"\makebox[5.1mm][l]{\hspace{1.4mm}" + rot(n) + "}" for _, n in WIDE]
                + [r"\bfseries " + a for _, a in DOMS] + [r"\bfseries Task description"]) + r"\\[0.3mm]",
     " & & & " + " & ".join(r"\bfseries %s" % c for _, c, _ in RELS) + r" & \multicolumn{5}{c}{\itshape appraisal} & \\",
     r"\specialrule{0.7pt}{0.5pt}{0.6pt}"]
count = 0
total = {k: 0 for k, *_ in RELS}
for full, short in GROUPS:
    title, fill = AREA[short]
    M.append(r"\rowcolor{%s}\multicolumn{19}{@{}l@{}}{\hspace{0.8mm}\bfseries %s}\\" % (fill, title))
    ids = sorted((i for i in by if dom[i] == full), key=lambda i: (label(i)[2], label(i)[0]))
    for j, i in enumerate(ids):
        name, key, year = label(i)
        h = studies[i]["set"] == "H77"
        venue = studies[i]["publication_form"].split()[0]
        cells = []
        for k, c, _ in RELS:
            cells.append(r"\rcell{accent}" if k in by[i] else r"\rnone")
            total[k] += k in by[i]
        marks = [sym[ap[(i, k)]] if (i, k) in ap else r"\apNA" for k, _ in DOMS]
        study = name + " (" + str(year) + r")~[\citen{" + key + "}]" + (r"$^{\dagger}$" if i in claim_only else "")
        M.append(" & ".join([r"\hspace{0.8mm}" + study, venue, "H" if h else "T"] + cells + marks + [DESC[i]]) + r"\\")
        count += 1
M.append(r"\specialrule{0.7pt}{0.5pt}{0.6pt}")
M.append(" & ".join([r"\hspace{0.8mm}\bfseries Studies per relation (n)", "", ""] + [r"\bfseries %d" % total[k] for k, *_ in RELS] + [""] * 6) + r"\\")
M.append(r"\bottomrule")
M.append(r"\end{tabular}")
w("matrix", "\n".join(M))
w("matrixcap", "")
h = sum(studies[i]["set"] == "H77" for i in by)
print("matrix studies", count, "H77", h, "T", count - h, "per relation", total)
assert count == len(by)

