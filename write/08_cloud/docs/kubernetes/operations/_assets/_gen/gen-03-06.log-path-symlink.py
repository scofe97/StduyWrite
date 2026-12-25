#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture — 컨테이너 stdout·stderr 가 containerd CRI 를 거쳐 /var/log/pods/<ns>_<pod>_<uid>/<ctr>/0.log 에 저장되고, /var/log/containers/<pod>_<ns>_<ctr>-<id>.log 심볼릭 링크가 원본 파일을 참조하며, kubelet(kubectl logs)과 DaemonSet 수집기(hostPath 읽기 전용)가 각 경로로 읽는 노드 경계와 흐름을 번호 화살표 1~4b 로 보인다. focal 은 실제 로그가 쌓이는 /var/log/pods 원본 파일.
"""노드 컨테이너 로그 경로와 심볼릭 링크·소비자 아키텍처 도식.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 960, 520
assert W % 4 == 0 and H % 4 == 0


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_w(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


def fit(txt, size, limit):
    w = text_w(txt, size)
    assert w <= limit, (txt, round(w, 1), limit)


class Canvas(D):
    """dd.py 를 수정하지 않고 zone·lead·legend 한글 가독성(>=13px)을 맞춘 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def zone(self, x, y, w, h, label, size=13, c=MUTED):
        """점선 경계 구획 — 라벨을 구획 안쪽 상단에 두어 테두리 걸침을 없앤다."""
        self.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
            f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
        )
        fam = KR if has_kr(label) else MONO
        fit(label, size, w - 24)
        self.t(x + 14, y + 24, label, size, c, fam, "start", 600)

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 84
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            x += 22 + int(text_w(lab, 13)) + 26


def card(d, rect, title, lines, col, focal=False):
    x, y, w, h = rect
    cx = x + w // 2
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
    d.tone(x, y, w, h, col, r=6, op="1F" if focal else "14", sw=1.6 if focal else 1.2)
    ft = KR if has_kr(title) else MONO
    ts = 13.5 if ft == KR else 12.5
    fit(title, ts, w - 16)
    ty = y + 28
    d.t(cx, ty, title, ts, col if focal else INK, ft, "middle", 600)
    for idx, (txt, lc) in enumerate(lines):
        fam = KR if has_kr(txt) else MONO
        sz = 13 if fam == KR else 11.5
        fit(txt, sz, w - 14)
        d.t(cx, ty + 24 + idx * 22, txt, sz, lc, fam, "middle")


d = Canvas(
    W,
    H,
    "KUBERNETES · CONTAINER LOG PATHS",
    "노드 컨테이너 로그 경로와 심볼릭 링크·소비자",
    "앱 컨테이너가 stdout과 stderr로 출력한 로그를 containerd CRI가 /var/log/pods 아래 0.log에 RFC3339Nano F/P 형식으로 기록하고, /var/log/containers 아래 .log 심볼릭 링크가 원본 파일을 가리키며, kubelet(kubectl logs)과 DaemonSet 수집기(hostPath 읽기 전용)가 각 경로로 읽는 구조를 번호 화살표 1~4b로 보인다. 4b 경유 경로는 /var/log/pods 동시 마운트가 필수다.",
    lead="실제 로그 파일은 /var/log/pods 에 쌓이고, /var/log/containers 는 호환용 심볼릭 링크입니다",
)

# 시작 트리거 (존 위 여백)
d.t(16, 102, "시작: stdout·stderr 출력", 13, INFO, KR, "start", 600)

# 3개 평면 경계 구획 (실행·파일시스템 경계, 좌표 4의 배수)
# Zone 1: x=16..256 (w=240) | Gap 1: 80px (x=256..336)
# Zone 2: x=336..604 (w=268) | Gap 2: 128px (x=604..732)
# Zone 3: x=732..944 (w=212)
Z1 = (16, 120, 240, 332)
Z2 = (336, 120, 268, 332)
Z3 = (732, 120, 212, 332)

d.zone(*Z1, "컨테이너 · CRI")
d.zone(*Z2, "호스트 /var/log")
d.zone(*Z3, "로그 소비자")

# 노드 좌표 (4의 배수, 존 헤더 아래 >=24px 여백)
N_APP = (28, 164, 216, 76)
N_CRI = (28, 320, 216, 104)

N_PODS = (348, 164, 244, 100)   # focal
N_SYML = (348, 324, 244, 100)

N_KUBL = (744, 164, 188, 96)
N_DS = (744, 324, 188, 100)

# 화살표 (노드보다 먼저 그림, 100% 직각, 교차 0건)
# 1: 앱 컨테이너 -> containerd CRI (수직 하강)
X_Z1 = N_APP[0] + N_APP[2] // 2  # 136
d.arrow([(X_Z1, N_APP[1] + N_APP[3]), (X_Z1, N_CRI[1] - 2)], INFO, m="info", sw=1.5)

