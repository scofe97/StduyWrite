#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow — /etc/kubernetes/manifests 의 static pod 매니페스트를 kubelet 이 inotify 와 20s fileCheckFrequency 로 감지해 FNV-128a 해시 UID 를 만들고, CRI 컨테이너를 직접 기동한 뒤 API 서버에 읽기 전용 mirror pod(kubernetes.io/config.mirror)를 등록하는 흐름과, YAML 문법 오류(20s 뒤 파드 제거)·플래그/인증서 오류(CrashLoopBackOff)·kubectl delete pod(mirror pod 만 재등록, 컨테이너 유지) 분기를 4레인 × 5단계로 보인다.
"""static pod 매니페스트 감시와 mirror pod 등록 흐름 도식.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

# 결정론적 격자 공식 (4레인 × 5단계, W=968)
W = 968
LABEL_W = 112
STEP_W = 168
RIGHT_PAD = 16
N_STEPS = 5
N_LANES = 4
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

HEADER_Y = 92
HEADER_H = 52
LANE_Y0 = HEADER_Y + HEADER_H  # 144
LANE_H = 100
NODE_W = 148
NODE_H = 56
LEGEND_Y = LANE_Y0 + N_LANES * LANE_H + 20  # 564
H = LEGEND_Y + 48  # 612
assert W % 4 == 0 and H % 4 == 0

STEPS = [
    ("01", "매니페스트 감지", False),
    ("02", "파싱·해시 UID", False),
    ("03", "CRI 기동", True),
    ("04", "mirror 등록", False),
    ("05", "delete 동작", False),
]

LANES = [
    ("API 서버", "mirror pod"),
    ("kubelet", "staticPodPath"),
    ("CRI 런타임", "컨테이너"),
    ("오류 분기", "결함 증상"),
]

# nodes: (lane_idx, step_idx, title, sub, state)
NODES = [
    (0, 3, "mirror 등록", "config.mirror", "ok"),
    (0, 4, "mirror 재등록", "kubectl delete", "warn"),
    (1, 0, "manifests/", "inotify · 20s", "info"),
    (1, 1, "파싱·검증", "fnv-128a UID", "info"),
    (1, 2, "SyncPod", "로컬 직접 관리", "focal"),
    (2, 2, "컨테이너 기동", "crictl ps", "ok"),
    (2, 3, "실행 유지", "hostNetwork", "ok"),
    (2, 4, "컨테이너 유지", "프로세스 지속", "ok"),
    (3, 1, "파드 사라짐", "20s 뒤 제거", "bad"),
    (3, 2, "CrashLoop", "플래그·인증서", "bad"),
]


def has_kr(text):
    return any("가" <= ch <= "힣" for ch in str(text))


def text_w(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


def fit(txt, size, limit):
    w = text_w(txt, size)
    assert w <= limit, (txt, round(w, 1), limit)


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def node_rect(lane, step):
    x = step_cx(step) - NODE_W // 2
    y = LANE_Y0 + lane * LANE_H + (LANE_H - NODE_H) // 2
    return x, y, NODE_W, NODE_H


d = D(
    W,
    H,
    "KUBERNETES · STATIC POD · LIFECYCLE DATA FLOW",
    "static pod 매니페스트 감시와 mirror pod 등록 흐름",
    "kubelet이 /etc/kubernetes/manifests를 inotify와 20s 주기로 감시해 FNV-128a 해시 UID를 만들고 CRI 런타임으로 컨테이너를 직접 기동한 뒤 API 서버에 읽기 전용 mirror pod(kubernetes.io/config.mirror)를 등록한다. YAML 문법 오류는 20s 주기 스캔에서 파드가 사라지고, 플래그·인증서 오류는 CrashLoopBackOff에 빠지며, kubectl delete pod는 mirror pod만 지워 곧바로 재등록된다.",
    lead=None,
)
d.t(12, 74, "kubelet 이 로컬 매니페스트로 CRI 컨테이너를 직접 띄우고, API 서버에는 읽기 전용 mirror pod 만 등록합니다", 13, MUTED, KR, "start")

# 레인 배경·구분선
for k in range(N_LANES):
    ly = LANE_Y0 + k * LANE_H
    if k % 2 == 0:
        d.o.append(f'<rect x="16" y="{ly}" width="{W - 32}" height="{LANE_H}" fill="{INK}05"/>')
    d.line(16, ly, W - 16, ly, RULE, 0.8)

d.line(16, LANE_Y0 + N_LANES * LANE_H, W - 16, LANE_Y0 + N_LANES * LANE_H, RULE, 0.8)
d.line(LABEL_W, HEADER_Y, LABEL_W, LANE_Y0 + N_LANES * LANE_H, RULE, 0.8)

# 시작 트리거
d.t(LABEL_W // 2, HEADER_Y + 28, "시작: YAML", 13, INFO, KR, "middle", 600)

# 단계 헤더 칩 (01~05)
for j, (num, label, is_focal) in enumerate(STEPS):
    cx = step_cx(j)
    col = ACC if is_focal else MUTED
    fill = f"{ACC}24" if is_focal else PAPER2
    stroke = ACC if is_focal else RULE
    d.box(cx - 20, HEADER_Y + 2, 40, 18, fill, stroke, sw=1.1 if is_focal else 0.8, r=9)
    d.t(cx, HEADER_Y + 15, num, 11, ACC if is_focal else INK, MONO, weight=600)
    fam = KR if has_kr(label) else MONO
    sz = 13 if fam == KR else 12
    fit(label, sz, STEP_W - 10)
    d.t(cx, HEADER_Y + 38, label, sz, col if is_focal else MUTED, fam, weight=600 if is_focal else 400)

# 레인 라벨
for k, (l1, l2) in enumerate(LANES):
    my = LANE_Y0 + k * LANE_H + LANE_H // 2
    f1 = KR if has_kr(l1) else MONO
    f2 = KR if has_kr(l2) else MONO
    s2 = 13 if f2 == KR else 11.5
    fit(l2, s2, LABEL_W - 14)
    d.t(LABEL_W // 2, my - 4, l1, 13 if f1 == KR else 12, INK, f1, weight=600)
    d.t(LABEL_W // 2, my + 16, l2, s2, MUTED, f2)

# 화살표 (노드보다 먼저 그림, 100% 직각, 교차 0건)
x10, y10, w10, h10 = node_rect(1, 0)
x11, y11, w11, h11 = node_rect(1, 1)
x12, y12, w12, h12 = node_rect(1, 2)
x22, y22, w22, h22 = node_rect(2, 2)
x23, y23, w23, h23 = node_rect(2, 3)
x24, y24, w24, h24 = node_rect(2, 4)
x03, y03, w03, h03 = node_rect(0, 3)
x04, y04, w04, h04 = node_rect(0, 4)
x31, y31, w31, h31 = node_rect(3, 1)
x32, y32, w32, h32 = node_rect(3, 2)
cx1 = step_cx(1)
cx2 = step_cx(2)
cx3 = step_cx(3)

# 1: (1,0) -> (1,1)
d.arrow([(x10 + w10, y10 + h10 // 2), (x11 - 2, y11 + h11 // 2)], INFO, m="info", sw=1.4)
d.t((x10 + w10 + x11) // 2, y10 + h10 // 2 - 9, "1", 11, INFO, MONO, "middle", 600)

# 2a: (1,1) -> (1,2)
d.arrow([(x11 + w11, y11 + h11 // 2), (x12 - 2, y12 + h12 // 2)], ACC, m="acc", sw=1.6)
d.t((x11 + w11 + x12) // 2, y11 + h11 // 2 - 9, "2a", 11, ACC, MONO, "middle", 600)

# 2b: (1,1) -> (3,1) (빈 셀 (2,1) 직통, YAML 문법 오류 — 라벨은 빈 좌측 칸으로 분리)
d.arrow([(cx1, y11 + h11), (cx1, y31 - 2)], BAD, m="bad", sw=1.5, dash="4 3")
d.t(cx1 - 12, LANE_Y0 + 2 * LANE_H + 54, "2b YAML 오류", 13, BAD, KR, "end", 600)

# 3a: (1,2) -> (2,2) (CRI 직접 기동)
d.arrow([(cx2, y12 + h12), (cx2, y22 - 2)], ACC, m="acc", sw=1.6)
d.t(cx2 + 10, y22 - 6, "3a CRI", 11, ACC, MONO, "start", 600)

# 3b: (1,2) -> 빈 셀 (1,3) 경유 -> (0,3) (mirror pod 등록)
d.arrow([(x12 + w12, y12 + h12 // 2), (cx3, y12 + h12 // 2), (cx3, y03 + h03 + 2)], OK, m="ok", sw=1.5)
d.t((x12 + w12 + cx3) // 2, y12 + h12 // 2 + 18, "3b mirror", 11, OK, MONO, "middle", 600)

# 4a: (2,2) -> (2,3) -> (2,4) (정상 실행 유지)
d.arrow([(x22 + w22, y22 + h22 // 2), (x23 - 2, y23 + h23 // 2)], OK, m="ok", sw=1.4)
d.t((x22 + w22 + x23) // 2, y22 + h22 // 2 - 9, "4a", 11, OK, MONO, "middle", 600)
d.arrow([(x23 + w23, y23 + h23 // 2), (x24 - 2, y24 + h24 // 2)], OK, m="ok", sw=1.4)

# 4b: (2,2) -> (3,2) (플래그·인증서 오류 -> CrashLoopBackOff — y=444 레인선 아래로 여유 분리)
d.arrow([(cx2, y22 + h22), (cx2, y32 - 2)], BAD, m="bad", sw=1.5, dash="4 3")
d.t(cx2 + 12, y32 - 4, "4b 실패", 13, BAD, KR, "start", 600)

# 5: (0,3) -> (0,4) (kubectl delete -> mirror 재등록)
d.arrow([(x03 + w03, y03 + h03 // 2), (x04 - 2, y04 + h04 // 2)], WARN, m="warn", sw=1.5)
d.t((x03 + w03 + x04) // 2, y03 + h03 // 2 - 9, "5", 11, WARN, MONO, "middle", 600)

# 노드 카드
STATE_STYLE = {
    "focal": (ACC, "1F", 1.6),
    "info": (INFO, "12", 1.1),
    "ok": (OK, "12", 1.1),
    "warn": (WARN, "12", 1.1),
    "bad": (BAD, "14", 1.2),
}

for lane, step, title, sub, st in NODES:
    nx, ny, nw, nh = node_rect(lane, step)
    cx = nx + nw // 2
    col, op, sw = STATE_STYLE[st]
    d.o.append(f'<rect x="{nx}" y="{ny}" width="{nw}" height="{nh}" rx="6" fill="{PAPER}"/>')
    d.tone(nx, ny, nw, nh, col, r=6, op=op, sw=sw)

    ft = KR if has_kr(title) else MONO
    fs = KR if has_kr(sub) else MONO
    t_sz = 13 if ft == KR else 12
    s_sz = 13 if fs == KR else 11.5
    fit(title, t_sz, nw - 10)
    fit(sub, s_sz, nw - 10)
    d.t(cx, ny + 23, title, t_sz, col if st in ("focal", "bad") else INK, ft, weight=600)
    d.t(cx, ny + 44, sub, s_sz, MUTED, fs)

# 범례 (13px, 하단 여유 612 - (564 + 22) = 26px >= 16px)
d.line(12, LEGEND_Y, W - 48, LEGEND_Y, RULE, 0.8)
d.t(12, LEGEND_Y + 22, "LEGEND", 8, SOFT, MONO, "start")
lx = 92
for lab, c in [
    ("직접 기동 핵심", ACC),
    ("감지·파싱", INFO),
    ("정상 기동·유지", OK),
    ("mirror 삭제·재등록", WARN),
    ("매니페스트·기동 오류", BAD),
]:
    d.o.append(
        f'<rect x="{lx}" y="{LEGEND_Y + 11}" width="14" height="12" rx="2" '
        f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
    )
    d.t(lx + 22, LEGEND_Y + 22, lab, 13, MUTED, KR, "start")
    lx += 34 + int(text_w(lab, 13))

out = ASSETS / "03-04.static-pod-lifecycle.svg"
d.save(str(out))
print(f"wrote {out.name} viewBox={W}x{H}")
