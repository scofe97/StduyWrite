#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence
"""RDS Multi-AZ 물리 장애 자동 페일오버와 논리 삭제 사고 PITR 복구 시퀀스 비교.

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
    _p = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _p)
    _mod = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_mod)
    sys.modules["dd"] = _mod
    from dd import Seq, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 984, 852
assert W % 4 == 0 and H % 4 == 0


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


class KrSeq(Seq):
    """한글 13px KR 스택(13/984=1.32%), ASCII 11px MONO 스택을 구분해 그린다."""

    def lanes(self, names, y0=100, lane_w=164):
        self.LX = {}
        xs = [116, 304, 492, 680, 868]
        for (nm, sub), x in zip(names, xs):
            self.LX[nm] = x
            self.box(x - lane_w // 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            self.t(x, y0 + 20, nm, 13 if has_kr(nm) else 12, INK, KR if has_kr(nm) else MONO, "middle", 600)
            self.t(x, y0 + 39, sub, 13 if has_kr(sub) else 11, MUTED, KR if has_kr(sub) else MONO)
        self.lane_top = y0 + 48
        return self.LX

    def act(self, lane, y1, y2, c=MUTED):
        x = self.LX[lane]
        self.o.append(
            f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" rx="2" '
            f'fill="{INK}0F" stroke="{c}" stroke-width="0.9"/>'
        )

    def msg(self, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, label_x=None):
        x1, x2 = self.LX[a], self.LX[b]
        sgn = 1 if x2 > x1 else -1
        self.path(f"M {x1 + 8 * sgn} {y} L {x2 - 10 * sgn} {y}", c, 1.5, m=mk, dash=dash)
        mx = label_x if label_x is not None else (x1 + x2) // 2
        self.t(mx, y - 9, label, 13 if has_kr(label) else 11, c, KR if has_kr(label) else MONO, "middle", 600)
        if sub:
            self.t(mx, y + 18, sub, 13 if has_kr(sub) else 11, MUTED, KR if has_kr(sub) else MONO)

    def state(self, a, txt, y, c):
        x = self.LX[a]
        sz = 13 if has_kr(txt) else 11
        w = sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in str(txt)) + 18
        self.o.append(
            f'<rect x="{x - w / 2:.1f}" y="{y - 12}" width="{w:.1f}" height="24" rx="4" '
            f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
        )
        self.t(x, y + 5, txt, sz, c, KR if has_kr(txt) else MONO, weight=600)


d = KrSeq(
    W,
    H,
    "RDS SEQUENCE · MULTI-AZ AUTO-FAILOVER VS PITR RECOVERY",
    "RDS Multi-AZ 자동 페일오버와 논리 삭제 PITR 복구 흐름",
    "상단 ALT 구간은 AZ-a Primary 장애 시 동기 Standby 가 자동 승격하고 DNS CNAME 이 갱신되는 흐름(RPO=0, RTO 60~120초)을, "
    "하단 ALT 구간은 14:00 DROP TABLE 사고 시 03:00 스냅샷과 03:00~13:59 S3 WAL·binlog 로 신규 RDS 인스턴스를 생성해 전환하는 흐름을 보인다.",
    lead="물리 장애는 Multi-AZ 가 DNS CNAME 으로 자동 승격하지만, 논리 삭제는 즉시 복제되어 PITR 로 새 DB 를 복원해야 합니다",
)

lanes = [
    ("App · DNS", "CNAME · 연결"),
    ("Standby", "AZ-b · 동기 복제"),
    ("Primary", "AZ-a · 원본 DB"),
    ("S3 백업", "스냅샷 · 5분 로그"),
    ("신규 RDS", "PITR 복원 DB"),
]
d.lanes(lanes, y0=100, lane_w=164)
d.rails(784)

# Combined fragment ALT (상단: Multi-AZ 물리 장애 / 하단: 논리 삭제 PITR)
FX, FY, FW, FH = 28, 268, 928, 504
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" '
    f'fill="{INK}0A" stroke="{INK}38" stroke-width="1"/>'
)
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="44" height="18" rx="2" '
    f'fill="{PAPER}" stroke="{INK}38" stroke-width="1"/>'
)
d.t(FX + 22, FY + 13, "ALT", 8, MUTED, MONO, "middle", 600)

# Guard 1 & Divider & Guard 2 (레인 x=116 과 x=304 사이 빈 구간 x=132 에 배치)
d.t(132, FY + 16, "[Multi-AZ 물리 장애]", 13, OK, KR, "start", 600)
DIV_Y = 496
d.line(FX + 8, DIV_Y, FX + FW - 8, DIV_Y, f"{INK}33", 1.0, "4 3")
d.t(132, DIV_Y + 20, "[논리 삭제 · PITR]", 13, ACC, KR, "start", 600)

# Activation bars (ALT 테두리·구분선·상태 칩과 겹치지 않게 구간 분리)
d.act("Primary", 172, 248, INFO)
d.act("Standby", 176, 204, INFO)
d.act("S3 백업", 220, 248, INFO)

d.act("Standby", 384, 472, OK)
d.act("App · DNS", 396, 472, OK)

d.act("S3 백업", 628, 660, ACC)
d.act("신규 RDS", 628, 664, ACC)
d.act("신규 RDS", 720, 748, WARN)
d.act("App · DNS", 720, 748, WARN)

# 0. 평시: 동기 복제 + 일간 스냅샷/5분 WAL 아카이브
d.msg("Primary", "Standby", "동기 물리 복제", 188, INFO, "info", sub="RPO = 0")
d.msg("Primary", "S3 백업", "스냅샷 · 5분 로그", 232, INFO, "info", sub="03:00 + WAL·binlog")

# 1. 상단 ALT: Multi-AZ 물리 장애 자동 페일오버
d.state("Primary", "AZ-a 장애", 316, BAD)
d.state("Standby", "Primary 자동 승격", 356, OK)
d.msg("Standby", "App · DNS", "DNS CNAME 갱신", 408, OK, "ok", dash="4 3", sub="RTO 60~120초")
d.msg("App · DNS", "Standby", "동일 주소 재연결", 456, OK, "ok", sub="TTL 60초 이하")

# 2. 하단 ALT: 14:00 DROP TABLE 논리 삭제 → PITR 신규 인스턴스 복원
d.state("Primary", "14:00 DROP TABLE", 544, BAD)
d.msg("Primary", "Standby", "삭제도 동기 복제", 588, BAD, "bad", dash="4 3", sub="Multi-AZ 방어 불가")
d.msg("S3 백업", "신규 RDS", "03:00+로그(~13:59)", 644, ACC, "acc", sub="신규 인스턴스 복원")
d.state("신규 RDS", "원본 유지 · 검증", 692, WARN)
d.msg("App · DNS", "신규 RDS", "신규 주소 전환", 736, WARN, "warn", sub="검증 후 컷오버", label_x=210)

LEG_Y = 804
assert H - LEG_Y == 48
d.legend(
    LEG_Y,
    [
        ("평시 복제·백업", INFO),
        ("장애·삭제 전파", BAD),
        ("자동 승격·재연결", OK),
        ("PITR 복원(핵심)", ACC),
        ("검증·주소 전환", WARN),
    ],
)

out = ASSETS / "AWS DR·Multi-Region·RDS PITR.rds-pitr-failover.svg"
d.save(str(out))
print("wrote", out)
