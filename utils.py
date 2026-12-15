import sys
import re
import os
import html
import hashlib
import time
import functools
import textwrap
import unicodedata
import warnings
import xml.etree.ElementTree as ET
import pandas as pd
from datetime import date
import urllib3
import json
import yaml
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as colors
import seaborn as sns

# ---------------------------------------------------------------------------
# LaTeX sanitization - Claude 
# ---------------------------------------------------------------------------

# TeX specials that must be escaped in text mode.
_LATEX_SPECIALS = {
    '\\': r'\textbackslash{}',
    '&': r'\&',
    '%': r'\%',
    '$': r'\$',
    '#': r'\#',
    '_': r'\_',
    '{': r'\{',
    '}': r'\}',
    '~': r'\textasciitilde{}',
    '^': r'\textasciicircum{}',
}

# Unicode with no Latin Modern glyph, or that renders better as a TeX command.
_UNICODE_MAP = {
    '\u00a0': '~',        # no-break space
    '\u2002': r'\,', '\u2003': r'\ ', '\u2005': r'\,',
    '\u2008': r'\,', '\u2009': r'\,', '\u200a': r'\,',  # thin/hair spaces
    '\u200b': '', '\ufeff': '',                          # zero-width
    '\u2010': '-', '\u2011': '-', '\u2012': '--',
    '\u2013': '--', '\u2014': '---',
    '\u2018': '`', '\u2019': "'", '\u201c': '``', '\u201d': "''",
    '\u2026': r'\ldots{}',
    '\u2212': r'$-$', '\u00b1': r'$\pm$', '\u00d7': r'$\times$',
    '\u00b7': r'$\cdot$', '\u2248': r'$\approx$', '\u2260': r'$\neq$',
    '\u2264': r'$\leq$', '\u2265': r'$\geq$', '\u221e': r'$\infty$',
    '\u2192': r'$\to$', '\u2032': r"$'$", '\u00b0': r'$^\circ$',
    '\u00ae': r'\textregistered{}', '\u00a9': r'\copyright{}',
    '\u2020': '', '\u2021': '',   # dagger / double dagger (affiliation markers)
}

# Greek -> math mode. Latin Modern's roman faces have no Greek at all.
_GREEK = {
    'α': 'alpha', 'β': 'beta', 'γ': 'gamma', 'δ': 'delta', 'ε': 'epsilon',
    'ζ': 'zeta', 'η': 'eta', 'θ': 'theta', 'ι': 'iota', 'κ': 'kappa',
    'λ': 'lambda', 'μ': 'mu', 'ν': 'nu', 'ξ': 'xi', 'π': 'pi', 'ρ': 'rho',
    'σ': 'sigma', 'τ': 'tau', 'υ': 'upsilon', 'φ': 'phi', 'χ': 'chi',
    'ψ': 'psi', 'ω': 'omega',
    'Γ': 'Gamma', 'Δ': 'Delta', 'Θ': 'Theta', 'Λ': 'Lambda', 'Ξ': 'Xi',
    'Π': 'Pi', 'Σ': 'Sigma', 'Υ': 'Upsilon', 'Φ': 'Phi', 'Ψ': 'Psi',
    'Ω': 'Omega',
}
_UNICODE_MAP.update({k: r'$\%s$' % v for k, v in _GREEK.items()})

# Combining accents -> TeX accent commands, for the accents='tex' mode.
_COMBINING = {
    '\u0300': '`', '\u0301': "'", '\u0302': '^', '\u0303': '~',
    '\u0304': '=', '\u0306': 'u', '\u0307': '.', '\u0308': '"',
    '\u030a': 'r', '\u030b': 'H', '\u030c': 'v', '\u0327': 'c',
    '\u0328': 'k', '\u0331': 'b',
}
_STANDALONE = {
    'ł': r'\l{}', 'Ł': r'\L{}', 'ø': r'\o{}', 'Ø': r'\O{}',
    'æ': r'\ae{}', 'Æ': r'\AE{}', 'œ': r'\oe{}', 'Œ': r'\OE{}',
    'å': r'\aa{}', 'Å': r'\AA{}', 'ß': r'\ss{}', 'ı': r'\i{}',
    'đ': r'\dj{}', 'Đ': r'\DJ{}', 'ð': r'\dh{}', 'þ': r'\th{}',
}

# Codepoints Latin Modern covers, so they can be passed through to LuaLaTeX.
_SAFE_RANGES = ((0x00a1, 0x00ff), (0x0100, 0x017f), (0x0180, 0x024f))

# East Asian scripts: Latin Modern has no glyphs, and the romanized name is
# already present, so drop these from the LaTeX output.
_CJK_RANGES = ((0x2E80, 0x9FFF), (0xAC00, 0xD7AF), (0xF900, 0xFAFF), (0xFF00, 0xFFEF))

def _is_cjk(ch):
    return any(lo <= ord(ch) <= hi for lo, hi in _CJK_RANGES)

# Greek inside a MathML fragment is already in math mode, so it needs the bare
# command without dollars. Without this, a raw beta reaches cmmi10 and vanishes.
_GREEK_MATH = {k: '\\%s ' % v for k, v in _GREEK.items()}
def _unwrap_math(value):
    """Strip the delimiters from a '$...$' replacement, for math-mode use."""
    if len(value) > 2 and value.startswith('$') and value.endswith('$'):
        return value[1:-1] + ' '
    return value


# Same substitutions as _UNICODE_MAP, but for text already inside math mode.
# Nesting '$' inside '$...$' is what produced the unbalanced-dollar bug.
_UNICODE_MATH_MAP = {k: _unwrap_math(v) for k, v in _UNICODE_MAP.items()}

# A '$...$' span in the source, ignoring escaped '\$'.
_TEX_MATH = r'(?<!\\)\$.*?(?<!\\)\$'

def _math_text(text):
    """Map non-ASCII inside a math fragment to math-mode commands."""
    return ''.join(_GREEK_MATH.get(c, c) for c in text)

def _sanitize_tex_math(fragment, context):
    """Pass through an existing '$...$' span, mapping Unicode to math commands.

    InspireHEP titles are LaTeX, so their math delimiters are real markup and
    must not be escaped. Only the non-ASCII characters inside need mapping.
    """
    out = []
    for ch in fragment:
        if ord(ch) < 128:
            out.append(ch)
        elif ch in _UNICODE_MATH_MAP:
            out.append(_UNICODE_MATH_MAP[ch])
        else:
            warnings.warn(
                'No math-mode LaTeX mapping for U+%04X (%s) in %r -- it may be '
                'dropped silently from the PDF.'
                % (ord(ch), unicodedata.name(ch, 'unnamed'), context[:60]))
            out.append(ch)
    # '$\Lambda $' -> '$\Lambda$'; the delimiter already ends the control word.
    return re.sub(r'\s+\$$', '$', ''.join(out))

