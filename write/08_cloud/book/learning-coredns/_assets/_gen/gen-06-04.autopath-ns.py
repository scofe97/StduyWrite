# 06-04 §5 「대가는 다시 메모리입니다」 — autopath 가 질의 하나를 받아 출발지 IP 로 네임스페이스를 찾고 검색 경로를 서버 안에서 도는 단계.
# 원서 근거: 원서 6장 p.40-41 (Example 6-27 p.40-41), autopath README (master, 2026-10-03 대조): "If the autopath
#            plugin sees a query that matches the first element of the configured search path... it relies on the kubernetes
#            plugin's Pod cache to resolve the client's IP address to a Pod."
# 예시 값: 출발지 192.0.2.7(문서용 주소)·네임스페이스 default 는 설명용이다. 응답 줄은 이 노트 §5 의 원서 출력 그대로.
# 타입 스펙: type-process — 질의가 단계 다섯을 차례로 지나고, 둘째 단계가 메모리를 요구하는 자리라는 것이 논지다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER2, RULE, OK, KR, MONO

W, H = 1000, 556
d = D(W, H, "LEARNING COREDNS · 06-04 §5",
      "출발지 IP 로 네임스페이스를 찾아야 검색 경로를 돈다",
      "autopath 는 질의가 검색 경로의 첫 항목으로 끝날 때만 움직인다. 출발지 IP 를 파드 캐시에서 찾아 네임스페이스를 알아내고, "
      "그 네임스페이스의 검색 경로를 서버 안에서 돌아 NXDOMAIN 이 아닌 첫 답을 CNAME 과 함께 돌려준다.",
      "주황 단계가 pods verified 를 요구하는 자리입니다")

# 시작 요청 배너 — 도메인을 한 줄에 온전히 표기(줄바꿈 방지)
d.box(20, 100, 564, 36, PAPER2, RULE, 1.0, 6)
d.t(32, 123, "시작 요청", 13, MUTED, KR, "start", 600)
d.t(102, 122, "example.com.default.svc.cluster.local", 12, INK, MONO, "start", 600)
d.t(392, 123, "· 출발지 192.0.2.7", 13, MUTED, KR, "start")
d.arrow([(104, 136), (104, 168)], MUTED, "ar", 1.3)

steps = [
    ("1 · 질의 수신", ["첫 검색 항목 일치", "출발지 192.0.2.7", "autopath 개시"], False),
    ("2 · 파드 캐시 조회", ["192.0.2.7", "= default 파드", "pods verified 필요"], True),
    ("3 · 검색 경로 조립", ["default.svc.cluster.local", "svc.cluster.local", "cluster.local · 호스트"], False),
    ("4 · 서버 내부 순회", ["후보별 내부 조회", "NXDOMAIN 아닌", "첫 답에서 멈춤"], False),
    ("5 · 응답 반환", ["질의 이름 IN CNAME", "→ example.com.", "example.com. IN A", "93.184.216.34 · 1회"], False),
]
BWS = [172, 176, 196, 164, 192]
BH, Y = 196, 172
XS = [20]
for w in BWS[:-1]:
    XS.append(XS[-1] + w + 15)

for i, (title, lines, focal) in enumerate(steps):
    x = XS[i]
    BW = BWS[i]
    if focal:
        d.tone(x, Y, BW, BH, ACC, 8, "12", 1.4)
    else:
        d.box(x, Y, BW, BH, PAPER2, RULE, 1.0, 8)
    d.t(x + 10, Y + 28, title, 13, ACC if focal else INK, KR, "start", 600)
    step_gap = 34 if len(lines) == 4 else 40
    top_off = 64 if len(lines) == 4 else 72
    for j, ln in enumerate(lines):
        has_kr = any("가" <= ch <= "힣" for ch in ln)
        sz = 13 if has_kr else 11
        col = ACC if (focal and j == 2) else (INK if j < len(lines) - 1 else MUTED)
        d.t(x + 10, Y + top_off + j * step_gap, ln, sz, col,
            KR if has_kr else MONO, "start", 600 if j == 0 else 400)
    if i < 4:
        d.path(f"M {x + BW + 1} {Y + BH / 2} L {XS[i + 1] - 2} {Y + BH / 2}", MUTED, 1.2, m="ar")

d.t(20, 404, "첫 항목으로 안 끝나는 질의 · 그대로 통과 · 도중 실패 · 원래 응답", 13, MUTED, KR, "start")
d.t(20, 430, "알려진 버그 · watch 반영 전 IP 재할당 시 옛 네임스페이스의 검색 경로", 13, MUTED, KR, "start")
d.t(20, 456, "예시 IP · 192.0.2.7 은 문서용 주소 · 93.184.216.34 는 2019 원서 예시 IP", 13, MUTED, KR, "start")

d.legend(496, [("pods verified 를 요구하는 단계", ACC)])
d.save("06-04.autopath-ns.svg")
