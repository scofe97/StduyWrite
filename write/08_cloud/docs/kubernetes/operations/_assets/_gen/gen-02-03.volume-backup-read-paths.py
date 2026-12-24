#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow — Velero 볼륨 백업 세 방식(CSI 스냅샷만, CSI 스냅샷 뒤 데이터 이동, File System Backup)의 원본 볼륨 → 중간 스냅샷·경로 → 읽는 주체·부하 노드 → 저장소 흐름과 노드 I/O·CPU 발생 위치를 대조한다. focal 은 CSI 데이터 이동의 Data Mover Pod(단계 03, B2 화살표).
"""Velero 볼륨 백업 세 방식의 읽기 경로와 노드 부하 위치 대조.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

# 결정론적 격자 공식 (3레인 × 4단계, W=960)
W = 960
LABEL_W = 132
STEP_W = 202
RIGHT_PAD = 20
N_STEPS = 4
N_LANES = 3
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

HEADER_Y = 92
HEADER_H = 52
LANE_Y0 = HEADER_Y + HEADER_H  # 144
LANE_H = 136
NODE_W = 168
NODE_H = 84
NODE_TOP_OFF = 38  # 레인 상단에서 노드까지 오프셋 (노드 테두리 내부 라벨 공간)
LEGEND_Y = LANE_Y0 + N_LANES * LANE_H + 20  # 572
H = LEGEND_Y + 44  # 616
assert W % 4 == 0 and H % 4 == 0

STEPS = [
    ("01", "원본 볼륨", False),
    ("02", "중간 스냅샷·경로", False),
    ("03", "읽는 주체 · 부하 노드", True),
    ("04", "저장소 (BSL · 백엔드)", False),
]

LANES = [
    ("A · CSI 스냅샷", "스냅샷만 유지"),
    ("B · CSI 이동", "move-data"),
    ("C · FSB 라이브", "PodVolumeBackup"),
]

# nodes: (lane, step, title, lines, state)
NODES = [
    (0, 0, "원본 PV (CSI)", ["블록·파일 스토리지"], "info"),
    (0, 1, "VolumeSnapshot", ["스토리지 API 생성", "크래시 일관성"], "ok"),
    # (0, 2) 빈 셀 — 워커 노드 읽기 없음
    # (0, 3) BSL / 원 스토리지 2상자로 분리 (별도 배치)
    (1, 0, "원본 PV (CSI)", ["블록·파일 스토리지"], "info"),
    (1, 1, "VolumeSnapshot", ["임시 BackupPVC", "크래시 일관성", "전송 후 스냅샷 삭제"], "info"),
    (1, 2, "Data Mover Pod", ["배치 노드 I/O·CPU", "velero-fs / velero-block"], "focal"),
    (1, 3, "BSL 오브젝트 저장소", ["Unified Repo", "네임스페이스당 1개"], "info"),
    (2, 0, "라이브 PV (Pod)", ["워크로드 쓰기 중"], "warn"),
    (2, 1, "kubelet hostPath", ["/var/lib/kubelet", "스냅샷 없음"], "warn"),
    (2, 2, "Data Mover Pod", ["워크로드 노드 경합", "Kopia (시점 불일치)"], "bad"),
    (2, 3, "BSL 오브젝트 저장소", ["Unified Repo", "네임스페이스당 1개"], "info"),
]


def is_ascii(text):
    return all(ord(ch) < 128 or ch in "·=()-/" for ch in text)


def fit(txt, size, limit):
    w = sum(size if "가" <= ch <= "힣" else size * 0.60 for ch in txt)
    assert w <= limit, (txt, round(w, 1), limit)


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def node_rect(lane, step):
    x = step_cx(step) - NODE_W // 2
    y = LANE_Y0 + lane * LANE_H + NODE_TOP_OFF
    return x, y, NODE_W, NODE_H


def draw_zone(x, y, w, h, label, col):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{col}08" stroke="{col}88" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    kr = any("가" <= ch <= "힣" for ch in label)
    d.t(x + 12, y + 18, label, 12, col, KR if kr else MONO, "start", 600)


d = D(
    W,
    H,
    "DATA FLOW · 02-03 §2",
    "Velero 볼륨 백업 세 방식의 읽기 경로와 부하 노드",
    "CSI 스냅샷만 남기는 A 경로는 워커 노드 읽기 없이 메타 JSON만 BSL에 올리고 스냅샷 데이터는 원 스토리지에 남긴다. CSI 데이터 이동 B 경로는 임시 BackupPVC를 배치 노드 테두리 안의 Data Mover Pod가 읽어 BSL로 올리고 완료 후 스냅샷을 지운다. FSB C 경로는 같은 워크로드 노드 안에서 라이브 hostPath를 직접 읽어 I/O 경합과 시점 불일치를 낳는다.",
    lead="볼륨 데이터가 워커 노드를 통과하는 B·C 경로에서만 노드 디스크 읽기와 CPU 부하가 생깁니다",
)

# 레인 배경·구분선
for k in range(N_LANES):
    ly = LANE_Y0 + k * LANE_H
    if k % 2 == 0:
        d.o.append(f'<rect x="12" y="{ly}" width="{W - 24}" height="{LANE_H}" fill="{INK}05"/>')
    d.line(12, ly, W - 12, ly, RULE, 0.8)

d.line(12, LANE_Y0 + N_LANES * LANE_H, W - 12, LANE_Y0 + N_LANES * LANE_H, RULE, 0.8)
d.line(LABEL_W, HEADER_Y, LABEL_W, LANE_Y0 + N_LANES * LANE_H, RULE, 0.8)

# 시작 트리거 표시 (좌측 열 상단)
fit("시작: backup", 13, LABEL_W - 16)
d.t(LABEL_W // 2 + 4, HEADER_Y + 28, "시작: backup", 13, INFO, KR, "middle", 600)

# 단계 헤더 칩 (01~04)
for j, (num, label, is_focal) in enumerate(STEPS):
    cx = step_cx(j)
    col = ACC if is_focal else MUTED
    fill = f"{ACC}24" if is_focal else PAPER2
    stroke = ACC if is_focal else RULE
    d.box(cx - 20, HEADER_Y + 2, 40, 18, fill, stroke, sw=1.1 if is_focal else 0.8, r=9)
    d.t(cx, HEADER_Y + 15, num, 11, ACC if is_focal else INK, MONO, weight=600)
    fit(label, 13, STEP_W - 12)
    d.t(cx, HEADER_Y + 38, label, 13, col if is_focal else MUTED, KR, weight=600 if is_focal else 400)

# 레인 이름
for k, (l1, l2) in enumerate(LANES):
    my = LANE_Y0 + k * LANE_H + LANE_H // 2 + 4
    f1 = MONO if is_ascii(l1) else KR
    f2 = MONO if is_ascii(l2) else KR
    s1 = 13 if f1 == KR else 11
    s2 = 12 if f2 == KR else 11
    fit(l1, s1, LABEL_W - 16)
    fit(l2, s2, LABEL_W - 16)
    d.t(12 + (LABEL_W - 12) // 2, my - 4, l1, s1, INK, f1, weight=600)
    d.t(12 + (LABEL_W - 12) // 2, my + 16, l2, s2, MUTED, f2)

# B·C 워커 노드 테두리 (화살표·노드보다 먼저 그림)
bx, by, bw, bh = node_rect(1, 2)
draw_zone(bx - 8, LANE_Y0 + 1 * LANE_H + 10, bw + 16, bh + 38, "배치 노드", ACC)

cx0, cy0, cw0, ch0 = node_rect(2, 0)
cx2, _, cw2, _ = node_rect(2, 2)
draw_zone(cx0 - 8, LANE_Y0 + 2 * LANE_H + 10, (cx2 + cw2 + 8) - (cx0 - 8), ch0 + 38, "워크로드 노드 (고정)", BAD)


# 화살표 (nodes 보다 먼저 그림, 직각 수평만 사용)
def h_arrow(lane, s_from, s_to, label, col, marker, dash=None, sub=None, label_dx=0):
    x1, y1, w1, h1 = node_rect(lane, s_from)
    x2, y2, w2, h2 = node_rect(lane, s_to)
    my = y1 + h1 // 2
    sx = x1 + w1
    ex = x2 - 2
    d.arrow([(sx, my), (ex, my)], col, m=marker, sw=1.6 if col == ACC else 1.4, dash=dash)
    mx = (sx + ex) // 2 + label_dx
    fl = MONO if is_ascii(label) else KR
    lsz = 11 if fl == MONO else 12
    d.t(mx, my - 10, label, lsz, col, fl, "middle", 600)
    if sub:
        fs = MONO if is_ascii(sub) else KR
        ssz = 11 if fs == MONO else 12
        d.t(mx, my + 18, sub, ssz, MUTED, fs, "middle")


# 경로 A: A1(스냅샷 생성) + A2(BSL 메타만 전송) + 원 스토리지 잔류
h_arrow(0, 0, 1, "A1", OK, "ok")

ax1, ay1, aw1, ah1 = node_rect(0, 1)
ax3, ay3, aw3, ah3 = node_rect(0, 3)
# A 끝 상자 2개 (BSL 상단 + 원 스토리지 하단)
A_TOP_Y = LANE_Y0 + 22
A_BOX_H = 46
A_BOT_Y = A_TOP_Y + A_BOX_H + 10  # LANE_Y0 + 78
a_top_my = A_TOP_Y + A_BOX_H // 2  # LANE_Y0 + 45 (ay1=LANE_Y0+38..122 평면 변 안쪽)
a_bot_my = A_BOT_Y + A_BOX_H // 2  # LANE_Y0 + 101 (ay1=LANE_Y0+38..122 평면 변 안쪽)

d.arrow([(ax1 + aw1, a_top_my), (ax3 - 2, a_top_my)], OK, m="ok", sw=1.4, dash="5 4")
d.t((ax1 + aw1 + ax3) // 2, a_top_my - 8, "A2 메타 JSON만 전송", 12, OK, KR, "middle", 600)

d.arrow([(ax1 + aw1, a_bot_my), (ax3 - 2, a_bot_my)], OK, m="ok", sw=1.4, dash="2 4")
d.t((ax1 + aw1 + ax3) // 2, a_bot_my - 8, "노드 읽기 없음", 12, MUTED, KR, "middle", 400)

# 경로 B: CSI 스냅샷 뒤 데이터 이동 (B2 가 focal 화살표)
h_arrow(1, 0, 1, "B1", INFO, "info")
h_arrow(1, 1, 2, "B2", ACC, "acc", label_dx=-4)
h_arrow(1, 2, 3, "B3", INFO, "info", label_dx=4)

# 경로 C: FSB (라이브 파일시스템 백업)
h_arrow(2, 0, 1, "C1", WARN, "warn")
h_arrow(2, 1, 2, "C2", BAD, "bad")
h_arrow(2, 2, 3, "C3", BAD, "bad", label_dx=4)

# 노드 상자
STATE_STYLE = {
    "focal": (ACC, "1F", 1.6),
    "info": (INFO, "12", 1.1),
    "ok": (OK, "12", 1.1),
    "warn": (WARN, "12", 1.1),
    "bad": (BAD, "14", 1.2),
}


def draw_node_box(nx, ny, nw, nh, title, lines, st):
    cx = nx + nw // 2
    col, op, sw = STATE_STYLE[st]
    d.o.append(f'<rect x="{nx}" y="{ny}" width="{nw}" height="{nh}" rx="6" fill="{PAPER}"/>')
    d.tone(nx, ny, nw, nh, col, r=6, op=op, sw=sw)

    ft = MONO if is_ascii(title) else KR
    ts = 13 if ft == KR else 12
    fit(title, ts, nw - 10)

    n = len(lines)
    if n == 1:
        ys = [ny + 32, ny + 56]
    elif n == 2:
        ys = [ny + 24, ny + 46, ny + 66]
    else:
        ys = [ny + 19, ny + 38, ny + 56, ny + 74]

    d.t(cx, ys[0], title, ts, col if st in ("focal", "bad") else INK, ft, weight=600)
    for idx, line in enumerate(lines):
        fl = MONO if is_ascii(line) else KR
        ls = 12 if fl == KR else 11
        fit(line, ls, nw - 8)
        fill_c = MUTED
        wgt = 400
        if st == "bad" and idx == 0:
            fill_c = col
        elif st == "focal" and idx == n - 1:
            fill_c = col
            wgt = 600
        d.t(cx, ys[idx + 1], line, ls, fill_c, fl, weight=wgt)


for lane, step, title, lines, st in NODES:
    nx, ny, nw, nh = node_rect(lane, step)
    draw_node_box(nx, ny, nw, nh, title, lines, st)

# A 경로 끝 상자 2개 분리 (BSL + 원 스토리지)
for box_y, title, sub, st in (
    (A_TOP_Y, "BSL 오브젝트 저장소", "메타 JSON만 저장", "info"),
    (A_BOT_Y, "원 스토리지 백엔드", "데이터 잔류", "ok"),
):
    cx = ax3 + aw3 // 2
    col, op, sw = STATE_STYLE[st]
    d.o.append(f'<rect x="{ax3}" y="{box_y}" width="{aw3}" height="{A_BOX_H}" rx="6" fill="{PAPER}"/>')
    d.tone(ax3, box_y, aw3, A_BOX_H, col, r=6, op=op, sw=sw)
    fit(title, 13, aw3 - 10)
    fit(sub, 12, aw3 - 10)
    d.t(cx, box_y + 20, title, 13, INK, KR, weight=600)
    d.t(cx, box_y + 39, sub, 12, MUTED, KR)

d.legend(
    LEGEND_Y,
    [
        ("데이터 이동 핵심", ACC),
        ("노드 I/O 없음", OK),
        ("CSI·BSL 흐름", INFO),
        ("라이브 접근", WARN),
        ("워크로드 경합", BAD),
    ],
)

out = ASSETS / "02-03.volume-backup-read-paths.svg"
d.save(str(out))
print(f"wrote {out.name} viewBox={W}x{H}")