def _mathml_node_to_tex(node):
    """Recursively convert one presentation-MathML node to a LaTeX fragment."""
    tag = node.tag.split('}')[-1]          # drop any XML namespace
    kids = [_mathml_node_to_tex(c) for c in node]
    text = _math_text((node.text or '').strip())

    if tag in ('math', 'mrow', 'mstyle', 'semantics'):
        return ''.join(kids) if kids else text
    if tag == 'mi':
        if node.get('mathvariant') == 'double-struck':
            return r'\mathbb{%s}' % text
        if text.startswith('\\'):
            return text            # already a math command, e.g. \beta
        return r'\mathrm{%s}' % text if len(text) > 1 else text
    if tag in ('mn', 'mo'):
        return {'=': '=', '+': '+', '-': '-'}.get(text, text)
    if tag == 'mtext':
        return r'\text{%s}' % text if text else r'\,'
    if tag == 'msub':
        return '%s_{%s}' % (kids[0], kids[1]) if len(kids) > 1 else ''.join(kids)
    if tag == 'msup':
        return '%s^{%s}' % (kids[0], kids[1]) if len(kids) > 1 else ''.join(kids)
    if tag == 'msubsup':
        return '%s_{%s}^{%s}' % tuple(kids[:3]) if len(kids) > 2 else ''.join(kids)
    if tag == 'msqrt':
        return r'\sqrt{%s}' % ''.join(kids)
    if tag == 'mfrac':
        return r'\frac{%s}{%s}' % (kids[0], kids[1]) if len(kids) > 1 else ''.join(kids)
    if tag == 'mfenced':
        return r'\left(%s\right)' % ''.join(kids)
    return ''.join(kids) if kids else text

def _convert_mathml(fragment):
    """Convert one <math>...</math> fragment to inline math, or strip it."""
    try:
        tex = _mathml_node_to_tex(ET.fromstring(fragment))
    except ET.ParseError:
        warnings.warn('Could not parse MathML, stripping tags: %s' % fragment[:60])
        return re.sub(r'<[^>]+>', '', fragment)
    tex = re.sub(r'\s+', ' ', tex).strip()
    return '$%s$' % tex if tex else ''

def _map_unicode(text, accents, context):
    out = []
    for ch in text:
        if ord(ch) < 128:
            out.append(ch)
        elif ch in _UNICODE_MAP:
            out.append(_UNICODE_MAP[ch])
        elif ch in _UNICODE_MAP:
            out.append(_UNICODE_MAP[ch])
        elif _is_cjk(ch):
            continue                              # drop; romanized name kept
        elif accents == 'tex':
            out.append(_to_tex_accent(ch, context))
        elif accents == 'tex':
            out.append(_to_tex_accent(ch, context))
        elif any(lo <= ord(ch) <= hi for lo, hi in _SAFE_RANGES):
            out.append(ch)                       # Latin Modern has this glyph
        else:
            warnings.warn(
                'No LaTeX mapping for U+%04X (%s) in %r -- it may be dropped '
                'silently from the PDF.'
                % (ord(ch), unicodedata.name(ch, 'unnamed'), context[:60]))
            out.append(ch)
    return ''.join(out)

def _to_tex_accent(ch, context):
    """Decompose an accented letter into a TeX accent command."""
    if ch in _STANDALONE:
        return _STANDALONE[ch]
    decomposed = unicodedata.normalize('NFD', ch)
    if len(decomposed) == 2 and decomposed[1] in _COMBINING:
        base, mark = decomposed
        if base in 'ij':
            base = r'\%s{}' % base           # dotless i/j under an accent
        return r'\%s{%s}' % (_COMBINING[mark], base)
    warnings.warn('No TeX accent for U+%04X (%s) in %r'
                  % (ord(ch), unicodedata.name(ch, 'unnamed'), context[:60]))
    return ch

def check_math_balanced(text, label):
    # Checks if 'text' has an odd number of unescaped '$'.
    if len(re.findall(r'(?<!\\)\$', text)) % 2:
        raise ValueError('Unbalanced $ in %s: %r' % (label, text))
    return text

@functools.lru_cache(maxsize=8192)
def sanitize_for_latex(text, accents='tex'):
    if text is None:
        return ''
    text = str(text)
    if text == 'nan':
        return text

    text = unicodedata.normalize('NFC', text)
    parts = re.split(r'(<math\b.*?</math\s*>|%s)' % _TEX_MATH, text,
                     flags=re.DOTALL | re.IGNORECASE)

    out = []
    for i, part in enumerate(parts):
        if i % 2:                                   # a math fragment
            if part.lstrip().lower().startswith('<math'):
                out.append(_convert_mathml(part))
            else:
                out.append(_sanitize_tex_math(part, text))
            continue
        part = re.sub(r'<[^>]+>', '', part)         # stray HTML tags
        part = html.unescape(part)                  # &amp; -> & before escaping
        part = ''.join(_LATEX_SPECIALS.get(c, c) for c in part)
        out.append(_map_unicode(part, accents, text))

    result = ''.join(out)
    # Merge adjacent math runs, but never consume a literal '\$'.
    result = re.sub(r'(?<!\\)\$\$', '', result)
    result = re.sub(r'(\\,){2,}', r'\\,', result)   # collapse repeated thin spaces
    result = re.sub(r'\s*[\(（]\s*[\)）]', '', result)   # "Name ()" -> "Name"
    return re.sub(r'[ \t]+', ' ', result).strip()


# ---------------------------------------------------------------------------
# Markdown sanitization - from Claude Opus 5 
# ---------------------------------------------------------------------------

_SUBSCRIPT = str.maketrans(
    '0123456789+-=()aehijklmnoprstuvx',
    '₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑₕᵢⱼₖₗₘₙₒₚᵣₛₜᵤᵥₓ')
_SUPERSCRIPT = str.maketrans(
    '0123456789+-=()in', '⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁱⁿ')
_DOUBLE_STRUCK = {
    'C': 'ℂ', 'H': 'ℍ', 'N': 'ℕ', 'P': 'ℙ',
    'Q': 'ℚ', 'R': 'ℝ', 'Z': 'ℤ',
}
# Markdown-active characters, as numeric entities so they survive inside HTML.
_MD_ACTIVE = {'_': '&#95;', '*': '&#42;', '`': '&#96;',
              '[': '&#91;', ']': '&#93;'}


