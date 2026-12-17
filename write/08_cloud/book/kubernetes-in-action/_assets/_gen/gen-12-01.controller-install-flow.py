# 12-01 §3 — 컨트롤러 설치 YAML의 6종 오브젝트와 고정 설치 순서 3단계.
# 값 출처: 12-01 §3 (ingress-nginx deploy.yaml 6종, IngressClass 선행 순서).
# 타입 스펙: type-process
import sys; sys.path.insert(0, ".")
from dd import D, ACC, INFO, MUTED, INK, PAPER2, RULE, KR, MONO
import ddx

W, H = 960, 540
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 12-01 §3",
    "설치 매니페스트 6종과 고정 순서",
    "컨트롤러 설치 YAML의 여섯 리소스 중 Deployment만 파드를 만들고, "
    "컨트롤러 설치 → IngressClass 생성 → Ingress 지목 순서가 고정된다.",
    "kubectl apply -f deploy.yaml 한 번이 만드는 구성 요소",
)

# 상단: 6종 리소스 격자
ddx.band(d, 100, 324, "매니페스트 6종 (Deployment만 파드 생성)", x=24, w=912)
OBJS = [
    ("Namespace", "ingress-nginx", None),
    ("Deployment", "컨트롤러 파드 생성", ACC),
    ("Service (LB)", "외부 IP 진입점", None),
    ("IngressClass", "클래스 이름표", INFO),
    ("SA · Role · Binding", "API 읽기 권한", None),
    ("ConfigMap", "전역 프록시 설정", None),
]
BW, BH, GX, GY = 276, 72, 20, 18
for i, (t, s, c) in enumerate(OBJS):
    col_i, row_i = i % 3, i // 3
    bx = 46 + col_i * (BW + GX)
    by = 140 + row_i * (BH + GY)
    cx, cy = bx + BW // 2, by + BH // 2
    if c is ACC:
        d.tone(bx, by, BW, BH, ACC, r=6, op="14", sw=1.4)
        tc = ACC
    else:
        d.box(bx, by, BW, BH, PAPER2, c or RULE, 1.1, 6)
        tc = c or INK
    d.t(cx, cy - 6, t, 13, tc, MONO, "middle", 600)
    d.t(cx, cy + 18, s, 12, MUTED, KR)

# 하단: 고정 순서 3단계 (원문자 미사용)
ddx.band(d, 344, 476, "선행 순서 (불일치 시 에러 없이 침묵)", x=24, w=912)
ORDS = [
    ("01 컨트롤러 설치", "Deployment 기동"),
    ("02 IngressClass 등록", "설치 시 생성"),
    ("03 Ingress 지목", "ingressClassName"),
]
SW = 248
SXS = [48, 356, 664]
for x, (t, s) in zip(SXS, ORDS):
    d.box(x, 384, SW, 68, PAPER2, INFO, 1.1, 6)
    d.t(x + SW // 2, 412, t, 13, INFO, KR, "middle", 600)
    s_mono = all(ord(ch) < 128 for ch in s)
    d.t(x + SW // 2, 436, s, 12, MUTED, MONO if s_mono else KR)
for i in range(2):
    d.path(f"M {SXS[i] + SW + 4} 418 L {SXS[i + 1] - 4} 418", MUTED, 1.5, m="ar")

d.legend(496, [("파드 생성 (실행)", ACC), ("선행 순서·클래스", INFO)])
d.save("12-01-controller-install-flow.svg")
print("ok controller-install-flow")
