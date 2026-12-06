# 사실 출처: 01-04.정적·동적 Agent 와 Label·실행환경.md 「3. Label 은 관리자가 붙인 약속」 111~115행
# 타입 스펙: type-data-flow
"""01-04 라벨 칸 문자열이 이름표 집합이 되고 잡의 라벨 식과 맞는지 갈리는 흐름 — 도식 생성기.

실행: cd ~/runners-high/write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-01-04.label-parse.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import (D, PAPER, PAPER2, INK, MUTED, RULE, OK, BAD, INFO,  # noqa: E402
                KR, MONO)

W, H = 960, 412

d = D(
    W, H,
    "JENKINS · LABEL PARSE",
    "라벨 칸 문자열이 이름표 집합이 되는 과정",
    "라벨 칸에 따옴표 없이 적은 team-a build 는 이름표 둘로 나뉘어 큐에 남고, 큰따옴표로 묶으면 이름표 하나로 Executor 에 배정된다",
    lead="같은 문자열도 큰따옴표 유무에 따라 이름표 집합이 갈립니다",
)

X0 = 30
CW, GAP = 148, 40
CH = 52
COLS = [X0 + i * (CW + GAP) for i in range(5)]


def fam(txt):
    return KR if any("가" <= c <= "힣" for c in txt) else MONO


# 열 머리
HY, HH = 92, 28
for x, title in zip(COLS, ["라벨 칸", "Label.parse", "이름표 집합",
                           "잡의 라벨 식과 대조", "빌드"]):
    d.box(x, HY, CW, HH, PAPER2, RULE, 1.0)
    d.t(x + CW // 2, HY + 18, title, 13, INK, fam(title), "middle", 600)


def track(y, name, col, rows):
    d.o.append(f'<rect x="{X0 - 6}" y="{y}" width="{W - 2 * (X0 - 6)}" height="100" rx="6" '
               f'fill="{PAPER2}" stroke="{RULE}" stroke-width="0.8"/>')
    d.t(X0 + 4, y + 17, name, 13, col, KR, "start", 600)
    cy = y + 32
    for i, (l1, l2, c1, c2, stroke) in enumerate(rows):
        x = COLS[i]
        d.box(x, cy, CW, CH, PAPER, stroke, 1.2)
        d.t(x + CW // 2, cy + 22, l1, 13, c1, fam(l1), "middle", 600 if c1 != INK else 400)
        d.t(x + CW // 2, cy + 41, l2, 13, c2, fam(l2), "middle")
        if i < len(rows) - 1:
            last = i == len(rows) - 2
            mk = "bad" if (last and stroke == BAD) or (last and rows[-1][4] == BAD) else "ok" if last else "ar"
            ac = BAD if mk == "bad" else OK if mk == "ok" else MUTED
            d.arrow([(x + CW + 2, cy + CH // 2), (COLS[i + 1] - 2, cy + CH // 2)], ac, mk, 1.3)


track(132, "따옴표 없음", BAD, [
    ("team-a build", "입력", INK, MUTED, INFO),
    ("공백 기준 분리", "토큰 2개", INK, MUTED, RULE),
    ("{team-a, build}", "이름표 2개", INK, MUTED, RULE),
    ("team-a build", "일치 없음", INK, BAD, BAD),
    ("큐에 남음", "Pod · 노드는 정상", BAD, MUTED, BAD),
])
track(244, "큰따옴표로 묶음", OK, [
    ('"team-a build"', "입력", INK, MUTED, INFO),
    ("따옴표 안은 묶음", "토큰 1개", INK, MUTED, RULE),
    ("{team-a build}", "이름표 1개", INK, MUTED, RULE),
    ("team-a build", "일치", INK, OK, OK),
    ("Executor 배정", "맞는 노드로", OK, MUTED, OK),
])

d.legend(364, [
    ("라벨 칸 입력", INFO),
    ("일치 없음 · 큐 대기", BAD),
    ("일치 · 배정", OK),
])

out_path = pathlib.Path(__file__).resolve().parent.parent / "01-04.label-parse.svg"
d.save(str(out_path))
print("saved", out_path)
