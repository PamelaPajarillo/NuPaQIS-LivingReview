"""Build the collaborator note and embed the decision file.

Run python3 output/make_qis_summary.py with reportlab, pypdf and PyYAML.
The comparison tables use Arial or Liberation Sans (regular and bold).
This report compares a fixed 409-paper baseline to the proposed index. The
editorial examples and scope checks belong to this proposal only.
"""

import io
import json
from collections import Counter
from datetime import date
from pathlib import Path

import yaml
from pypdf import PdfReader, PdfWriter
from reportlab.lib.colors import HexColor as H
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics as metrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

src = Path(__file__).resolve().parent
jdata = (src / "qis_category_proposal.json").read_bytes()
proposal = json.loads(jdata)
papers = {int(i): r for i, r in proposal["papers"].items()}
notes = yaml.safe_load((src.parent / "NUPAQIS_METHODS.yaml").read_text(encoding="utf-8"))
# The old index positions fix the order of rows in the comparison table.
baseline = {
    "Quantum Algorithms - Amplitude Amplification and Estimation": 38,
    "Quantum Algorithms - Error Mitigation and Noise Robustness": 39,
    "Quantum Algorithms - Ground States and Eigenvalue Estimation": 40,
    "Quantum Algorithms - Hamiltonian Simulation and Time Evolution": 41,
    "Quantum Algorithms - Linear Systems and Matrix Inversion": 42,
    "Quantum Algorithms - Quantum Walks": 43,
    "Quantum Algorithms - State Preparation and Field Digitization": 44,
    "Computing Paradigms - Quantum Annealing": 45,
    "Computing Paradigms - Continuous Variable and Photonic Quantum Computing": 46,
    "Computing Paradigms - Analog Quantum Simulators": 47,
    "Computing Paradigms - Tensor Network Methods": 48,
    "Quantum Machine Learning - Supervised Methods": 49,
    "Quantum Machine Learning - Unsupervised and Generative Methods": 50,
    "Quantum Machine Learning - Variational Quantum Algorithms": 51,
    "Quantum Machine Learning - Reinforcement Learning": 52,
    "Quantum Information - Entanglement and Bell Nonlocality": 53,
    "Quantum Information - Entanglement Entropy and Complexity": 54,
    "Quantum Information - Magic and Nonstabilizerness": 55,
    "Quantum Information - Open Quantum Systems and Decoherence": 56,
    "Quantum Information - State Tomography and Characterization": 57,
    "Quantum Sensors - Atomic, Molecular, and Nuclear Platforms": 58,
    "Quantum Sensors - Optical and Photonic Platforms": 59,
    "Quantum Sensors - Optomechanical and Levitated Platforms": 60,
    "Quantum Sensors - Resonant Cavities and Circuits": 61,
    "Quantum Sensors - Superconducting and Solid-State Platforms": 62,
    "Quantum Metrology - Entanglement-Enhanced Sensing": 63,
}
categories = proposal["categories"]
groups = {k[0]: name.split(" - ")[0] for k, name in categories.items()}
subs = {k: name.split(" - ")[-1] for k, name in categories.items()}
codes = {**baseline, **{name: k for k, name in categories.items()}}
refs = {i: (r["title"], r["arxiv"], r["doi"]) for i, r in papers.items()}
why = {i: r["reason"] for i, r in papers.items()}
before = {i: [baseline[name] for name in r["before"]] for i, r in papers.items()}
proposed = {i: [codes[name] for name in r["proposed"]] for i, r in papers.items()}
focus = set(papers)
added = {i for i, r in papers.items() if r["entry"] == "additional placement"}
screened = {i for i, r in papers.items() if r["entry"] == "boundary check"}
original = {i: before[i] for i in focus - added - screened}
provisional = {i for i, r in papers.items() if r["provisional"]}
method_counts = Counter(t for r in papers.values() for t in r["methods"])
tagged = sum(bool(r["methods"]) for r in papers.values())
# Keep the attachment and the catalogue in sync when rebuilding this proposal.
catalogue = yaml.safe_load((src.parent / "NUPAQIS.yaml").read_text(encoding="utf-8"))
records = {row["ID"]: row for row in catalogue}
for paper_id, decision in papers.items():
    row = records[paper_id]
    if row["QIS_Categories"] != "; ".join(decision["proposed"]) or row.get("QIS_Methods", "") != "; ".join(
        decision["methods"]
    ):
        raise ValueError(f"Check the categories and methods for INSPIRE {paper_id} before rebuilding")
