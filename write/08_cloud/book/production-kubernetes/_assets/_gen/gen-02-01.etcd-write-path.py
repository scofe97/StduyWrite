# 타입 스펙: type-architecture
# 02-01.etcd-write-path — 통합 배치와 전용 배치에서 쓰기 요청이 etcd 쿼럼에 닿는 경로
# 선언: 구성요소가 어느 머신 경계 안팎에 있는지가 논지라 존으로 묶은 architecture 다.
# 방향: 좌 → 우로 쓰기 요청과 피어 복제가 흐르고, 팔로워 → 리더로 과반 ACK 응답이 돌아온다.
# 값: 2379(클라이언트)·2380(피어) 포트, 하트비트 100ms, 선출 1000ms, 선출 ≥ RTT × 10, 쿼럼 2/3 은 etcd 공식 문서 값이다.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dd import D, PAPER, INK, MUTED, SOFT, ACC, OK, WARN, INFO, RULE, KR, MONO


class D13(D):
    """dd.py 수정 없이 13px 한글 가독성(kr-ratio >= 1.3%)을 맞추는 로컬 래퍼."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.t(12, 74, lead, 13, MUTED, KR, "start")

    def chip(s, cx, cy, txt, c=MUTED, size=13, pad=7):
        is_kr = any("가" <= ch <= "힣" for ch in str(txt))
        w = sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt)) + pad * 2
        s.o.append(
            f'<rect x="{cx - w / 2:.1f}" y="{cy - 11}" width="{w:.1f}" height="22" '
            f'rx="4" fill="{PAPER}" stroke="{c}" stroke-width="0.9"/>'
        )
        s.t(cx, cy + 4.5, txt, size, c, KR if is_kr else MONO)

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            x += 36 + sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)


W, H = 1000, 668
ROW_H0 = (104, 344)
NODE_H = 48

d = D13(
    W, H, "WRITE PATH · 02-01",
    "쓰기 요청이 etcd 쿼럼에 닿는 경로",
    "통합 배치는 API 서버와 etcd 가 한 머신에 있고 전용 배치는 전용 etcd 머신 3대가 따로 떨어져 네트워크 구간이 추가된다.",
    lead="어느 쪽이든 멤버 사이 복제 지연이 쓰기마다 붙는다 (로컬 멤버가 리더인 예시)",
)


def node(x, y, w, lines, c=INFO, focal=False):
    if focal:
        d.tone(x, y, w, NODE_H, ACC, 6, "12", 1.4)
        c = ACC
    else:
        d.tone(x, y, w, NODE_H, c, 6, "10", 1.1)
    d.t(x + w / 2, y + 20, lines[0], 13, c, KR, "middle", 600)
    d.t(x + w / 2, y + 39, lines[1], 13, MUTED, KR)


def zone(x, y, w, h, label):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="#F5F5F3" fill-opacity="0.02" stroke="#F5F5F3" stroke-opacity="0.22" '
        f'stroke-width="0.9" stroke-dasharray="5 4"/>'
    )
    d.t(x + 10, y + 19, label, 13, MUTED, KR, "start")


def row(h0, title, kind):
    d.t(12, h0, title, 14, INK, KR, "start", 600)
    z1_top = h0 + 16
    f1_top = z1_top + 28
    z2_top = z1_top + 96
    f2_top = z2_top + 28
    ty1 = f1_top + NODE_H / 2          # h0 + 68
    ty2 = f2_top + NODE_H / 2          # h0 + 164
    cy = (ty1 + ty2) / 2               # h0 + 116
    lead_top = cy - NODE_H / 2         # h0 + 92

    # 머신 경계 존 (화살표보다 먼저 그린다)
    if kind == "colo":
        zone(140, lead_top - 32, 452, NODE_H + 44, "컨트롤 플레인 머신 1")
        zone(768, z1_top, 200, 84, "컨트롤 플레인 머신 2")
        zone(768, z2_top, 200, 84, "컨트롤 플레인 머신 3")
    else:
        zone(140, lead_top - 32, 148, NODE_H + 44, "컨트롤 플레인")
        zone(440, lead_top - 32, 152, NODE_H + 44, "전용 etcd 머신 1")
        zone(768, z1_top, 200, 84, "전용 etcd 머신 2")
        zone(768, z2_top, 200, 84, "전용 etcd 머신 3")

    # 1. 클라이언트 → API 서버 (44px ≥ 168/4 → short advice 0건)
    node(12, lead_top, 88, ("클라이언트", "쓰기 요청"), MUTED)
    d.path(f"M 104 {cy} L 148 {cy}", MUTED, 1.5, m="ar")
    node(152, lead_top, 124, ("kube-apiserver", "요청 수신"), INFO)

    # 2. API 서버 → etcd 리더 (2379 클라이언트 포트)
    d.path(f"M 280 {cy} L 448 {cy}", INFO, 1.5, m="info")
    d.chip(364, cy - 22, "2379 · 클라이언트", INFO, 13, pad=6)
    if kind == "colo":
        d.t(364, cy + 24, "같은 머신", 13, MUTED, KR)
    else:
        d.t(364, cy + 24, "네트워크 구간 추가", 13, WARN, KR)
    node(452, lead_top, 128, ("etcd-1 · 리더", "쿼럼 2/3 확인"), focal=True)

    # 3. 리더 → 팔로워 2대 (2380 피어 복제) + 4. 팔로워 → 리더 (ACK 2/3)
    names = ("etcd-2 · 팔로워", "etcd-3 · 팔로워")
    node(780, f1_top, 176, (names[0], "로그 복제 · fsync"), INFO)
    node(780, f2_top, 176, (names[1], "로그 복제 · fsync"), INFO)

    # 위 팔로워: 바깥쪽 ACC 복제, 안쪽 OK ACK (교차 없음)
    d.path(f"M 584 {cy - 12} L 632 {cy - 12} L 632 {ty1 - 8} L 776 {ty1 - 8}", ACC, 1.6, m="acc")
    d.path(f"M 776 {ty1 + 10} L 664 {ty1 + 10} L 664 {cy - 4} L 584 {cy - 4}", OK, 1.4, m="ok", dash="5 4")

    # 아래 팔로워: 바깥쪽 ACC 복제, 안쪽 OK ACK (교차 없음)
    d.path(f"M 584 {cy + 12} L 632 {cy + 12} L 632 {ty2 + 8} L 776 {ty2 + 8}", ACC, 1.6, m="acc")
    d.path(f"M 776 {ty2 - 10} L 664 {ty2 - 10} L 664 {cy + 4} L 584 {cy + 4}", OK, 1.4, m="ok", dash="5 4")

    # 포트·ACK 라벨 (선에 닿지 않게 여유 확보)
    d.t(704, ty1 - 18, "2380 · 피어", 13, ACC, KR, "middle", 600)
    d.t(704, ty2 + 26, "2380 · 피어", 13, ACC, KR, "middle", 600)
    d.chip(712, cy, "ACK · 2/3", OK, 13, pad=6)


row(ROW_H0[0], "통합 배치 · colocated (컨트롤 플레인 3대 공용)", "colo")
row(ROW_H0[1], "전용 배치 · dedicated (전용 etcd 머신 3대 분리)", "ded")

# 기본값 vs 튜닝 하한 시각 분리
d.line(12, 560, W - 48, 560, RULE, 0.7, dash="3 4")
d.t(16, 594, "기본값", 13, INFO, KR, "start", 600)
d.chip(144, 589, "하트비트 100ms", INFO, 13, pad=7)
d.chip(284, 589, "선출 1000ms", INFO, 13, pad=7)
d.line(364, 574, 364, 604, RULE, 1.0)
d.t(380, 594, "튜닝 하한", 13, ACC, KR, "start", 600)
d.chip(576, 589, "선출 ≥ 왕복 시간(RTT) × 10", ACC, 13, pad=8)

d.legend(
    620,
    [
        ("피어 복제 · 리더", ACC),
        ("팔로워 과반 ACK", OK),
        ("전용 배치 추가 구간", WARN),
        ("클러스터 구성요소", INFO),
    ],
)
d.save(str(Path(__file__).resolve().parent.parent / "02-01.etcd-write-path.svg"))
print("ok 02-01.etcd-write-path")
