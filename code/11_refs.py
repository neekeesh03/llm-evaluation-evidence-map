#!/usr/bin/env python3
"""Build 01_Paper/refs.tex (main paper, ordered by first citation) from the keyed bibitems of the earlier draft plus
the entries added in this revision. Fails if a cited key has no entry; reports entries that are never cited.
"""
import pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "07_Human_Reference" / "0_input" / "LLM" / "ijait-v3"
PAPER = ROOT / "01_Paper"
B = chr(92)

ADDED = {
    "vaswani2017attention": r"""A. Vaswani, N. Shazeer, N. Parmar, J. Uszkoreit, L. Jones, A. N. Gomez, et al.,
Attention is all you need,
{\it Advances in Neural Information Processing Systems} {\bf 30} (2017),
\url{https://doi.org/10.48550/arXiv.1706.03762}.""",
    "arogyasami2026mitigating": r"""D. Arogyasami,
Mitigating large language model hallucinations for clinical data extraction: A retrieval-augmented framework with structured output enforcement,
{\it Zenodo preprint} (2026),
\url{https://doi.org/10.5281/zenodo.19631129}.""",
    "brier1950verification": r"""G. W. Brier,
Verification of forecasts expressed in terms of probability,
{\it Monthly Weather Review} {\bf 78}(1) (1950) 1--3,
\url{https://doi.org/10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2}.""",
    "guo2017calibration": r"""C. Guo, G. Pleiss, Y. Sun and K. Q. Weinberger,
On calibration of modern neural networks,
{\it Proc. of the 34th International Conference on Machine Learning} (2017),
\url{https://doi.org/10.48550/arXiv.1706.04599}.""",
    "jarvelin2002cumulated": r"""K. J\"arvelin and J. Kek\"al\"ainen,
Cumulated gain-based evaluation of IR techniques,
{\it ACM Transactions on Information Systems} {\bf 20}(4) (2002) 422--446,
\url{https://doi.org/10.1145/582415.582418}.""",
}


def load():
    out = {}
    for fn in ("refs_base.tex", "refs_new.tex"):
        s = (SRC / fn).read_text(encoding="utf-8")
        for it in s.split(B + "bibitem{")[1:]:
            key, body = it.split("}", 1)
            out[key] = body.split(B + "end{thebibliography}")[0].strip()
    out.update(ADDED)
    return out


def cited_order(files):
    keys = []
    for f in files:
        t = f.read_text(encoding="utf-8")
        for m in re.finditer(r"\\cite\{([^}]+)\}", t):
            for k in m.group(1).split(","):
                k = k.strip()
                if k not in keys:
                    keys.append(k)
    return keys


def sections(tex):
    s = (PAPER / tex).read_text(encoding="utf-8")
    return [PAPER / (x if x.endswith(".tex") else x + ".tex") for x in re.findall(r"\\input\{((?:sections|tables)/[^}]+)\}", s)]


def write(name, keys, items):
    lines = [B + "begin{thebibliography}{000}", ""]
    for k in keys:
        lines += [B + "bibitem{" + k + "} " + items[k], ""]
    lines.append(B + "end{thebibliography}")
    (PAPER / name).write_text("\n".join(lines) + "\n", encoding="utf-8")


items = load()
main = cited_order(sections("main.tex"))
missing = [k for k in main if k not in items]
assert not missing, missing
write("refs.tex", main, items)
print("main references:", len(main))
sup = PAPER / "supplement.tex"
if sup.exists():
    keys = cited_order([sup] + sections("supplement.tex"))
    missing = [k for k in keys if k not in items]
    assert not missing, missing
    write("sup_refs.tex", keys, items)
    print("supplement references:", len(keys))
print("never cited in main:", sorted(set(items) - set(main)))