assert set(method_counts) == set(notes)
assert all(len(r["methods"]) == len(set(r["methods"])) for r in papers.values())
assert all(not r.get("QIS_Methods") for i, r in records.items() if i not in focus)
assert (len(original), len(added), len(screened), len(provisional)) == (409, 4, 4, 2)
assert Counter(papers[i]["change"] for i in focus - screened) == {
    "primary label": 404,
    "cross-list only": 8,
    "unchanged": 1,
}

for folder, regular, bold in [
    ("/System/Library/Fonts/Supplemental", "Arial", "Arial Bold"),
    ("/usr/share/fonts/truetype/liberation2", "LiberationSans-Regular", "LiberationSans-Bold"),
    ("/usr/share/fonts/truetype/liberation", "LiberationSans-Regular", "LiberationSans-Bold"),
    ("C:/Windows/Fonts", "arial", "arialbd"),
]:
    if (Path(folder) / (regular + ".ttf")).is_file():
        for fn, font in [("A", regular), ("B", bold)]:
            metrics.registerFont(TTFont(fn, str(Path(folder) / (font + ".ttf"))))
        break
else:
    raise RuntimeError("Install Arial or Liberation Sans to typeset the comparison tables.")
W, Y = A4
L = 45
R = W - L
w = R - L
ink = "#152C43"
gray = "#445E74"
teal = "#006B72"
blue = "#22587F"
mist = "#EBF4F5"
rule = "#C6D7DF"
white = "#FFFFFF"
buf = io.BytesIO()
c = Canvas(buf, pagesize=A4, pageCompression=1)
c.setTitle("NuPaQIS | Classify by the goal of the calculation")
c.setSubject("A purpose-based index of quantum computing in nuclear and particle physics")
c.setAuthor("NuPaQIS classification review")


def txt(x, y, t, size=10, f="A", col=ink, align="l"):
    t = str(t)
    length = metrics.stringWidth(t, f, size)
    x = x - (length if align == "r" else length / 2 if align == "c" else 0)
    assert x >= L - 1 and x + length <= R + 1, (x, t, x + length)
    c.setFont(f, size)
    c.setFillColor(H(col))
    c.drawString(x, Y - y, t)
    return x + length


def para(y, t, size=10.5, lead=14, x=L, width=w, f="A", col=ink, dry=False):
    for line in simpleSplit(t, f, size, width):
        if not dry:
            txt(x, y, line, size, f, col)
        y += lead
    return y


def rect(x, y, b, h, col):
    c.setFillColor(H(col))
    c.rect(x, Y - y - h, b, h, fill=1, stroke=0)


def line(y, x=L, b=w):
    rect(x, y, b, 0.55, rule)


def head(title, topic, tag, sec):
    global pg
    pg = c.getPageNumber()
    c.bookmarkPage(str(pg))
    c.addOutlineEntry(title, str(pg))
    txt(L, 33, "NuPaQIS   /   LIVING REVIEW", 8.6, "B", teal)
    txt(R, 33, sec.upper(), 8.6, "B", gray, "r")
    line(43)
    txt(L, 76, title, 22, "B")
    txt(L, 96, topic, 10.1, "A", gray)
    if tag:
        txt(R, 96, tag, 9.3, "B", teal, "r")
    line(798)
    txt(
        L,
        815,
        "NuPaQIS classification proposal   /   "
        + date.fromisoformat(proposal["date"]).strftime("%d %B %Y"),
        8.6,
        "A",
        gray,
    )
    if pg > 2:
        txt(R - 110, 815, "Category codes", 8.6, "B", teal, "r")
        c.linkRect("", "2", (R - 181, Y - 819, R - 108, Y - 804), relative=0, thickness=0)
    if pg > 1:
        txt(R - 53, 815, "Contents", 8.6, "B", teal, "r")
        c.linkRect("", "1", (R - 104, Y - 819, R - 50, Y - 804), relative=0, thickness=0)
    txt(R, 815, f"{pg:02}  /  {pages:02}", 8.6, "B", ink, "r")


def end(y):
    assert y < 792, (pg, y)
    c.showPage()


def sub(y, t):
    txt(L, y, t, 13, "B", teal)
    return y + 19


