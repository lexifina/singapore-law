"""Appends the amendments to the Constitution of the Republic of Singapore since the 2020 Revised Edition
(append-only: new commits on main, one per in-force day).

    python -X utf8 append.py --repo DIR --part 1 [--dry-run]    # four commits (first run)
    python -X utf8 append.py --repo DIR --part 2 [--dry-run]    # eight commits (second run, on top of part 1)
    python -X utf8 append.py --repo DIR --notes [--source FILE] [--dry-run]  # notes.json (Article 5(2A))

acts/constitution-of-the-republic-of-singapore/ holds the 2020 Revised Edition (in operation 31 December 2021). This
script applies, from the Acts as passed that the repository already holds under acts-as-passed/ (the Government
Gazette's Acts Supplement), every later amendment, one commit per in-force day.

Part 1:
  2022-01-31  Act 32 of 2021, section 3 only: Article 22(1)(fa) replaced by (fa) and (fb). The Act came into
              operation in two stages (14 and 31 January 2022, Singapore Statutes Online's version dates); the commit
              takes the later day, when all of it was in operation.
  2022-10-28  Act 25 of 2022: Article 22(k), Digital and Intelligence Service.
  2023-01-03  Act 40 of 2022: new Article 156 (institution of marriage), replacing "[Omitted]".
  2026-09-15  Act 9 of 2025: Articles 2(1), 21A(2)(a)(iv), 22(d) and 22I (Presidential Council for Racial and
              Religious Harmony).
Part 2:
  2022-01-31  Act 32 of 2021, the rest (sections 2 and 4 to 25; section 26 is transitional): Judicial Service
              Commission and Legal Service Commission (new Articles 111B to 111Q), Articles 2, 96, 102 to 104, 108,
              110, 110D, 112 to 115, 119, 142, 144, 148F and the First Schedule; Articles 111 and 111AA repealed; Part 9
              divided into Chapters 1 to 5 (written as a "Chapter:" line under each Article's Part line).
  2022-05-27  Act 19 of 2022: Articles 37E, 45, 46 and 72 (disqualification for convictions).
  2023-04-24  Act 13 of 2023, sections 3 and 4: Article 46 ("permission" for "leave"), Article 148C(5) and (6).
  2023-09-14  Act 35 of 2023, sections 2 and 4 (deemed in operation that day): new Article 22Q, Articles 21A(6)
              and 37IA(2)(c)(ia).
  2023-11-24  Act 35 of 2023, section 3: new Article 33A.
  2023-12-01  Act 26 of 2023: Article 2(7A) and (7B).
  2024-06-01  Act 13 of 2023, section 2: Article 9(6)(b), psychoactive substances.
  2024-12-09  Act 31 of 2024: Articles 106(1), 110D(6), 111C and 111K (platform work associations).

Every new wording is taken from the Act's own quoted text and checked to appear in it; a deleted provision keeps its
label with "[Deleted by Act N of YYYY]", and a repealed Article reads "[Repealed by Act N of YYYY]", as the Revised
Edition does. One heading the held text lacks (Article 104, Act 32 of 2021 s.8(b)) is taken from the Acts Supplement
PDF. Commits are dated noon Asia/Singapore on the in-force day, committer Lexifina, with In-force, Source and Kind
trailers.
"""
import argparse
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

C = 'acts/constitution-of-the-republic-of-singapore'
EG = 'https://assets.egazette.gov.sg/{}/Legislative%20Supplements/Acts%20Supplement/{}.pdf'
ACTS = {
    (2021, 32): ('Constitution of the Republic of Singapore (Amendment) Act 2021', EG.format(2021, 31), '2021-11-16'),
    (2022, 25): ('Constitution of the Republic of Singapore (Amendment No. 2) Act 2022', EG.format(2022, 25),
                 '2022-08-19'),
    (2022, 40): ('Constitution of the Republic of Singapore (Amendment No. 3) Act 2022', EG.format(2023, '02'),
                 '2022-12-27'),
    (2025, 9): ('Constitution of the Republic of Singapore (Amendment) Act 2025', EG.format(2025, 11), '2025-02-26'),
}


def act_section(repo, y, n, s):
    d = next((repo / 'acts-as-passed' / str(y)).glob(f'{n:03d}-constitution-of-the-republic-of-singapore-*'))
    return (d / f'article-{s:03d}.md').read_text(encoding='utf-8')


def quoted(t, after=None):
    """The text between the first opening quote after `after` and the section's last closing quote, as paragraphs."""
    q = t[t.index('“', t.index(after) if after else 0) + 1:t.rindex('”')]
    return [re.sub(r'\s+', ' ', p).strip() for p in q.split('\n\n') if p.strip()]