# 2: containerd CRI -> /var/log/pods (꺾임, 세로 구간 x=272)
X_G1 = 272
Y_CRI_OUT = N_CRI[1] + N_CRI[3] // 2  # 372
Y_PODS_IN = N_PODS[1] + N_PODS[3] // 2  # 214
d.arrow([(N_CRI[0] + N_CRI[2], Y_CRI_OUT), (X_G1, Y_CRI_OUT), (X_G1, Y_PODS_IN), (N_PODS[0] - 2, Y_PODS_IN)], ACC, m="acc", sw=1.6)

# symlink 참조: /var/log/containers -> /var/log/pods (유일한 점선: 정적 파일시스템 참조)
X_Z2 = N_PODS[0] + N_PODS[2] // 2  # 470
d.arrow([(X_Z2, N_SYML[1]), (X_Z2, N_PODS[1] + N_PODS[3] + 2)], WARN, m="warn", sw=1.4, dash="4 3")

# 3: /var/log/pods -> kubelet (수평 직선)
Y_3 = 196
d.arrow([(N_PODS[0] + N_PODS[2], Y_3), (N_KUBL[0] - 2, Y_3)], OK, m="ok", sw=1.5)

# 4a: /var/log/pods -> DaemonSet 수집기 (직접 tail, 꺾임 세로 구간 x=636)
X_G2 = 636
Y_4A_START = 240
Y_4A_END = 356
d.arrow([(N_PODS[0] + N_PODS[2], Y_4A_START), (X_G2, Y_4A_START), (X_G2, Y_4A_END), (N_DS[0] - 2, Y_4A_END)], OK, m="ok", sw=1.5)

# 4b: /var/log/containers -> DaemonSet 수집기 (심볼릭 링크 경유 읽기: 실선으로 정적 점선과 구분)
Y_4B = 392
d.arrow([(N_SYML[0] + N_SYML[2], Y_4B), (N_DS[0] - 2, Y_4B)], WARN, m="warn", sw=1.5)

# 노드 카드
card(
    d, N_APP, "앱 컨테이너",
    [
        ("stdout · stderr", INFO),
    ],
    INFO,
)
card(
    d, N_CRI, "containerd CRI",
    [
        ("RFC3339Nano F/P", MUTED),
        ("ReopenContainerLog 처리", INFO),
    ],
    INFO,
)

card(
    d, N_PODS, "/var/log/pods/",
    [
        ("<ns>_<pod>_<uid>/", INK),
        ("<ctr>/0.log", ACC),
    ],
    ACC, focal=True,
)
card(
    d, N_SYML, "/var/log/containers/",
    [
        ("<pod>_<ns>_<ctr>-<id>.log", WARN),
        ("심볼릭 링크", MUTED),
    ],
    WARN,
)

card(
    d, N_KUBL, "kubelet",
    [
        ("kubectl logs", OK),
        ("최신 파일만", MUTED),
    ],
    OK,
)
card(
    d, N_DS, "DaemonSet 수집기",
    [
        ("hostPath 읽기 전용", OK),
        ("tail · 체크포인트", MUTED),
    ],
    OK,
)

# 화살표 라벨 (가로 선 위, 세로 선 오른쪽 start 정렬, 겹침 0건)
d.t(X_Z1 + 10, 284, "1 출력", 13, INFO, KR, "start", 600)
d.t(X_G1 + 10, 298, "2 기록", 13, ACC, KR, "start", 600)
d.t(X_Z2 + 10, 300, "원본 참조", 13, WARN, KR, "start", 600)

X_G2_MID = (Z2[0] + Z2[2] + Z3[0]) // 2  # 668
d.t(X_G2_MID, Y_3 - 10, "3 조회", 13, OK, KR, "middle", 600)
d.t(X_G2 + 10, 300, "4a 직접", 13, OK, KR, "start", 600)
d.t(X_G2_MID, Y_4B - 10, "4b 경유", 13, WARN, KR, "middle", 600)
d.t(X_G2_MID, Y_4B + 18, "/var/log/pods", 11.5, MUTED, MONO, "middle")
d.t(X_G2_MID, Y_4B + 36, "동시 마운트 필수", 13, WARN, KR, "middle")

# 범례 (y=472, H=520 -> 하단 여유 24px)
d.legend(
    472,
    [
        ("생산 · CRI 런타임", INFO),
        ("실제 로그 파일 (정본)", ACC),
        ("호환 링크 · 경유 경로", WARN),
        ("로그 소비 · 수집", OK),
    ],
)

out = ASSETS / "03-06.log-path-symlink.svg"
d.save(str(out))
print(f"wrote {out.name} viewBox={W}x{H}")