def table(y, rows, pos, hh=22, fs=10):
    for ix, row in enumerate(rows):
        if not ix or ix % 2:
            rect(L, y, w, hh, ink if not ix else mist)
        for j, v in enumerate(row):
            offset, align = pos[j]
            txt(
                L + offset,
                y + hh / 2 + fs * 0.35,
                v,
                fs,
                "B" if not ix or j == 0 or row[0] == "Total" else "A",
                ink if ix else white,
                align,
            )
        y += hh
    line(y)
    return y


def call(y, t, d):
    y1 = para(y + 37, d, 10.4, 14, L + 13, w - 26, dry=True)
    rect(L, y, w, y1 - y + 3, mist)
    rect(L, y, 3, y1 - y + 3, teal)
    txt(L + 13, y + 17, t, 11, "B", teal)
    para(y + 37, d, 10.4, 14, L + 13, w - 26)
    return y1 + 3


def toc(y, pgno, t, r):
    txt(L, y, t, 10.2, "B", blue)
    txt(R, y, r, 10, "B", blue, "r")
    c.linkRect("", str(pgno), (L, Y - y - 5, R, Y - y + 12), relative=0, thickness=0)
    line(y + 7)
    return y + 23


def pretty(t):
    for a, b in [
        ("$", ""),
        ("\\mathbb{Z}_2", "Z2"),
        ("Z_2", "Z2"),
        ("\\mathbb{D}_8", "D8"),
        ("^6Li", "lithium-6"),
        ("\\beta", "β"),
        ("–", "-"),
        ("—", "-"),
        ("‑", "-"),
    ]:
        t = t.replace(a, b)
    for a, b in [
        (r"\theta", "θ"),
        (r"{\tt Advantage}", "Advantage"),
        (r"\mathbb Z2", "Z2"),
        (r"\mathcal{N}", "N"),
        (r"\hat{q}", "q-hat"),
        ("N_c", "Nc"),
        ("_2", "2"),
    ]:
        t = t.replace(a, b)
    assert "\\" not in t, t
    assert all(ord(ch) in metrics.getFont("A").face.charWidths for ch in t), t
    return t


def link(x, y, display, url):
    x2 = txt(x, y, display, 9, "A", teal)
    c.linkURL(url, (x, Y - y - 2, x2, Y - y + 9), relative=0, thickness=0)
    return x2


def external(i, x, y):
    _, a, d = refs[i]
    if a:
        x = link(x, y, "arXiv " + a, "https://arxiv.org/abs/" + a)
    elif d:
        x = link(x, y, "DOI", "https://doi.org/" + d)
    if a or d:
        txt(x + 6, y, "|", 9, "A", gray)
        x += 16
    link(x, y, "INSPIRE " + str(i), "https://inspirehep.net/literature/" + str(i))


short = {
    38: "Amplitude methods",
    39: "Error mitigation",
    40: "Eigenvalues",
    41: "Time evolution",
    42: "Linear systems",
    43: "Quantum walks",
    44: "State preparation / digitization",
    45: "Annealing",
    46: "Photonic / continuous variables",
    47: "Analog simulators",
    48: "Tensor networks",
    49: "Supervised methods",
    50: "Unsupervised / generative",
    51: "Variational algorithms",
    52: "Reinforcement learning",
    53: "Entanglement",
    54: "Entropy and complexity",
    55: "Magic",
    56: "Open quantum systems",
    57: "State tomography",
    58: "Atomic sensors",
    59: "Optical sensors",
    60: "Optomechanics",
    61: "Cavities and circuits",
    62: "Solid-state sensors",
    63: "Entanglement-enhanced sensing",
}


def label(k):
    return k if k in subs else short[int(k)]


def dest(i):
    return " + ".join(label(k) for k in proposed[i])


def linked(i, y, heading, note):
    x = txt(L, y, heading, 10.6, "B")
    assert x < L + 303
    external(i, L + 311, y)
    y = para(y + 17, note, 10.4, 13.8)
    line(y - 2)
    return y + 15


def route(i):
    previous = before[i]
    old = short[previous[0]]
    if previous[0] >= 53 or len(previous) > 1:
        old = " + ".join(short[j] for j in previous)
        if metrics.stringWidth(old, "B", 9) > 197:
            old = short[previous[0]] + " + " + str(len(previous) - 1) + " more"
    answer = dest(i)
    if i in screened:
        return "Unchanged    /    " + short[previous[0]]
    if metrics.stringWidth(old + "  →  " + answer, "B", 8.5) > 302:
        old = short[previous[0]] + (" + others" if len(previous) > 1 else "")
    return old + "  →  " + answer