def article(heading_line, part_line, paras):
    return '\n\n'.join([heading_line + '\n' + part_line] + paras) + '\n'


def sub1(text, old, new):
    if text.count(old) != 1:
        sys.exit(f'expected once: {old[:60]!r}')
    return text.replace(old, new)


def steps(repo):
    f = lambda a: (repo / C / f'article-{a}.md')
    rd = lambda a: f(a).read_text(encoding='utf-8')

    def s1():
        fa, fb = quoted(act_section(repo, 2021, 32, 3))
        old = next(l for l in rd('022').split('\n') if l.startswith('(fa) '))
        return {'022': sub1(rd('022'), old, fa + '\n\n' + fb)}

    def s2():
        t = act_section(repo, 2022, 25, 2)
        assert 'deleting the words “and Navy” in paragraph (k)' in t and '“, Navy, and Digital and Intelligence' in t
        return {'022': sub1(rd('022'), '(k) the Chiefs of the Air Force, Army and Navy;',
                            '(k) the Chiefs of the Air Force, Army, Navy, and Digital and Intelligence Service;')}

    def s3():
        q = quoted(act_section(repo, 2022, 40, 2))
        head, first = q[0].split(' 156.—')
        part = rd('156').split('\n')[1]
        return {'156': article(f'# 156. {head}', part, [first] + q[1:])}

    def s4():
        out = {}
        (d,) = quoted(act_section(repo, 2025, 9, 2), 'insert —')
        pres = next(l for l in rd('002').split('\n') if l.startswith('“President” means'))
        out['002'] = sub1(rd('002'), pres + '\n', pres + '\n\n' + d.strip() + '\n')
        (iv,) = quoted(act_section(repo, 2025, 9, 3))
        old = next(l for l in rd('021a').split('\n') if l.startswith('(iv) whether to confirm under Article 22I'))
        out['021a'] = sub1(rd('021a'), old, iv)
        (dd,) = quoted(act_section(repo, 2025, 9, 4))
        old = next(l for l in rd('022').split('\n') if l.startswith('(d) '))
        out['022'] = sub1(rd('022'), old, dd)
        q = quoted(act_section(repo, 2025, 9, 5))
        head, first = q[0].split(' 22I.—')
        part = rd('022i').split('\n')[1]
        out['022i'] = article(f'# 22I. {head}', part, [first] + q[1:])
        return out

    return [
        ('2022-01-31', (2021, 32), s1, 'Article 22(1)(fa) replaced by (fa) and (fb) (section 3 of the Act)',
         'In-force-basis: the Act came into operation in two stages, 14 and 31 January 2022 (Singapore Statutes '
         'Online version dates); dated the later day\nPartial: section 3 only; the Act\'s other sections are not '
         'applied in this commit'),
        ('2022-10-28', (2022, 25), s2, 'Article 22(k): Chiefs of the Air Force, Army, Navy, and Digital and '
         'Intelligence Service', 'In-force-basis: Singapore Statutes Online version date'),
        ('2023-01-03', (2022, 40), s3, 'new Article 156, institution of marriage',
         'In-force-basis: Singapore Statutes Online version date'),
        ('2026-09-15', (2025, 9), s4, 'Articles 2(1), 21A(2)(a)(iv), 22(d) and 22I: Presidential Council for '
         'Racial and Religious Harmony', 'In-force-basis: Singapore Statutes Online version date (current version '
         'as at 10 December 2026)'),
    ]



# ---------------------------------------------------------------------------------------------------------------
# Part 2: the remaining amendments, 2022-2024.

ACTS.update({
    (2022, 19): ('Constitution of the Republic of Singapore (Amendment) Act 2022', EG.format(2022, 19), '2022-05-24'),
    (2023, 13): ('Constitution of the Republic of Singapore (Amendment) Act 2023', EG.format(2023, 19), '2023-04-03'),
    (2023, 26): ('Constitution of the Republic of Singapore (Amendment No. 2) Act 2023', EG.format(2023, 31),
                 '2023-08-21'),
    (2023, 35): ('Constitution of the Republic of Singapore (Amendment No. 3) Act 2023', EG.format(2023, 40),
                 '2023-11-24'),
    (2024, 31): ('Constitution of the Republic of Singapore (Amendment) Act 2024', EG.format(2024, 35), '2024-11-08'),
})
P9 = 'Part: PART 9 THE PUBLIC SERVICE'
# Act 32 of 2021, s.8(b): the new heading of Article 104 is missing from the text held under acts-as-passed/; it is
# taken from the Act in the Acts Supplement PDF (Gazette 2021, Acts Supplement No. 31).
HEADING_104 = 'Provisions about public service'
CLAUSE = re.compile(r'\(\d+[A-Z]*\) ')