def _mathml_node_to_unicode(node):
    """Recursively convert one presentation-MathML node to plain Unicode."""
    tag = node.tag.split('}')[-1]
    kids = [_mathml_node_to_unicode(c) for c in node]
    text = (node.text or '').strip()

    if tag in ('math', 'mrow', 'mstyle', 'semantics'):
        return ''.join(kids) if kids else text
    if tag == 'mi':
        if node.get('mathvariant') == 'double-struck':
            return _DOUBLE_STRUCK.get(text, text)
        return text
    if tag == 'mn':
        return text
    if tag == 'mo':
        return ' = ' if text == '=' else text
    if tag == 'mtext':
        return text if text else ' '
    if tag in ('msub', 'msup') and len(kids) > 1:
        base, script = kids[0], kids[1]
        table = _SUBSCRIPT if tag == 'msub' else _SUPERSCRIPT
        # Use real sub/superscript glyphs only if every character has one.
        if script and all(ord(c) in table for c in script):
            return base + script.translate(table)
        return '%s%s%s' % (base, '_' if tag == 'msub' else '^', script)
    if tag == 'msqrt':
        inner = ''.join(kids)
        return '√%s' % inner if len(inner) == 1 else '√(%s)' % inner
    if tag == 'mfrac' and len(kids) > 1:
        return '%s/%s' % (kids[0], kids[1])
    if tag == 'mfenced':
        return '(%s)' % ''.join(kids)
    return ''.join(kids) if kids else text

def _convert_mathml_unicode(fragment):
    try:
        out = _mathml_node_to_unicode(ET.fromstring(fragment))
    except ET.ParseError:
        warnings.warn('Could not parse MathML, stripping tags: %s' % fragment[:60])
        return re.sub(r'<[^>]+>', '', fragment)
    return re.sub(r'\s+', ' ', out).strip()

@functools.lru_cache(maxsize=8192)
def sanitize_for_markdown(text, escape_emphasis=True):

    if text is None:
        return ''
    text = str(text)
    if text == 'nan':
        return text

    text = unicodedata.normalize('NFC', text)
    parts = re.split(r'(<math\b.*?</math\s*>)', text,
                     flags=re.DOTALL | re.IGNORECASE)

    out = []
    for i, part in enumerate(parts):
        if i % 2:
            math_text = _convert_mathml_unicode(part)
            if escape_emphasis:
                math_text = ''.join(_MD_ACTIVE.get(c, c) for c in math_text)
            out.append(math_text)
            continue
        part = re.sub(r'<[^>]+>', '', part)     # stray HTML tags
        part = html.unescape(part)              # normalize, then re-escape once
        part = (part.replace('&', '&amp;')
                    .replace('<', '&lt;')
                    .replace('>', '&gt;'))
        if escape_emphasis:
            part = ''.join(_MD_ACTIVE.get(c, c) for c in part)
        out.append(part)

    return re.sub(r'[ \t]+', ' ', ''.join(out)).strip()

# ---------------------------------------------------------------------------
# On-disk HTTP cache - Claude Opus 5 
# ---------------------------------------------------------------------------

_CACHE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.inspire_cache')
_REFRESH = os.environ.get('INSPIRE_REFRESH', '') == '1'


# INSPIRE allows about 15 requests per 5 seconds per IP, so stay under 3 per second.
_MIN_INTERVAL = 0.35        # seconds between network requests
_MAX_ATTEMPTS = 5           # first try plus 4 retries
_RETRY_STATUSES = {429, 500, 502, 503, 504}
_last_request = [0.0]

def fetch_url(http, url):
    """GET a URL, returning the response body as text, cached on disk.

    Requests are throttled, temporary failures (rate limits, server errors,
    dropped connections) are retried with increasing waits, and only
    successful responses are cached. Anything else raises an error that names
    the URL, so a bad response can never end up in the generated files.
    """
    path = os.path.join(_CACHE_DIR,
                        hashlib.sha1(url.encode('utf-8')).hexdigest())
    if not _REFRESH and os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as handle:
            return handle.read()

    problem = ''
    for attempt in range(_MAX_ATTEMPTS):
        wait = _MIN_INTERVAL - (time.monotonic() - _last_request[0])
        if wait > 0:
            time.sleep(wait)
        _last_request[0] = time.monotonic()

        delay = 2 ** attempt                   # 1, 2, 4, 8 seconds between tries
        try:
            response = http.request('GET', url, retries=False, timeout=30.0)
        except urllib3.exceptions.HTTPError as err:
            problem = 'connection error (%s)' % err.__class__.__name__
        else:
            if response.status == 200:
                break
            problem = 'HTTP %d' % response.status
            if response.status not in _RETRY_STATUSES:
                raise RuntimeError('INSPIRE request failed with %s: %s' % (problem, url))
            retry_after = response.headers.get('Retry-After', '')
            if retry_after.isdigit():
                delay = max(delay, int(retry_after))
        if attempt < _MAX_ATTEMPTS - 1:
            print('  %s for %s, retrying in %d s' % (problem, url, delay), file=sys.stderr)
            time.sleep(delay)
    else:
        raise RuntimeError('INSPIRE request still failing after %d attempts (%s): %s'
                           % (_MAX_ATTEMPTS, problem, url))

    text = response.data.decode('utf-8')
    os.makedirs(_CACHE_DIR, exist_ok=True)
    tmp = path + '.tmp'                       # atomic: never cache a partial read
    with open(tmp, 'w', encoding='utf-8') as handle:
        handle.write(text)
    os.replace(tmp, path)
    return text

def clear_inspire_cache():
    """Delete every cached InspireHEP response."""
    if os.path.isdir(_CACHE_DIR):
        for name in os.listdir(_CACHE_DIR):
            os.remove(os.path.join(_CACHE_DIR, name))