def entry(i, y, dry=False):
    y = para(y, pretty(refs[i][0]), 10.15, 12.5, L, w, "B", dry=dry)
    if not dry:
        t = route(i)
        fs = min(9.25, 301 / metrics.stringWidth(t, "B", 1))
        if fs < 8.1:
            t = short[before[i][0]] + "  →  " + label(proposed[i][0]) + "  (primary)"
            fs = 9
        txt(L, y + 1, t, fs, "B", blue)
        external(i, L + 311, y + 1)
    y = para(y + 14, why[i], 9.7, 12.1, L, w, "A", gray, dry=dry)
    if not dry:
        line(y - 3)
    return y


def allocate(rr):
    """Minimize pages first, then balance whitespace without splitting an entry."""
    best = [(0, 0, [])]
    for j in range(1, len(rr) + 1):
        opts = []
        for a in range(j - 1, -1, -1):
            chunk = rr[a:j]
            size = sum(heights[i] + 12 for i in chunk)
            if size > 670:
                break
            n, cost, acc = best[a]
            opts.append((n + 1, cost + (670 - size) ** 2, acc + [chunk]))
        best.append(min(opts))
    return best[-1][-1]


def span(a, b):
    return str(a) if a == b else str(a) + " – " + str(b)


def family(i):
    return proposed[i][0][0] if proposed[i][0] in subs else "B"


family_labels = {
    "S": "Simulation of quantum systems",
    "L": "Quantum machine learning",
    "O": "Search, optimization and estimation",
    "M": "Quantum computing methods",
    "X": "Cross-topic overviews",
    "B": "Information and sensing",
}
first = {}
sections = {}
ranges = {}
sets = {}
pages = 7
for g in family_labels:
    rr = sorted(
        [i for i in focus if family(i) == g],
        key=lambda i: (int(i in screened), proposed[i][0], before[i][0], i),
    )
    sets[g] = rr
    heights = {i: entry(i, 0, True) for i in rr}
    sections[g] = allocate(rr)
    begin = pages + 1
    for chunk in sections[g]:
        pages += 1
        for i in chunk:
            first.setdefault(proposed[i][0], pages)
    ranges[g] = (begin, pages)
assert sum(map(len, sets.values())) == 417
countsP = Counter(z[0] for z in proposed.values())
countsA = Counter(k for z in proposed.values() for k in z)
print("layout", pages, ranges)
head(
    "Classify by the goal of the calculation",
    "A proposal for the quantum information science (QIS) index of the NuPaQIS Living Review",
    "",
    "01   /   Principle",
)
y = call(
    116,
    "Why separate the research goal from the technique?",
    "We propose choosing the primary QIS category of each computing paper by its research goal. Studies of energy spectra now appear under eigenvalues, variational algorithms or tensor networks. We would group them together and add QIS Methods so readers can also search by technique.",
)
y = sub(y + 27, "What would change in the index?")
rect(L, y, w, 23, ink)
for dx, title in [(9, "Index entry"), (143, "Question it answers"), (380, "Proposed change")]:
    txt(L + dx, y + 15, title, 10.2, "B", white)
y += 23
for j, (name, key, question, action) in enumerate(
    [
        (
            "NuPa Categories",
            "NUPA_Categories",
            "What nuclear or particle physics topic is studied?",
            "Keep all assignments",
        ),
        ("QIS Categories", "QIS_Categories", "What is the main goal of the study?", "Regroup by goal"),
        ("QIS Methods", "QIS_Methods", "How does the study tackle the problem?", "Add a new field"),
    ]
):
    if j != 1:
        rect(L, y, w, 36, mist)
    accent = teal if j == 2 else ink
    txt(L + 9, y + 15, name, 10.5, "B", accent)
    txt(L + 9, y + 28, key, 9.2, "A", gray)
    right_edge = txt(L + 143, y + 22, question, 10.1)
    assert right_edge < L + 373
    txt(L + 380, y + 22, action, 10.1, "B" if j == 2 else "A", accent)
    y += 36
