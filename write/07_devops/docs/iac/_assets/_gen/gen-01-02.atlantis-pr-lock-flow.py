#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence
"""Atlantis PR 기반 IaC GitOps — PR plan · 디렉토리 Lock · 경합 PR 차단 · apply 후 자동 머지 시퀀스.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
본문 근거: 01-02.Atlantis·IaC PR GitOps와 드리프트 제어.md §2.
공식 근거: Atlantis Docs (How Atlantis Works · Locking · Command Requirements · Policy Checking · Automerging).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 912
assert W % 4 == 0 and H % 4 == 0


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


class AtlantisSeq(Seq):
    """4개 참여자 레인을 4px 격자에 맞추고 한글은 KR 13px(1.35%), ASCII 식별자는 MONO 12px 로 구분한다."""

    def lanes(self, names, y0=96, lane_w=184):
        self.LX = {}
        centers = [112, 348, 584, 820]
        for x, (nm, sub) in zip(centers, names):
            self.LX[nm] = x
            self.box(x - lane_w // 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            sz_n = 13 if has_kr(nm) else 13
            self.t(x, y0 + 20, nm, sz_n, INK, KR if has_kr(nm) else MONO, "middle", 600)
            sz_s = 13 if has_kr(sub) else 12
            self.t(x, y0 + 39, sub, sz_s, MUTED, KR if has_kr(sub) else MONO)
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
        self.path(f"M {x1 + 5 * sgn} {y} L {x2 - 5 * sgn} {y}", c, 1.5, m=mk, dash=dash)
        mx = label_x if label_x is not None else (x1 + x2) // 2
        lsz = 13 if has_kr(label) else 12
        self.t(mx, y - 10, label, lsz, c, KR if has_kr(label) else MONO, "middle", 600)
        if sub:
            ssz = 13 if has_kr(sub) else 12
            self.t(mx, y + 18, sub, ssz, MUTED, KR if has_kr(sub) else MONO)

    def state(self, a, txt, y, c):
        x = self.LX[a]
        is_kr = has_kr(txt)
        sz = 13 if is_kr else 12
        w = int(sum(sz if "가" <= ch <= "힣" else sz * 0.64 for ch in str(txt)) + 24)
        w = (w + 3) // 4 * 4
        # 불투명 PAPER 바탕을 깔아 뒤쪽 라이프라인 점선이 글자에 비치지 않게 한다
        self.o.append(
            f'<rect x="{x - w // 2}" y="{y - 12}" width="{w}" height="24" rx="4" fill="{PAPER}"/>'
        )
        self.o.append(
            f'<rect x="{x - w // 2}" y="{y - 12}" width="{w}" height="24" rx="4" '
            f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
        )
        self.t(x, y + 4, txt, sz, c, KR if is_kr else MONO, "middle", 600)

    def opt_frame(self, x, y, w, h, guard):
        self.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" '
            f'fill="{INK}0A" stroke="{BAD}66" stroke-width="1"/>'
        )
        self.o.append(
            f'<rect x="{x}" y="{y}" width="44" height="18" rx="2" '
            f'fill="{PAPER}" stroke="{BAD}66" stroke-width="1"/>'
        )
        self.t(x + 22, y + 12, "OPT", 8, BAD, MONO, "middle", 600)
        # 가드 라벨은 좌측 라이프라인(x+20)에서 16px 이상 오른쪽에 배치
        gsz = 13 if has_kr(guard) else 11
        self.t(x + 44, y + 28, guard, gsz, BAD, KR if has_kr(guard) else MONO, "start", 600)


d = AtlantisSeq(
    W,
    H,
    "IAC GITOPS · 01-02 · SEQUENCE",
    "Atlantis PR plan · Lock · apply · 머지 흐름",
    "PR #101 이 prod/vpc 디렉토리를 변경하면 Git Webhook 을 받은 Atlantis 가 디렉토리·워크스페이스 락을 획득하고 "
    "terraform plan 과 conftest 정책 검사를 실행해 PR 코멘트로 보고한다. 락 점유 중 PR #102 가 같은 prod/vpc 를 "
    "변경하면 OPT 분기에서 락 충돌로 차단된다. 리뷰어 승인과 atlantis apply 요청 뒤 저장된 plan 이 Cloud API 에 "
    "반영되면 PR #101 자동 머지와 락 해제로 종료된다.",
    lead="PR #101 이 prod/vpc 락을 잡은 동안 경합 PR #102 는 차단되고, 승인·apply 후 자동 머지와 락 해제로 끝납니다",
)

d.lanes(
    [
        ("개발자 · 리뷰어", "PR #101 · #102"),
        ("Git · Webhook", "PR · Branch Rule"),
        ("Atlantis", "Lock · plan · OPA"),
        ("Cloud API", "Infra · State"),
    ],
    y0=96,
    lane_w=184,
)
d.rails(852)

# 활성 구간 막대 (state 칩 y=264, 828 와 겹치지 않게 y 분리)
d.act("Git · Webhook", 172, 232, INFO)
d.act("Atlantis", 216, 244, INFO)
d.act("Atlantis", 288, 360, INFO)
d.act("Cloud API", 300, 324, INFO)
d.act("Git · Webhook", 452, 548, BAD)
d.act("Atlantis", 488, 548, BAD)
d.act("Git · Webhook", 596, 652, INFO)
d.act("Atlantis", 636, 796, ACC)
d.act("Cloud API", 680, 752, ACC)
d.act("Git · Webhook", 780, 800, OK)

# 1~4. PR #101 열기 → Webhook → Lock 획득 → plan · conftest → 코멘트
d.msg("개발자 · 리뷰어", "Git · Webhook", "PR #101 open", 180, c=INFO, mk="info", sub="prod/vpc 변경")
d.msg("Git · Webhook", "Atlantis", "Webhook (#101)", 224, c=INFO, mk="info", sub="autoplan 트리거")
d.state("Atlantis", "LOCK: prod/vpc (#101)", 264, WARN)
d.msg("Atlantis", "Cloud API", "terraform plan", 308, c=INFO, mk="info", sub="State 읽기 · diff")
d.msg("Atlantis", "Git · Webhook", "plan 코멘트", 352, c=OK, mk="ok", dash="5 4", sub="conftest PASS")

# OPT 결합 프래그먼트: Lock 점유 중 경합 PR #102 차단 (참여 레인 0..2 만 감쌈)
d.opt_frame(92, 392, 520, 176, "[경합: PR #102 · 동일 prod/vpc]")
d.msg("개발자 · 리뷰어", "Git · Webhook", "PR #102 open", 460, c=BAD, mk="bad", sub="prod/vpc 수정")
d.msg("Git · Webhook", "Atlantis", "Webhook (#102)", 496, c=BAD, mk="bad")
d.msg("Atlantis", "Git · Webhook", "Lock 충돌 차단", 536, c=BAD, mk="bad", dash="5 4", sub="#101 점유 중")

# 8~12. 리뷰어 승인 + apply 요청 → 저장 plan 적용(Focal) → 자동 머지 + Lock 해제
d.msg("개발자 · 리뷰어", "Git · Webhook", "Approve · atlantis apply", 604, c=OK, mk="ok")
d.msg("Git · Webhook", "Atlantis", "게이트 통과", 644, c=INFO, mk="info", sub="approved · mergeable")
d.msg("Atlantis", "Cloud API", "terraform apply", 688, c=ACC, mk="acc", sub="저장 plan 적용")
d.msg("Cloud API", "Atlantis", "반영 완료 · State 갱신", 744, c=OK, mk="ok", dash="5 4")
d.msg("Atlantis", "Git · Webhook", "PR #101 자동 머지", 788, c=OK, mk="ok")
d.state("Atlantis", "UNLOCK: prod/vpc", 828, OK)

LEG_Y = 868
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("정상 · 해제", OK),
        ("요청 · 계획", INFO),
        ("Lock 점유", WARN),
        ("Lock 차단", BAD),
        ("저장 plan 적용", ACC),
    ],
)

out_path = ASSETS / "01-02.atlantis-pr-lock-flow.svg"
d.save(str(out_path))
print("ok", out_path.name, W, H)
