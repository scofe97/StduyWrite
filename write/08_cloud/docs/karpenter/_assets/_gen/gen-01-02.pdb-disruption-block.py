#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence
"""PDB 설정에 따른 Karpenter Eviction 차단(429)과 정상 허용(200) 시퀀스.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import Seq, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import Seq, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 640
LANE_Y = 96
LANE_H = 48
LANE_W = 168
RAIL_BOT = 568

FX, FY, FW, FH = 44, 164, 888, 404
DIV_Y = 364
LEG_Y = 596

assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


class KrSeq(Seq):
    """Seq 의 한글 폰트 분기와 활성화 막대·결합 프래그먼트를 지원하는 서브클래스."""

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
            f'<rect x="{cx - 4}" y="{y1}" width="8" height="{y2 - y1}" '
            f'fill="{INK}10" stroke="{MUTED}" stroke-width="0.8"/>'
        )

    def guard(self, x, y, txt, c):
        # 점선 생명선이 가드 텍스트 뒤를 관통하지 않도록 배경 캡슐을 깐다.
        tw = int(len(txt) * 7.2) + 18
        self.o.append(
            f'<rect x="{x}" y="{y - 12}" width="{tw}" height="20" rx="3" '
            f'fill="{PAPER}" stroke="{c}66" stroke-width="0.8"/>'
        )
        self.t(x + 9, y + 2, txt, 11, c, MONO, "start", 600)

    def call(self, a, b, label, y, c=INFO, mk="info", dash=None, sw=1.5, lx=None):
        x1, x2 = self.LX[a], self.LX[b]
        d_dir = 1 if x2 > x1 else -1
        self.path(f"M {x1 + 6 * d_dir} {y} L {x2 - 8 * d_dir} {y}", c, sw, m=mk, dash=dash)
        mx = lx if lx is not None else (x1 + x2) // 2
        kr = has_kr(label)
        sz = 13 if kr else 11
        self.t(mx, y - 10, label, sz, c, KR if kr else MONO, "middle", 600)

    def badge(self, name, txt, y, c):
        cx = self.LX[name]
        kr = has_kr(txt)
        sz = 13 if kr else 11
        w = int(sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in txt)) + 20
        self.o.append(
            f'<rect x="{cx - w // 2}" y="{y - 12}" width="{w}" height="24" rx="4" '
            f'fill="{PAPER}" stroke="{c}" stroke-width="1.1"/>'
        )
        self.o.append(
            f'<rect x="{cx - w // 2}" y="{y - 12}" width="{w}" height="24" rx="4" '
            f'fill="{c}18" stroke="none"/>'
        )
        self.t(cx, y + 4, txt, sz, c, KR if kr else MONO, "middle", 600)


d = KrSeq(
    W,
    H,
    "SEQUENCE · PDB EVICTION BLOCK VS ALLOW",
    "PDB 설정에 따른 Eviction 차단과 허용",
    "replicas=1·minAvailable=1(allowed=0)이면 API Server 가 429 Too Many Requests 를 반환해 "
    "Karpenter 가 재시도를 반복하고 Node A 가 영구 유지됩니다. 반면 replicas=2·minAvailable=1(allowed=1)이면 "
    "200 OK 로 축출이 승인되어 Pod 1 이 타 노드로 재배치되고 Node A 가 종료됩니다.",
    lead="replicas=1 · minAvailable=1 은 429 로 Node A 가 영구 유지되고, replicas=2 는 200 OK 로 정상 종료합니다",
)

# 1. 참여자 4명과 생명선
d.actors(
    [
        ("Karpenter", "Drain", 128),
        ("API Server", "Eviction", 368),
        ("PDB", "policy/v1", 608),
        ("Node A", "Pod 1", 848),
    ]
)
d.rails(RAIL_BOT)

# 2. ALT 결합 프래그먼트 (차단 vs 허용 2구간)
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" '
    f'fill="{INK}08" stroke="{INK}38" stroke-width="1"/>'
)
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="44" height="20" rx="2" '
    f'fill="{PAPER}" stroke="{INK}38" stroke-width="1"/>'
)
d.t(FX + 22, FY + 14, "ALT", 10, MUTED, MONO, "middle", 600)

# 상단 구간 가드: 차단 케이스 (생명선 가림 방지 캡슐)
d.guard(FX + 56, FY + 16, "replicas=1 · minAvailable=1 -> allowed=0", BAD)

# 활성화 막대 (상단)
d.act("Karpenter", 208, 320)
d.act("API Server", 212, 316)
d.act("PDB", 244, 284)

# 상단 메시지 4건
d.call("Karpenter", "API Server", "POST .../pod-1/eviction", 216, INFO, "info")
d.call("API Server", "PDB", "PDB 확인", 248, INFO, "info")
d.call("PDB", "API Server", "거부 (0)", 280, BAD, "bad", dash="5 3")
d.call("API Server", "Karpenter", "429 Too Many Requests", 312, BAD, "bad", dash="5 3")

# 상단 결과 상태 칩
d.badge("Karpenter", "재시도", 340, WARN)
d.badge("Node A", "Node A 유지", 340, BAD)

# ALT 구분선
d.line(FX + 8, DIV_Y, FX + FW - 8, DIV_Y, f"{INK}38", 1.0, dash="5 4")

# 하단 구간 가드: 정상 케이스 (생명선 가림 방지 캡슐)
d.guard(FX + 16, DIV_Y + 20, "replicas=2 · minAvailable=1 -> allowed=1", OK)

# 활성화 막대 (하단)
d.act("Karpenter", 408, 532)
d.act("API Server", 412, 504)
d.act("PDB", 440, 476)

# 하단 메시지 5건 (유일한 Coral Focal: 200 OK)
d.call("Karpenter", "API Server", "POST .../pod-1/eviction", 416, INFO, "info")
d.call("API Server", "PDB", "PDB 확인", 444, INFO, "info")
d.call("PDB", "API Server", "허용 (1)", 472, OK, "ok", dash="5 3")
d.call("API Server", "Karpenter", "200 OK", 500, ACC, "acc", sw=1.8)
d.call("Karpenter", "Node A", "재배치 · Drain", 528, OK, "ok", lx=488)

# 하단 결과 상태 칩
d.badge("Node A", "Node A 종료", 552, OK)

# 3. 범례
d.legend(
    LEG_Y,
    [
        ("Eviction 요청", INFO),
        ("429 차단·유지", BAD),
        ("재시도 대기", WARN),
        ("200 축출 승인", ACC),
        ("재배치·종료", OK),
    ],
)

out = ASSETS / "01-02.pdb-disruption-block.svg"
d.save(str(out))
print(f"wrote {out.name}")
