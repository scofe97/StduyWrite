# 13-01 §5 — PROGRAMMED: True 요약 출력 함정과 3층(listeners[]) 진단 분기
# 타입 스펙: type-flowchart
# 근거: Gateway API v1.7.1 gateways.yaml additionalPrinterColumns (.status.conditions Programmed) · gateway_types.go
# 모든 좌표는 4의 배수, viewBox 폭 920, 본문 한글 라벨 12px 이상으로 가독성을 확보한다.
import sys; sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 920, 476
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 13-01",
    "PROGRAMMED: True 함정과 3층 진단 분기",
    "게이트웨이 접속 404 또는 TLS 실패 시 kubectl get gtw의 PROGRAMMED: True 요약만 보고 멈추면 오진하지만, "
    "3층 status.listeners[]를 조회하면 attachedRoutes: 0이나 ResolvedRefs: False 원인을 즉시 찾는 흐름도입니다.",
    lead="PROGRAMMED: True는 입구 설정 생성 완료를 뜻할 뿐, Route 연결이나 리스너 참조 성공까지 보장하지 않습니다",
)

def diamond(cx, cy, hw, hh, l1, l2, c=INFO):
    pts = f"{cx},{cy-hh} {cx+hw},{cy} {cx},{cy+hh} {cx-hw},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{PAPER2}" stroke="{c}" stroke-width="1.2"/>')
    d.t(cx, cy - 4, l1, 12, INK, KR, "middle", 600)
    d.t(cx, cy + 16, l2, 12, MUTED, KR, "middle")

# 시작 oval (BAD)
d.o.append(f'<rect x="24" y="216" width="144" height="64" rx="32" fill="{BAD}14" stroke="{BAD}" stroke-width="1.2"/>')
d.t(96, 244, "시작: 접속 실패", 12, BAD, KR, "middle", 600)
d.t(96, 264, "404 · TLS 오류", 12, INK, KR, "middle")

# Arrow 1 -> Step 1 (kubectl get gtw)
d.arrow([(168, 248), (208, 248)], INFO, "info")
d.t(188, 236, "1", 12, INFO, MONO, "middle", 600)

d.tone(212, 212, 168, 72, INFO, r=6, op="12", sw=1.1)
d.t(296, 238, "kubectl get gtw", 12, INFO, MONO, "middle", 600)
d.t(296, 258, "PROGRAMMED: True", 12, INK, MONO, "middle")
d.t(296, 276, "1·2층 요약만 출력", 12, MUTED, KR, "middle")

# Arrow 2 -> Decision diamond
d.arrow([(380, 248), (414, 248)], INFO, "info")
d.t(397, 236, "2", 12, INFO, MONO, "middle", 600)

diamond(492, 248, 78, 46, "3층 리스너", "추가 조회?", INFO)

# Branch 3a (Up -> BAD: 오진)
d.arrow([(492, 202), (492, 148), (584, 148)], BAD, "bad")
d.t(538, 138, "3a 중단", 12, BAD, KR, "middle", 600)

d.tone(588, 108, 308, 80, BAD, r=6, op="14", sw=1.2)
d.t(742, 136, "초록불로 오해해 외부 추적", 13, BAD, KR, "middle", 600)
d.t(742, 158, "Service · Pod · DNS만 점검", 12, INK, KR, "middle")
d.t(742, 178, "리스너 결함 미발견", 12, MUTED, KR, "middle")

# Branch 3b (Down -> focal ACC: 3층 조회)
d.arrow([(492, 294), (492, 344), (544, 344)], ACC, "acc")
d.t(518, 334, "3b 조회", 12, ACC, KR, "middle", 600)

d.tone(548, 292, 196, 104, ACC, r=6, op="16", sw=1.5)
d.t(646, 318, "status.listeners[]", 12, ACC, MONO, "middle", 600)
d.t(646, 340, "attachedRoutes: 0", 12, INK, MONO, "middle")
d.t(646, 360, "ResolvedRefs: False", 12, INK, MONO, "middle")
d.t(646, 382, "Accepted · Conflicted", 11, MUTED, MONO, "middle")

# Arrow 4 -> OK: 원인 특정
d.arrow([(744, 344), (776, 344)], OK, "ok")
d.t(760, 332, "4", 12, OK, MONO, "middle", 600)

d.tone(780, 304, 116, 80, OK, r=6, op="14", sw=1.2)
d.t(838, 332, "원인 특정", 13, OK, KR, "middle", 600)
d.t(838, 354, "Route 미결합", 12, INK, KR, "middle")
d.t(838, 374, "Secret 오류", 12, MUTED, KR, "middle")

d.legend(428, [
    ("1·2층 조회", INFO),
    ("실패 · 오진 경로", BAD),
    ("3층 정밀 조회 (focal)", ACC),
    ("원인 특정", OK),
])

d.save("13-01-status-layers-hide-problem.svg")
print("ok")
