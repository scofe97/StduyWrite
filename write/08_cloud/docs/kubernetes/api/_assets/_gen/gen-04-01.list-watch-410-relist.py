#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence
"""List-Watch 초기 스냅샷·Bookmark 갱신·etcd compaction 에 따른 410 Gone 과 Relist 복구 시퀀스.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import Seq, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import Seq, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 960, 772
LANE_Y = 96
LANE_H = 48
LANE_W = 200
RAIL_BOT = 704

FX, FY, FW, FH = 64, 344, 520, 344
DIV_Y = 500
LEG_Y = 724

assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


class KrSeq(Seq):
    """Seq 서브클래스: 한글은 KR 13px, ASCII·값은 MONO 11px 로 구분하고 활성화 막대·가드를 지원한다."""

    def actors(self, specs, y0=LANE_Y, lw=LANE_W, lh=LANE_H):
        self.LX = {}
        for nm, sub, cx in specs:
            self.LX[nm] = cx
            self.box(cx - lw // 2, y0, lw, lh, PAPER2, RULE, 1.0, r=6)
            self.t(cx, y0 + 20, nm, 13, INK, KR if has_kr(nm) else MONO, "middle", 600)
            self.t(cx, y0 + 38, sub, 11, MUTED, KR if has_kr(sub) else MONO, "middle")
        self.lane_top = y0 + lh
        return self.LX

    def act(self, name, y1, y2):
        cx = self.LX[name]
        self.o.append(
            f'<rect x="{cx - 4}" y="{y1}" width="8" height="{y2 - y1}" rx="2" '
            f'fill="{INK}10" stroke="{MUTED}" stroke-width="0.8"/>'
        )

    def guard(self, x, y, txt, c):
        kr = has_kr(txt)
        sz = 13 if kr else 11
        if kr:
            tw = int(sum(sz * 0.92 if "가" <= ch <= "힣" else sz * 0.56 for ch in txt)) + 20
        else:
            tw = int(len(txt) * (sz * 0.68)) + 22
        self.o.append(
            f'<rect x="{x}" y="{y - 14}" width="{tw}" height="22" rx="3" '
            f'fill="{PAPER}" stroke="{c}66" stroke-width="0.8"/>'
        )
        self.t(x + 10, y + 2, txt, sz, c, KR if kr else MONO, "start", 600)

    def call(self, a, b, label, y, c=INFO, mk="info", dash=None, sw=1.5):
        x1, x2 = self.LX[a], self.LX[b]
        sgn = 1 if x2 > x1 else -1
        self.path(f"M {x1 + 6 * sgn} {y} L {x2 - 8 * sgn} {y}", c, sw, m=mk, dash=dash)
        mx = (x1 + x2) // 2
        kr = has_kr(label)
        sz = 13 if kr else 11
        self.t(mx, y - 10, label, sz, c, KR if kr else MONO, "middle", 600)

    def badge(self, name, txt, y, c):
        cx = self.LX[name]
        kr = has_kr(txt)
        sz = 13 if kr else 11
        w = int(sum(sz * 0.95 if "가" <= ch <= "힣" else sz * 0.62 for ch in txt)) + 22
        self.o.append(
            f'<rect x="{cx - w // 2}" y="{y - 13}" width="{w}" height="26" rx="4" '
            f'fill="{PAPER}" stroke="{c}" stroke-width="1.1"/>'
        )
        self.o.append(
            f'<rect x="{cx - w // 2}" y="{y - 13}" width="{w}" height="26" rx="4" '
            f'fill="{c}18" stroke="none"/>'
        )
        self.t(cx, y + 5, txt, sz, c, KR if kr else MONO, "middle", 600)


d = KrSeq(
    W,
    H,
    "SEQUENCE · LIST-WATCH · BOOKMARK · 410 RELIST",
    "List-Watch 프로토콜과 410 Gone Relist 복구",
    "Reflector 가 API Server 에서 LIST 로 rv=1050 스냅샷을 받은 뒤 allowWatchBookmarks=true 로 WATCH 를 엽니다. "
    "유휴 상태에서 etcd revision 이 1200 으로 올라가고 rv<1150 이 compaction 으로 폐기되면, "
    "BOOKMARK(rv=1200)를 받은 경로는 재연결에 성공하고 rv=1050 에 머문 경로는 410 Gone 후 전체 Relist 로 rv=1300 을 복구합니다.",
    lead="Bookmark 로 유휴 rv 를 갱신하면 바로 재개되고, compaction 으로 밀린 rv=1050 은 410 Gone 후 Relist 로 복구합니다",
)

# 1. 참여자 3명과 생명선 (Reflector · API Server · etcd)
d.actors(
    [
        ("Reflector", "client-go", 164),
        ("API Server", "Watch Cache", 484),
        ("etcd", "MVCC Store", 804),
    ]
)
d.rails(RAIL_BOT)

# 2. 초기 스냅샷(LIST)과 Watch 구독
d.act("Reflector", 172, 292)
d.act("API Server", 176, 248)
d.act("etcd", 204, 224)
d.act("API Server", 272, 324)
d.act("etcd", 304, 324)

d.call("Reflector", "API Server", "LIST /pods", 180, INFO, "info")
d.call("API Server", "etcd", "동기화 (rev=1050)", 212, INFO, "info")
d.call("API Server", "Reflector", "200 (rv=1050)", 240, INFO, "info", dash="5 3")
d.call("Reflector", "API Server", "WATCH rv=1050 · bookmarks", 280, INFO, "info")
d.call("etcd", "API Server", "타 리소스 (rev=1200)", 312, INFO, "info")

# 3. ALT 결합 프래그먼트 (Reflector <-> API Server 만 포함, etcd 는 바깥)
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" '
    f'fill="{INK}08" stroke="{INK}38" stroke-width="1"/>'
)
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="44" height="20" rx="2" '
    f'fill="{PAPER}" stroke="{INK}38" stroke-width="1"/>'
)
d.t(FX + 22, FY + 14, "ALT", 10, MUTED, MONO, "middle", 600)

# 상단 영역: Bookmark 수신 후 재연결 성공
d.guard(FX + 56, FY + 18, "Bookmark · rv=1200", OK)
d.act("Reflector", 392, 484)
d.act("API Server", 392, 484)

d.call("API Server", "Reflector", "BOOKMARK rv=1200", 400, OK, "ok", dash="5 3")
d.call("Reflector", "API Server", "재연결 WATCH rv=1200", 440, OK, "ok")
d.call("API Server", "Reflector", "200 · MODIFIED", 476, OK, "ok", dash="5 3")

# etcd 생명선 위 상태 배지 (ALT 바깥, 시간축 정합)
d.badge("etcd", "compaction rv<1150", 440, BAD)

# ALT 구분선
d.line(FX + 8, DIV_Y, FX + FW - 8, DIV_Y, f"{INK}38", 1.0, dash="5 4")

# 하단 영역: Bookmark 미수신 -> 410 Gone -> Relist 복구 (Focal)
d.guard(FX + 16, DIV_Y + 22, "미수신 · rv=1050", BAD)
d.act("Reflector", 544, 672)
d.act("API Server", 544, 672)

d.call("Reflector", "API Server", "재연결 WATCH rv=1050", 556, BAD, "bad")
d.call("API Server", "Reflector", "410 Gone", 592, BAD, "bad", dash="5 3")
d.call("Reflector", "API Server", "Relist (LIST)", 628, ACC, "acc", sw=1.8)
d.call("API Server", "Reflector", "200 (rv=1300)", 664, ACC, "acc", dash="5 3", sw=1.8)

# 최신 etcd revision 표시 (ALT 바깥)
d.badge("etcd", "rev=1300", 664, INFO)

# 4. 범례 (본문에 사용된 4색만 선언)
d.legend(
    LEG_Y,
    [
        ("List-Watch", INFO),
        ("Bookmark 재개", OK),
        ("Compaction·410", BAD),
        ("Relist 복구", ACC),
    ],
)

out = ASSETS / "04-01.list-watch-410-relist.svg"
d.save(str(out))
print(f"wrote {out.name}  viewBox={W}x{H}")