# ---------------------------------------------------------------------------
# Dataframe Creation and LaTeX/Markdown 
# ---------------------------------------------------------------------------
def format_pub_info(run, date_arxiv, date_doi, eprint, eprint_url, doi, doi_url):
    date_vec_arxiv = date_arxiv.split("-")
    date_vec_doi = date_doi.split("-")

    str_arxiv = ''
    str_doi = ''

    if date_arxiv != 'nan' and eprint != 'nan':
        # Prefix 
        if run == 'md':
            str_arxiv = "\n+ <strong>Posted on <a href=\"%s\">arXiv:%s</a>:</strong> " % (eprint_url, eprint)
        elif run == 'tex':
            str_arxiv = "\item \\textbf{Posted on arXiv:} "
        # Append Date
        if len(date_vec_arxiv) == 3:
            str_arxiv += date(int(date_vec_arxiv[0]), int(date_vec_arxiv[1]), int(date_vec_arxiv[2])).strftime("%d %B %Y")
        elif len(date_vec_arxiv) == 2:
            str_arxiv += date(int(date_vec_arxiv[0]), int(date_vec_arxiv[1]), 1).strftime("%B %Y")
        else:
            str_arxiv += date(int(date_vec_arxiv[0]), 1, 1).strftime("%Y")
    
    if date_doi != 'nan':
        # Prefix
        if doi == 'nan' and doi_url != 'nan':
            # DOI exists but INSPIRE has no journal name
            if run == 'md':
                str_doi = "\n+ <strong>Published in <a href=\"%s\">%s</a>:</strong> " % (doi_url, doi_url.replace('https://doi.org', ''))
            elif run == 'tex':
                str_doi = "\item \\textbf{Published:} " 
        elif doi == 'nan':
            #Date but no DOI or journal
            if run == 'md':
                str_doi = "\n+ <strong>Published: </strong>"
            elif run == 'tex':
                str_doi = "\item \\textbf{Published:} "
        elif run == 'md':
            str_doi = "\n+ <strong>Published in <a href=\"%s\">%s</a>:</strong> " % (doi_url, doi)
        elif run == 'tex':
            str_doi = "\item \\textbf{Published in %s:} " % (doi)
        
        # Append Date
        if len(date_vec_doi) == 3:
            str_doi += date(int(date_vec_doi[0]), int(date_vec_doi[1]), int(date_vec_doi[2])).strftime("%d %B %Y")
        elif len(date_vec_doi) == 2:
            str_doi += date(int(date_vec_doi[0]), int(date_vec_doi[1]), 1).strftime("%B %Y")
        else:
            str_doi += date(int(date_vec_doi[0]), 1, 1).strftime("%Y")
            
    if str_arxiv != '' and str_doi != '':
        return str_arxiv + ('' if run == 'md' else ' ') + str_doi
    elif str_arxiv != '' and str_doi == '':
        return str_arxiv
    elif str_arxiv == '' and str_doi != '':
        return str_doi
    else:
        return ''

def get_year(date_arxiv, date_doi):
    date_vec_arxiv = date_arxiv.split("-")
    date_vec_doi = date_doi.split("-")

    str_arxiv = ''
    str_doi = ''

    if date_arxiv != 'nan':
       # Append Date
        if len(date_vec_arxiv) == 3:
            str_arxiv += date(int(date_vec_arxiv[0]), int(date_vec_arxiv[1]), int(date_vec_arxiv[2])).strftime("%Y")
        elif len(date_vec_arxiv) == 2:
            str_arxiv += date(int(date_vec_arxiv[0]), int(date_vec_arxiv[1]), 1).strftime("%Y")
        else:
            str_arxiv += date(int(date_vec_arxiv[0]), 1, 1).strftime("%Y")

    if date_doi != 'nan':
        # Append Date
        if len(date_vec_doi) == 3:
            str_doi += date(int(date_vec_doi[0]), int(date_vec_doi[1]), int(date_vec_doi[2])).strftime("%Y")
        elif len(date_vec_doi) == 2:
            str_doi += date(int(date_vec_doi[0]), int(date_vec_doi[1]), 1).strftime("%Y")
        else:
            str_doi += date(int(date_vec_doi[0]), 1, 1).strftime("%Y")
            
    if str_arxiv != '':
        return str_arxiv
    elif str_doi != '':
        return str_doi
    else:
        return ''
    
