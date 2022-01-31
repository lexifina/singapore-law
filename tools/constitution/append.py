"""Appends four amendments to the Constitution of the Republic of Singapore (append-only: four new commits on main).

    python -X utf8 append.py --repo DIR [--dry-run]

acts/constitution-of-the-republic-of-singapore/ holds the 2020 Revised Edition (in operation 31 December 2021). This
script applies, from the Acts as passed that the repository already holds under acts-as-passed/ (the Government
Gazette's Acts Supplement), the amendments to Articles 2, 21A, 22, 22I and 156, one commit per in-force day:

  2022-01-31  Act 32 of 2021, section 3 only: Article 22(1)(fa) replaced by (fa) and (fb). The Act came into
              operation in two stages (14 and 31 January 2022, Singapore Statutes Online's version dates); the commit
              takes the later day, when all of it was in operation. Its other sections are not applied here.
  2022-10-28  Act 25 of 2022: Article 22(k), Digital and Intelligence Service.
  2023-01-03  Act 40 of 2022: new Article 156 (institution of marriage), replacing "[Omitted]".
  2026-09-15  Act 9 of 2025: Articles 2(1), 21A(2)(a)(iv), 22(d) and 22I (Presidential Council for Racial and
              Religious Harmony).

Every new wording is taken from the Act's own quoted text and checked to appear in it. Commits are dated noon
Asia/Singapore on the in-force day, committer Lexifina, with In-force, Source and Kind trailers. Not applied (open):
the rest of Act 32 of 2021 and Acts 19 of 2022, 13 of 2023, 26 of 2023, 35 of 2023 and 31 of 2024.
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


def git(repo, *a, env=None):
    return subprocess.run(['git', '-C', str(repo), *a], check=True, capture_output=True, text=True,
                          env=env).stdout.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', required=True, type=Path)
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    if 'Institution of marriage' in (a.repo / C / 'article-156.md').read_text(encoding='utf-8'):
        sys.exit('main already holds Article 156 (2022)')
    for i, (day, (y, n), fn, what, extra) in enumerate(steps(a.repo)):
        title, src, assent = ACTS[(y, n)]
        files = fn()
        if a.dry_run:
            for k, v in files.items():
                print(f'== {day} article-{k}.md\n{v[:400]}')
            continue
        for k, v in files.items():
            (a.repo / C / f'article-{k}.md').write_bytes(v.encode('utf-8'))
        paths = [f'{C}/article-{k}.md' for k in files]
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
