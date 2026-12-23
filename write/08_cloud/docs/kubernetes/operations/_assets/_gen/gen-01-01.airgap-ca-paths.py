#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture — 폐쇄망 노드에서 사설 CA 신뢰 경로 둘(시스템 신뢰 저장소 vs containerd hosts.toml)이 클라이언트(curl·openssl·containerd·crictl)와 사내 레지스트리 사이에 어떻게 갈리는지, 그리고 DNS(curl 6)·TCP(curl 7)·TLS/CA(curl 60, openssl 20/21/19) 진단 지점을 번호 화살표 1~5로 보인다. focal 은 config_path 누락 시 흔히 막히는 containerd hosts.toml 경로.
"""폐쇄망 사설 CA 신뢰 두 경로와 진단 지점 아키텍처 도식.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 960, 560
assert W % 4 == 0 and H % 4 == 0


def text_w(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


def fit(txt, size, limit):
    w = text_w(txt, size)
    assert w <= limit, (txt, round(w, 1), limit)


class Canvas(D):
    """dd.py 를 수정하지 않고 lead·legend 한글 가독성(>=13px)을 맞춘 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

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


def zone_inner(d, x, y, w, h, label):
    """점선 영역 상자 — 라벨을 상자 안쪽 상단에 배치해 변 걸침을 없앤다."""
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    fit(label, 13, w - 24)
    d.t(x + 14, y + 22, label, 13, MUTED, KR, "start", 600)


def card(d, rect, title, lines, col, focal=False):
    x, y, w, h = rect
    cx = x + w // 2
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
    if focal:
        d.tone(x, y, w, h, col, r=6, op="1F", sw=1.6)
    else:
        d.tone(x, y, w, h, col, r=6, op="14", sw=1.2)
    ft = KR if any("가" <= ch <= "힣" for ch in title) else MONO
    ts = 13.5 if ft == KR else 12.5
    fit(title, ts, w - 16)
    ty = y + 26
    d.t(cx, ty, title, ts, col if focal else INK, ft, "middle", 600)
    for idx, (txt, lc) in enumerate(lines):
        fam = KR if any("가" <= ch <= "힣" for ch in txt) else MONO
        sz = 13 if fam == KR else 11.5
        fit(txt, sz, w - 14)
        d.t(cx, ty + 23 + idx * 22, txt, sz, lc, fam, "middle")


d = Canvas(
    W,
    H,
    "KUBERNETES · AIR-GAPPED CA TRUST",
    "폐쇄망 사설 CA 신뢰 두 경로와 단계별 오류 진단",
    "노드 클라이언트(curl·openssl s_client, containerd·crictl pull)에서 사내 레지스트리까지 시스템 신뢰 저장소 경로와 containerd hosts.toml 전용 경로의 차이, 그리고 DNS curl(6)·TCP curl(7)·TLS/CA curl(60) 및 openssl 20/21/19 오류 진단 지점을 번호 화살표 1~5로 보인다.",
    lead="hosts.toml 경로는 containerd 전용이므로 curl·기본 openssl 검증과 분리해 확인합니다",
)

# ── 시작 트리거 (존 위 여백) ────────────────────────────────────────────────
d.t(16, 102, "시작: 사내 레지스트리 접근 · 사설 CA 검증", 13, INFO, KR, "start", 600)

# ── 3개 평면 구획 (flat zone <= 3, 모든 좌표 4의 배수) ──────────────────────
# Zone 1: x=16..236 (w=220) | Gap 1: 100px (x=236..336)
# Zone 2: x=336..624 (w=288) | Gap 2: 92px  (x=624..716)
# Zone 3: x=716..944 (w=228)
Z1 = (16, 116, 220, 376)
Z2 = (336, 116, 288, 376)
Z3 = (716, 116, 228, 376)

zone_inner(d, *Z1, "노드 클라이언트")
zone_inner(d, *Z2, "CA 신뢰 저장소 분기")
zone_inner(d, *Z3, "사내 망 · 레지스트리")

# ── 노드 좌표 ───────────────────────────────────────────────────────────────
N_CLI = (28, 152, 196, 108)
N_CTD = (28, 332, 196, 140)

N_SYS = (348, 152, 264, 120)
N_HST = (348, 308, 264, 164)    # focal

N_ERR = (728, 152, 204, 136)
N_REG = (728, 324, 204, 148)

# ── 화살표 (노드보다 먼저 그림, 직각만 사용, 교차 0건) ─────────────────────
# 1: curl/openssl -> 시스템 신뢰 저장소 (직선 수평, 길이 122px)
Y1 = 192
d.arrow([(N_CLI[0] + N_CLI[2], Y1), (N_SYS[0] - 2, Y1)], OK, m="ok", sw=1.5)

