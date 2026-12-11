# 타입 스펙: type-architecture
# 02-01.etcd-write-path — 통합 배치와 전용 배치에서 쓰기 요청이 etcd 쿼럼에 닿는 경로
# 선언: 구성요소가 어느 머신 경계 안팎에 있는지가 논지라 sequence 가 아니라 존으로 묶은 architecture 다.
# 방향: 쓰기 요청이 흐르는 방향(좌 → 우)이고 복제도 리더에서 팔로워로 같은 방향이다.
# 값: 2379·2380 포트, 하트비트 100ms, 선출 1000ms, 선출 ≥ RTT × 10, 쿼럼 2/3 은 etcd 공식 문서 값이다(책에는 값이 없다).
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dd import D, INK, MUTED, SOFT, ACC, WARN, INFO, KR, MONO

W, H = 1000, 556
ROW_H0 = (100, 288)           # 두 줄의 머리글 y
NODE_H = 44

d = D(W, H, "WRITE PATH · 02-01",
      "쓰기 요청이 etcd 쿼럼에 닿는 경로",
      "통합 배치는 API 서버와 etcd 가 한 머신에 있고 전용 배치는 둘 사이에 네트워크 구간이 하나 더 생긴다.",
      lead="어느 쪽이든 멤버 사이 복제 구간의 지연이 쓰기 속도를 정한다")


def node(x, y, w, lines, c=INFO, focal=False):
    if focal:
        d.tone(x, y, w, NODE_H, ACC, 6, "12", 1.4)
        c = ACC
    else:
        d.tone(x, y, w, NODE_H, c, 6, "10", 1.1)
    d.t(x + w / 2, y + 19, lines[0], 13, c, KR, "middle", 600)
    d.t(x + w / 2, y + 36, lines[1], 13, MUTED, KR)


def zone(x, y, w, h, label):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#F5F5F3" fill-opacity="0.02" '
               f'stroke="#F5F5F3" stroke-opacity="0.18" stroke-width="0.9" stroke-dasharray="5 4"/>')
    d.t(x + 12, y + 18, label, 13, MUTED, KR, "start")


def row(h0, title, kind):
    d.t(12, h0, title, 14, INK, KR, "start", 600)
    f1_top = h0 + 46
    f2_top = f1_top + 64
    lead_top = (f1_top + f2_top) // 2 + 0          # 리더·API·클라이언트 가운데 줄
    cy = lead_top + NODE_H / 2
    # 존 (화살표보다 먼저 그린다)
    if kind == "colo":
        zone(172, lead_top - 32, 400, NODE_H + 44, "컨트롤 플레인 머신 1")
    else:
        zone(172, lead_top - 32, 160, NODE_H + 44, "컨트롤 플레인 머신")
        zone(412, h0 + 14, 500, 156, "전용 etcd 머신 ×3")
    # 클라이언트 → API 서버
    node(24, lead_top, 96, ("클라이언트", "쓰기 요청"), MUTED)
    d.path(f"M 124 {cy} L 184 {cy}", MUTED, 1.5, m="ar")
    node(188, lead_top, 128, ("kube-apiserver", "요청 수신"))
    # API 서버 → etcd 리더
    d.path(f"M 320 {cy} L 424 {cy}", INFO, 1.5, m="info")
    d.chip(372, cy - 20, "2379", INFO, 11)
    if kind == "colo":
        d.t(372, cy + 22, "같은 머신", 13, MUTED, KR)
    else:
        d.t(372, cy + 22, "네트워크 1홉", 13, WARN, KR)
    node(428, lead_top, 128, ("etcd 리더", "쿼럼 2/3 확인"), focal=True)
    # 리더 → 팔로워 두 대 (복제)
    name = ("머신 2 · etcd 팔로워", "머신 3 · etcd 팔로워") if kind == "colo" else ("etcd-2 · 팔로워", "etcd-3 · 팔로워")
    for top, nm in ((f1_top, name[0]), (f2_top, name[1])):
        node(724, top, 176, (nm, "로그 복제 수신"))
        ty = top + NODE_H / 2
        d.path(f"M 560 {cy} L 640 {cy} L 640 {ty} L 720 {ty}", ACC, 1.5, m="acc")
        d.chip(682, ty - 20, "2380", ACC, 11)


row(ROW_H0[0], "통합 배치 · colocated", "colo")
row(ROW_H0[1], "전용 배치 · dedicated", "ded")

# 복제 구간 기본값
d.t(24, 494, "복제 구간 기본값", 13, MUTED, KR, "start")
d.chip(228, 490, "하트비트 100ms", ACC, 11)
d.chip(372, 490, "선출 1000ms", ACC, 11)
d.chip(520, 490, "선출 ≥ RTT × 10", ACC, 11)

d.legend(512, [("복제 구간(지연이 붙는 자리)", ACC), ("전용 배치에서 늘어나는 구간", WARN), ("컨트롤 플레인 구성요소", INFO)])
d.save(str(Path(__file__).resolve().parent.parent / "02-01.etcd-write-path.svg"))
print("ok 02-01.etcd-write-path")
