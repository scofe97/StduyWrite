# 타입 스펙: type-process
# 02-01.chapter-overview — 2장 배포 모델 전체 지도
# 선언: 슬롯(문서·절 번호·절 제목·결정할 것)이 카드마다 반복되는 단계 지도 → semantic-patterns "Stage framework with semantic slots".
# 칸 사이로 건너가는 데이터가 없고 화살표는 읽는 순서라 data-flow 가 아니라 process 다.
# 윗줄은 02-01(이 편) §1~§4, 아랫줄은 02-02(다음 편) §1~§2 와 책 밖 보강(02-02 §3)이다.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dd import D, INK, MUTED, SOFT, OK, INFO, RULE, KR, MONO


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
            x += 40 + sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)


W, H = 1000, 540
ZX0 = 16
X0, GAP = 28, 24
CARD_W = 212
CARD_H = 116
Z1_Y, Z1_H = 96, 160
Z2_Y, Z2_H = 300, 160
ROW1_Y = Z1_Y + 32
ROW2_Y = Z2_Y + 32

d = D13(
    W, H, "CHAPTER MAP · 02-01",
    "2장 배포 모델 전체 지도",
    "윗줄 02-01 §1~§4 는 이 편, 아랫줄 02-02 §1~§2 와 부록 02-02 §3 은 다음 편이며 각 카드가 그 절의 결정을 보인다.",
    lead="이 편은 무엇을 어디에 둘지, 다음 편은 그것을 어떻게 만들고 올릴지 다룬다",
)


def zone(x, y, w, h, label, c):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="#F5F5F3" fill-opacity="0.02" stroke="{c}" stroke-opacity="0.35" '
        f'stroke-width="1.0" stroke-dasharray="5 4"/>'
    )
    d.t(x + 12, y + 20, label, 13, c, KR, "start", 600)


# 두 편을 점선 구획으로 분리
zone(ZX0, Z1_Y, CARD_W * 4 + GAP * 3 + 24, Z1_H, "02-01 (이 편)", INFO)
zone(ZX0, Z2_Y, CARD_W * 3 + GAP * 2 + 24, Z2_H, "02-02 (다음 편)", MUTED)

CARDS = [
    # (줄, 칸, 태그, 제목 줄들, 결정할 것, 색)
    (0, 0, "02-01 §1", ("매니지드와", "자체 구축"), "매니지드 대 자체 구축", INFO),
    (0, 1, "02-01 §2", ("배포 자동화 방식",), "기성 도구 대 맞춤 자동화", INFO),
    (0, 2, "02-01 §3", ("아키텍처와", "토폴로지 설계"), "etcd 배치 · 계층 · 연합", INFO),
    (0, 3, "02-01 §4", ("인프라 계층 설계와", "네트워크 분리"), "머신 유형 · LB 분리", INFO),
    (1, 0, "02-02 §1", ("인프라 자동화와", "머신 프로비저닝 전략"), "머신 이미지 · 노드 조인", MUTED),
    (1, 1, "02-02 §2", ("애드온과", "업그레이드"), "애드온 · 업그레이드 전략", MUTED),
    (1, 2, "부록 · 02-02 §3", ("책 밖 보강:", "API 주소 한 칸"), "API 서버 주소(kubeconfig)", OK),
]


def pos(row, col):
    return X0 + (CARD_W + GAP) * col, (ROW1_Y if row == 0 else ROW2_Y)


for row, col, tag, title, sub, c in CARDS:
    x, y = pos(row, col)
    d.tone(x, y, CARD_W, CARD_H, c, 6, "10", 1.2)
    is_kr = any("가" <= ch <= "힣" for ch in tag)
    d.t(x + 14, y + 24, tag, 13 if is_kr else 12, c, KR if is_kr else MONO, "start", 600)
    for k, line in enumerate(title):
        d.t(x + 14, y + 48 + k * 20, line, 14, INK, KR, "start", 600)
    d.t(x + 14, y + 100, sub, 13, MUTED, KR, "start")

# 같은 줄 화살표: 카드 사이 가로
for row, ncards in ((0, 4), (1, 3)):
    for col in range(ncards - 1):
        x, y = pos(row, col)
        d.path(
            f"M {x + CARD_W + 4} {y + CARD_H / 2} L {x + CARD_W + GAP - 4} {y + CARD_H / 2}",
            MUTED, 1.6, m="ar",
        )

# 02-01 §4 → 02-02 §1: 윗줄 끝에서 아랫줄 처음으로 ㄷ자 (존 라벨 오른쪽으로 여유 있게 진입)
x4, y4 = pos(0, 3)
x5, y5 = pos(1, 0)
cx4 = x4 + CARD_W / 2
cx5 = x5 + CARD_W * 0.72
mid = (Z1_Y + Z1_H + Z2_Y) / 2
d.path(
    f"M {cx4} {y4 + CARD_H + 4} L {cx4} {mid} L {cx5} {mid} L {cx5} {y5 - 4}",
    MUTED, 1.6, m="ar",
)

d.legend(496, [("02-01 (이 편)", INFO), ("02-02 (다음 편)", MUTED), ("책 밖 보강(정본 링크)", OK)])
d.save(str(Path(__file__).resolve().parent.parent / "02-01.chapter-overview.svg"))
print("ok 02-01.chapter-overview")