def quotes(t):
    """Top-level quoted passages of a section, in order (nested quotes kept)."""
    out, depth, start = [], 0, None
    for i, ch in enumerate(t):
        if ch == '“':
            if depth == 0:
                start = i + 1
            depth += 1
        elif ch == '”' and depth:
            depth -= 1
            if depth == 0:
                out.append(t[start:i])
    return out


def paras(q):
    ps = [re.sub(r'\s+', ' ', p).strip() for p in q.split('\n\n') if p.strip()]
    out = []
    for p in ps:  # a bare "and"/"or" split off by a page break belongs to the paragraph before it
        if p in ('and', 'or') and out:
            out[-1] += ' ' + p
        else:
            out.append(p)
    return out


def Q(repo, y, n, s, i=0):
    return quotes(act_section(repo, y, n, s))[i]


class Art:
    """One article file as blocks: blocks[0] is the heading block (# line, Part line, optional Chapter line)."""

    def __init__(self, repo, a):
        self.a = a
        self.b = (repo / C / f'article-{a}.md').read_text(encoding='utf-8').rstrip('\n').split('\n\n')

    def text(self):
        return '\n\n'.join(self.b) + '\n'

    def find(self, prefix, lo=1, hi=None):
        hi = len(self.b) if hi is None else hi
        hits = [i for i in range(lo, hi) if self.b[i].startswith(prefix)]
        if len(hits) != 1:
            sys.exit(f'article {self.a}: {len(hits)} blocks start with {prefix!r}')
        return hits[0]

    def clause(self, k):
        i = self.find(f'({k}) ')
        j = next((j for j in range(i + 1, len(self.b)) if CLAUSE.match(self.b[j])), len(self.b))
        return i, j

    def para(self, label, lo=1, hi=None, nxt=None):
        """Blocks of paragraph (label) within [lo, hi): up to the next clause or the paragraph labelled nxt."""
        hi = len(self.b) if hi is None else hi
        i = self.find(f'({label}) ', lo, hi)
        j = next((j for j in range(i + 1, hi) if CLAUSE.match(self.b[j]) or (nxt and self.b[j].startswith(f'({nxt}) '))),
                 hi)
        return i, j

    def sub(self, old, new, lo=1, hi=None, count=1):
        hi = len(self.b) if hi is None else hi
        n = sum(self.b[k].count(old) for k in range(lo, hi))
        if n != count:
            sys.exit(f'article {self.a}: {old[:50]!r} found {n} times, expected {count}')
        for k in range(lo, hi):
            self.b[k] = self.b[k].replace(old, new)

    def heading(self, new):
        h = self.b[0].split('\n')
        h[0] = re.sub(r'^(# \S+) .*$', lambda m: f'{m.group(1)} {new}', h[0])
        self.b[0] = '\n'.join(h)


def split_head(p, num):
    m = re.match(rf'^(.+?) {num}\.(?:—| )(.*)$', p)
    if not m:
        sys.exit(f'Article {num}: no heading in {p[:60]!r}')
    return m.group(1), m.group(2)


def deleted(label, act):
    return f'({label}) [Deleted by {act}]'


def split_articles(ps, nums):
    """Split quoted paragraphs into articles {num: (heading, chapter, [paragraphs])}; a heading may stand alone in
    the paragraph before the article number."""
    out, chapter, cur, pending = {}, None, None, None
    for k, p in enumerate(ps):
        if re.match(r'Chapter \d+ — ', p):
            chapter = p
            continue
        m = re.match(r'^(?:(.+?) )?(\d+[A-Z]*)\.(?:—| )(.*)$', p)
        if m and m.group(2) in nums:
            cur = m.group(2)
            out[cur] = (m.group(1) or pending, chapter, [m.group(3)])
            pending = None
            continue
        nm = re.match(r'^(\d+[A-Z]*)\.(?:—| )', ps[k + 1]) if k + 1 < len(ps) else None
        if nm and nm.group(1) in nums:
            pending = p
            continue
        out[cur][2].append(p)
    if list(out) != nums or not all(v[0] for v in out.values()):
        sys.exit(f'articles found {list(out)}, expected {nums}')
    return out


