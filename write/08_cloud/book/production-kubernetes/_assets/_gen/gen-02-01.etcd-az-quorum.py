# 타입 스펙: type-deployment
# 02-01.etcd-az-quorum — etcd 3멤버의 가용 영역 2개(2+1) 대 3개(1+1+1) 배치와 장애 시 쿼럼 대조
# 선언: 실제 인프라 경계(AZ) 안에 etcd 멤버를 몇 대 배치했는지가 장애 결과를 결정하므로 deployment 다.
# 값: 3멤버 과반(쿼럼) = 2, 피어 포트 2380 은 etcd 공식 문서 기준이다.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dd import D, PAPER, INK, MUTED, SOFT, ACC, OK, BAD, INFO, RULE, KR, MONO


class D13(D):
    """dd.py 수정 없이 13px 한글 가독성(kr-ratio >= 1.3%)을 맞추는 로컬 래퍼."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.t(12, 74, lead, 13, MUTED, KR, "start")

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
            x += 34 + sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)


W, H = 1000, 560

d = D13(
    W, H, "AZ QUORUM · 02-01",
    "etcd 3멤버의 가용 영역 배치와 AZ 1개 장애 시 쿼럼",
    "AZ 2개(2+1)에서는 AZ-a 장애 시 1/3만 남아 과반 2에 못 미쳐 중단되고, AZ 3개(1+1+1)에서는 2/3가 남아 합의를 유지한다.",
    lead="3멤버의 과반(쿼럼)은 2대다 · 한 영역 장애를 견디려면 영역 3곳에 1대씩 나눈다",
)


def az_zone(x, y, w, h, label, c):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{c}" fill-opacity="0.04" stroke="{c}" stroke-opacity="0.55" '
        f'stroke-width="1.1" stroke-dasharray="5 4"/>'
    )
    d.t(x + 12, y + 22, label, 13, c, KR, "start", 600)


def member_node(x, y, w, h, name, state, c):
    d.tone(x, y, w, h, c, 6, "12", 1.2)
    # deployment 노드 타입 태그 (ASCII 10px mono)
    d.o.append(
        f'<rect x="{x + 8}" y="{y + 8}" width="44" height="16" rx="2" '
        f'fill="{PAPER}" stroke="{c}" stroke-width="0.8"/>'
    )
    d.t(x + 30, y + 19, "NODE", 10, c, MONO, "middle", 600)
    d.t(x + w - 10, y + 20, ":2380", 11, MUTED, MONO, "end")
    d.t(x + w / 2, y + 48, name, 14, INK, MONO, "middle", 600)
    d.t(x + w / 2, y + 72, state, 13, c, KR, "middle", 600)


def result_box(x, y, w, h, l1, l2, l3, c):
    d.tone(x, y, w, h, c, 6, "14", 1.4)
    d.t(x + w / 2, y + 32, l1, 15, c, KR, "middle", 600)
    d.t(x + w / 2, y + 58, l2, 13, INK, KR, "middle")
    d.t(x + w / 2, y + 82, l3, 13, MUTED, KR, "middle")


# ---- 상단: AZ 2개 배치 (2 + 1) ----
t1 = 104
d.t(12, t1, "AZ 2개 배치 (2 + 1) — AZ-a 장애 시 과반 상실", 14, INK, KR, "start", 600)
zy1 = t1 + 14
ny1 = zy1 + 36
az_zone(24, zy1, 356, 136, "AZ-a · 장애 발생 (2대 손실)", BAD)
member_node(40, ny1, 152, 86, "etcd-1", "중단 (손실)", BAD)
member_node(212, ny1, 152, 86, "etcd-2", "중단 (손실)", BAD)

az_zone(400, zy1, 200, 136, "AZ-b · 정상 (1대)", INFO)
member_node(424, ny1, 152, 86, "etcd-3", "단독 생존", INFO)

d.path(f"M 604 {zy1 + 68} L 664 {zy1 + 68}", BAD, 1.6, m="bad")
result_box(668, zy1 + 16, 292, 104, "생존 1 / 3 · 쿼럼 상실", "쓰기 · 선형화 읽기 중단", "과반 2 미달로 선출 불가", BAD)

# ---- 하단: AZ 3개 배치 (1 + 1 + 1) ----
t2 = 304
d.t(12, t2, "AZ 3개 배치 (1 + 1 + 1) — AZ-a 장애 시 쿼럼 유지", 14, INK, KR, "start", 600)
zy2 = t2 + 14
ny2 = zy2 + 36
az_zone(24, zy2, 172, 136, "AZ-a · 장애 (1대)", BAD)
member_node(36, ny2, 148, 86, "etcd-1", "중단 (손실)", BAD)

az_zone(216, zy2, 176, 136, "AZ-b · 정상 (1대)", OK)
member_node(230, ny2, 148, 86, "etcd-2", "생존 · 리더", OK)

az_zone(436, zy2, 176, 136, "AZ-c · 정상 (1대)", OK)
member_node(450, ny2, 148, 86, "etcd-3", "생존 · 팔로워", OK)

# focal 1곳: AZ-b ↔ AZ-c 피어 합의 유지 연결
d.path(f"M 382 {ny2 + 43} L 446 {ny2 + 43}", ACC, 1.8, m="acc", dash="5 4")
d.t(414, ny2 + 28, "2380", 12, ACC, MONO, "middle", 600)
d.t(414, ny2 + 64, "합의", 13, ACC, KR, "middle", 600)

d.path(f"M 616 {zy2 + 68} L 664 {zy2 + 68}", OK, 1.6, m="ok")
result_box(668, zy2 + 16, 292, 104, "생존 2 / 3 · 쿼럼 유지", "쓰기 · 읽기 정상 동작", "AZ 1개 장애 허용 (과반 2)", OK)

d.legend(
    516,
    [
        ("장애 영역 · 쿼럼 상실", BAD),
        ("단독 생존 (과반 미달)", INFO),
        ("정상 생존 · 쿼럼 유지", OK),
        ("생존 피어 합의(2380)", ACC),
    ],
)
d.save(str(Path(__file__).resolve().parent.parent / "02-01.etcd-az-quorum.svg"))
print("ok 02-01.etcd-az-quorum")
