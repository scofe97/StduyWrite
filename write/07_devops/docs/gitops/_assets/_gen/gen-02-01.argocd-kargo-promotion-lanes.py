# 02-01 §3 — 새 이미지 태그 v1.4.2 가 staging 에 반영되고 prod 로 승격되는 레인별 값 흐름.
# 본문 근거: 02-01 §3·§4.
# 공식 근거: akuity/kargo v1.12.8 docs 50-user-guide(core-concepts, patterns, working-with-stages, verification).
# 타입 스펙: type-swimlane — 레인은 개발·CI / Kargo / Git / Argo CD / 클러스터, 화살표는 값이 가는 방향. Kargo→Argo CD 동기화 요청(argocd-update)은 생략한다.
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, INFO, KR, MONO

W, H = 960, 600
d = D(
    W,
    H,
    "GITOPS · 02-01",
    "v1.4.2 가 staging 을 거쳐 prod 로 가는 길",
    "CI 가 api v1.4.2 이미지를 올리면 Kargo 가 Freight 를 만든다. Kargo 는 stage/staging 브랜치에 새 태그를 쓰고 "
    "Argo CD 가 그 브랜치를 읽어 staging 클러스터에 적용한다. staging 이 Healthy 로 검증되면 사람이 prod 승격을 지시하고, "
    "Kargo 가 stage/prod 브랜치에 같은 태그를 쓰며 Argo CD 가 prod 에 적용한다.",
    "Kargo 는 Git 에 쓰고 Argo CD 는 Git 을 읽습니다. 화살표는 값이 가는 방향입니다",
)

TOP, LH, BH = 96, 88, 52
LANES = ["개발 · CI", "Kargo", "Git 설정 저장소", "Argo CD", "클러스터"]
for i, name in enumerate(LANES):
    y = TOP + LH * i
    d.line(12, y, W - 12, y, RULE, 1.0)
    d.t(16, y + 48, name, 13, MUTED, KR, "start", 600)
d.line(12, TOP + LH * 5, W - 12, TOP + LH * 5, RULE, 1.0)


def top(lane):
    return TOP + LH * lane + 18


def mid(lane):
    return top(lane) + BH // 2


C1, W1 = 140, 168
C2, W2 = 360, 208
C3, W3 = 700, 220
X1, X2, X3 = C1 + W1 // 2, C2 + W2 // 2, C3 + W3 // 2


def down(x, a, b, c, m, label=None, dash=None):
    d.arrow([(x, top(a) + BH), (x, top(b))], c=c, m=m, sw=1.5, dash=dash)
    if label:
        d.t(x + 12, TOP + LH * b + 15, label, 13, c, KR, "start", 600)


# 연결선
down(X1, 0, 1, MUTED, "ar", "새 태그")
d.arrow([(C1 + W1, mid(1)), (C2, mid(1))], c=MUTED, m="ar", sw=1.5)
for x in (X2, X3):
    down(x, 1, 2, OK, "ok", "쓰기")
    down(x, 2, 3, INFO, "info", "읽기")
    down(x, 3, 4, INFO, "info", "적용")
down(X3, 0, 1, MUTED, "ar", "지시", dash="5 4")
# 검증 관문: staging 상태가 Kargo 로 올라가 prod 승격 대상이 된다
GX = 636
d.arrow([(C2 + W2, mid(3)), (GX, mid(3)), (GX, mid(1)), (C3, mid(1))], c=ACC, m="acc", sw=1.8)
d.t(GX - 10, mid(2) + 4, "검증됨", 13, ACC, KR, "end", 600)


def node(x, w, lane, head, value, c=None):
    y = top(lane)
    if c:
        d.tone(x, y, w, BH, c, r=6, op="14", sw=1.2)
    else:
        d.box(x, y, w, BH, fill=PAPER2, stroke=RULE, sw=1.0, r=6)
    kr = any("가" <= ch <= "힣" for ch in head)
    d.t(x + w / 2, y + 21, head, 13, INK, KR if kr else MONO, "middle", 600)
    kr = any("가" <= ch <= "힣" for ch in value)
    d.t(x + w / 2, y + 41, value, 13, c or MUTED, KR if kr else MONO, "middle")


node(C1, W1, 0, "이미지 push", "api:v1.4.2")
node(C3, W3, 0, "사람의 승격 지시", "prod ← v1.4.2")
node(C1, W1, 1, "Freight", "api:v1.4.2")
node(C2, W2, 1, "Stage staging", "자동 승격", OK)
node(C3, W3, 1, "Stage prod", "수동 승격", OK)
node(C2, W2, 2, "stage/staging", "v1.4.1 → v1.4.2")
node(C3, W3, 2, "stage/prod", "v1.4.1 → v1.4.2")
node(C2, W2, 3, "shop-staging", "Synced · Healthy", INFO)
node(C3, W3, 3, "shop-prod", "Synced · Healthy", INFO)
node(C1, W1, 4, "승격 전", "두 환경 v1.4.1")
node(C2, W2, 4, "staging Pod", "api:v1.4.2")
node(C3, W3, 4, "prod Pod", "api:v1.4.2")

d.legend(556, [("Kargo 쓰기", OK), ("Argo CD 읽기·적용", INFO), ("prod 승격 관문", ACC), ("점선 사람 지시", MUTED)])

out_path = (
    sys.argv[1]
    if len(sys.argv) > 1
    else str(pathlib.Path(__file__).resolve().parent.parent / "02-01.argocd-kargo-promotion-lanes.svg")
)
d.save(out_path)
print("ok 02-01.argocd-kargo-promotion-lanes.svg")
