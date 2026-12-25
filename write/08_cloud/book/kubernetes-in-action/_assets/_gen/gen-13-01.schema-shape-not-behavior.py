# 13-01 §2 — 관문 1(CRD 스키마·CEL)과 관문 2(컨트롤러 런타임 지원) 분기 흐름도
# 타입 스펙: type-flowchart
# 근거: Gateway API v1.7.1 gateways.yaml (16개 CEL 검증 블록) · conformance.md (release channel vs support level)
# 모든 좌표는 4의 배수, viewBox 폭 920, 본문 한글 라벨 12px 이상으로 가독성을 확보한다.
import sys; sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 520
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 13-01",
    "CRD·CEL 스키마 관문과 컨트롤러 관문",
    "kubectl apply 시 API 서버가 CRD 스키마와 CEL 검증 규칙으로 1차 검사한 뒤 저장하면, "
    "컨트롤러가 2차 관문에서 지원 등급에 따라 프록시에 반영하거나 미지원 필드를 조용히 무시·거부하는 흐름도입니다.",
    lead="release channel은 관문 1(스키마·CEL 안정성), support level은 관문 2(컨트롤러 구현 이식성)를 맡습니다",
)

def diamond(cx, cy, hw, hh, l1, l2, c=INFO):
    pts = f"{cx},{cy-hh} {cx+hw},{cy} {cx},{cy+hh} {cx-hw},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{PAPER2}" stroke="{c}" stroke-width="1.2"/>')
    d.t(cx, cy - 4, l1, 12, INK, KR, "middle", 600)
    d.t(cx, cy + 16, l2, 12, MUTED, KR, "middle")

# 시작 oval
d.o.append(f'<rect x="24" y="148" width="140" height="56" rx="28" fill="{INFO}14" stroke="{INFO}" stroke-width="1.2"/>')
d.t(94, 172, "시작: apply", 12, INFO, KR, "middle", 600)
d.t(94, 192, "YAML 제출", 12, INK, KR, "middle")

# Arrow 1
d.arrow([(164, 176), (204, 176)], INFO, "info")
d.t(184, 164, "1", 12, INFO, MONO, "middle", 600)

# Decision 1: 관문 1 (CRD + CEL)
diamond(288, 176, 82, 46, "관문 1: API 서버", "CRD 스키마 · CEL?", INFO)

# Gate 1 FAIL (down -> BAD)
d.arrow([(288, 222), (288, 278)], BAD, "bad")
d.t(300, 254, "2a 거부", 12, BAD, KR, "start", 600)
d.tone(184, 282, 208, 68, BAD, r=6, op="14", sw=1.2)
d.t(288, 308, "apply 즉시 실패", 13, BAD, KR, "middle", 600)
d.t(288, 330, "예: HTTP 리스너에 tls 금지", 12, MUTED, KR, "middle")

# Gate 1 PASS (right -> etcd 저장)
d.arrow([(370, 176), (424, 176)], OK, "ok")
d.t(396, 164, "2b 통과", 12, OK, KR, "middle", 600)

d.tone(428, 144, 128, 64, OK, r=6, op="12", sw=1.1)
d.t(492, 170, "etcd 저장", 13, OK, KR, "middle", 600)
d.t(492, 192, "get 조회 정상", 12, MUTED, KR, "middle")

# Arrow 3 -> Decision 2: 관문 2 (컨트롤러)
d.arrow([(556, 176), (596, 176)], INFO, "info")
d.t(576, 164, "3", 12, INFO, MONO, "middle", 600)

diamond(680, 176, 82, 46, "관문 2: 컨트롤러", "해당 필드 구현?", WARN)

# Gate 2 PASS (up/right -> OK)
d.arrow([(680, 130), (680, 108), (748, 108)], OK, "ok")
d.t(714, 98, "4a 구현됨", 12, OK, KR, "middle", 600)
d.tone(752, 84, 144, 48, OK, r=6, op="14", sw=1.2)
d.t(824, 104, "프록시 반영", 13, OK, KR, "middle", 600)
d.t(824, 122, "Accepted: True", 11, MUTED, MONO, "middle")

# Gate 2 FAIL (down -> focal ACC)
d.arrow([(680, 222), (680, 278)], ACC, "acc")
d.t(692, 254, "4b 미지원 (Extended 등)", 12, ACC, KR, "start", 600)
d.tone(548, 282, 348, 68, ACC, r=6, op="16", sw=1.5)
d.t(722, 308, "조용히 무시 · status 조건 기록", 13, ACC, KR, "middle", 600)
d.t(722, 330, "apply 예외 없음 · status 직접 점검 필요", 12, INK, KR, "middle")

# 하단 두 축 대응 스트립 (y=380..448)
d.box(24, 380, 424, 68, PAPER2, INFO, 1.0, 6)
d.t(236, 406, "release channel (standard · experimental)", 12, INFO, MONO, "middle", 600)
d.t(236, 430, "관문 1 보장 · API 스키마와 CEL 안정성", 12, MUTED, KR, "middle")

d.box(472, 380, 424, 68, PAPER2, WARN, 1.0, 6)
d.t(684, 406, "support level (Core · Extended · 구현별)", 12, WARN, KR, "middle", 600)
d.t(684, 430, "관문 2 보장 · 컨트롤러 간 동작 이식성", 12, MUTED, KR, "middle")

d.legend(472, [
    ("제출 · 관문 1", INFO),
    ("통과 · 반영", OK),
    ("관문 2 · 등급", WARN),
    ("CEL 거부", BAD),
    ("미지원 함정 (focal)", ACC),
])

d.save("13-01-schema-shape-not-behavior.svg")
print("ok")