def get_dataframe(yaml_file, categories_hep, categories_qis):
    
    # Load the YAML file
    with open(yaml_file, 'r') as file:
        data = yaml.load(file, Loader=yaml.FullLoader)

    # Convert the YAML data to a Pandas DataFrame
    df = pd.DataFrame.from_dict(data)

    # Check if there are multiple entries with the same ID
    if df['ID'].duplicated().any():
        duplicated_ids = df[df['ID'].duplicated()]['ID'].tolist()
        print("Error: The following IDs are duplicated in the YAML file:")
        for dup_id in duplicated_ids:
            print(f"- {dup_id}")
        sys.exit(1)
    
    # Check to make sure each paper's categories are valid
    def check_categories(categories, category_list):
        for category in categories.split('; '):
            if category not in category_list:
                return False
        return True
    
    def invalid_categories(categories, category_list):
        return [cat for cat in str(categories).split('; ') if cat not in category_list]
    
    # Check to make sure each paper has at least one valid NUPA category and at least one valid QIS category
    exit_condition = False
    df["NUPA_Check"] = df["NUPA_Categories"].str.contains('|'.join(categories_hep), case=False)
    df["QIS_Check"] = df["QIS_Categories"].str.contains('|'.join(categories_qis), case=False)
    df["NUPA_Category_Check"] = df["NUPA_Categories"].apply(lambda x: check_categories(x, categories_hep))
    df["QIS_Category_Check"] = df["QIS_Categories"].apply(lambda x: check_categories(x, categories_qis))
    check_hep = df[~df["NUPA_Check"] | ~df["NUPA_Category_Check"]]
    check_qis = df[~df["QIS_Check"] | ~df["QIS_Category_Check"]]
    if len(check_hep) > 0:
        print("The following papers have invalid NUPA categories:")
        for paper_id, cats in zip(check_hep['ID'], check_hep['NUPA_Categories']):
            bad = invalid_categories(cats, categories_hep)
            print(f"- ID {paper_id}: {','.join(repr(c) for c in bad)}")
        exit_condition = True
    if len(check_qis) > 0:
        print("The following papers have invalid QIS categories:")
        for paper_id, cats in zip(check_qis['ID'], check_qis['QIS_Categories']):
            bad = invalid_categories(cats, categories_qis)
            print(f"- ID {paper_id}: {','.join(repr(c) for c in bad)}")
        exit_condition = True

    # Stop if there are any invalid categories
    if exit_condition:
        sys.exit(1)
    
    # Parse out primary category and secondary categories
    def sort_categories(categories, primary = False):
        if primary:
            return categories.split('; ', 1)[0]
        else:
            return categories.split('; ', 1)[1] if len(categories.split('; ')) > 1 else 'N/A'
    
    df["NUPA_Primary"] = df["NUPA_Categories"].apply(lambda x: sort_categories(x, primary = True))
    df["NUPA_Secondary"] = df["NUPA_Categories"].apply(lambda x: sort_categories(x, primary = False))
    df["QIS_Primary"] = df["QIS_Categories"].apply(lambda x: sort_categories(x, primary = True))
    df["QIS_Secondary"] = df["QIS_Categories"].apply(lambda x: sort_categories(x, primary = False))
    # A solver or platform is searchable independently of the paper's objectives.
    if "QIS_Methods" not in df:
        df["QIS_Methods"] = ""
    df["QIS_Methods"] = df["QIS_Methods"].fillna("")

    def get_inspirehep_metadata(label, http):
        url = 'https://inspirehep.net/api/literature/' + str(label)
        metadata = json.loads(fetch_url(http, url))
        return metadata

    def get_doi_metadata(label, http):
        if label != 'nan':
            url = 'https://inspirehep.net/api/doi/' + str(label)
            metadata = json.loads(fetch_url(http, url))
            return metadata['metadata']
        else:
            return json.loads('{}')

    MAX_AUTHORS_SHOWN = 10  # longer author lists are cut to this many + 'et al.'
    def get_author_list(metadata):
        author_list = ''
        
        if 'authors' in metadata['metadata'].keys():
            for i in metadata['metadata']['authors']:
                author_list += re.sub(r'[\u2020\u2021]', '', i['full_name']).strip() + " and "
            author_list = author_list[:-5]
        else:
            author_list =  'nan'
        
        # Fix Formatting
        author_list = author_list.split(' and ')
        formatted_author_list = []
        for author in author_list:
            if ',' in author:
                formatted_author_list.append(author.split(',')[1].strip() + ' ' + author.split(',')[0].strip())
        fixed_author = ', '.join(formatted_author_list[:MAX_AUTHORS_SHOWN])
        if len(formatted_author_list) > MAX_AUTHORS_SHOWN:
            fixed_author += ' et al.'

        # Collaborations
        collaboration_list = []
        if 'collaborations' in metadata['metadata'].keys():
            for c in metadata['metadata']['collaborations']:
                collaboration_name = c['value'].strip()
                if 'collaboration' not in collaboration_name.lower():
                    collaboration_name += ' Collaboration'
                collaboration_list.append(collaboration_name)
        if len(collaboration_list) > 0:
            collaborations = ' and '.join(collaboration_list)
            # Large collaboration (or no individual authors), list only the collaboration
            if len(metadata['metadata'].get('authors', [])) > 10 or fixed_author == '':
                return collaborations
            # Small collaboration: list the authors followed by the collaboration
            return fixed_author + ' (' + collaborations + ')' 

        return fixed_author

    def get_author_url_list(metadata):
        author_list = ''

        if 'authors' in metadata['metadata'].keys():
            for i in metadata['metadata']['authors'][:MAX_AUTHORS_SHOWN]:
                author_name = i['full_name']
                if ',' in author_name:
                    author_name = author_name.split(',')[1].strip() + ' ' + author_name.split(',')[0].strip()
                author_list += "<a href=\"%s\"> %s</a>" % (i['record']['$ref'].replace('/api',''), author_name) + ", "
        author_list = author_list[:-2]
        if len(metadata['metadata'].get('authors', [])) > MAX_AUTHORS_SHOWN:
            author_list += ' et al.'
    
        # Collaborations
        collaboration_list = []
        if 'collaborations' in metadata['metadata'].keys():
            for c in metadata['metadata']['collaborations']:
                collaboration_name = c['value'].strip()
                if 'collaboration' not in collaboration_name.lower():
                    collaboration_name += ' Collaboration'
                if 'record' in c.keys():
                    collaboration_name = "<a href=\"%s\"> %s </a>" % (c['record']['$ref'].replace('/api',''), collaboration_name)
                collaboration_list.append(collaboration_name)
        if len(collaboration_list) > 0:
            collaborations = ' and '.join(collaboration_list)
            # Large collaboration (or no individual authors), list only the collaboration
            if len(metadata['metadata'].get('authors', [])) > 10 or author_list == '':
                return collaborations
            # Small collaboration: list the authors followed by the collaboration
            return author_list + ' (' + collaborations + ')' 

        return author_list

    def get_journal_doi(doi, metadata_doi):
        if doi != 'nan':
            if 'publication_info' in metadata_doi.keys():
                if len(metadata_doi['publication_info']) != 1:
                    full_journal_name = ''
                    for i in metadata_doi['publication_info']:
                        if 'pubinfo_freetext' in i.keys():
                            full_journal_name = i['pubinfo_freetext']
                        elif 'journal_title' in i.keys():
                            full_journal_name = i['journal_title']
                        else:
                            return 'nan'
                    return full_journal_name
                elif 'pubinfo_freetext' in metadata_doi['publication_info'][0].keys():
                    return metadata_doi['publication_info'][0]['pubinfo_freetext']
                elif 'journal_title' in metadata_doi['publication_info'][0].keys():
                    return metadata_doi['publication_info'][0]['journal_title']
                elif 'journal_title' in metadata_doi['publication_info'][0].keys():
                    return metadata_doi['publication_info'][0]['journal_title']
                else:
                     return 'nan'            
            else:
                return 'nan'
        else:
            return 'nan'
    
    def get_bibtex(metadata, http):
        url = metadata["links"]["bibtex"]
        return fetch_url(http, url)

    def get_title(metadata):
        titles = metadata['metadata']['titles']
        for t in titles:
            if t.get('source') == 'arXiv':
                return t['title']
        return titles[0]['title']

    # Read InspireHEP entry
    http = urllib3.PoolManager()
    df['ID'] = df['ID'].astype(str)
    df["metadata"] = df.apply(lambda x: get_inspirehep_metadata(x["ID"], http), axis=1)
    df["inspirehep_url"] = "https://inspirehep.net/literature/" + df["ID"]
    df["title"] = df["metadata"].apply(get_title)
    df["authors"] = df["metadata"].apply(lambda x: get_author_list(x))
    df["authors_url"] = df["metadata"].apply(lambda x: get_author_url_list(x))
    df["eprint"] = df["metadata"].apply(lambda x: x['metadata']['arxiv_eprints'][0]['value'] if 'arxiv_eprints' in x['metadata'].keys() else 'nan')
    df["doi"] = df["metadata"].apply(lambda x: x['metadata']['dois'][0]['value'] if 'dois' in x['metadata'].keys() else 'nan')
    df["eprint_url"] = df["eprint"].apply(lambda x: "https://arxiv.org/abs/" + x if x != 'nan' else 'nan')
    df["doi_url"] = df["doi"].apply(lambda x: "https://doi.org/" + x if x != 'nan' else 'nan')
    df["arxiv_date"] = df["metadata"].apply(lambda x: x['metadata']['preprint_date'] if 'preprint_date' in x['metadata'].keys() else 'nan')
    df["doi_date"] = df["metadata"].apply(lambda x: x['metadata']['imprints'][0]['date'] if 'imprints' in x['metadata'].keys() else (x['metadata']['publication_info'][0]['year'] if 'publication_info' in x['metadata'].keys() and 'journal_title' in x['metadata']['publication_info'][0] else 'nan'))
    df["metadata_doi"] = df.apply(lambda x: get_doi_metadata(x['doi'], http), axis=1)
    df["journal_name"] = df.apply(lambda x: get_journal_doi(x['doi'], x['metadata_doi']), axis=1)
    df["Publish_Info_md"] = df.apply(lambda x: format_pub_info('md', str(x['arxiv_date']), str(x['doi_date']), str(x['eprint']), str(x['eprint_url']), str(x['journal_name']), str(x['doi_url'])), axis=1)
    df["Publish_Info_latex"] = df.apply(lambda x: format_pub_info('tex', str(x['arxiv_date']), str(x['doi_date']), str(x['eprint']), str(x['eprint_url']), str(x['journal_name']), str(x['doi_url'])), axis=1)
    
    # What kind of paper each entry is
    inspire_paper_types = {
        'conference paper': 'Conference paper',
        'book chapter': 'Book chapter',
        'note': 'Note',
        'thesis': 'Thesis',
        'report': 'Report',
        'book': 'Book',
    }

    def get_paper_types(metadata, tagged):
        found = []
        if tagged and str(tagged).lower() not in ('nan', 'none', ''):
            found += [part.strip() for part in str(tagged).split(';') if part.strip()]
        for value in metadata['metadata'].get('document_type') or []:
            label = inspire_paper_types.get(value)
            if label and label not in found:
                found.append(label)
        return found or ['Research paper']

    has_tags = 'Paper_Type' in df.columns
    df["Paper_Types"] = df.apply(
        lambda x: get_paper_types(x["metadata"],
                                  x['Paper_Type'] if has_tags else None), axis=1)
    df["Paper_Types_str"] = df["Paper_Types"].apply(lambda x: '; '.join(x))
    
    df["bibtex_tag"] = df["metadata"].apply(lambda x: x['metadata']['texkeys'][0])
    df["bibtex"] = df["metadata"].apply(lambda x: get_bibtex(x, http))
    df["year"] = df.apply(lambda x: get_year(str(x['arxiv_date']), str(x['doi_date'])), axis=1)
    # Compress dataframe with useful information
    df = df[["ID", "title", "authors", "authors_url", "eprint", "doi", "eprint_url", "doi_url", "inspirehep_url", "Publish_Info_md", "Publish_Info_latex",
             "NUPA_Primary", "NUPA_Secondary", "QIS_Primary", "QIS_Secondary", "bibtex_tag", "bibtex", "year", "Paper_Types", "Paper_Types_str", "QIS_Methods"]]
    
    # Check for identical bibtex entries
    if df['bibtex'].duplicated().any():
        duplicated_bibtex = df[df['bibtex'].duplicated()]['ID'].tolist()
        print("Warning: The following IDs have identical BibTeX entries in the YAML file:")
        for dup_id in duplicated_bibtex:
            print(f"- {dup_id}")
        sys.exit(1)

    return df