line(y)
y = para(
    y + 20,
    f"The optional QIS_Methods field makes {tagged} papers searchable by method. A paper may have several tags. Only primary categories count in the heatmap.",
    10.4,
    14,
)
y = sub(y + 16, "When is the method itself the research goal?")
y = para(
    y,
    "Quantum Computing Methods is a QIS category for papers that design or evaluate a component or compare methods. An algorithm that solves a problem from input to final output belongs with that problem, even if the paper also analyzes its cost.",
    10.4,
    14,
)
y = para(
    y + 5,
    "Consider two studies on page 3. Calculating the deuteron binding energy falls under Simulation of Quantum Systems. Comparing the resource requirements of two eigensolvers falls under Quantum Computing Methods. Both papers carry the Variational Quantum Algorithms tag.",
    10.4,
    14,
)
y = sub(y + 16, "Contents")
for a, b, lab in [
    (2, 2, "Category definitions and counts"),
    (3, 4, "Examples     /     Variational algorithms, track reconstruction and scattering"),
    (5, 7, "Changes to the index     /     Destinations, scope and QIS Methods"),
]:
    y = toc(y, a, lab, span(a, b))
for g, title in family_labels.items():
    a, b = ranges[g]
    y = toc(y, a, "Paper decisions     /     " + title + "  (" + str(len(sets[g])) + ")", span(a, b))
end(y)

# Define the local codes before any worked examples.
head(
    "Category definitions and counts",
    "Codes are local to this proposal. Select a row to open the corresponding paper list.",
    "",
    "02   /   Reference",
)
goals = {
    "S": "Calculate properties, dynamics or samples on a quantum device or with tools such as tensor networks.",
    "L": "Learn a predictor, a representation, a distribution or a policy from data or feedback.",
    "O": "Find a match or assignment, evaluate an integral or infer a quantity for the problem at hand.",
    "M": "Design a component or system, control errors, compare methods or establish resource limits.",
    "X": "Use only for reviews and white papers spanning several QIS areas without a dominant question.",
}
y = 115
for g, group_name in groups.items():
    keys = [k for k in subs if k[0] == g]
    rect(L, y, w, 22, ink)
    txt(L + 8, y + 15, g, 10.2, "B", white)
    txt(
        L + 40,
        y + 15,
        group_name if g != "X" else "Reviews and white papers across research areas",
        10.2,
        "B",
        white,
    )
    for b, lab in [(365, "Primary"), (437, "Secondary"), (w - 9, "Page")]:
        txt(L + b, y + 15, lab, 9.3, "B", white, "r")
    y += 22
    right_edge = txt(L + 8, y + 12, goals[g], 9.6, "A", gray)
    assert right_edge < R - 5
    y += 17
    for j, k in enumerate(keys):
        if j % 2 == 0:
            rect(L, y, w, 19, mist)
        txt(L + 8, y + 14, k, 10, "B", teal)
        txt(L + 40, y + 14, subs[k], 10.1)
        for b, qty in [(365, countsP[k]), (437, countsA[k] - countsP[k]), (w - 9, first[k])]:
            txt(L + b, y + 14, qty, 10, "B" if b != 437 else "A", teal if b > 437 else ink, "r")
        c.linkRect("", str(first[k]), (L, Y - y - 19, R, Y - y), relative=0, thickness=0)
        y += 19
    line(y)
    y += 6
