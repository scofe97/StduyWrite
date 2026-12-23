# 02-01 §1 — NetworkPolicy from 셀렉터의 AND(- 1개)와 OR(- 2개) 허용 범위 대조.
# 본문 근거: 이 노트 §1 「셀렉터의 AND 와 OR」 (정책은 g04 네임스페이스에 위치, g04 라벨 app=orion).
# 타입 스펙: type-dp-security-matrix — 네임스페이스 라벨 × 파드 라벨 조합별 AND·OR 허용 여부를 격자로 비교한다.
# 축약: 스펙의 10~11px 라벨은 한글 13px 이상 권장 규칙에 맞춰 키우고 행 높이를 60 으로 늘렸다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, INK, PAPER2, RULE, OK, BAD, KR, MONO

LEFT, COMP_W, GAP = 12, 316, 16
ROLE_W, ROLE_GAP = 260, 16
HEAD_Y, HEAD_H = 100, 64
ROW_Y0, ROW_H, STRIDE = 180, 60, 72

cols = [
    ("AND (- 1개)", "한 항목에 두 셀렉터"),
    ("OR (- 2개)", "- 로 가른 두 항목"),
]
rows = [
    ("ns: g04 (app=orion) · tier=frontend", "두 조건 모두 일치"),
    ("ns: g04 (app=orion) · tier=other", "네임스페이스 라벨만 일치"),
    ("ns: default · tier=frontend", "NS 라벨 없음 · 파드만 일치"),
    ("ns: default · tier=outside", "NS·파드 라벨 모두 불일치"),
]
cells = {
    (0, 0): ("허용", "두 조건 일치", False),
    (0, 1): ("허용", "두 조건 일치", False),
    (1, 0): ("차단", "파드 라벨 불일치", False),
    (1, 1): ("허용", "app=orion 만으로 통과", True),
    (2, 0): ("차단", "NS 라벨 불일치", False),
    (2, 1): ("차단", "단독 podSelector 는 g04 만", False),
    (3, 0): ("차단", "둘 다 불일치", False),
    (3, 1): ("차단", "둘 다 불일치", False),
}

n_roles = len(cols)
W = LEFT + COMP_W + GAP + n_roles * ROLE_W + (n_roles - 1) * ROLE_GAP + 48
rows_bottom = ROW_Y0 + (len(rows) - 1) * STRIDE + ROW_H
LEG_Y = rows_bottom + 28
H = LEG_Y + 48

d = D(W, H, "CKS STUDY GUIDE · 02-01 §1",
      "from 셀렉터의 AND 와 OR 허용 범위",
      "g04 네임스페이스(라벨 app=orion)에 둔 정책에서 namespaceSelector(app=orion) 와 podSelector(tier=frontend) 를 "
      "한 항목(AND)으로 적을 때와 두 항목(OR)으로 가를 때 네 가지 출발 파드 조합의 허용 여부를 대조한 행렬이다.",
      "대시(-) 하나만 늘어나도 app=orion 네임스페이스의 모든 파드가 열립니다")


def col_x(j):
    return LEFT + COMP_W + GAP + j * (ROLE_W + ROLE_GAP)


# 헤더
d.box(LEFT, HEAD_Y, COMP_W, HEAD_H, PAPER2, RULE, 0.9)
d.t(LEFT + 16, HEAD_Y + 26, "출발 파드 조건 (정책 위치: g04)", 14, INK, KR, "start", 600)
d.t(LEFT + 16, HEAD_Y + 48, "네임스페이스 라벨 × 파드 라벨", 13, MUTED, KR, "start")
for j, (name, sub) in enumerate(cols):
    x = col_x(j)
    d.box(x, HEAD_Y, ROLE_W, HEAD_H, PAPER2, RULE, 0.9)
    d.t(x + ROLE_W / 2, HEAD_Y + 26, name, 14, INK, MONO, "middle", 600)
    d.t(x + ROLE_W / 2, HEAD_Y + 48, sub, 13, MUTED, KR)

# 행
for i, (name, sub) in enumerate(rows):
    y = ROW_Y0 + i * STRIDE
    d.box(LEFT, y, COMP_W, ROW_H, PAPER2, RULE, 0.9)
    d.t(LEFT + 14, y + 24, name, 11.5, INK, MONO, "start", 600)
    d.t(LEFT + 14, y + 46, sub, 13, MUTED, KR, "start")
    for j in range(n_roles):
        x = col_x(j)
        verdict, note, focal = cells[(i, j)]
        c = ACC if focal else (OK if verdict == "허용" else BAD)
        d.tone(x, y, ROLE_W, ROW_H, c, 6, "1A" if not focal else "26", 1.4 if focal else 1.0)
        d.t(x + ROLE_W / 2, y + 24, verdict, 15, c, KR, "middle", 600)
        d.t(x + ROLE_W / 2, y + 46, note, 13, MUTED, KR)

d.legend(LEG_Y, [("허용", OK), ("차단", BAD), ("- 하나로 더 열리는 칸", ACC)])
d.save("02-01.selector-and-or.svg")
