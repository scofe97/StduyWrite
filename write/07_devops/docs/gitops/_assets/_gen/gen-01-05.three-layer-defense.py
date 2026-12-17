#!/usr/bin/env python3
# 타입 스펙: type-dp-security-matrix
# 01-05 §2 — 배포 시점(sync-wave·PreSync), 기동 시점(initContainer), 런타임(앱 재시도·readinessProbe) 3층 역할 비교 행렬.
# 본문 근거: 01-05 §2, Kubernetes Init Containers / Probes 공식 문서, Argo CD v3.6.7 sync-waves.md.
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

LP, RP, COMP_W, GAP0, ROLE_W, GAP = 16, 16, 200, 12, 212, 12
HEAD_Y, HEAD_H, ROW_H, ROW_S = 96, 56, 52, 60

LAYERS = [
    ("배포 시점", "sync-wave · PreSync"),
    ("기동 시점", "initContainer"),
    ("런타임 상시", "재연결 · readinessProbe"),
]

ROWS = [
    ("동작 시점", "개입 구간"),
    ("초기 배포 순서", "Day-0 설치"),
    ("운영 중 재기동", "노드 재부팅 · 의존 재시작"),
    ("의존 장애 영향", "DB · 브로커 다운"),
    ("적합한 대상", "권장 책임"),
]

# 각 셀: (주 라벨, 보조 라벨 또는 None, 상태 레벨)
CELLS = [
    [("sync 1회", None, "info"), ("Pod 시작 시", None, "info"), ("생애주기 전체", None, "ok")],
    [("단계 · wave 정렬", None, "ok"), ("의존 완료 대기", None, "warn"), ("재시도로 수렴", None, "warn")],
    [("미작동", None, "bad"), ("앱 Pod 유지 시 미작동", "노드 재부팅·재생성 시 재실행", "warn"), ("자동 재연결", "유일한 상시 복원", "focal")],
    [("후행 wave 정지", None, "warn"), ("Init:0/1 고착", None, "bad"), ("트래픽만 차단", None, "ok")],
    [("CRD · 인프라 · 선행 Job", None, "info"), ("볼륨 · 권한 · 파일 준비", None, "info"), ("외부 미들웨어 의존", None, "ok")],
]

N = len(LAYERS)
W = LP + COMP_W + GAP0 + N * ROLE_W + (N - 1) * GAP + RP  # 904
ROW0 = HEAD_Y + HEAD_H + 16  # 168
rows_bottom = ROW0 + (len(ROWS) - 1) * ROW_S + ROW_H  # 460
LEG = rows_bottom + 24  # 484
H = LEG + 44  # 528


def fam(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) else MONO


def rx(j):
    return LP + COMP_W + GAP0 + j * (ROLE_W + GAP)


def ry(k):
    return ROW0 + k * ROW_S


d = D(
    W,
    H,
    "GITOPS · 01-05 · MATRIX",
    "배포·기동·런타임 3층 방어 역할 비교",
    "sync-wave·PreSync(배포 시점), initContainer(기동 시점), 앱 재연결·readinessProbe(런타임 상시)를 다섯 기준으로 비교한 행렬. initContainer 는 노드 재부팅·Pod 재생성 시 재실행되지만 앱 Pod 가 유지된 채 의존만 재시작될 때는 작동하지 않으며, 상시 복원력을 제공하는 것은 런타임 층뿐이다.",
    "initContainer 는 Pod 재생성 때만 다시 돕니다. 앱 Pod 유지 중 의존 재기동까지 막는 층은 런타임뿐입니다.",
)

# 열 헤더
d.box(LP, HEAD_Y, COMP_W, HEAD_H, PAPER2, RULE, 1.0, 6)
d.t(LP + COMP_W // 2, HEAD_Y + 24, "비교 기준", 13, INK, KR, "middle", 600)
d.t(LP + COMP_W // 2, HEAD_Y + 44, "관찰 상황", 12, MUTED, KR, "middle")

for j, (name, sub) in enumerate(LAYERS):
    x = rx(j)
    d.tone(x, HEAD_Y, ROLE_W, HEAD_H, INFO, 6, "18", 1.0)
    d.t(x + ROLE_W // 2, HEAD_Y + 24, name, 13, INK, KR, "middle", 600)
    d.t(x + ROLE_W // 2, HEAD_Y + 44, sub, 12, MUTED, fam(sub), "middle")

# 데이터 행
for k, (rname, rhint) in enumerate(ROWS):
    y = ry(k)
    d.box(LP, y, COMP_W, ROW_H, PAPER2, RULE, 0.9, 4)
    d.t(LP + 12, y + 22, rname, 13, INK, KR, "start", 600)
    d.t(LP + 12, y + 41, rhint, 12, MUTED, fam(rhint), "start")

    for j, (val, sub, lv) in enumerate(CELLS[k]):
        x = rx(j)
        cx = x + ROLE_W // 2
        if lv == "ok":
            d.tone(x, y, ROLE_W, ROW_H, OK, 4, "14", 1.0)
            c = OK
        elif lv == "warn":
            d.tone(x, y, ROLE_W, ROW_H, WARN, 4, "14", 1.0)
            c = WARN
        elif lv == "bad":
            d.tone(x, y, ROLE_W, ROW_H, BAD, 4, "14", 1.0)
            c = BAD
        elif lv == "focal":
            d.tone(x, y, ROLE_W, ROW_H, ACC, 4, "1A", 1.6)
            c = ACC
        else:
            d.tone(x, y, ROLE_W, ROW_H, INFO, 4, "10", 0.9)
            c = INK

        if sub:
            d.t(cx, y + 22, val, 13, c, fam(val), "middle", 600)
            d.t(cx, y + 41, sub, 12, ACC if lv == "focal" else MUTED, fam(sub), "middle")
        else:
            d.t(cx, y + 31, val, 13, c, fam(val), "middle", 600 if lv != "info" else 500)

d.legend(
    LEG,
    [
        ("충족·권장", OK),
        ("조건부", WARN),
        ("미대응·고착", BAD),
        ("시점·대상", INFO),
        ("핵심 방어선", ACC),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "01-05.three-layer-defense.svg"
d.save(str(out_path))
print("ok", out_path.name, W, H)