def get_method_descriptions():
    """Read notes keyed by the exact tags used in QIS_Methods."""
    with open('NUPAQIS_METHODS.yaml', encoding='utf-8') as file:
        return {name: entry['Description'] for name, entry in yaml.safe_load(file).items()}


def get_ai_text(categories_yaml):
    """Names of the topics and methods whose description includes text written by AI."""
    with open(categories_yaml, encoding='utf-8') as file:
        names = [entry['Category'] for document in yaml.safe_load_all(file)
                 for entry in document or [] if entry.get('AI_Text')]
    with open('NUPAQIS_METHODS.yaml', encoding='utf-8') as file:
        return names + [name for name, entry in yaml.safe_load(file).items() if entry.get('AI_Text')]


def method_anchor(name):
    return 'qis-method-' + re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')


def get_categories(yaml_file):
    # Read YAML file
    df_categories = {}
    list_categories = {}
    heatmap_categories = {}
    categories_description = {}
    with open(yaml_file, 'r') as file:
        data = yaml.load_all(file, Loader=yaml.FullLoader)

        # Convert the YAML data to a Pandas DataFrame
        for idx, d in enumerate(data):
            df_categories[idx] = pd.DataFrame.from_dict(d)
            list_categories[idx] = df_categories[idx]['Category'].tolist()
            heatmap_categories[idx] = df_categories[idx]['Heatmap'].tolist()
            categories_description[idx] = df_categories[idx]['Description'].tolist()
    
    return list_categories[0], categories_description[0], heatmap_categories[0], list_categories[1], categories_description[1], heatmap_categories[1] 

def plot_histogram(df, run):
    counts = df['%s_Primary' % run].value_counts()
    title = "Nuclear and Particle Physics" if run == 'NUPA' else "Quantum Information Science"
    sns.set_theme(style="whitegrid")
    plt.figure(figsize=(25, 20))
    bar_color = "skyblue" if run == 'NUPA' else "lightgreen"
    # Plot
    bars = plt.bar(counts.index, counts.values, color=bar_color)
    plt.xlabel("%s Categories" % title, fontsize=25, labelpad=16 if run == "QIS" else None)
    plt.ylabel("Number of Papers", fontsize=25)
    plt.title("Number of Papers in the %s Category" % title, fontsize=25, pad=20)
    plt.xticks(rotation=75, ha='right', fontsize=20)
    plt.yticks(fontsize=20)

    # Add value labels above each bar
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width() / 2,
                 height + 0.3,
                 str(int(height)),
                 ha='center', va='bottom', fontsize=15)

    plt.tight_layout()
    plt.savefig("%s_Histogram.png" % run, dpi=300)