# 2: containerd -> 시스템 신뢰 저장소 (공용 CA 경로, 꺾임 — 세로 구간 x=256)
X_G1 = 256
d.arrow([(N_CTD[0] + N_CTD[2], 364), (X_G1, 364), (X_G1, 240), (N_SYS[0] - 2, 240)], OK, m="ok", sw=1.5)

# 3: containerd -> hosts.toml (전용 CA 경로, 직선 수평, 길이 122px)
Y3 = 424
d.arrow([(N_CTD[0] + N_CTD[2], Y3), (N_HST[0] - 2, Y3)], ACC, m="acc", sw=1.6)

# 4a: 시스템 저장소 -> 오류 진단 지점 (점선, 직선 수평, 길이 114px)
Y4A = 192
d.arrow([(N_SYS[0] + N_SYS[2], Y4A), (N_ERR[0] - 2, Y4A)], WARN, m="warn", sw=1.4, dash="4 3")

# 4b: 시스템 저장소 -> 사내 레지스트리 (정상 통과, 꺾임 — 세로 구간 x=648)
X_G2 = 648
d.arrow([(N_SYS[0] + N_SYS[2], 244), (X_G2, 244), (X_G2, 364), (N_REG[0] - 2, 364)], OK, m="ok", sw=1.5)

# 5: hosts.toml -> 사내 레지스트리 (crictl pull 검증, 직선 수평, 길이 114px)
Y5 = 424
d.arrow([(N_HST[0] + N_HST[2], Y5), (N_REG[0] - 2, Y5)], ACC, m="acc", sw=1.6)

# ── 노드 카드 ───────────────────────────────────────────────────────────────
card(
    d, N_CLI, "curl · openssl",
    [
        ("시스템 CA 기본 참조", MUTED),
        ("hosts.toml 시 -CAfile", MUTED),
        ("DNS · TCP · TLS 진단", INFO),
    ],
    INFO,
)
card(
    d, N_CTD, "containerd · crictl",
    [
        ("이미지 pull 주체", MUTED),
        ("CA 추가 뒤 재시작 필수", WARN),
        ("crictl pull 최종 확인", INFO),
    ],
    INFO,
)

card(
    d, N_SYS, "경로 A: 시스템 신뢰 저장소",
    [
        ("update-ca-certificates", MUTED),
        ("update-ca-trust (RHEL)", MUTED),
        ("curl·openssl·containerd 공용", OK),
    ],
    OK,
)
card(
    d, N_HST, "경로 B: hosts.toml (전용)",
    [
        ("config_path 선행 설정 필수", INK),
        ("/etc/containerd/certs.d", MUTED),
        ("containerd · crictl 전용", ACC),
        ("curl · 기본 openssl 미참조", WARN),
    ],
    ACC, focal=True,
)

card(
    d, N_ERR, "오류 코드 진단 지점",
    [
        ("DNS: curl (6)", WARN),
        ("TCP: curl (7) · timeout", WARN),
        ("TLS: curl (60)", WARN),
        ("CA: openssl 20/21/19", WARN),
    ],
    WARN,
)
card(
    d, N_REG, "사내 레지스트리",
    [
        ("registry.example.internal", MUTED),
        ("/v2/ 응답 200 · 401", OK),
        ("Verify return code: 0", OK),
        ("이미지 pull 성공", OK),
    ],
    OK,
)

# ── 번호 화살표 라벨 (가로 선 위, 세로 선 오른쪽 start 정렬, 겹침 0건) ─────
d.t(286, Y1 - 12, "1 기본 확인", 13, OK, KR, "middle", 600)
d.t(X_G1 + 10, 306, "2 공용 CA", 13, OK, KR, "start", 600)
d.t(286, Y3 - 12, "3 전용 CA", 13, ACC, KR, "middle", 600)

d.t(670, Y4A - 12, "4a 실패 분기", 13, WARN, KR, "middle", 600)
d.t(X_G2 + 10, 306, "4b 정상", 13, OK, KR, "start", 600)
d.t(670, Y5 - 12, "5 pull 확인", 13, ACC, KR, "middle", 600)

# ── 범례 (y=512, H=560 → 하단 여유 24px) ────────────────────────────────────
d.legend(
    512,
    [
        ("노드 클라이언트", INFO),
        ("시스템 공용 · 정상 통과", OK),
        ("hosts.toml 전용 (핵심 함정)", ACC),
        ("오류 코드 · 재시작 주의", WARN),
    ],
)

out = ASSETS / "01-01.airgap-ca-paths.svg"
d.save(str(out))
print(f"wrote {out.name} viewBox={W}x{H}")
