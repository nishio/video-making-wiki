#!/usr/bin/env python3
"""新しい log entry を `wiki/log/` に **atomic** に追加する（log.md に手で prepend しない）。

使い方（時刻は書かない。この道具が時計を見て入れる）:
    python3 scripts/log_add.py '## file back | summary
    - body line
    - body line'

見出しに時刻を書いても使わず、いまの時刻（JST）に置き換える。AI が見当で時刻を書き、
実際より先の時刻が残り続けたため。
過去の出来事を後から記録するときだけ、時刻を明示する:
    python3 scripts/log_add.py --at '2026-06-24 00:44' - < entry.txt

1 entry = 1 ファイルになるので、並行 session の entry と git で絶対に絡まない
（commit-isolation の hunk 外科手術が消える）。stdin からも受け取れる:
    python3 scripts/log_add.py - < entry.txt

背景: 構造的負債は全部atomic単位をshared Markdownに通したartifact-20260624
"""
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import log_lib  # noqa: E402

WIKI = Path(__file__).resolve().parent.parent / "wiki"


JST = timezone(timedelta(hours=9))
# `## [時刻] op | ...` と `## op | ...` の両方を受ける
HEAD_RE = re.compile(r"\A\s*##[ \t]*(?:\[([^\]\n]*)\][ \t]*)?(?=[^|\n]*\|)")


def stamp(text: str, at=None, now=None):
    """見出しの時刻を at（無ければいまの時刻）にした text と、捨てた時刻（無ければ None）を返す。"""
    now = now or datetime.now(JST).replace(tzinfo=None)
    if at:
        when = datetime.strptime(at, "%Y-%m-%d %H:%M")
        if when > now:
            raise ValueError(f"--at が未来です: {at}（いまは {now:%Y-%m-%d %H:%M}）")
        ts = at
    else:
        ts = f"{now:%Y-%m-%d %H:%M}"
    m = HEAD_RE.match(text)
    if not m:
        raise ValueError("entry は '## op | 概要' で始める必要があります")
    written = m.group(1)
    return f"## [{ts}] " + text[m.end():], written if written and written != ts else None


def main() -> int:
    args, at = sys.argv[1:], None
    if args[:1] == ["--at"] and len(args) >= 2:
        at, args = args[1], args[2:]
    if len(args) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    text = sys.stdin.read() if args[0] == "-" else args[0]
    if not text.strip():
        print("empty entry", file=sys.stderr)
        return 2
    try:
        text, dropped = stamp(text, at)
        path = log_lib.add_entry(WIKI, text)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    if dropped:
        print(f"見出しの時刻 [{dropped}] は使わず、時計の時刻を入れた（過去の出来事なら --at）", file=sys.stderr)
    print(f"wrote {path.relative_to(WIKI.parent)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
