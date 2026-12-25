#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart
"""API 서버 무응답·TLS handshake timeout 발생 시 구간별 원인 분리 진단 분기.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W = 1000
H = 720
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "KUBERNETES · API HANG · TRIAGE FLOW",
    "API 서버 무응답·타임아웃 구간별 진단 분기",
    "TLS handshake timeout(10s) 또는 API 응답 지연이 났을 때 프록시(NO_PROXY) 선확인 후 오류 호스트(API 주소 대 레지스트리), VIP 실패·마스터 직결(<master-ip>:6443) 대조, 직결 연결 여부, APF 429 편중 순으로 레지스트리·앞단 LB·apiserver 프로세스·APF 과부하·뒷단(etcd·웹훅, 전 레벨 지연·429) 구간을 가른다.",
    lead=None,
)
d.t(12, 74, "프록시 선확인 → 오류 호스트 → VIP·마스터 직결(<master-ip>:6443) → 직결 연결 → APF 429 순으로 가릅니다", 13, MUTED, KR, "start")


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_w(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


def oval(x, y, w, h, line1, line2, c, op="14", sw=1.4):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" '
        f'fill="{c}{op}" stroke="{c}" stroke-width="{sw}"/>'
    )
    if line2:
        f1 = KR if has_kr(line1) else MONO
        f2 = KR if has_kr(line2) else MONO
        s1 = 13 if f1 == KR else 12
        s2 = 13 if f2 == KR else (11 if len(line2) >= 20 else 12)
        d.t(x + w / 2, y + 25, line1, s1, INK, f1, "middle", 600)
        d.t(x + w / 2, y + 45, line2, s2, c, f2, "middle", 600)
    else:
        f1 = KR if has_kr(line1) else MONO
        d.t(x + w / 2, y + h / 2 + 5, line1, 13 if f1 == KR else 12, INK, f1, "middle", 600)


def diamond(cx, cy, rx, ry, txt, c=MUTED):
    pts = f"{cx},{cy - ry} {cx + rx},{cy} {cx},{cy + ry} {cx - rx},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{PAPER2}" stroke="{c}" stroke-width="1.2"/>')
    f = KR if has_kr(txt) else MONO
    d.t(cx, cy + 5, txt, 13 if f == KR else 12, INK, f, "middle", 600)


def alabel(x, y, txt, c=MUTED, anchor="middle"):
    sz = 13 if has_kr(txt) else 12
    f = KR if has_kr(txt) else MONO
    d.t(x, y, txt, sz, c, f, anchor, 600)


def legend13(y, items):
    d.line(12, y, d.w - 48, y, RULE, 0.8)
    d.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
    x = 96
    for lab, c in items:
        d.o.append(
            f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
            f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
        )
        d.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
        x += 44 + int(text_w(lab, 13))


# 좌표 (4의 배수, 100% 직각 화살표, 역주행·변 관통·교차 0)
# 종료 타원 5개 (y=592..652, 폭 184, 간격 12, 좌우 여백 16)
END_Y = 592
END_W = 184
END_H = 60
E1X, E2X, E3X, E4X, E5X = 16, 212, 408, 604, 800
E1CX = E1X + END_W // 2  # 108
E2CX = E2X + END_W // 2  # 304
E3CX = E3X + END_W // 2  # 500
E4CX = E4X + END_W // 2  # 696
E5CX = E5X + END_W // 2  # 892

# 결정 다이아몬드 4개 (좌우 꼭짓점이 바깥쪽 타겟보다 항상 안쪽에 위치)
D1X, D1Y, D1RX, D1RY = 300, 216, 104, 32  # 좌 196 > E1CX(108), 우 404 < D2X(476)
D2X, D2Y, D2RX, D2RY = 476, 312, 104, 32  # 좌 372 > E2CX(304), 우 580 < D3X(640)
D3X, D3Y, D3RX, D3RY = 640, 408, 104, 32  # 좌 536 > E3CX(500), 우 744 < D4X(796)
D4X, D4Y, D4RX, D4RY = 796, 504, 76, 32   # 좌 720 > E4CX(696), 우 872 < E5CX(892)

# 시작 타원: D1X 중앙 정렬 (152..448, y=92..152)
SW, SH = 296, 60
SX, SY = D1X - SW // 2, 92

# 1. 화살표 (노드보다 먼저 그림 — z-order 규칙)
# 시작 -> 결정 1
d.arrow([(D1X, SY + SH), (D1X, D1Y - D1RY - 2)], ACC, "acc", 1.5)

# 결정 1 좌 (1 아니오 · 레지스트리) -> E1
d.arrow([(D1X - D1RX, D1Y), (E1CX, D1Y), (E1CX, END_Y - 2)], INFO, "info", 1.5)

# 결정 1 우 (예 · API 주소) -> 결정 2
d.arrow([(D1X + D1RX, D1Y), (D2X, D1Y), (D2X, D2Y - D2RY - 2)], MUTED, "ar", 1.5)

# 결정 2 좌 (2 예 · VIP만 실패) -> E2
d.arrow([(D2X - D2RX, D2Y), (E2CX, D2Y), (E2CX, END_Y - 2)], WARN, "warn", 1.5)

# 결정 2 우 (아니오) -> 결정 3
d.arrow([(D2X + D2RX, D2Y), (D3X, D2Y), (D3X, D3Y - D3RY - 2)], MUTED, "ar", 1.5)

# 결정 3 좌 (3 예 · 연결 불가) -> E3
d.arrow([(D3X - D3RX, D3Y), (E3CX, D3Y), (E3CX, END_Y - 2)], BAD, "bad", 1.5)

# 결정 3 우 (아니오 · 느림·429) -> 결정 4
d.arrow([(D3X + D3RX, D3Y), (D4X, D3Y), (D4X, D4Y - D4RY - 2)], MUTED, "ar", 1.5)

# 결정 4 좌 (4 예 · 특정 429) -> E4
d.arrow([(D4X - D4RX, D4Y), (E4CX, D4Y), (E4CX, END_Y - 2)], BAD, "bad", 1.5)

# 결정 4 우 (5 아니오 · 전 레벨 지연) -> E5
d.arrow([(D4X + D4RX, D4Y), (E5CX, D4Y), (E5CX, END_Y - 2)], BAD, "bad", 1.5)

# 2. 도형
oval(SX, SY, SW, SH, "시작: TLS timeout(10s)·지연", "프록시(NO_PROXY) 선확인", ACC, "16", 1.5)

diamond(D1X, D1Y, D1RX, D1RY, "호스트가 API 주소?", MUTED)
diamond(D2X, D2Y, D2RX, D2RY, "VIP 실패·직결 정상?", MUTED)
diamond(D3X, D3Y, D3RX, D3RY, "직결 TLS·연결 실패?", MUTED)
diamond(D4X, D4Y, D4RX, D4RY, "특정 흐름 429?", MUTED)

oval(E1X, END_Y, END_W, END_H, "1 레지스트리 구간", "crictl pull · ImagePull", INFO)
oval(E2X, END_Y, END_W, END_H, "2 LB maxconn 포화", "scur=slim(포화)", WARN)
oval(E3X, END_Y, END_W, END_H, "3 프로세스·호스트", "/livez·crictl ps·CPU", BAD)
oval(E4X, END_Y, END_W, END_H, "4 API 과부하·APF", "429 · dump_queues", BAD)
oval(E5X, END_Y, END_W, END_H, "5 뒷단 etcd·웹훅", "fsync · 웹훅 10s", BAD)

# 3. 분기 라벨 (선에서 충분히 띄우고 viewBox 안쪽 여백 확보)
alabel(192, D1Y - 12, "1 아니오 · 레지스트리", INFO, "end")
alabel(480, D1Y - 12, "예 · API 주소", MUTED, "middle")
alabel(368, D2Y - 12, "2 예 · VIP만 실패", WARN, "end")
alabel(652, D2Y + 36, "아니오 · 직결도 이상", MUTED, "start")
alabel(488, D3Y + 52, "3 예 · 연결 불가", BAD, "end")
alabel(808, D3Y + 36, "아니오 · 느림·429", MUTED, "start")
alabel(684, D4Y + 52, "4 예 · 특정 429", BAD, "end")
alabel(878, D4Y + 44, "5 아니오", BAD, "end")
alabel(878, D4Y + 62, "전 레벨 지연·429", BAD, "end")

# 4. 범례 (y=672, 하단 여유 720 - (672+22) = 26px >= 16px)
legend13(
    672,
    [
        ("증상 진입", ACC),
        ("비-API 구간", INFO),
        ("앞단 LB 병목", WARN),
        ("API·호스트·뒷단", BAD),
    ],
)

out = ASSETS / "03-05.api-hang-triage.svg"
d.save(str(out))
print(f"wrote {out.name}  viewBox={W}x{H}")