def new_article(num, head, part, chapter, ps):
    hb = f'# {num}. {head}\n{part}' + (f'\nChapter: {chapter}' if chapter else '')
    return '\n\n'.join([hb] + ps) + '\n'


def steps2(repo):
    A = lambda a: Art(repo, a)
    A21 = 'Act 32 of 2021'

    def act32():
        out = {}
        # s.2: Article 2(1), definition of "Judicial Service Commission".
        a = A('002')
        (d,) = paras(Q(repo, 2021, 32, 2, 1))
        i = a.find('“high judicial office”')
        a.b.insert(i + 1, d)
        out['002'] = a
        # s.4: Article 96 re-enacted.
        q = paras(Q(repo, 2021, 32, 4))
        head, first = split_head(q[0], '96')
        out['096'] = new_article('96', head, A('096').b[0].split('\n')[1], None, [first] + q[1:])
        # Part 9 chapters (ss.5, 9, 14, 15) are written into the heading blocks below.
        # s.6: Article 102.
        a = A('102')
        (ba,) = paras(Q(repo, 2021, 32, 6))
        a.b.insert(a.find('(b) ', *a.clause(1)) + 1, ba)
        i, j = a.clause(2)
        a.b[i:j] = [deleted(2, A21)]
        out['102'] = a
        # s.7: Article 103 re-enacted.
        q = paras(Q(repo, 2021, 32, 7))
        head, first = split_head(q[0], '103')
        out['103'] = (head, [first] + q[1:])
        # s.8: Article 104 becomes clause (1); new clauses (2) onwards; new heading.
        a = A('104')
        if len(a.b) != 2:
            sys.exit('Article 104: expected one paragraph')
        a.b[1] = '(1) ' + a.b[1]
        qs = quotes(act_section(repo, 2021, 32, 8))
        a.b += paras(qs[0])
        a.heading(qs[1] if len(qs) > 1 else HEADING_104)
        out['104'] = a
        # s.10: Article 108(2)(b).
        a = A('108')
        old, new = quotes(act_section(repo, 2021, 32, 10))
        i, j = a.clause(2)
        a.sub(old, new, *a.para('b', i, j))
        out['108'] = a
        # s.11: Article 110.
        a = A('110')
        old, ins, head = quotes(act_section(repo, 2021, 32, 11))
        i, j = a.clause(1)
        a.sub(old, old + ' ' + ins, i, j)
        for k in (2, 3, 4):
            i, j = a.clause(k)
            a.b[i:j] = [deleted(k, A21)]
        a.heading(head)
        out['110'] = a
        # s.12: Article 110D(3)(a) and (8).
        a = A('110d')
        o1, n1, o2, n2 = quotes(act_section(repo, 2021, 32, 12))
        i, j = a.clause(3)
        a.sub(o1, n1, *a.para('a', i, j))
        a.sub(o2, n2, *a.clause(8))
        out['110d'] = a
        # s.13: Articles 111 and 111AA repealed.
        for k in ('111', '111aa'):
            a = A(k)
            a.heading('[Repealed]')
            a.b[1:] = [f'[Repealed by {A21}]']
            out[k] = a
        # s.14: Chapters 3 and 4, Articles 111B to 111Q.
        nums = [f'111{c}' for c in 'BCDEFGHIJKLMNOPQ']
        for num, (head, ch, ps) in split_articles(paras(Q(repo, 2021, 32, 14)), nums).items():
            out[num.lower()] = (head, ps)
        # s.16-19: Articles 112 to 115.
        a = A('112')
        old, new = quotes(act_section(repo, 2021, 32, 16))
        a.sub(old, new, *a.clause(1))
        out['112'] = a
        a = A('113')
        old, new, hold, hnew = quotes(act_section(repo, 2021, 32, 17))
        for k in (1, 2):
            a.sub(old, new, *a.clause(k))
        i, j = a.clause(3)
        a.b[i:j] = [deleted(3, A21)]
        a.b[0] = sub1(a.b[0], hold, hnew)
        out['113'] = a
        a = A('114')
        o1, n1, o2, n2 = quotes(act_section(repo, 2021, 32, 18))
        a.sub(o1, n1, *a.clause(1))
        a.sub(o2, n2, *a.clause(2))
        out['114'] = a
        a = A('115')
        old, new = quotes(act_section(repo, 2021, 32, 19))
        a.sub(old, new, *a.clause(1))
        out['115'] = a
        # s.20: Article 119 re-enacted.
        q = paras(Q(repo, 2021, 32, 20))
        head, first = split_head(q[0], '119')
        out['119'] = (head, [first] + q[1:])
        # s.21: Article 142(4), definition of "relevant assets", paragraph (i).
        a = A('142')
        old, _, new = quotes(act_section(repo, 2021, 32, 21))
        i, j = a.clause(4)
        a.sub(old, new, i, j)
        out['142'] = a
        # s.22: Article 144(3)(d) deleted.
        a = A('144')
        i, j = a.clause(3)
        k = a.find('(d) ', i, j)
        a.b[k] = deleted('d', A21)
        out['144'] = a
        # s.23: Article 148F(3) replaced.
        a = A('148f')
        i, j = a.clause(3)
        a.b[i:j] = paras(Q(repo, 2021, 32, 23))
        out['148f'] = a
        # s.25: "Public Service Commission" -> "Commission" in the listed provisions.
        old, new = quotes(act_section(repo, 2021, 32, 25))[:2]
        for art, cls in (('105', range(3, 9)), ('106', [1]), ('107', [1, 2]), ('108', range(1, 5)), ('109', [1, 2]),
                         ('110', [1]), ('110d', [1, (2, 'b'), 3, 4, (7, 'd'), 8]), ('111a', [2])):
            a = out.get(art) or A(art)
            for c in cls:
                if isinstance(c, tuple):
                    i, j = a.clause(c[0])
                    i, j = a.para(c[1], i, j)
                else:
                    i, j = a.clause(c)
                n = sum(a.b[k].count(old) for k in range(i, j))
                if not n:
                    sys.exit(f'article {art} clause {c}: no {old!r}')
                a.sub(old, new, i, j, count=n)
            out[art] = a
        # The First Schedule, item 5 (s.24), is a schedule file.
        files = {}
        sch = (repo / C / 'schedule-01.md').read_text(encoding='utf-8').rstrip('\n').split('\n\n')
        i = next(k for k, b in enumerate(sch) if b.startswith('5. Oath for the due execution'))
        if not sch[i + 2].startswith('6. '):
            sys.exit('First Schedule item 5: unexpected layout')
        sch[i:i + 2] = paras(Q(repo, 2021, 32, 24))
        files['schedule-01'] = '\n\n'.join(sch) + '\n'
        # Part 9 chapter lines.
        ch = {**dict.fromkeys(['102', '103', '104'], 'Chapter 1 — General provisions'),
              **dict.fromkeys(['105', '106', '107', '108', '109', '110', '110a', '110b', '110c', '110d', '111', '111aa',
                               '111a'], 'Chapter 2 — The Public Service Commission'),
              **dict.fromkeys([f'111{c}' for c in 'bcdefghi'], 'Chapter 3 — The Judicial Service Commission'),
              **dict.fromkeys([f'111{c}' for c in 'jklmnopq'], 'Chapter 4 — The Legal Service Commission'),
              **dict.fromkeys(['112', '113', '114', '115', '116', '117', '118', '119'],
                              'Chapter 5 — Supplementary Provisions')}
        quoted_ch = {c for s in (5, 9, 14, 15) for c in paras('\n\n'.join(quotes(act_section(repo, 2021, 32, s))))
                     if c.startswith('Chapter ')}
        if set(ch.values()) != quoted_ch:
            sys.exit(f'chapter headings differ from the Act: {sorted(quoted_ch)}')
        for k, chapter in ch.items():
            v = out.get(k)
            if isinstance(v, tuple):
                files[k] = new_article(k.upper().lstrip('0'), v[0], P9, chapter, v[1])
                continue
            a = v or A(k)
            h = a.b[0].split('\n')
            if h[1] != P9 or len(h) != 2:
                sys.exit(f'article {k}: unexpected heading block')
            a.b[0] = '\n'.join(h + [f'Chapter: {chapter}'])
            out[k] = a
        for k, v in out.items():
            if k not in files:
                if isinstance(v, tuple):
                    sys.exit(f'article {k}: no chapter')
                files[k] = v.text() if isinstance(v, Art) else v
        return files

    def act19():
        out = {}
        for art, s, para, nxt in (('037e', 2, 'c', None), ('045', 3, 'e', 'f'), ('072', 5, 'c', 'd')):
            a = A(art)
            q = paras(Q(repo, 2022, 19, s))
            i, j = a.clause(1) if art == '045' else (1, len(a.b))
            i, j = a.para(para, i, j, nxt)
            if not a.b[j - 1].startswith('. Provided that'):
                sys.exit(f'article {art}: no proviso after ({para})')
            a.b[i:j] = q
            out[art] = a
        a = out['045']
        i, j = a.clause(3)
        a.b[i:j] = [deleted(3, 'Act 19 of 2022')]
        a = A('046')
        (c,) = paras(Q(repo, 2022, 19, 4))
        i, j = a.clause(4)
        i, j = a.para('c', i, j, 'd')
        a.b[i:j] = [c]
        out['046'] = a
        return {k: v.text() for k, v in out.items()}

    def act13_ss34():
        a = A('046')
        old, new = quotes(act_section(repo, 2023, 13, 3))
        n4 = sum(a.b[k].count(old) for k in range(*a.clause(4)))
        if not n4:
            sys.exit('Article 46(4): no "leave"')
        a.sub(old, new, *a.clause(4), count=n4)
        i, j = a.clause(6)
        a.sub(old, new, *a.para('b', i, j), count=1)
        b = A('148c')
        b.b.insert(b.clause(4)[1], '\n\n'.join(paras(Q(repo, 2023, 13, 4))))
        return {'046': a.text(), '148c': b.text()}

    def act35_ss24():
        q = paras(Q(repo, 2023, 35, 2))
        head, first = split_head(q[0], '22Q')
        part = '\n'.join(A('022p').b[0].split('\n')[1:])
        out = {'022q': new_article('22Q', head, part, None, [first] + q[1:])}
        a = A('021a')
        i, j = a.clause(6)
        a.b[i:j] = paras(Q(repo, 2023, 35, 4, 0))
        out['021a'] = a.text()
        a = A('037ia')
        i, j = a.clause(2)
        i, j = a.para('c', i, j)
        k = a.find('(i) ', i, j)
        a.b.insert(k + 1, '\n\n'.join(paras(Q(repo, 2023, 35, 4, 1))))
        out['037ia'] = a.text()
        return out

    def act35_s3():
        q = paras(Q(repo, 2023, 35, 3))
        head, first = split_head(q[0], '33A')
        part = '\n'.join(A('033').b[0].split('\n')[1:])
        return {'033a': new_article('33A', head, part, None, [first] + q[1:])}

    def act26():
        a = A('002')
        a.b.insert(a.clause(7)[1], '\n\n'.join(paras(Q(repo, 2023, 26, 2))))
        return {'002': a.text()}

    def act13_s2():
        a = A('009')
        old, new = quotes(act_section(repo, 2023, 13, 2))
        i, j = a.clause(6)
        i, j = a.para('b', i, j)
        if a.b[i:j][0].count(old) != 1:
            sys.exit('Article 9(6)(b): "drugs" not found once')
        a.b[i] = a.b[i].replace(old, old + new, 1)
        return {'009': a.text()}

    def act31():
        out = {}
        for art, s, para, cl in (('106', 2, 'd', 1), ('110d', 3, 'b', 6), ('111c', 4, 'd', None),
                                 ('111k', 5, 'd', None)):
            a = A(art)
            orr, ins = quotes(act_section(repo, 2024, 31, s))
            i, j = a.clause(cl) if cl else (1, len(a.b))
            k = a.find(f'({para}) ', i, j)
            if not a.b[k].endswith('; ' + orr):
                sys.exit(f'article {art}: ({para}) does not end with "; or"')
            a.b[k] = a.b[k][:-len(' ' + orr)]
            a.b.insert(k + 1, ins)
            out[art] = a.text()
        return out

    return [
        ('2022-01-31', (2021, 32), act32, 'Articles 2, 96, 102 to 104, 108, 110, 110D, 111 to 111Q, 112 to 115, '
         '119, 142, 144, 148F and the First Schedule: Judicial Service Commission and new Chapters of Part 9',
         'In-force-basis: the Act came into operation in two stages, 14 and 31 January 2022 (Singapore Statutes '
         'Online version dates); dated the later day\nPartial: all of the Act except section 3 (applied earlier) '
         'and section 26 (transitional)\nHeading-source: the new heading of Article 104 (section 8(b)) is from the '
         'Acts Supplement PDF; the text held under acts-as-passed/ lacks it'),
        ('2022-05-27', (2022, 19), act19, 'Articles 37E, 45, 46 and 72: disqualification for convictions',
         'In-force-basis: first published in the Gazette 27 May 2022; no commencement provision'),
        ('2023-04-24', (2023, 13), act13_ss34, 'Article 46 ("permission" for "leave") and Article 148C(5) and (6)',
         'In-force-basis: first published in the Gazette 24 April 2023; section 2 commenced later\n'
         'Partial: sections 3 and 4'),
        ('2023-09-14', (2023, 35), act35_ss24, 'new Article 22Q, Article 21A(6) and Article 37IA(2)(c)(ia)',
         'In-force-basis: section 1(2) of the Act (deemed in operation 14 September 2023)\nPartial: sections 2 and 4'),
        ('2023-11-24', (2023, 35), act35_s3, 'new Article 33A: Ministers may perform foreign and international '
         'functions', 'In-force-basis: first published in the Gazette 24 November 2023\nPartial: section 3'),
        ('2023-12-01', (2023, 26), act26, 'Article 2(7A) and (7B): oaths taken by video link',
         'In-force-basis: Singapore Statutes Online annotation "wef 01/12/2023"'),
        ('2024-06-01', (2023, 13), act13_s2, 'Article 9(6)(b): psychoactive substances',
         'In-force-basis: Singapore Statutes Online version date\nPartial: section 2'),
        ('2024-12-09', (2024, 31), act31, 'Articles 106(1), 110D(6), 111C and 111K: platform work associations',
         'In-force-basis: Singapore Statutes Online version date'),
    ]

