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

W, H = 960, 804
LEG_Y = 756
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def is_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


d = D(
    W,
    H,
    "PROXY · 00-01 · ISOLATION FLOWCHART",
    "앞단 프록시와 백엔드 원본 장애 분리 진단",
    "수집기 연결 실패 발생 시 1단계 systemctl cat 으로 타깃 주소를 확인하고, 2단계 ss -lntp 로 "
    "haproxy :13100 리슨 유무를 분기한 뒤, 3단계 원본 두 대(.21·.22:3100/ready) 직결과 앞단(.20:13100/ready) 응답을 "
    "대조해 원본 장애·HAProxy 장애·수집기 측 원인을 분리하고 복구 뒤 VIP 원복까지 확인하는 흐름도.",
    lead="시작: 수집기 500·연결 거부 발생 시 소켓 점유와 원본 2대 직결·앞단 응답 대조로 장애 계층을 분리합니다.",
)


def oval(x, y, w, h, title, sub=None, c=INFO, fill=PAPER2, sw=1.2, title_c=INK):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" '
        f'fill="{fill}" stroke="{c}" stroke-width="{sw}"/>'
    )
    if sub is None:
        d.t(x + w / 2, y + h / 2 + 5, title, 13 if is_kr(title) else 12, title_c, KR if is_kr(title) else MONO, "middle", 600)
    else:
        d.t(x + w / 2, y + 22, title, 13 if is_kr(title) else 12, title_c, KR if is_kr(title) else MONO, "middle", 600)
        d.t(x + w / 2, y + 43, sub, 13 if is_kr(sub) else 12, MUTED, KR if is_kr(sub) else MONO, "middle")


def diamond(cx, cy, hw, hh, line1, line2=None, c=INFO, fill=PAPER2, sw=1.3, title_c=INK):
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{fill}" stroke="{c}" stroke-width="{sw}"/>')
    if line2 is None:
        d.t(cx, cy + 5, line1, 13 if is_kr(line1) else 12, title_c, KR if is_kr(line1) else MONO, "middle", 600)
    else:
        d.t(cx, cy - 3, line1, 13 if is_kr(line1) else 12, title_c, KR if is_kr(line1) else MONO, "middle", 600)
        d.t(cx, cy + 16, line2, 13 if is_kr(line2) else 12, MUTED, KR if is_kr(line2) else MONO, "middle")


# 3-column symmetric geometry (W=960, all coords multiples of 4)
# Left col (origin failure): x=20..260 (w=240, mid=140)
# Center spine:              CX=480, box x=360..600 (w=240), diamond hw=120 -> 360..600
# Right col (HAProxy fault): x=700..940 (w=240, mid=820)
# Horizontal gaps: 260..360 (100px) and 600..700 (100px)
LX, LW, LCX = 20, 240, 140
CX, BW, HW, HH = 480, 240, 120, 36
RX, RW, RCX = 700, 240, 820

# 1. Orthogonal connectors (drawn before shapes; zero crossings; lengths 48..168px, ratio 3.5 < 4)
# Center spine vertical arrows
d.arrow([(CX, 132), (CX, 180)], INFO, "info", 1.5)   # Start -> Step 1 (len=48)
d.arrow([(CX, 236), (CX, 284)], INFO, "info", 1.5)   # Step 1 -> Step 2 diamond (len=48)
d.arrow([(CX, 356), (CX, 404)], ACC, "acc", 1.5)     # Step 2 (2a) -> Step 3-1 diamond (len=48)
d.arrow([(CX, 476), (CX, 524)], OK, "ok", 1.5)       # Step 3-1 (3a) -> Step 3-2 diamond (len=48)
d.arrow([(CX, 596), (CX, 652)], OK, "ok", 1.5)       # Step 3-2 (4a) -> Healthy oval (len=56)

# Right exit from Step 2 (ss -lntp :13100 absent -> HAProxy stopped suspicion)
d.arrow([(CX + HW, 320), (RX, 320)], WARN, "warn", 1.5, dash="5 3")  # len=100
# Right column: HAProxy stopped -> HAProxy fault recovery (len=180? 532-348=184 -> use h=60 & y=352..532 = 180; 180/48=3.75 < 4!)
d.arrow([(RCX, 352), (RCX, 532)], WARN, "warn", 1.4, dash="5 3")     # len=180 (180/48 = 3.75 < 4)

# Left exit from Step 3-1 (3b direct check failed -> compare with front-end :13100)
d.arrow([(CX - HW, 440), (LX + LW, 440)], BAD, "bad", 1.5, dash="5 3")  # len=100
# Left column: front-end compare -> origin action oval (len=60)
d.arrow([(LCX, 472), (LCX, 532)], BAD, "bad", 1.5)

