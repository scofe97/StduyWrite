# 12-03 §2 — 컨트롤러 직접 지정(Before) vs IngressClass 간접층(After).
# 타입 스펙: type-architecture-delta — Before · 변경 목록 · After 세 칸.
#           같은 좌표에 Ingress 둘과 ALB 컨트롤러를 고정하고, ADDED(alb-internal·alb-public)·REWIRED·REMOVED 만 드러낸다.
#           HTML 메타데이터 계약은 dd 프리미티브 도식이라 적용하지 않고 변경 어휘와 3칸 배치·비색상(+/−) 표지를 따른다.
# 값 근거: 12-03 §2 본문 및 AWS Load Balancer Controller 공식 문서(ingress.k8s.aws/alb, scheme: internal / internet-facing).
import sys
sys.path.insert(0, ".")
from dd import D, ACC, OK, BAD, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO

W, H = 960, 484
assert W % 4 == 0 and H % 4 == 0

d = D(W, H, "KUBERNETES IN ACTION · 12-03",
      "컨트롤러 직접 지정과 IngressClass 간접층 비교",
      "Before 는 두 Ingress 가 같은 컨트롤러를 직접 가리켜 설정을 구분할 수 없고, "
      "After 는 alb-internal·alb-public 클래스를 사이에 두어 scheme 파라미터를 분리한다.",
      "ALB 컨트롤러 하나로 internal·public 설정을 분리하기 전후 구조 차이")

PY, PH, PW = 100, 312, 312
BX = (24, 624)
LX, LW = 352, 256


def panel(x0, label, after):
    d.box(x0, PY, PW, PH, PAPER, RULE, 0.9, 8)
    d.t(x0 + 16, PY + 28, label, 13, ACC if after else SOFT, KR, "start", 600)

    yi = PY + 48      # Ingress 둘 (Before·After 동일 좌표)
    yc = PY + 144     # 간접층 자리 (After 에서 ADDED)
    ya = PY + 244     # ALB 컨트롤러 (Before·After 동일 좌표)

    c1, c2 = x0 + 78, x0 + 234
    if not after:
        d.path(f"M {c1} {yi+44} L {c1} {ya-2}", BAD, 1.4, m="bad", dash="6 4")
        d.path(f"M {c2} {yi+44} L {c2} {ya-2}", BAD, 1.4, m="bad", dash="6 4")
        d.o.append(f'<circle cx="{x0+156}" cy="{yc-12}" r="8" fill="{PAPER}" stroke="{BAD}" stroke-width="1.1"/>')
        d.t(x0 + 156, yc - 7, "−", 13, BAD, MONO, "middle", 600)
        d.t(x0 + 156, yc + 20, "ingress.k8s.aws/alb", 11, BAD, MONO, "middle", 600)
        d.t(x0 + 156, yc + 42, "직접 지정", 13, BAD, KR, "middle")
    else:
        d.path(f"M {c1} {yi+44} L {c1} {yc-2}", ACC, 1.5, m="acc", dash="6 4")
        d.path(f"M {c2} {yi+44} L {c2} {yc-2}", ACC, 1.5, m="acc", dash="6 4")
        d.path(f"M {c1} {yc+56} L {c1} {ya-2}", OK, 1.4, m="ok")
        d.path(f"M {c2} {yc+56} L {c2} {ya-2}", OK, 1.4, m="ok")

    # Ingress 둘 (UNCHANGED)
    for i, name in enumerate(("사내 API", "공개 API")):
        bx = x0 + 8 + i * 156
        d.box(bx, yi, 140, 44, PAPER2, MUTED, 1.0, 6)
        d.t(bx + 70, yi + 27, name, 13, INK, KR, "middle", 600)

    # After 전용 ADDED IngressClass 둘 (둘 다 ADDED 녹색 + '+' 배지)
    if after:
        for i, (cls, sch) in enumerate((("alb-internal", "internal"),
                                        ("alb-public", "internet-facing"))):
            bx = x0 + 8 + i * 156
            d.box(bx, yc, 140, 56, PAPER2, OK, 1.2, 6)
            d.t(bx + 70, yc + 22, cls, 12, OK, MONO, "middle", 600)
            d.t(bx + 70, yc + 44, sch, 11, MUTED, MONO, "middle")
            d.o.append(f'<circle cx="{bx+132}" cy="{yc+8}" r="8" fill="{PAPER}" stroke="{OK}" stroke-width="1.1"/>')
            d.t(bx + 132, yc + 13, "+", 13, OK, MONO, "middle", 600)

    # ALB 컨트롤러 (Before·After 동일 UNCHANGED 회색)
    d.box(x0 + 8, ya, 296, 52, PAPER2, MUTED, 1.0, 6)
    d.t(x0 + 156, ya + 22, "ALB 컨트롤러", 13, INK, KR, "middle", 600)
    d.t(x0 + 156, ya + 42, "클래스별 분리" if after else "설정 구분 불가",
        13, MUTED, KR, "middle")


panel(BX[0], "Before · 직접 지정", False)
panel(BX[1], "After · 클래스 추가", True)

# 가운데 변경 목록
d.t(LX + LW // 2, PY + 28, "변경 목록", 13, SOFT, KR, "middle", 600)
ledger = [
    ("REMOVED", BAD, "직접 참조", "controller 직접 지정"),
    ("ADDED", OK, "클래스 둘", "alb-internal · alb-public"),
    ("REWIRED", ACC, "참조 경로", "ingressClassName 경유"),
]
for i, (word, c, obj, l2) in enumerate(ledger):
    y = PY + 64 + i * 84
    if i:
        d.line(LX, y - 16, LX + LW, y - 16, RULE, 0.8)
    d.t(LX, y + 8, word, 13, c, MONO, "start", 600)
    d.t(LX + 92, y + 8, obj, 13, INK, KR, "start")
    is_ascii = all(ord(ch) < 128 or ch in "· " for ch in l2)
    d.t(LX, y + 36, l2, 12 if is_ascii else 13, MUTED, MONO if is_ascii else KR, "start")

d.legend(436, [("REWIRED", ACC), ("ADDED", OK), ("REMOVED", BAD), ("UNCHANGED", MUTED)])
d.save("12-03-why-class-indirection.svg")
print("ok 12-03-why-class-indirection")
