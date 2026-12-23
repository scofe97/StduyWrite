# 사실 출처: BIND 9 ARM, macOS resolver(5)·dig(1), systemd-resolved, Kubernetes Customizing DNS Service
# 타입 스펙: type-steps
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, INFO, KR, MONO


class Canvas(D):
    """dd.py 무수정으로 부제·범례 한글을 13px 로 렌더한다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 13 * 0.62 for ch in lab)
            x += int(tw) + 48


def draw_icon(d, kind, cx, cy, c):
    """24x24 미니멀 라인 아이콘 (aria-hidden 장식)."""
    if kind == "server":
        d.o.append(f'<rect x="{cx - 10}" y="{cy - 9}" width="20" height="7" rx="2" fill="none" stroke="{c}" stroke-width="1.5"/>')
        d.o.append(f'<rect x="{cx - 10}" y="{cy + 2}" width="20" height="7" rx="2" fill="none" stroke="{c}" stroke-width="1.5"/>')
        d.o.append(f'<circle cx="{cx - 5}" cy="{cy - 5.5}" r="1.2" fill="{c}"/>')
        d.o.append(f'<circle cx="{cx - 5}" cy="{cy + 5.5}" r="1.2" fill="{c}"/>')
    elif kind == "split":
        d.o.append(f'<path d="M {cx - 10} {cy} H {cx - 2} L {cx + 4} {cy - 7} H {cx + 10}" fill="none" stroke="{c}" stroke-width="1.6"/>')
        d.o.append(f'<path d="M {cx - 2} {cy} L {cx + 4} {cy + 7} H {cx + 10}" fill="none" stroke="{c}" stroke-width="1.6"/>')
        d.o.append(f'<circle cx="{cx - 10}" cy="{cy}" r="2" fill="{c}"/>')
        d.o.append(f'<circle cx="{cx + 10}" cy="{cy - 7}" r="2" fill="{c}"/>')
        d.o.append(f'<circle cx="{cx + 10}" cy="{cy + 7}" r="2" fill="{c}"/>')
    elif kind == "pod":
        pts = f"{cx},{cy - 11} {cx + 10},{cy - 5} {cx + 10},{cy + 5} {cx},{cy + 11} {cx - 10},{cy + 5} {cx - 10},{cy - 5}"
        d.o.append(f'<polygon points="{pts}" fill="none" stroke="{c}" stroke-width="1.5"/>')
        d.o.append(f'<path d="M {cx - 10} {cy - 5} L {cx} {cy} L {cx + 10} {cy - 5} M {cx} {cy} V {cy + 11}" fill="none" stroke="{c}" stroke-width="1.3"/>')


W, H = 960, 440
d = Canvas(
    W,
    H,
    "3-STEP DNS DIAGNOSIS",
    "DNS 이름 해석 3단계 계층별 진단 순서",
    "1단계 권한 서버 직접 질의(dig @10.0.0.53), 2단계 OS Split DNS 분기 확인(scutil·dscacheutil·resolvectl), 3단계 클러스터 Pod 확인(nslookup ;) 순서로 고장 층을 좁힌다.",
    "권한 서버 → OS Split DNS → 클러스터 Pod 순으로 확인해 고장 구간을 분리",
)

STEPS = [
    {
        "num": "01",
        "title": "1단계 · 권한 서버 직접 질의",
        "cmd1": "dig @10.0.0.53 +short",
        "cmd2": "api · demo.apps",
        "chk1": "점검: 존 파일 · rndc reload",
        "chk2": "방화벽 53 · allow-query",
        "icon": "server",
        "focal": False,
    },
    {
        "num": "02",
        "title": "2단계 · OS Split DNS 확인",
        "cmd1": "scutil --dns · dscacheutil",
        "cmd2": "resolvectl status · query",
        "chk1": "점검: /etc/resolver · ~도메인",
        "chk2": "macOS 는 dig 대신 dscacheutil",
        "icon": "split",
        "focal": True,
    },
    {
        "num": "03",
        "title": "3단계 · 클러스터 Pod 확인",
        "cmd1": "kubectl run ... busybox",
        "cmd2": "nslookup api… · github.com",
        "chk1": "점검: coredns ConfigMap",
        "chk2": "스텁 블록 · 노드 resolv.conf",
        "icon": "pod",
        "focal": False,
    },
]

OUTER_X = 48
STAGE_W = 288
RAIL_Y = 160
RAIL_H = 44
MED_CY = RAIL_Y + RAIL_H // 2  # 182
MED_R = 28
NUM_Y = 116

# 1. Contiguous horizontal rail (3 equal segments touching end to end)
for i, st in enumerate(STEPS):
    sx = OUTER_X + i * STAGE_W
    if st["focal"]:
        d.o.append(f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" fill="{ACC}14"/>')
        d.line(sx, RAIL_Y, sx + STAGE_W, RAIL_Y, ACC, 1.3)
        d.line(sx, RAIL_Y + RAIL_H, sx + STAGE_W, RAIL_Y + RAIL_H, ACC, 1.3)
    else:
        fill = PAPER2 if i % 2 == 0 else "#1D2430"
        d.o.append(f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" fill="{fill}"/>')
        d.line(sx, RAIL_Y, sx + STAGE_W, RAIL_Y, RULE, 0.9)
        d.line(sx, RAIL_Y + RAIL_H, sx + STAGE_W, RAIL_Y + RAIL_H, RULE, 0.9)

# 2. Numbers, vertical guides, medallions, and stage copy
for i, st in enumerate(STEPS):
    cx = OUTER_X + i * STAGE_W + STAGE_W // 2
    col = ACC if st["focal"] else INFO

    # Step number + vertical guide
    d.t(cx, NUM_Y, st["num"], 12, col, MONO, "middle", 600)
    d.line(cx, NUM_Y + 8, cx, RAIL_Y - 12, col, 1.1)

    # Medallion: opaque paper mask + outline + icon
    d.o.append(f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{PAPER}" stroke="none"/>')
    if st["focal"]:
        d.o.append(f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{ACC}18" stroke="{ACC}" stroke-width="1.5"/>')
    else:
        d.o.append(f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{PAPER2}" stroke="{INFO}" stroke-width="1.2"/>')
    draw_icon(d, st["icon"], cx, MED_CY, col)

    # Title + commands + failure checks
    d.t(cx, 244, st["title"], 15, ACC if st["focal"] else INK, KR, "middle", 600)
    d.t(cx, 274, st["cmd1"], 12, INK, MONO)
    d.t(cx, 294, st["cmd2"], 12, MUTED, MONO)
    d.line(cx - 104, 310, cx + 104, 310, RULE, 0.8)
    d.t(cx, 332, st["chk1"], 13, INK if st["focal"] else MUTED, KR)
    d.t(cx, 354, st["chk2"], 13, MUTED, KR)

d.legend(388, [
    ("순차 진단 단계", INFO),
    ("주요 함정 구간 (OS 리졸버 우회 · ~)", ACC),
])

d.save("02-01.dns-diagnosis-steps.svg")