# Right exit from Step 3-2 (4b front-end failed -> HAProxy fault recovery)
d.arrow([(CX + HW, 560), (RX, 560)], WARN, "warn", 1.5, dash="5 3")  # len=100
# Right column: HAProxy recovery -> Restore VIP oval (len=64)
d.arrow([(RCX, 588), (RCX, 652)], OK, "ok", 1.5)

# 2. Shapes
# Start oval (y=92..132)
oval(360, 92, BW, 40, "시작: 수집기 연결 실패", c=INFO, sw=1.2)

# Step 1 rect (y=180..236, h=56)
d.box(360, 180, BW, 56, PAPER2, INFO, 1.2)
d.t(CX, 202, "1단계: systemctl cat", 13, INK, KR, "middle", 600)
d.t(CX, 223, "타깃 192.0.2.20:13100", 12, MUTED, MONO, "middle")

# Step 2 diamond: ss -lntp (:13100 LISTEN?) (cy=320, y=284..356)
diamond(CX, 320, HW, HH, "2단계: ss -lntp", ":13100 LISTEN?", c=INFO)

# Right branch of Step 2 (2b): HAProxy not listening (y=292..352, h=60)
d.tone(RX, 292, RW, 60, WARN, r=6, op="14", sw=1.2)
d.t(RCX, 316, "HAProxy 미기동 의심", 13, WARN, KR, "middle", 600)
d.t(RCX, 338, "원본 직결 확인 후 복구", 13, MUTED, KR, "middle")

# Step 3-1 diamond — FOCAL 1 (ACC, cy=440, y=404..476)
diamond(CX, 440, HW, HH, "3-1: .21·.22:3100", "원본 2대 모두 200?", c=ACC, fill=f"{ACC}14", sw=1.6, title_c=ACC)

# Left branch of Step 3-1 (3b): compare with front-end before deciding (y=408..472, h=64)
d.tone(LX, 408, LW, 64, BAD, r=6, op="14", sw=1.2)
d.t(LCX, 432, "앞단 :13100 대조", 13, BAD, KR, "middle", 600)
d.t(LCX, 456, "200=1대 · 5xx=전체", 13, MUTED, KR, "middle")

# Left end oval: origin remediation (y=532..588, h=56)
oval(LX, 532, LW, 56, "원본 장애 조치", "거부(7)면 양쪽 동시 점검", c=BAD, fill=f"{BAD}14", sw=1.2, title_c=BAD)

# Step 3-2 diamond: front-end :13100/ready (cy=560, y=524..596)
diamond(CX, 560, HW, HH, "3-2: .20:13100", "앞단 200 응답?", c=INFO)

# Right box: HAProxy fault confirmed & recovery/bypass (y=532..588, h=56)
d.tone(RX, 532, RW, 56, WARN, r=6, op="14", sw=1.2)
d.t(RCX, 554, "4단계: HAProxy 복구", 13, WARN, KR, "middle", 600)
d.t(RCX, 575, "검증·기동 · 지연 시 .21 우회", 13, MUTED, KR, "middle")

# Center bottom end oval: both healthy (y=652..708, h=56)
oval(360, 652, BW, 56, "프록시·원본 정상", "수집기 설정·방화벽 조사", c=OK, fill=f"{OK}14", sw=1.3, title_c=OK)

# Right bottom end oval: restore VIP after recovery (y=652..708, h=56)
oval(RX, 652, RW, 56, "복구 후 VIP 원복", "HA·TLS 경로 정상 확인", c=OK, fill=f"{OK}14", sw=1.3, title_c=OK)

# 3. Connector labels (a=예, b=아니오 consistent throughout; aligned 1:1 with 4 stages)
d.t(CX + 12, 160, "1 설정 확인", 13, INFO, KR, "start", 600)
d.t(CX + 12, 264, "2 소켓 확인", 13, INFO, KR, "start", 600)
d.t(CX + 12, 384, "2a 예", 13, ACC, KR, "start", 600)
d.t(CX + 12, 504, "3-1a 예 (200)", 13, OK, KR, "start", 600)
d.t(CX + 12, 628, "3-2a 예 (200)", 13, OK, KR, "start", 600)

d.t(650, 308, "2b 아니오", 13, WARN, KR, "middle", 600)
d.t(310, 428, "3-1b 아니오", 13, BAD, KR, "middle", 600)
d.t(650, 548, "3-2b 아니오", 13, WARN, KR, "middle", 600)
d.t(RCX + 12, 624, "4 원복 검증", 13, OK, KR, "start", 600)

# 4. Legend
d.legend(
    LEG_Y,
    [
        ("조회·정상 확인", INFO),
        ("핵심 분기 (focal)", ACC),
        ("정상·원복", OK),
        ("프록시 장애", WARN),
        ("원본 장애", BAD),
    ],
)

out_path = ASSETS / "00-01.proxy-vs-backend-isolation.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
