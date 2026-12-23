# 04-02.cni-contract — 명세가 작아서 구현이 다양해졌다
# 본문 요구: "CNI 명세 1.1.0 의 연산은 여섯 (ADD·DEL·CHECK·STATUS·VERSION·GC) … ADD 기준 설정 JSON 을 stdin 으로
#           주고 결과 JSON 을 stdout 으로 받는다 … DEL·CHECK·STATUS·GC 는 성공 시 빈 stdout" + 환경 변수 + IPAM 분리.
# 타입 스펙: type-architecture — 런타임·플러그인 바이너리·IPAM 세 구성요소와 stdin/stdout·IPAM 양방향 연결
import sys
sys.path.insert(0, ".")
import dd, ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, WARN, INFO, PAPER2, KR, MONO

W, H = 1000, 464
d = D(W, H, "CNI SPEC 1.1.0 · SIX OPERATIONS",
      "플러그인이 지켜야 할 것은 연산 여섯과 JSON 두 줄기뿐",
      "런타임이 환경 변수와 설정 JSON 을 stdin 으로 넘겨 바이너리를 실행하고, ADD 는 결과 JSON 을 stdout 으로 받는다. "
      "CHECK·STATUS·GC·DEL 은 성공 시 빈 stdout 을 반환하며, IPAM 은 별도 플러그인으로 주소 할당을 위임받아 결과를 반환한다.",
      lead="계약이 작아서 구현이 다양해졌다 · ADD 기준 JSON 입출력")

BY, BH = 120, 224
RX, RW = 24, 200
PX, PW = 332, 336
IX, IW = 776, 200

d.box(RX, BY, RW, BH, PAPER2, INFO, 1.1, 8)
d.t(RX + RW // 2, BY + 52, "런타임", 14, INFO, KR, "middle", 600)
for i, ln in enumerate(["kubelet 요청 수신", "컨테이너 런타임이", "플러그인 실행"]):
    d.t(RX + RW // 2, BY + 96 + i * 28, ddx.fit(ln, 13, RW - 20, ln), 13, MUTED, KR)

d.box(PX, BY, PW, BH, PAPER2, RULE, 1.1, 8)
d.t(PX + PW // 2, BY + 34, "플러그인 바이너리", 14, INK, KR, "middle", 600)
d.t(PX + PW // 2, BY + 58, "얇은 실행 파일", 13, SOFT, KR)
d.tone(PX + 14, BY + 74, PW - 28, 132, ACC, 6, "12", 1.4)
OPS = [("ADD", "네트워크 추가"), ("DEL", "제거"), ("CHECK", "상태 확인"),
       ("STATUS", "플러그인 상태"), ("VERSION", "버전 보고"), ("GC", "자원 정리")]
for i, (op, sub) in enumerate(OPS):
    cx = PX + 14 + 52 + (i % 3) * 102
    cy = BY + 110 + (i // 3) * 58
    d.t(cx, cy, op, 13, ACC, MONO, "middle", 600)
    d.t(cx, cy + 22, ddx.fit(sub, 13, 98, sub), 13, MUTED, KR, "middle")

d.box(IX, BY, IW, BH, PAPER2, WARN, 1.1, 8)
d.t(IX + IW // 2, BY + 52, "IPAM", 14, WARN, MONO, "middle", 600)
for i, ln in enumerate(["IP 할당만 분리한", "별도 플러그인", "주소 · 경로 결정"]):
    d.t(IX + IW // 2, BY + 96 + i * 28, ddx.fit(ln, 13, IW - 20, ln), 13, MUTED, KR)

# 런타임 ↔ 플러그인 (양쪽 간격 통일: box+6 ~ box-8)
YA, YB = BY + 76, BY + 164
d.path(f"M {RX+RW+6} {YA} L {PX-8} {YA}", MUTED, 1.5, m="ar")
d.t((RX + RW + PX) // 2, YA - 26, "환경 변수", 13, INFO, KR, "middle", 600)
d.t((RX + RW + PX) // 2, YA - 8, "stdin JSON", 12, MUTED, MONO)

d.path(f"M {PX-6} {YB} L {RX+RW+8} {YB}", MUTED, 1.5, m="ar")
d.t((RX + RW + PX) // 2, YB - 26, "ADD 결과", 13, MUTED, KR, "middle", 600)
d.t((RX + RW + PX) // 2, YB - 8, "stdout JSON", 12, MUTED, MONO)

# 플러그인 ↔ IPAM (양방향 위임/반환)
d.path(f"M {PX+PW+6} {YA} L {IX-8} {YA}", WARN, 1.5, m="warn", dash="4 4")
d.t((PX + PW + IX) // 2, YA - 10, "IPAM 위임", 13, WARN, KR, "middle", 600)

d.path(f"M {IX-6} {YB} L {PX+PW+8} {YB}", WARN, 1.5, m="warn", dash="4 4")
d.t((PX + PW + IX) // 2, YB - 10, "IP · 경로 반환", 13, WARN, KR, "middle", 600)

d.t(24, 384, "ADD: 설정·결과 JSON · DEL·CHECK·STATUS·GC: 성공 시 빈 stdout · VERSION: 버전 JSON",
    13, MUTED, KR, "start")
d.legend(412, [("호출하는 쪽", INFO), ("IP 할당 분리", WARN), ("명세가 요구하는 전부", ACC)])
d.save("04-02.cni-contract.svg")
print("ok cni-contract")
