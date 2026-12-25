#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart
"""앞단 프록시 장애와 백엔드 원본 장애의 4단계 계층 분리 진단 흐름도.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _home = pathlib.Path(str(pathlib.Path.home()).split("/.agy-homes/")[0])
    _prim = _home / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 1004
LEG_Y = 956
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def is_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


d = D(
    W,
    H,
    "PROXY · 00-01 · ISOLATION FLOWCHART",
    "앞단 프록시와 백엔드 원본 장애 분리 진단",
    "수집기 연결 실패 발생 시 1단계 systemctl cat 으로 타깃 주소를 확인하고, 2단계 양 노드 VIP 보유 여부(미바인드 시 keepalived 점검)와 "
    "ss -lntp :13100 리슨 유무를 분기한 뒤, 3단계 원본 두 대(.21·.22:3100/ready) 직결 생존 수(2대·1대·0대)와 앞단(.20:13100/ready) 응답을 "
    "대조해 원본 부분·전체 장애, 복합 장애, HAProxy 단독 장애, 수집기 측 원인을 분리하고 복구 뒤 VIP 원복까지 확인하는 흐름도.",
    lead="시작: 수집기 500·연결 거부 시 VIP·소켓 점유와 원본 생존 수별 앞단 응답 대조로 장애 계층을 분리합니다.",
)


def oval(x, y, w, h, title, sub=None, c=INFO, fill=PAPER2, sw=1.2, title_c=INK):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" '
        f'fill="{fill}" stroke="{c}" stroke-width="{sw}"/>'
    )
    if sub is None:
        d.t(x + w / 2, y + h / 2 + 5, title, 13 if is_kr(title) else 12, title_c, KR if is_kr(title) else MONO, "middle", 600)
    else:
        d.t(x + w / 2, y + 23, title, 13 if is_kr(title) else 12, title_c, KR if is_kr(title) else MONO, "middle", 600)
        d.t(x + w / 2, y + 45, sub, 13 if is_kr(sub) else 12, MUTED, KR if is_kr(sub) else MONO, "middle")


def diamond(cx, cy, hw, hh, line1, line2=None, c=INFO, fill=PAPER2, sw=1.3, title_c=INK):
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{fill}" stroke="{c}" stroke-width="{sw}"/>')
    if line2 is None:
        d.t(cx, cy + 5, line1, 13 if is_kr(line1) else 12, title_c, KR if is_kr(line1) else MONO, "middle", 600)
    else:
        d.t(cx, cy - 3, line1, 13 if is_kr(line1) else 12, title_c, KR if is_kr(line1) else MONO, "middle", 600)
        d.t(cx, cy + 16, line2, 13 if is_kr(line2) else 12, MUTED, KR if is_kr(line2) else MONO, "middle")


# 3-column symmetric geometry (W=960, all coords multiples of 4)
# Left col (origin / composite): x=20..272 (w=252, mid=146)
# Center spine:                  CX=480, box x=360..600 (w=240), diamond hw=124 -> 356..604
# Right col (VIP / HAProxy):     x=688..940 (w=252, mid=814)
LX, LW, LCX = 20, 252, 146
CX, BW, HW, HH = 480, 240, 124, 40
RX, RW, RCX = 688, 252, 814

# 1. Orthogonal connectors (drawn before shapes; zero crossings; straight lengths 48..184px, ratio 3.83 < 4)
# Center spine vertical arrows
d.arrow([(CX, 128), (CX, 176)], INFO, "info", 1.5)   # Start -> Step 1 (len=48)
d.arrow([(CX, 232), (CX, 280)], INFO, "info", 1.5)   # Step 1 -> Step 2-1 diamond (len=48)
d.arrow([(CX, 360), (CX, 408)], INFO, "info", 1.5)   # Step 2-1 (2-1a) -> Step 2-2 diamond (len=48)
d.arrow([(CX, 488), (CX, 536)], ACC, "acc", 1.5)     # Step 2-2 (2-2a) -> Step 3-1 diamond (len=48)
d.arrow([(CX, 616), (CX, 664)], OK, "ok", 1.5)       # Step 3-1 (3-1a) -> Step 3-2 diamond (len=48)
d.arrow([(CX, 744), (CX, 796)], OK, "ok", 1.5)       # Step 3-2 (3-2a) -> Healthy oval (len=52)

# Right exit from Step 2-1 (VIP absent on both nodes -> keepalived check)
d.arrow([(CX + HW, 320), (RX, 320)], WARN, "warn", 1.5, dash="5 3")  # len=84

# Right exit from Step 2-2 (:13100 absent -> HAProxy stopped suspicion)
d.arrow([(CX + HW, 448), (RX, 448)], WARN, "warn", 1.5, dash="5 3")  # len=84
# Right column: HAProxy stopped -> HAProxy fault recovery (len=192; 192/48 = 4.0)
d.arrow([(RCX, 480), (RCX, 672)], WARN, "warn", 1.4, dash="5 3")

# Left exit from Step 3-1 (3-1b: 0 or 1 origin healthy -> split by origin survival count)
d.arrow([(CX - HW, 576), (LCX, 576), (LCX, 620)], BAD, "bad", 1.5, dash="5 3")
# Left 3-1b down exit (1 origin healthy) -> 1-origin + front-end comparison box (len=48)
d.arrow([(LCX, 700), (LCX, 748)], BAD, "bad", 1.5)
# Left 3-1b right-down exit (0 origins healthy) -> 0-origin + front-end comparison box (multi-segment orthogonal)
d.arrow([(LCX + 126, 660), (316, 660), (316, 892), (LX + LW, 892)], BAD, "bad", 1.5, dash="5 3")

# Right exit from Step 3-2 (3-2b: front-end failed -> HAProxy fault recovery)
d.arrow([(CX + HW, 704), (RX, 704)], WARN, "warn", 1.5, dash="5 3")  # len=84
# Right column: HAProxy recovery -> Restore VIP oval (len=64)
d.arrow([(RCX, 732), (RCX, 796)], OK, "ok", 1.5)

# 2. Shapes
# Start oval (y=88..128)
oval(360, 88, BW, 40, "시작: 수집기 연결 실패", c=INFO, sw=1.2)

# Step 1 rect (y=176..232, h=56)
d.box(360, 176, BW, 56, PAPER2, INFO, 1.2)
d.t(CX, 198, "1단계: systemctl cat", 13, INK, KR, "middle", 600)
d.t(CX, 219, "타깃 192.0.2.20:13100", 12, MUTED, MONO, "middle")

# Step 2-1 diamond: VIP check on both nodes (cy=320, y=280..360)
diamond(CX, 320, HW, HH, "2-1: ip -4 addr", "VIP 보유 노드 있음?", c=INFO)

# Right terminal of Step 2-1 (2-1b): VIP unbound on both nodes (y=292..348, h=56)
oval(RX, 292, RW, 56, "VIP 미바인드 장애", "keepalived 상태·로그 점검", c=WARN, fill=f"{WARN}14", sw=1.2, title_c=WARN)

# Step 2-2 diamond: ss -lntp (:13100 LISTEN?) (cy=448, y=408..488)
diamond(CX, 448, HW, HH, "2-2: ss -lntp", ":13100 LISTEN?", c=INFO)

# Right branch of Step 2-2 (2-2b): HAProxy not listening (y=420..480, h=60)
d.tone(RX, 420, RW, 60, WARN, r=6, op="14", sw=1.2)
d.t(RCX, 444, "HAProxy 미기동 의심", 13, WARN, KR, "middle", 600)
d.t(RCX, 466, "원본 직결 확인 후 복구", 13, MUTED, KR, "middle")

# Step 3-1 diamond — focal (ACC, cy=576, y=536..616)
diamond(CX, 576, HW, HH, "3-1: .21·.22:3100", "원본 2대 모두 200?", c=ACC, fill=f"{ACC}14", sw=1.6, title_c=ACC)

# Left branch diamond (3-1b): origin survival count split (LCX=146, cy=660, y=620..700, hw=126)
diamond(LCX, 660, 126, HH, "3-1b: 생존 원본 수", "1대만 200 응답?", c=BAD, fill=f"{BAD}14", sw=1.3, title_c=BAD)

# Left box 1 (1 origin alive): compare with front-end :13100 (y=748..824, h=76)
d.tone(LX, 748, LW, 76, BAD, r=6, op="14", sw=1.2)
d.t(LCX, 770, "1대 생존 · 앞단 :13100 대조", 13, BAD, KR, "middle", 600)
d.t(LCX, 792, "앞단 200·간헐 5xx: 1대 복구", 13, INK, KR, "middle")
d.t(LCX, 814, "앞단 지속 실패: 원본·HAProxy 점검", 13, WARN, KR, "middle")

# Left box 2 (0 origins alive): compare with front-end :13100 (y=856..932, h=76)
d.tone(LX, 856, LW, 76, BAD, r=6, op="14", sw=1.2)
d.t(LCX, 878, "0대 생존 · 앞단 :13100 대조", 13, BAD, KR, "middle", 600)
d.t(LCX, 900, "앞단 5xx: 원본 풀 전체 복구", 13, INK, KR, "middle")
d.t(LCX, 922, "앞단 연결 실패(7·28): 양쪽 점검", 13, WARN, KR, "middle")

# Step 3-2 diamond: front-end :13100/ready (cy=704, y=664..744)
diamond(CX, 704, HW, HH, "3-2: .20:13100", "앞단 200 응답?", c=INFO)

# Right box: HAProxy fault confirmed & recovery/bypass (y=672..732, h=60)
d.tone(RX, 672, RW, 60, WARN, r=6, op="14", sw=1.2)
d.t(RCX, 696, "4단계: HAProxy 복구", 13, WARN, KR, "middle", 600)
d.t(RCX, 718, "검증·기동 · 지연 시 .21 우회", 13, MUTED, KR, "middle")

# Center bottom end oval: both healthy (y=796..856, h=60)
oval(360, 796, BW, 60, "프록시·원본 정상", "수집기 설정·방화벽 조사", c=OK, fill=f"{OK}14", sw=1.3, title_c=OK)

# Right bottom end oval: restore VIP after recovery (y=796..856, h=60)
oval(RX, 796, RW, 60, "복구 후 VIP 원복", "ss -tnp · HA·TLS 경로 확인", c=OK, fill=f"{OK}14", sw=1.3, title_c=OK)

# 3. Connector labels (a=예/있음, b=아니오/없음 consistent throughout)
d.t(CX + 12, 156, "1 설정 확인", 13, INFO, KR, "start", 600)
d.t(CX + 12, 260, "2-1 VIP 확인", 13, INFO, KR, "start", 600)
d.t(CX + 12, 388, "2-1a 있음", 13, INFO, KR, "start", 600)
d.t(CX + 12, 516, "2-2a 예", 13, ACC, KR, "start", 600)
d.t(CX + 12, 644, "3-1a 예 (2대)", 13, OK, KR, "start", 600)
d.t(CX + 12, 774, "3-2a 예 (200)", 13, OK, KR, "start", 600)

d.t(646, 308, "2-1b 없음", 13, WARN, KR, "middle", 600)
d.t(646, 436, "2-2b 없음", 13, WARN, KR, "middle", 600)
d.t(256, 564, "3-1b 아니오", 13, BAD, KR, "middle", 600)
d.t(LCX + 12, 728, "예 (1대)", 13, BAD, KR, "start", 600)
d.t(274, 648, "아니오 (0대)", 13, BAD, KR, "start", 600)
d.t(646, 692, "3-2b 아니오", 13, WARN, KR, "middle", 600)
d.t(RCX + 12, 766, "4 원복 검증", 13, OK, KR, "start", 600)

# 4. Legend
d.legend(
    LEG_Y,
    [
        ("조회·정상 확인", INFO),
        ("핵심 분기", ACC),
        ("정상·원복", OK),
        ("프록시·VIP 장애", WARN),
        ("원본 장애", BAD),
    ],
)

out_path = ASSETS / "00-01.proxy-vs-backend-isolation.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