primary = sum(countsP[k] for k in categories)
secondary = sum(countsA[k] - countsP[k] for k in categories)
assert primary == 404 and sum(any(k in categories for k in row) for row in proposed.values()) == 406
y = sub(y + 14, "How to read the counts")
y = para(
    y,
    f"Choose one primary entry. A secondary entry requires a separate result. File a focused review with its main topic. The first four groups have {primary - countsP['X1']} primary entries. Including the {countsP['X1']} overviews gives {primary}. The {secondary} secondary entries count links to topics, so one paper can contribute several links.",
    10.35,
    14,
)
y = para(
    y + 6,
    "The paper lists also use short names for existing quantum information and sensing categories. Each arrow leads from the current entry to the proposal. A plus sign separates topics, with the primary topic first. The attached comparison gives every category in full.",
    10.35,
    14,
)
end(y)
head(
    "One technique, four research goals",
    "A variational quantum algorithm (VQA) adjusts the parameters of a circuit to optimize an objective.",
    "",
    "03   /   Examples",
)
former_vqa = [i for i in original if before[i][0] == 51]
to_group = Counter(family(i) for i in former_vqa)
assert len(former_vqa) == 64 and set(to_group) == set("SLOM")
y = call(
    116,
    "Where would the 64 papers now indexed primarily under VQA go?",
    f"Of these 64 papers, {to_group['S']} go to simulation, {to_group['L']} to machine learning, {to_group['O']} to search and optimization and {to_group['M']} to methods.",
)
y = sub(y + 28, "What does the variational circuit do?")
for i, h, note in [
    (
        1647601,
        "S1   /   Compute a binding energy",
        "A variational quantum eigensolver (VQE) estimates the deuteron binding energy. Readers looking for nuclear spectra can find the result alongside calculations with other solvers.",
    ),
    (
        1822903,
        "L1   /   Learn an event classifier",
        "Training adjusts circuit parameters to discriminate events. The test is whether the classifier predicts labels for new examples.",
    ),
    (
        2032051,
        "O1   /   Select tracks in one event",
        "The LUXE study uses VQE to minimize a binary cost for the observed hits. The solution assigns hits to tracks.",
    ),
    (
        2950739,
        "M6   /   Compare eigensolvers",
        "The authors use light nuclei as test cases to compare two solvers and establish how their relative resource requirements vary across a nuclear shell.",
    ),
]:
    y = linked(i, y + 2, h, note)
y = sub(y + 9, "What should the algorithm return?")
y = para(
    y,
    "Search and combinatorial optimization both return a discrete solution for a given input. In tracking, a solution can be a template that matches the observed hits or a set of tracks that minimizes an assignment cost. A model trained to predict compatible hits across events belongs under L1.",
    10.3,
    13.7,
    col=gray,
)
for i, h, note in [
    (
        2717866,
        "O1   /   Match a hit pattern",
        "The authors search for a trajectory template compatible with an incomplete set of detector hits.",
    ),
    (
        2684188,
        "O1   /   Select compatible tracks",
        "A linear solver minimizes a track assignment cost. Like VQE in the LUXE study, it selects tracks for one event.",
    ),
    (
        2066509,
        "O1   /   Partition an event",
        "The clustering algorithms assign particles in a given event to jets.",
    ),
    (
        2744332,
        "O2   /   Estimate a loop integral",
        "Amplitude estimation yields a numerical integral. A search for allowed configurations of a loop diagram belongs under O1 because it returns discrete candidates.",
    ),
]:
    y = linked(i, y + 4, h, note)
end(y)
head(
    "What does a simulation return?",
    "The physical process belongs in the NuPa index. The QIS entry follows the question being answered.",
    "",
    "04   /   Examples",
)
y = sub(132, "A collision can lead to several computational tasks")
for i, h, note in [
    (
        2925564,
        "S2   /   Follow a collision in time",
        "The calculation follows two hadrons through a collision and resolves subsequent particle production.",
    ),
    (
        1845763,
        "S3   /   Evaluate a matrix element",
        "The authors choose initial and final states and evaluate a time-ordered product of Wilson lines. Time evolution is a step in obtaining the matrix element.",
    ),
    (
        945972,
        "S4   /   Draw an outcome",
        "The algorithm of Jordan, Lee and Preskill returns a possible set of outgoing momenta. Its complexity analysis establishes the cost of drawing that sample.",
    ),
    (
        1944902,
        "L3   /   Learn a distribution",
        "A generative adversarial network learns from examples of Monte Carlo events. Here the distribution itself must be learned from data.",
    ),
]:
    y = linked(i, y + 2, h, note)
y = sub(y + 9, "What if the paper develops a component?")
for i, h, note in [
    (
        2753868,
        "M2   /   Prepare an incoming state",
        "The authors design a protocol for creating an interacting hadron wave packet. They test how faithfully the device prepares that input.",
    ),
    (
        2640041,
        "M3   /   Construct an interaction gate",
        "The authors design gates for the color structure of quark and gluon interactions. They use diagram color factors to test the gates.",
    ),
    (
        2944584,
        "S3   /   Calculate interference",
        "Here a coherent sum over diagrams gives interference terms in a scattering probability. The interaction gates serve that calculation.",
    ),
]:
    y = linked(i, y + 2, h, note)