SSO_ACT5 = 'https://sso.agc.gov.sg/Acts-Supp/5-1991/'
SSO_CONS = 'https://sso.agc.gov.sg/Act/CONS1963?ValidDate=20260915'
ACT5_COMMENCEMENT = ('Date of Commencement: 1st February 1991 Sections 7 and 16 Date of Commencement: 30th November '
                     '1991 Sections 2, 4, 5, 6, 8 to 15 and 17 to 26')
ACT5_S3 = ('(2A) Unless the President, acting in his discretion, otherwise directs the Speaker in writing, a Bill '
           'seeking to amend this clause, Articles 17 to 22, 22A to 22O, 35, 65, 66, 69, 70, 93A, 94, 95, 105, 107, '
           '110A, 110B, 151 or any provision in Part IV or XI shall not be passed by Parliament unless it has been '
           'supported at a national referendum by not less than two-thirds of the total number of votes cast by the '
           'electors registered under the Parliamentary Elections Act (Cap. 218).')


def act5_page_text(saved=None):
    """Act 5 of 1991 as published in Singapore Statutes Online (Acts Supplement), tags stripped. `saved` is a
    copy of that page saved earlier (the site sometimes answers automated requests with an empty challenge page)."""
    import html
    import urllib.request
    if saved:
        return _clean(html.unescape(re.sub(r'<[^>]+>', ' ', Path(saved).read_text(encoding='utf-8'))))
    req = urllib.request.Request(SSO_ACT5, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
                                                 'Accept-Language': 'en'})
    t = urllib.request.urlopen(req, timeout=90).read().decode('utf-8')
    return _clean(html.unescape(re.sub(r'<[^>]+>', ' ', t)))


