#!/usr/bin/env python3
# 타입 스펙: type-dp-security-matrix
# 03-01 §3 — Argo CD 와 Flux v2 의 6대 아키텍처·운영 축 비교 행렬.
# 본문 근거: 03-01 §3 「Flux·Argo CD 7축 비교」.
# 공식 근거: Flux v2.10.2 Docs, Argo CD v3.6.7 Docs, Flagger v1.45.0 Docs, Argo Rollouts v1.10.2 Docs.
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

# 격자 파라미터 (4px 단위)
LP, RP, COMP_W, GAP0, ROLE_W, GAP = 16, 16, 172, 12, 240, 12
HEAD_Y, HEAD_H, ROW_H, ROW_S = 96, 52, 56, 64

COLS = [
    ("Argo CD", "중앙 플랫폼"),
    ("Flux v2", "K8s 컨트롤러"),
    ("실무 선택 포인트", "분기 기준"),
]

ROWS = [
    ("아키텍처 단위", "제어 모델"),
    ("멀티 클러스터", "토폴로지"),
    ("Helm 처리", "릴리스 관리"),
    ("시크릿·SOPS", "복호화 경계"),
    ("UI·RBAC", "접근 제어"),
    ("점진 배포 짝", "트래픽 제어"),
]

# 각 셀: (주 라벨, 보조 라벨 또는 None, 상태 레벨: ok | warn | info | focal)
CELLS = [
    [
        ("Application 중심", "API·Repo·Controller", "info"),
        ("전용 컨트롤러 분업", "Source·Kustomize·Helm", "ok"),
        ("단일 플랫폼 vs CR 조합", None, "info"),
    ],
    [
        ("허브-앤-스포크 관리", "ApplicationSet", "ok"),
        ("클러스터별 자율 에이전트", "CAPI·kubeConfig", "info"),
        ("중앙 가시성 vs 장애 격리", None, "warn"),
    ],
    [
        ("helm template 렌더", "자체 적용·helm ls 불가", "warn"),
        ("Helm SDK 네이티브", "drift·자동 롤백", "focal"),
        ("Hook·리비전 필요 여부", None, "info"),
    ],
    [
        ("플러그인·ESO 조합", "목적지 컨트롤러 권장", "warn"),
        ("Kustomize SOPS 내장", "age·GPG·KMS", "ok"),
        ("외부 금고 vs Git 암호화", None, "info"),
    ],
    [
        ("내장 Web UI·SSO", "AppProject·자체 RBAC", "ok"),
        ("CLI·선택 UI 연계", "K8s RBAC·SA 위임", "warn"),
        ("개발자 UI vs K8s 보안", None, "info"),
    ],
    [
        ("Argo Rollouts", "Rollout CR 교체", "info"),
        ("Flagger", "기존 Deployment 유지", "info"),
        ("CR 전환 비용·메시 호환", None, "info"),
    ],
]

N = len(COLS)
W = LP + COMP_W + GAP0 + N * ROLE_W + (N - 1) * GAP + RP  # 960
ROW0 = HEAD_Y + HEAD_H + 16  # 164
rows_bottom = ROW0 + (len(ROWS) - 1) * ROW_S + ROW_H  # 540
LEG = rows_bottom + 24  # 564
H = LEG + 44  # 608


def fam(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) or "·" in txt else MONO


def rx(j):
    return LP + COMP_W + GAP0 + j * (ROLE_W + GAP)


def ry(k):
    return ROW0 + k * ROW_S


d = D(
    W,
    H,
    "GITOPS · 03-01 · MATRIX",
    "Argo CD 와 Flux v2 운영 축 비교 행렬",
    "아키텍처 단위, 멀티 클러스터, Helm 처리, 시크릿과 SOPS, UI와 RBAC, 점진 배포 짝 여섯 행을 "
    "Argo CD, Flux v2, 실무 선택 포인트 세 열로 비교한 격자. "
    "Helm 처리 행의 Flux v2 칸은 Helm SDK 네이티브 릴리스 생명주기와 drift·자동 롤백을 제공해 두 도구의 대표 설계 분기점을 이룬다.",
    "Argo CD 는 중앙 UI·허브 멀티 클러스터에, Flux v2 는 K8s 네이티브 보안·Helm SDK·SOPS 내장에 강점이 있습니다",
)

# 열 헤더
d.box(LP, HEAD_Y, COMP_W, HEAD_H, PAPER2, RULE, 1.0, 6)
d.t(LP + COMP_W // 2, HEAD_Y + 22, "비교 축", 14, INK, KR, "middle", 600)
d.t(LP + COMP_W // 2, HEAD_Y + 42, "평가 기준", 13, MUTED, KR, "middle")

for j, (name, sub) in enumerate(COLS):
    x = rx(j)
    d.tone(x, HEAD_Y, ROLE_W, HEAD_H, INFO, 6, "18", 1.0)
    d.t(x + ROLE_W // 2, HEAD_Y + 22, name, 14, INK, fam(name), "middle", 600)
    d.t(x + ROLE_W // 2, HEAD_Y + 42, sub, 13, MUTED, fam(sub), "middle")

# 데이터 행
for k, (rname, rhint) in enumerate(ROWS):
    y = ry(k)
    d.box(LP, y, COMP_W, ROW_H, PAPER2, RULE, 0.9, 4)
    d.t(LP + 12, y + 24, rname, 14, INK, fam(rname), "start", 600)
    d.t(LP + 12, y + 44, rhint, 13, MUTED, fam(rhint), "start")

    for j, (val, sub, lv) in enumerate(CELLS[k]):
        x = rx(j)
        cx = x + ROLE_W // 2
        if lv == "ok":
            d.tone(x, y, ROLE_W, ROW_H, OK, 4, "14", 1.0)
            c = OK
        elif lv == "warn":
            d.tone(x, y, ROLE_W, ROW_H, WARN, 4, "14", 1.0)
            c = WARN
        elif lv == "focal":
            d.tone(x, y, ROLE_W, ROW_H, ACC, 4, "1A", 1.6)
            c = ACC
        else:
            d.tone(x, y, ROLE_W, ROW_H, INFO, 4, "10", 0.9)
            c = INK

        if sub:
            d.t(cx, y + 24, val, 13, c, fam(val), "middle", 600)
            d.t(cx, y + 44, sub, 13, ACC if lv == "focal" else MUTED, fam(sub), "middle")
        else:
            d.t(cx, y + 34, val, 13, c, fam(val), "middle", 600 if lv != "info" else 500)

d.legend(
    LEG,
    [
        ("내장 강점", OK),
        ("보완·트레이드오프", WARN),
        ("구조·선택 축", INFO),
        ("핵심 분기점", ACC),
    ],
)

out_path = (
    sys.argv[1]
    if len(sys.argv) > 1
    else str(pathlib.Path(__file__).resolve().parent.parent / "03-01.flux-vs-argocd-matrix.svg")
)
d.save(out_path)
print("ok", pathlib.Path(out_path).name, W, H)