y = call(
    y + 3,
    "When are two entries warranted?",
    "One paper develops separate algorithms for shower histories and helicity amplitudes. It receives S4 and S3. Measuring a circuit repeatedly to estimate an amplitude does not by itself justify a sampling entry.",
)
external(1820606, L, y + 17)
y = sub(y + 41, "Does the hardware determine the topic?")
y = linked(
    1748650,
    y + 1,
    "M4   /   Design an ion simulator",
    "The authors engineer ion interactions to realize a gauge Hamiltonian. Measuring string breaking on an analog device belongs under S2.",
)
end(y)

head(
    "Where would the papers go?",
    "Each paper appears once, under its current primary topic and its proposed primary research area.",
    "",
    "05   /   Changes",
)
y = para(
    128,
    "Of the 1,018 papers in the review, 396 have a primary computing entry and 13 have only a secondary computing entry. We also identify four papers elsewhere in the review whose main goal is computational. The table tracks these 413 papers, including those that keep their primary topic.",
)
y = sub(y + 17, "From current primary topics to proposed research areas")


def flow(name, ids):
    cnt = Counter(family(i) for i in ids)
    return [name] + [str(cnt[g]) if cnt[g] else "–" for g in family_labels] + [len(ids)]


rows = [["Current primary topic", "S", "L", "O", "M", "X", "Other", "Total"]]
names = [
    "Amplitude amplification and estimation",
    "Error mitigation and noise robustness",
    "Ground states and eigenvalues",
    "Hamiltonian simulation and time evolution",
    "Linear systems and matrix inversion",
    "Quantum walks",
    "State preparation and field digitization",
    "Quantum annealing",
    "Continuous variables and photonics",
    "Analog quantum simulators",
    "Tensor network methods",
    "Supervised methods",
    "Unsupervised and generative methods",
    "Variational quantum algorithms",
    "Reinforcement learning",
]
for j, t in enumerate(names, 38):
    rows.append(flow(t, [i for i in original if original[i][0] == j]))
rows += [
    flow("Computing as a secondary entry only", [i for i in original if original[i][0] > 52]),
    flow("Four additional papers", added),
    flow("Total", focus - screened),
]
y = table(y, rows, [(8, "l")] + [(b, "r") for b in [249, 284, 319, 354, 389, 445, 496]], 19, 9.6)
y = para(
    y + 17,
    "The codes refer to page 2. Other covers nine papers in quantum information or sensing.",
    9.7,
    12.8,
    col=gray,
)
y = sub(y + 15, "What changes for individual papers?")
y = para(
    y,
    "Of the 413 papers, 404 change primary labels, eight change secondary entries only and one keeps its entries and gains a method tag. Both papers on reinforcement learning keep their primary topic. For one of them, quantum annealing moves from a secondary entry to a method tag.",
    10.25,
    13.5,
)
y = para(
    y + 6,
    "The proposal would bring the number of papers with a computing or overview entry from 409 to 406. Seven leave this set and four enter it. Of those 406, two have a computing entry only as a secondary topic.",
    10.25,
    13.5,
)
old_overlap = sum(
    len({papers[i]["before"][n].split(" - ")[0] for n, k in enumerate(before[i]) if k <= 52}) > 1
    for i in original
)
new_overlap = sum(len({k[0] for k in proposed[i] if k in subs}) > 1 for i in original)
y = para(
    y + 7,
    f"Of the original 409 papers, {old_overlap} appear in multiple computing groups today and {new_overlap} would do so under this proposal. This comparison counts distinct groups per paper. A technique recorded in QIS Methods does not count as a second group.",
    10.25,
    13.5,
)
end(y)
head(
    "Which papers cross the boundary?",
    "The proposed changes preserve the full paper list and every NuPa assignment.",
    "",
    "06   /   Evidence",
)
y = sub(128, "Four additional papers with a computational goal")
for i, t, d in [
    (
        2668892,
        "S1   /   Nuclear ground energies",
        "Classical shadows supply the basis for an eigensolver. The output is a ground energy. The study currently appears under State Tomography and Characterization.",
    ),
    (
        2756990,
        "S2   /   String dynamics in a medium",
        "The calculation follows a string in the Schwinger model through time. Constructing a steady state is a second result under Open Quantum Systems and Decoherence.",
    ),
    (
        3085232,
        "S2   /   Collective neutrino evolution",
        "The calculation compares flavor equilibration with different initial conditions. Entanglement growth remains a distinct secondary result.",
    ),
    (
        2069448,
        "M4   /   Computing hardware",
        "The study assesses hardware for particle physics algorithms. Its separate discussion of microwave cavities as sensors remains accessible through the sensing index.",
    ),
]:
    y = linked(i, y + 1, t, d) - 8
