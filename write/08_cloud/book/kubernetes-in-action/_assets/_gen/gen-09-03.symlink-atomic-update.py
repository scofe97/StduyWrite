# 09-03 §3 — ..data 하나만 튼다
# 갱신 전후 같은 체인(개별 심링크 → ..data → 타임스탬프 디렉터리)을 같은 좌표로 두 번 그려, 바뀌는 간선 하나만 드러낸다.
# 타입 스펙: type-architecture-delta.md — Before · Changes · After 세 칸. 같은 좌표에서 REWIRED 간선 하나·ADDED·REMOVED 디렉터리 하나씩만 달라진다. HTML 메타데이터 계약은 dd 프리미티브 도식이라 적용하지 않고 변경 어휘(ADDED·REMOVED·REWIRED)와 3칸 배치만 따른다.
# 값 근거: 본문 실측(kind-k8s-lab) — 디렉터리 ..2026_08_14_17_06_20.* → ..2026_08_14_17_07_32.*, 개별 심링크 mtime 17:06 그대로.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, BAD, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO
import ddx

W, H = 960, 484
d = D(W, H, "KUBERNETES IN ACTION · 09-03",
      "링크 하나만 틀어 전부를 동시에 바꾼다",
      "갱신 전후 볼륨 구조를 같은 좌표에 두 번 그린다. app.conf·db.conf 심링크는 그대로이고 "
      "..data 가 가리키는 타임스탬프 디렉터리만 옛 것에서 새 것으로 바뀐다.",
      "kind 실측 — 수정 뒤 반영까지 약 62초")

PY, PH, PW = 100, 312, 312          # 패널 위 y · 높이 · 폭
BX = (24, 624)                       # Before · After 패널 x
LX, LW = 352, 256                    # 변경 목록 x · 폭
DIR_OLD = "..2026_08_14_17_06_20.300…"
DIR_NEW = "..2026_08_14_17_07_32.211…"


def panel(x0, label, tsdir, content, after):
    d.box(x0, PY, PW, PH, PAPER, RULE, 0.9, 8)
    d.t(x0 + 16, PY + 28, label, 13, ACC if after else SOFT, KR, "start", 600)

    # 연결선을 먼저 긋고 상자를 덮는다
    ya, yd, yt = PY + 48, PY + 144, PY + 240      # 개별 심링크 · ..data · 디렉터리 행 위쪽
    for cx in (x0 + 78, x0 + 234):
        d.path(f"M {cx} {ya+48} L {cx} {yd}", MUTED, 1.4, m="ar")
    if after:
        d.path(f"M {x0+156} {yd+48} L {x0+156} {yt}", ACC, 1.6, m="acc", dash="6 4")
        d.t(x0 + 172, yd + 76, "REWIRED", 13, ACC, MONO, "start", 600)
    else:
        d.path(f"M {x0+156} {yd+48} L {x0+156} {yt}", MUTED, 1.4, m="ar")

    # 개별 심링크 둘 — 변하지 않는 맥락이라 조용하게
    for i, name in enumerate(("app.conf", "db.conf")):
        bx = x0 + 8 + i * 156
        d.box(bx, ya, 140, 48, PAPER2, RULE, 1.0, 6)
        d.t(bx + 70, ya + 20, name, 13, INK, MONO, "middle", 600)
        d.t(bx + 70, ya + 38, "mtime 17:06" + (" 유지" if after else ""), 13, MUTED, KR)

    # ..data — 바뀌는 지점. focal 은 갱신 후 한 곳
    if after:
        d.o.append(f'<rect x="{x0+8}" y="{yd}" width="296" height="48" rx="6" '
                   f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
        d.t(x0 + 156, yd + 20, "..data", 13, ACC, MONO, "middle", 600)
        d.t(x0 + 156, yd + 38, "심링크 · 대상 전환", 13, ACC, KR)
    else:
        d.box(x0 + 8, yd, 296, 48, PAPER2, RULE, 1.0, 6)
        d.t(x0 + 156, yd + 20, "..data", 13, INK, MONO, "middle", 600)
        d.t(x0 + 156, yd + 38, "심링크", 13, MUTED, KR)

    # 타임스탬프 디렉터리 — 갱신 전은 REMOVED(점선), 갱신 후는 ADDED(실선)
    c = OK if after else BAD
    if after:
        d.box(x0 + 8, yt, 296, 56, PAPER2, c, 1.2, 6)
    else:
        d.o.append(f'<rect x="{x0+8}" y="{yt}" width="296" height="56" rx="6" '
                   f'fill="{PAPER2}" stroke="{c}" stroke-width="1.2" stroke-dasharray="5 4"/>')
    d.t(x0 + 156, yt + 24, ddx.fit(tsdir, 13, 260, "디렉터리"), 13, c, MONO, "middle", 600)
    d.t(x0 + 156, yt + 44, ddx.fit(f"app.conf · db.conf : {content}", 13, 260, "내용"), 13, INK, MONO)
    # +/− 표지: 색에 기대지 않고 모양으로도 구분
    d.o.append(f'<circle cx="{x0+288}" cy="{yt+12}" r="8" fill="{PAPER}" stroke="{c}" stroke-width="1.1"/>')
    d.t(x0 + 288, yt + 17, "+" if after else "−", 13, c, MONO, "middle", 600)


panel(BX[0], "갱신 전 · 17:06:20", DIR_OLD, "before", False)
panel(BX[1], "갱신 후 · 17:07:32", DIR_NEW, "after", True)

# 가운데 변경 목록 — 바뀐 것만 적는다
d.t(LX + LW // 2, PY + 28, "변경 목록", 13, SOFT, KR, "middle", 600)
ledger = [
    ("REWIRED", ACC, "..data", "옛 디렉터리 → 새 디렉터리", "개별 심링크는 손대지 않음"),
    ("ADDED", OK, "새 디렉터리", "..17_07_32.211…", "내용 : after"),
    ("REMOVED", BAD, "옛 디렉터리", "..17_06_20.300…", "내용 : before"),
]
for i, (word, c, obj, l2, l3) in enumerate(ledger):
    y = PY + 56 + i * 96
    if i:
        d.line(LX, y - 16, LX + LW, y - 16, RULE, 0.8)
    d.t(LX, y + 8, word, 13, c, MONO, "start", 600)
    d.t(LX + 92, y + 8, obj, 13, INK, MONO if obj.startswith("..") else KR, "start")
    d.t(LX, y + 34, l2, 13, MUTED, MONO if l2.startswith("..") else KR, "start")
    d.t(LX, y + 56, l3, 13, MUTED, MONO if l3.startswith("내용 : a") or l3.startswith("내용 : b") else KR, "start")

d.legend(440, [("REWIRED", ACC), ("ADDED", OK), ("REMOVED", BAD), ("UNCHANGED", MUTED)])
d.save("09-03.symlink-atomic-update.svg")
print("ok")
