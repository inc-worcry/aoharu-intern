#!/usr/bin/env python3
"""GitHub Pages（確認用コピー）に出すファイルを作る。

inc-worcry.github.io/aoharu-intern/ は本番（Xserver・FTP配信）と同じ中身の確認用コピー。
検索に載せないよう、コピーの全HTMLに noindex を入れ、canonical と既存の robots 指定を外す。
（noindex と「本番を向いた canonical」を同じページに置くと、noindex が本番側に
  当てはめられるおそれがあるため、コピー側では canonical を外す）

書き換えるのはコピー先だけ。リポジトリのファイル（＝本番に配るファイル）は変えない。

使い方: python3 pages_noindex.py <リポジトリ> <出力先>
"""
import re
import shutil
import sys
from pathlib import Path

NOINDEX = '<meta name="robots" content="noindex, nofollow">'

# github.io のコピーが本番の配信元を兼ねているフォルダ（触ると本番に noindex が付く）。
# aoharu-intern.com/pool は Pages（inc-worcry.github.io/aoharu-intern/pool/）を中継して表示している
# （2026-12-15 確認。ほかの aoharu-intern.com のパスは Xserver＝aoharu-intern.worcry.com を中継）。
PROD_ORIGIN_DIRS = ('pool/',)

HEAD_OPEN = re.compile(r'<head\b[^>]*>', re.I)
HEAD_CLOSE = re.compile(r'</head\s*>', re.I)
CANONICAL = re.compile(r'[ \t]*<link\b[^>]*\brel\s*=\s*["\']?canonical\b[^>]*>[ \t]*\r?\n?', re.I)
ROBOTS = re.compile(r'[ \t]*<meta\b[^>]*\bname\s*=\s*["\']?(?:robots|googlebot)\b[^>]*>[ \t]*\r?\n?', re.I)


def ignore(_dir, names):
    # 隠しファイル（.git .github .DS_Store .htaccess）と作業メモ（*.md）はコピーに入れない
    return [n for n in names if n.startswith('.') or n.endswith('.md')]


def add_noindex(text):
    """<head> 内の canonical と robots 指定を外し、<head> の直後に noindex を入れる。
    <head> がないファイル（Search Console の確認用ファイルなど）は None を返して触らない。"""
    m_open = HEAD_OPEN.search(text)
    if not m_open:
        return None
    m_close = HEAD_CLOSE.search(text, m_open.end())
    head_end = m_close.start() if m_close else len(text)
    head = text[m_open.end():head_end]
    head = CANONICAL.sub('', head)
    head = ROBOTS.sub('', head)
    return text[:m_open.end()] + '\n' + NOINDEX + head + text[head_end:]


def check(text):
    m_open = HEAD_OPEN.search(text)
    m_close = HEAD_CLOSE.search(text, m_open.end())
    head = text[m_open.end():m_close.start() if m_close else len(text)]
    return (head.count(NOINDEX) == 1
            and not CANONICAL.search(head)
            and len(ROBOTS.findall(head)) == 1)


def main(src, dst):
    src, dst = Path(src).resolve(), Path(dst).resolve()
    if dst == src or src in dst.parents:
        sys.exit('出力先はリポジトリの外にしてください')
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=ignore)

    changed, untouched, prod, bad = 0, [], [], []
    for f in sorted(dst.rglob('*.html')):
        rel = f.relative_to(dst).as_posix()
        if rel.startswith(PROD_ORIGIN_DIRS):
            prod.append(rel)
            continue
        # surrogateescape：UTF-8 以外のバイトが混じっていても、そのまま書き戻す
        text = f.read_bytes().decode('utf-8', errors='surrogateescape')
        out = add_noindex(text)
        if out is None:
            untouched.append(f.relative_to(dst))
            continue
        f.write_bytes(out.encode('utf-8', errors='surrogateescape'))
        changed += 1
        if not check(out):
            bad.append(f.relative_to(dst))

    print(f'noindex を入れたHTML: {changed} 件')
    for p in untouched:
        print(f'<head> がないので触らないHTML: {p}')
    for p in prod:
        print(f'本番の配信元なので触らないHTML: {p}')
    if bad:
        for p in bad:
            print(f'::error::noindex の差し込みを確認できません: {p}')
        sys.exit(1)
    if changed == 0:
        sys.exit('::error::HTMLが1件も見つかりません')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