def plot_2D_nupaqis_heatmap(df, categories_nupa, categories_qis, heatmap_nupa, heatmap_qis):

    # Use the same ordered groups as the web heatmap when the taxonomy changes.
    nupa_heatmap = list(dict.fromkeys(heatmap_nupa))
    qis_heatmap = list(dict.fromkeys(heatmap_qis))

    # Build the matrix
    heatmap_data = np.zeros((len(nupa_heatmap), len(qis_heatmap)))

    for i, nupa_cat in enumerate(categories_nupa):
        for j, qis_cat in enumerate(categories_qis):
            for k, nupa in enumerate(nupa_heatmap):
                for l, qis in enumerate(qis_heatmap):
                    if heatmap_nupa[i] == nupa and heatmap_qis[j] == qis:
                        count = len(df[(df['NUPA_Primary'] == nupa_cat) & 
                                       (df['QIS_Primary'] == qis_cat)])
                        heatmap_data[k, l] += count

    cmap = plt.cm.Blues
    cmap = cmap.copy()
    cmap.set_under(color='white')
    max_count = np.max(heatmap_data)
    norm = colors.Normalize(vmin=0.001, vmax=max_count)

    plt.figure(figsize=(16, 14))
    plt.imshow(heatmap_data, cmap=cmap, norm=norm, aspect='auto')

    cbar = plt.colorbar()
    cbar.set_label('Number of Papers', fontsize=20, labelpad=15)
    cbar.ax.tick_params(labelsize=20)

    # Axis labels
    plt.xticks(
        ticks=np.arange(len(qis_heatmap)),
        labels=[textwrap.fill(s, width=30) for s in qis_heatmap],
        rotation=45,
        ha='right',
        rotation_mode='anchor',
        fontsize=20,
    )
    plt.yticks(
        ticks=np.arange(len(nupa_heatmap)),
        labels=nupa_heatmap,
        fontsize=20
    )
    plt.xlabel('Quantum Information Science (QIS) Topics', fontsize=20)
    plt.ylabel('Nuclear and Particle Physics (NuPa) Topics', fontsize=20)
    plt.suptitle('NuPaQIS Living Review: Papers by Research Area', fontsize=30, fontweight='bold')

    # Add numbers inside each cell
    for i in range(len(nupa_heatmap)):
        for j in range(len(qis_heatmap)):
            val = heatmap_data[i, j]

            # Choose text color based on background intensity
            if val > max_count * 0.45:
                text_color = "white"
            else:
                text_color = "black"

            plt.text(j, i, int(val),
                     ha='center', va='center',
                     fontsize=20, color=text_color)

    # Grid lines
    plt.gca().set_xticks(np.arange(-0.5, len(qis_heatmap), 1), minor=True)
    plt.gca().set_yticks(np.arange(-0.5, len(nupa_heatmap), 1), minor=True)
    plt.grid(which='minor', color='gray', linestyle='-', linewidth=0.2, alpha=0.4)

    plt.tight_layout(pad=3.0)
    plt.savefig('NUPAQIS_2D_Heatmap.png', dpi=300)
    plt.close()

def histogram_by_year(df):
    years = pd.to_numeric(df['year'], errors='coerce').dropna().astype(int)
    counts = years.value_counts().sort_index()
    full_range = range(int(counts.index.min()), int(counts.index.max()) + 1)
    counts = counts.reindex(full_range, fill_value=0)

    with sns.axes_style("whitegrid"):
        fig, ax = plt.subplots(figsize=(18, 8))

        bars = ax.bar(counts.index, counts.values)
        ax.set_xlabel("Year", fontsize=20)
        ax.set_ylabel("Number of Papers", fontsize=20)
        ax.set_title("Number of Papers in NuPaQIS by Year", fontsize=25, pad=20)
        ax.set_xticks(list(counts.index))
        ax.set_xticklabels(counts.index, rotation=45, ha='right', fontsize=15)
        ax.margins(x=0.01)

        # Value labels above each bar
        for bar in bars:
            height = bar.get_height()
            if height > 0:
                ax.text(bar.get_x() + bar.get_width() / 2,
                        height + 0.3,
                        str(int(height)),
                        ha='center', va='bottom', fontsize=10)

        fig.tight_layout()
        fig.savefig("NUPAQIS_Year.png", dpi=300)
        plt.close(fig)

def list_subcategories_to_md(OUTPUT_FILE_MAIN, subcategories, description, run_type):
    textcolor = 'textbfcolor9bc53d' if run_type == 'NUPA' else 'textbfcolor5bc0eb'
    for category in subcategories:
        if (category != 'Reviews') and (category != 'Whitepapers and Proceedings'):
            OUTPUT_FILE_MAIN.write("<details>\n")
            anchor = category.replace(",", "").replace(" ", "-").lower()
            OUTPUT_FILE_MAIN.write("<summary> <b>%s: </b> <a href=\"/BY_%s/README.md#%s%s\"> Link to Papers </a>  <code>Expand for Description</code> </summary>\n\n" % (category, run_type, textcolor, anchor))
            OUTPUT_FILE_MAIN.write("\n\n%s\n" % (description[subcategories.index(category)]))
            OUTPUT_FILE_MAIN.write("</details>\n\n")
        elif (category == 'Reviews'):
            OUTPUT_FILE_MAIN.write("<details>\n")
            OUTPUT_FILE_MAIN.write("<summary> <b>Reviews, Whitepapers, and Proceedings: </b> <a href=\"/BY_%s/README.md#textbfreviews-and-whitepapers\"> Link to Papers </a>  <code>Expand for Description</code> </summary>\n\n" % (run_type))
            OUTPUT_FILE_MAIN.write("\n\nThe references below contain (static) reviews and whitepapers listed in applications of quantum information science to particle physics. Note that the majority of the references are from the Snowmass Community Planning Exercises.\n" )
            OUTPUT_FILE_MAIN.write("</details>\n\n")
        else:
            continue
    OUTPUT_FILE_MAIN.write("\n\n")
    
