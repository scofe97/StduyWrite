#!/usr/bin/env python3
# 사실 출처: OpenSSH PROTOCOL.certkeys (V_9_9_P1), NIST SP 800-53 Rev.5 (AC-2, AC-6, AU-2, AU-12), Teleport / HashiCorp Boundary Docs, lampson-lab 06-01
# 타입 스펙: type-sequence
"""운영자 JIT 승인·단명 SSH 인증서 발급·세션 레코딩·TTL 만료 자동 회수 시퀀스."""
import importlib.util
import os
import sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
if not os.path.exists(os.path.join(ASSETS, "dd.py")):
    _p = Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    if _p.exists():
        _spec = importlib.util.spec_from_file_location("dd", _p)
        _mod = importlib.util.module_from_spec(_spec)
        _spec.loader.exec_module(_mod)
        sys.modules["dd"] = _mod

from dd import Seq, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 984, 776
assert W % 4 == 0 and H % 4 == 0


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


class KrSeq(Seq):
    """한글 13px KR 스택(13/984=1.32%), ASCII 11px MONO 스택을 구분해 그린다."""

    def add_open_marker(self):
        # 비동기 로그 전송용 open 화살표 마커 추가
        marker = (
            f'<marker id="open-info" viewBox="0 0 8 8" refX="7" refY="4" '
            f'markerWidth="7" markerHeight="7" orient="auto">'
            f'<polyline points="1 1, 7 4, 1 7" fill="none" stroke="{INFO}" stroke-width="1.3"/>'
            f"</marker>"
        )
        idx = self.o.index("</defs>")
        self.o.insert(idx, marker)

    def lanes(self, names, y0=100, lane_w=160):
        self.LX = {}
        xs = [112, 300, 492, 684, 872]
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

    def state_kr(self, lane, txt, y, c):
        x = self.LX[lane]
        kr = has_kr(txt)
        w = len(txt) * (13.0 if kr else 7.2) + 20
        self.o.append(
            f'<rect x="{x - w / 2}" y="{y - 12}" width="{w}" height="24" rx="9" '
            f'fill="{PAPER}" stroke="{c}" stroke-width="1.1"/>'
        )
        self.t(x, y + 5, txt, 13 if kr else 11, c, KR if kr else MONO, "middle", 600)


d = KrSeq(
    W,
    H,
    "PAM · JIT · SHORT-LIVED SSH CERTIFICATE",
    "JIT 승인과 단명 SSH 인증서·세션 감사 흐름",
    "운영자가 장애 티켓을 근거로 PAM·SSH CA에 JIT 접근을 요청하고 IdP·승인자의 MFA 검증과 기간 한정 승인을 거치면, CA가 30분 TTL 단명 SSH 인증서를 발급한다. 운영자는 PAM 프록시를 통해 운영 호스트에 접속해 TrustedUserCAKeys와 Principal 검증을 통과하고, 세션 PTY와 명령은 감사 저장소로 비동기 기록된다. 30분 뒤 인증서가 만료되면 재접속 요청은 PAM을 거쳐 운영 호스트에서 거부되고 거부 응답도 PAM을 거쳐 돌아오며, 기존 세션은 상한 정책으로 종료된다.",
    lead="상시 고정 키 대신 요청·승인·단명 서명·세션 녹화·자동 만료 순으로 특권 접근을 통제합니다",
)
d.add_open_marker()

# ── 1. Lifelines & Activation Bars ─────────────────────────────────────────
d.lanes(
    [
        ("운영자", "시작: 티켓 요청"),
        ("IdP·승인자", "MFA · 승인"),
        ("PAM·SSH CA", "정책 · 서명 · 프록시"),
        ("운영 호스트", "sshd · User CA"),
        ("감사 저장소", "S3 · SIEM"),
    ],
    y0=96,
    lane_w=160,
)
d.rails(704)

d.act("운영자", 172, 468, INFO)
d.act("IdP·승인자", 224, 296, WARN)
d.act("PAM·SSH CA", 176, 512, ACC)
d.act("운영 호스트", 424, 512, OK)
d.act("운영자", 564, 664, BAD)
d.act("PAM·SSH CA", 568, 664, BAD)
d.act("운영 호스트", 584, 648, BAD)

# ── 2. Phase 1: JIT 승인 & 단명 인증서 발급 (steps 1~4) ────────────────────
d.msg("운영자", "PAM·SSH CA", "1. JIT 접근 요청", 184, INFO, "info", sub="티켓 · TTL 30m", label_x=206)
d.msg("PAM·SSH CA", "IdP·승인자", "2. MFA·승인 요청", 236, WARN, "warn", sub="역할 · 사유 대조")
d.msg("IdP·승인자", "PAM·SSH CA", "3. 기간 한정 승인", 288, OK, "ok", dash="4 3", sub="30m · operator")
# FOCAL 1곳: 단명 SSH 인증서 발급 (ACC)
d.msg("PAM·SSH CA", "운영자", "4. 단명 SSH 인증서 발급", 344, ACC, "acc", sub="Valid 30m · Key ID", label_x=208)

# ── 3. Phase 2: 프록시 경유 접속 & 세션 레코딩 (steps 5~7) ─────────────────
d.msg("운영자", "PAM·SSH CA", "5. 프록시 SSH 접속", 400, OK, "ok", sub="인증서 · Serial 제시", label_x=208)
d.msg("PAM·SSH CA", "운영 호스트", "6. CA·Principal 검증", 436, OK, "ok", sub="TrustedUserCAKeys")
# 비동기 로그 전송: dashed + open arrowhead
d.msg("PAM·SSH CA", "감사 저장소", "7. 세션 녹화·명령 전송", 488, INFO, "open-info", dash="4 3", sub="PTY · Serial · WORM", label_x=778)

# ── 4. Phase 3: TTL 만료 후 자동 회수 (분할 점선으로 text-line 회피) ─────────
d.line(48, 536, 344, 536, BAD, 1.0, "6 4")
d.line(640, 536, W - 48, 536, BAD, 1.0, "6 4")
d.o.append(f'<rect x="348" y="524" width="288" height="24" rx="4" fill="{PAPER}" stroke="{BAD}" stroke-width="0.9"/>')
d.t(492, 541, "30분 경과 · Valid 만료 (자동 회수)", 13, BAD, KR, "middle", 600)

d.msg("운영자", "PAM·SSH CA", "8. 만료 인증서 재접속", 576, BAD, "bad", sub="Valid 초과", label_x=208)
d.msg("PAM·SSH CA", "운영 호스트", "8. PAM 경유 전달", 596, BAD, "bad", label_x=588)
d.msg("운영 호스트", "PAM·SSH CA", "9. 인증 거부 (expired)", 632, BAD, "bad", dash="4 3", label_x=588)
d.msg("PAM·SSH CA", "운영자", "9. 거부 전달 (expired)", 652, BAD, "bad", dash="4 3", label_x=208)

# State chip on PAM showing open session cap
d.state_kr("PAM·SSH CA", "열린 세션 상한 종료", 686, WARN)

# ── 5. Legend ──────────────────────────────────────────────────────────────
d.legend(
    728,
    [
        ("요청·감사", INFO),
        ("승인·상한", WARN),
        ("단명 인증서 (Focal)", ACC),
        ("허용 접속", OK),
        ("만료 거부", BAD),
    ],
)

out = d.save("05-01.jit-pam-flow.svg")
print("wrote", out)