y = sub(y + 7, "When the primary question belongs elsewhere")
for i, t, d in [
    (
        3157169,
        "Sensing   /   Sensitivity to axions",
        "Error correction protects a spin qubit sensor against dephasing. The sensitivity of the detector is the result, and error correction is recorded as a method.",
    ),
    (
        3103920,
        "Information   /   Complexity of string breaking",
        "The authors use a simulated state to quantify complexity. The time evolution provides the state for that measurement. A tensor network tag preserves the implementation detail.",
    ),
]:
    y = linked(i, y + 1, t, d) - 8
y = sub(y + 7, "When a formulation leads to an evolution algorithm")
y = linked(
    2850186,
    y + 2,
    "M1 + S2   /   A common representation for gauge theories",
    "The orbifold lattice formulation gives a common representation for SU(N) Yang-Mills theories. Section 7 treats time evolution as an application. The explicit evolution circuits justify a secondary entry.",
)
y = call(
    y + 4,
    "Evidence and open questions",
    "We reviewed the original 409 papers and screened the remaining 609 titles. Four papers enter the computing index and four boundary cases keep their entries. We used 415 available abstracts and checked selected full texts. The following two placements rely on titles alone and remain provisional.",
)
for i in sorted(provisional):
    y += 14
    txt(L, y, "S2", 9.5, "B", teal)
    y = para(y, refs[i][0], 9.65, 12, L + 23, w - 127, "B")
    external(i, R - 88, y - 12)
y = para(
    y + 7,
    "The attached qis_category_proposal.json gives all 417 decisions, with full category names, sources, reasons and method tags.",
    10.15,
    13.25,
    col=gray,
)
end(y)
head(
    "Finding papers by method",
    "Readers can follow the same method across research topics.",
    "",
    "07   /   QIS Methods",
)
y = call(
    116,
    "When does a paper receive a tag?",
    "We tag a method when a study uses, develops or evaluates it as part of its main contribution. A paper can carry several tags or none.",
)
rows = [["QIS method", "Papers"]] + [[name, method_counts[name]] for name in sorted(notes)]
y = table(y + 18, rows, [(9, "l"), (w - 10, "r")], 23, 10.2)
y = sub(y + 29, "One calculation, two methods")
y = linked(
    2892342,
    y,
    "O2   /   Estimate photon interaction cross sections",
    "The authors combine a quantum walk with amplitude estimation to calculate cross sections. Readers can find this study through either method or under Numerical Integration and Statistical Inference.",
)
y = sub(y + 6, "Where would the existing introductions go?")
y = para(
    y,
    "S2 retains the Hamiltonian evolution text. L1 covers supervised learning, L2 autoencoders and clustering, and L3 generative models. L1 keeps the shared introduction, omitting the sentence that places VQA under machine learning.",
    10.25,
    13.5,
)
y = para(
    y + 4,
    "The notes on quantum walks, annealing, continuous variables and photonics, and VQA move to QIS Methods. The seven introductions retain all 14 references.",
    10.25,
    13.5,
)
y = sub(y + 9, "Questions for discussion")
y = para(
    y,
    "Which results merit a secondary entry? Which methods would you search for across topics?",
    10.3,
    13.5,
)
end(y)
for g, name in family_labels.items():
    sec = sections[g]
    for ix, chunk in enumerate(sec):
        desc = "Current topic  →  proposed entries, primary first. See page 2 for the key."
        head(
            name,
            desc,
            f"{len(sets[g])} papers    /    {ix + 1} of {len(sec)}",
            "Paper decisions   /   " + ("Other topics" if g == "B" else g),
        )
        y = 126
        gap = min(24, (659 - sum(entry(i, 0, True) for i in chunk)) / max(1, len(chunk) - 1))
        for j, i in enumerate(chunk):
            if j:
                y += gap
            y = entry(i, y)
        end(y)
assert pg == pages
c.save()
buf.seek(0)
writer = PdfWriter(clone_from=PdfReader(buf))
writer.add_attachment("qis_category_proposal.json", jdata)
output = src / "pdf" / "qis_category_reorganization_summary.pdf"
output.parent.mkdir(exist_ok=True)
writer.write(output)
