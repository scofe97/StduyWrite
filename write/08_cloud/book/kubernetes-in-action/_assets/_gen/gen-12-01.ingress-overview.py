# 12-01 진입 — 이름은 여럿, 공인 IP는 하나.
# 값 출처: 12-01 본문 (kiada.example.com, api.example.com/quote, api.example.com/questions, 11.22.33.44).
# 타입 스펙: type-architecture
import sys; sys.path.insert(0, ".")
from dd import D, ACC, INFO, OK, MUTED, INK, PAPER2, RULE, KR, MONO

W, H = 960, 424
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 12-01",
    "이름은 여럿, 공인 IP는 하나",
    "도메인 A 레코드는 모두 같은 공인 IP를 가리키고, 그 뒤의 L7 프록시가 HTTP 호스트와 "
    "경로를 읽어 서비스별로 분기한다.",
    "kiada · quote · quiz 세 서비스를 한 IP로 노출",
)

HOSTS = [
    ("kiada.example.com", "A → 11.22.33.44"),
    ("api.example.com/quote", "A → 11.22.33.44"),
    ("api.example.com/questions", "A → 11.22.33.44"),
]
YS = (148, 232, 316)

# 도메인 -> 수렴선 -> 공인 IP
for (h, rec), y in zip(HOSTS, YS):
    d.box(24, y - 30, 260, 60, PAPER2, INFO, 1.1, 6)
    d.t(154, y - 6, h, 12, INFO, MONO, "middle", 600)
    d.t(154, y + 16, rec, 12, MUTED, MONO)
    if y != YS[1]:
        d.path(f"M 284 {y} L 316 {y} L 316 {YS[1]}", MUTED, 1.4)
d.path(f"M 284 {YS[1]} L 360 {YS[1]}", MUTED, 1.5, m="ar")

# 단일 공인 IP (focal)
d.tone(364, YS[1] - 40, 156, 80, ACC, r=6, op="14", sw=1.4)
d.t(442, YS[1] - 6, "11.22.33.44", 14, ACC, MONO, "middle", 600)
d.t(442, YS[1] + 18, "Ingress 공인 IP", 12, ACC, KR)

d.path(f"M 520 {YS[1]} L 564 {YS[1]}", MUTED, 1.5, m="ar")

# L7 프록시
d.box(568, YS[1] - 40, 168, 80, PAPER2, RULE, 1.1, 6)
d.t(652, YS[1] - 6, "L7 프록시", 14, INK, KR, "middle", 600)
d.t(652, YS[1] + 18, "Host · path 분기", 12, MUTED, KR)

# 분기선 -> 서비스 3종
d.path(f"M 736 {YS[1]} L 768 {YS[1]}", OK, 1.4)
d.path(f"M 768 {YS[0]} L 768 {YS[-1]}", OK, 1.4)
for nm, y in zip(("kiada", "quote", "quiz"), YS):
    d.path(f"M 768 {y} L 804 {y}", OK, 1.4, m="ok")
    d.box(808, y - 30, 128, 60, PAPER2, OK, 1.1, 6)
    d.t(872, y - 6, nm, 13, OK, MONO, "middle", 600)
    d.t(872, y + 16, "ClusterIP", 12, MUTED, MONO)

d.legend(376, [("도메인 A 레코드", INFO), ("단일 공인 IP", ACC), ("분기 대상 서비스", OK)])
d.save("12-01-ingress-overview.svg")
print("ok ingress-overview")