def _clean(t):
    t = re.sub(r'\s+', ' ', t.replace('\u201c', '"').replace('\u201d', '"'))
    return re.sub(r' ([,.)])', r'\1', re.sub(r'\( ', '(', t))


def notes(repo, dry_run, saved=None):
    """Writes notes.json: Article 5(2A), inserted by section 3 of Act 5 of 1991, never brought into operation.
    Checks, against Singapore Statutes Online, the section 3 wording and the Act's commencement notes (which list
    every section but 1 and 3), and that the held current text of Article 5 has no clause (2A)."""
    import json
    t = act5_page_text(saved)
    checks = [ACT5_COMMENCEMENT in t, ACT5_S3 in t,
              '(2A)' not in (repo / C / 'article-005.md').read_text(encoding='utf-8')]
    print(f'{sum(checks)}/{len(checks)} match')
    if not all(checks):
        sys.exit('source check failed')
    data = {'status': [{
        'provision': 'Article 5(2A)', 'state': 'not-in-force',
        'by': 'Constitution of the Republic of Singapore (Amendment) Act 1991 (No. 5 of 1991), section 3',
        'date': '1991-01-18', 'source': SSO_ACT5,
        'text': ACT5_S3,
        'basis': ('Act 5 of 1991 s. 1(2) lets different provisions commence on different dates; its commencement '
                  'notes name sections 7 and 16 (1 February 1991) and sections 2, 4, 5, 6, 8 to 15 and 17 to 26 '
                  '(30 November 1991), not section 3; the consolidation in force from 15 September 2026 '
                  f'({SSO_CONS}) prints Article 5 without a clause (2A). Date is the date of assent.')}],
        'notes': [{'provision': 'Article 5(2A)', 'note': ACT5_COMMENCEMENT, 'source': SSO_ACT5}]}
    (repo / C / 'notes.json').write_bytes((json.dumps(data, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))
    readme = repo / C / 'README.md'
    line = ('- `notes.json`: status notes; Article 5(2A) (inserted by section 3 of Act 5 of 1991) has never been '
            'brought into operation (Singapore Statutes Online).\n')
    old = readme.read_text(encoding='utf-8') if readme.exists() else (
        '# Constitution of the Republic of Singapore: notes\n\n')
    if line not in old:
        readme.write_bytes((old + line).encode('utf-8'))
    if dry_run:
        return
    git(repo, 'add', f'{C}/notes.json', f'{C}/README.md', 'tools/constitution/append.py')
    msg = ('Constitution of the Republic of Singapore: status note, Article 5(2A) not in operation\n\n'
           'Section 3 of the Constitution of the Republic of Singapore (Amendment) Act 1991 (Act 5 of 1991) inserted '
           'Article 5(2A); the Act\'s commencement notes leave section 3 out and the current consolidation has no '
           'clause (2A).\n\nKind: documentation\nIn-force: 2026-09-15\n'
           f'Source: {SSO_ACT5}\nSource: {SSO_CONS}\n')
    env = dict(os.environ, GIT_AUTHOR_NAME='Singapore Statutes Online', GIT_AUTHOR_EMAIL='sso@agc.gov.sg.invalid',
               GIT_AUTHOR_DATE='2026-09-15T12:00:00+08:00',
               GIT_COMMITTER_DATE=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S+00:00'))
    git(repo, '-c', 'user.name=Lexifina', '-c', 'user.email=singapore-law@lexifina.com', 'commit', '-q', '-m', msg,
        env=env)
    print(git(repo, 'rev-parse', 'HEAD'))


def git(repo, *a, env=None):
    return subprocess.run(['git', '-C', str(repo), *a], check=True, capture_output=True, text=True,
                          env=env).stdout.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', required=True, type=Path)
    ap.add_argument('--part', type=int, choices=(1, 2), default=2)
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--notes', action='store_true', help='write notes.json (status notes) instead of amendments')
    ap.add_argument('--source', help='with --notes: a saved copy of the Act 5 of 1991 page instead of fetching it')
    a = ap.parse_args()
    if a.notes:
        return notes(a.repo, a.dry_run, a.source)
    if a.part == 1 and 'Institution of marriage' in (a.repo / C / 'article-156.md').read_text(encoding='utf-8'):
        sys.exit('main already holds Article 156 (2022)')
    if a.part == 2 and (a.repo / C / 'article-111b.md').exists():
        sys.exit('main already holds Article 111B (2022)')
    fname = lambda k: f'{k}.md' if k.startswith('schedule') else f'article-{k}.md'
    for i, (day, (y, n), fn, what, extra) in enumerate(steps(a.repo) if a.part == 1 else steps2(a.repo)):
        title, src, assent = ACTS[(y, n)]
        files = fn()
        if a.dry_run:
            for k, v in files.items():
                (a.repo / C / fname(k)).write_bytes(v.encode('utf-8'))
            print(day, ' '.join(sorted(files)))
            continue
        for k, v in files.items():
            (a.repo / C / fname(k)).write_bytes(v.encode('utf-8'))
        paths = [f'{C}/{fname(k)}' for k in files]
        if i == 0:
            paths.append('tools/constitution/append.py')
        git(a.repo, 'add', *paths)
        msg = (f'Constitution of the Republic of Singapore: {what} ({title}, Act {n} of {y}), in force {day}\n\n'
               f'Amended by {title} (Act {n} of {y}), assented to {assent}. The wording is the Act\'s own, from '
               f'the Acts Supplement as held under acts-as-passed/.\n\n'
               f'Kind: constitution\nIn-force: {day}\n{extra}\nAmended-by: Act {n} of {y}\nSource: {src}\n')
        env = dict(os.environ, GIT_AUTHOR_NAME=f'Act {n} of {y}', GIT_AUTHOR_EMAIL=f'act-{y}-{n}@egazette.gov.sg.invalid',
                   GIT_AUTHOR_DATE=f'{day}T12:00:00+08:00',
                   GIT_COMMITTER_DATE=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S+00:00'))
        git(a.repo, '-c', 'user.name=Lexifina', '-c', 'user.email=singapore-law@lexifina.com', 'commit', '-q', '-m',
            msg, env=env)
        print(day, git(a.repo, 'rev-parse', 'HEAD'))


if __name__ == '__main__':
    main()
