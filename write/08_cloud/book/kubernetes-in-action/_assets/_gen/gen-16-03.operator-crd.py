# 16-03 §4 — 사용자가 만지는 것은 하나뿐이다
# 캡션의 마지막 절("사용자는 커스텀 오브젝트만 다룹니다")이 요점이라, 만들어지는 오브젝트를
# 나열하는 데서 그치면 안 되고 사용자 손이 닿는 경계가 그어져 있어야 한다.
# 타입 스펙: type-architecture.md — 구성요소와 연결. CRD 가 타입을 만들고, 사용자가 그 타입의 오브젝트를 만들고, Operator 가
#           그것을 감시해 아래 셋을 만든다. 위 대괄호가 사용자 손이 닿는 범위를 가른다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, INFO, OK, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO

d = D(960, 548, "KUBERNETES IN ACTION · 16-03",
      "사용자가 만지는 것은 하나뿐이다",
      "Operator 는 CRD 로 API 에 오브젝트 타입을 더하고, 인스턴스가 만들어지면 StatefulSet·Service·Secret 을 자동 생성·관리한다.",
      "MongoDB Operator · 커스텀 오브젝트 단일 제어")

def box_node(cx, cy, title, sub, w, h, c, focal=False, mono_title=False):
    x, y = cx - w // 2, cy - h // 2
    if focal:
        d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
                   f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
        tc, sc = ACC, MUTED
    else:
        d.box(x, y, w, h, PAPER2, c, 1.1, 6)
        tc, sc = c, MUTED
    d.t(cx, cy - 6, title, 13, tc, MONO if mono_title else KR, "middle", 600)
    d.t(cx, cy + 16, sub, 12, sc, KR)

# 상단 조작 범위 대괄호 (CRD ~ MongoDB 오브젝트)
d.path("M 48 164 L 48 152 L 604 152 L 604 164", ACC, 1.2)
d.t(326, 140, "사용자 조작 범위", 13, ACC, KR, "middle", 600)

# 상단 3개 노드 (y: 176..260, cy=218)
box_node(168, 218, "CRD", "API 타입 추가", 240, 84, INFO, mono_title=True)
box_node(484, 218, "MongoDB 오브젝트", "사용자 선언 대상", 240, 84, ACC, focal=True)
box_node(792, 218, "Operator", "커스텀 컨트롤러", 216, 84, OK, mono_title=True)

# 수평 화살표 및 라벨 (양쪽 박스 간격 76px / 80px)
d.path("M 292 218 L 358 218", MUTED, 1.5, m="ar")
d.t(326, 200, "타입 등록", 12, SOFT, KR)

d.path("M 608 218 L 678 218", ACC, 1.5, m="acc")
d.t(644, 200, "감시 · 조정", 12, ACC, KR)

# 하단 자동 생성·관리 영역 (y: 312..476)
d.box(48, 312, 864, 164, PAPER, RULE, 0.9, 8)
d.t(380, 338, "Operator 자동 생성·관리 영역 — 직접 수정 금지", 13, SOFT, KR)

# 수직 줄기(96px) → 가로 버스 → 3개 드롭(30px >= 96/4)
d.path("M 792 260 L 792 356", OK, 1.3)
d.path("M 200 356 L 792 356", OK, 1.3)

for cx, nm, sub in ((200, "StatefulSet", "파드 · PVC"),
                    (496, "Service", "headless · 신원"),
                    (792, "Secret", "자격 증명")):
    box_node(cx, 424, nm, sub, 224, 68, INFO, mono_title=True)
    d.path(f"M {cx} 356 L {cx} 386", OK, 1.3, m="ok")

d.legend(496, [("선언 · 산출물", INFO), ("사용자 선언 대상", ACC), ("자동화 주체", OK)])
d.save("16-03-operator-crd.svg")
print("ok")