def write_papers_to_md(df, output_file, categories_main, categories_sub, main_type, sub_type,
                       method_descriptions):
    def render_method(name):
        label = html.escape(name)
        if name in method_descriptions:
            return f'<a href="../README.md#{method_anchor(name)}">{label}</a>'
        return label

    methods = {
        paper_id: '; '.join(render_method(tag.strip()) for tag in tags.split(';'))
        for paper_id, tags in zip(df['ID'], df['QIS_Methods'])
    }

    # Get Main Categories
    for main_category in categories_main:

        # Print Title of Main Category
        if (main_category != 'Reviews') and (main_category != 'Whitepapers and Proceedings'):
            if main_type != "NUPA":
                output_file.write("##  $\\textbf{{\\color{#5BC0EB}%s}}$\n\n" % (main_category))
            else:
                output_file.write("##  $\\textbf{{\\color{#9BC53D}%s}}$\n\n" % (main_category))
        elif (main_category == 'Reviews'):
            output_file.write("##  $\\textbf{Reviews and Whitepapers and Proceedings}$\n\n")

        # Retrieve papers by checking for substring in categories
        df_main = df.loc[df['%s_Primary' % main_type].str.contains(main_category, case=False)]
        
        for sub_category in categories_sub:
            
            # Retrieve papers by checking for substring in categories
            df_sub = df_main.loc[df['%s_Primary' % sub_type].str.contains(sub_category, case=False)]
            papers = df_sub.values.tolist()

            if len(papers) > 0:
                # Print Title of Category
                if (main_category != 'Reviews') and (main_category != 'Whitepapers and Proceedings'):
                    if sub_type != "NUPA":
                        output_file.write("###  $\\textbf{{\\color{#5BC0EB}%s}}$\n\n" % (sub_category))
                    else:
                        output_file.write("###  $\\textbf{{\\color{#9BC53D}%s}}$\n\n" % (sub_category))

                else:
                    output_file.write("###  $\\textbf{%s}$\n\n" % (sub_category))

                # Formatting and write to file
                for paper in papers:

                    output_file.write("<details>\n")

                    if (str(paper[4]) != 'nan') and (str(paper[5]) != 'nan'):
                        output_file.write("<summary> (%s) <b>%s</b> [<a href=\"%s\">arXiv</a>] [<a href=\"%s\">DOI</a>] [<a href=\"%s\">INSPIRE</a>] <code>Expand</code> </summary>" % (paper[17], paper[1], paper[6], paper[7], paper[8]))
                    elif str(paper[4]) != 'nan':
                        output_file.write("<summary> (%s) <b>%s</b> [<a href=\"%s\">arXiv</a>] [<a href=\"%s\">INSPIRE</a>] <code>Expand</code><br> </summary>" % (paper[17], paper[1], paper[6], paper[8]))
                    elif str(paper[5])!= 'nan':
                        output_file.write("<summary> (%s) <b>%s</b> [<a href=\"%s\">DOI</a>] [<a href=\"%s\">INSPIRE</a>] <code>Expand</code><br> </summary>" % (paper[17], paper[1], paper[7], paper[8]))
                    else:
                        output_file.write("<summary> (%s) <b>%s</b> [<a href=\"%s\">INSPIRE</a>] <code>Expand</code><br> </summary>" % (paper[17], paper[1], paper[8]))

                    # Write brief description and summary of paper
                    output_file.write("\n\n+ <strong>Authors:</strong> %s%s" % (paper[3], paper[9]))
                    if methods[paper[0]]:
                        output_file.write("\n+ <strong>Methods:</strong> %s" % methods[paper[0]])
                    output_file.write("</details>\n\n")
                
        # Crosslists Papers (Add papers from secondary categories)
        df_crosslisted = df.loc[df['%s_Secondary' % main_type].str.contains(main_category, case=False)]
        crosslisted_papers = df_crosslisted.values.tolist()
        if len(crosslisted_papers) > 0:
            if sub_type != "NUPA":
                output_file.write("###  $\\textbf{{\\color{#5BC0EB}Crosslists}}$\n\n")
            else:
                output_file.write("###  $\\textbf{{\\color{#9BC53D}Crosslists}}$\n\n")
            for paper in crosslisted_papers:
                output_file.write("<details>\n")

                if (str(paper[4]) != 'nan') and (str(paper[5]) != 'nan'):
                    output_file.write("<summary> (%s) <b>%s</b> [<a href=\"%s\">arXiv</a>] [<a href=\"%s\">DOI</a>] [<a href=\"%s\">INSPIRE</a>] <code>Expand</code> </summary>" % (paper[17], paper[1], paper[6], paper[7], paper[8]))
                elif str(paper[4]) != 'nan':
                    output_file.write("<summary> (%s) <b>%s</b> [<a href=\"%s\">arXiv</a>] [<a href=\"%s\">INSPIRE</a>] <code>Expand</code><br> </summary>" % (paper[17], paper[1], paper[6], paper[8]))
                elif str(paper[5])!= 'nan':
                    output_file.write("<summary> (%s) <b>%s</b> [<a href=\"%s\">DOI</a>] [<a href=\"%s\">INSPIRE</a>] <code>Expand</code><br> </summary>" % (paper[17], paper[1], paper[7], paper[8]))
                else:
                    output_file.write("<summary> (%s) <b>%s</b> [<a href=\"%s\">INSPIRE</a>] <code>Expand</code><br> </summary>" % (paper[17], paper[1],paper[8]))

                # Write brief description and summary of paper
                output_file.write("\n\n+ <strong>Authors:</strong> %s%s" % (paper[3], paper[9]))
                if methods[paper[0]]:
                    output_file.write("\n+ <strong>Methods:</strong> %s" % methods[paper[0]])
                output_file.write("</details>\n\n")

                output_file.write("\n\n")

def write_papers_to_tex(df, file, categories_main, categories_sub, main_type, sub_type):
    methods = df.set_index('ID')['QIS_Methods'].to_dict()
    # Get Categories and Subcategories
    if main_type == 'NUPA':
        file.write("\section{Nuclear and Particle Physics in Quantum Information Science}\n\n")
    elif main_type == 'QIS':
        file.write("\section{Quantum Information Science in Nuclear and Particle Physics}\n\n")
    
    for main_category in categories_main:
        # Print Title of Main Category
        if (main_category != 'Reviews') and (main_category != 'Whitepapers and Proceedings'):
            file.write("\subsection{%s}\n\n" % main_category)
        elif (main_category == 'Reviews'):
            file.write("\subsection{Reviews and Whitepapers and Proceedings}\n\n")

        # Retrieve papers by checking for substring in categories
        df_main = df.loc[df['%s_Primary' % main_type].str.contains(main_category, case=False)]
        
        for sub_category in categories_sub:
            
            # Retrieve papers by checking for substring in categories
            df_sub = df_main.loc[df['%s_Primary' % sub_type].str.contains(sub_category, case=False)]
            papers = df_sub.values.tolist()

            if len(papers) > 0:
                
                file.write("\subsubsection{%s}\n\n" % sub_category)

                # Formatting and write to file
                for paper in papers:

                    file.write("\paragraph{%s~\cite{%s}}\n" % (check_math_balanced(sanitize_for_latex(paper[1]), paper[15]), paper[15]))
                    file.write("\\begin{itemize}\n")
                    file.write("\t\item \\textbf{Authors:} %s\n\t%s\n" % (sanitize_for_latex(paper[2]), paper[10]))                    
                    if methods[paper[0]]:
                        file.write("\t\\item \\textbf{Methods:} %s\n" % sanitize_for_latex(methods[paper[0]]))
                    file.write("\end{itemize}\n\n")
                file.write("\n\n")
        
        # Crosslists Papers (Add papers from secondary categories)
        df_crosslisted = df.loc[df['%s_Secondary' % main_type].str.contains(main_category, case=False)]
        crosslisted_papers = df_crosslisted.values.tolist()
        if len(crosslisted_papers) > 0:
            file.write("\subsubsection{Crosslists}\n\n")
            # Formatting and write to file
            for paper in crosslisted_papers:

                file.write("\paragraph{%s~\cite{%s}}\n" % (check_math_balanced(sanitize_for_latex(paper[1]), paper[15]), paper[15]))
                file.write("\\begin{itemize}\n")
                file.write("\t\item \\textbf{Authors:} %s\n\t%s\n" % (sanitize_for_latex(paper[2]), paper[10]))                    
                if methods[paper[0]]:
                    file.write("\t\\item \\textbf{Methods:} %s\n" % sanitize_for_latex(methods[paper[0]]))
                file.write("\end{itemize}\n\n")
            file.write("\n\n")

def write_bib(df, OUTPUT_FILE_BIB):
    for paper in df.values.tolist():
        OUTPUT_FILE_BIB.write("%s\n" % re.sub(r'(\\[A-Za-z]+)(?=[^\x00-\x7F])', r'\1 ', paper[16]))
