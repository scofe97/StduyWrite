# 12-03 §1 — IP 기준 어피니티의 양방향 실패 vs 쿠키 기준 식별.
# 타입 스펙: type-dp-security-matrix — 행은 두 네트워크 상황, 열은 실제 인원·IP 기준·쿠키 기준.
#           IP 기준 열에서만 깨지므로 그 열을 BAD focal 축으로 둔다. 모든 한글 라벨은 13px 이상이다.
# 값 근거: 12-03 §1 본문(사무실 NAT 100명, Wi-Fi→LTE 전환, Set-Cookie: SESSION_COOKIE).
import sys
sys.path.insert(0, ".")
from dd import D, OK, BAD, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO

W, H = 960, 412
assert W % 4 == 0 and H % 4 == 0

d = D(W, H, "KUBERNETES IN ACTION · 12-03",
      "IP 는 경로 속성, 쿠키는 사용자 표식",
      "IP 기준 어피니티는 사무실 NAT 에서 100명을 한 파드에 몰고 모바일 망 전환 시 세션을 끊지만, "
      "쿠키 기준은 두 상황 모두 사용자를 올바르게 식별한다.",
      "L4 Service 는 IP 기준만 가능하고, L7 프록시는 HTTP 쿠키로 사용자를 식별합니다")

cols = [(200, "상황"), (204, "실제 상태"), (248, "IP 기준"), (236, "쿠키 기준 (L7)")]
rows = [
    [("여럿 → 한 명", "사무실 NAT"), ("사용자 100명", "출발지 IP 1개"),
     ("파드 1개 집중", "부하 분산 상실"), ("100명 개별 식별", "SESSION_COOKIE")],
    [("한 명 → 여럿", "Wi-Fi → LTE"), ("사용자 1명", "출발지 IP 변경"),
     ("다른 파드 배정", "세션 단절"), ("같은 파드 유지", "Set-Cookie 유지")],
]

x0, hdr_y, row_h, gap = 24, 128, 92, 12
XS, x = [], x0
for cw, name in cols:
    XS.append((x, cw))
    d.t(x + cw // 2, hdr_y, name, 13, SOFT, KR, "middle", 600)
    x += cw + gap

for r, cells in enumerate(rows):
    y = hdr_y + 20 + r * (row_h + gap)
    for i, ((cx0, cw), (top, sub)) in enumerate(zip(XS, cells)):
        if i == 2:
            d.o.append(f'<rect x="{cx0}" y="{y}" width="{cw}" height="{row_h}" rx="6" '
                       f'fill="{BAD}12" stroke="{BAD}" stroke-width="1.4"/>')
            tc = BAD
        elif i == 3:
            d.box(cx0, y, cw, row_h, PAPER2, OK, 1.1, 6)
            tc = OK
        else:
            d.box(cx0, y, cw, row_h, PAPER2, RULE, 1.0, 6)
            tc = INK
        d.t(cx0 + 18, y + 36, top, 14, tc, KR, "start", 600)
        is_ascii = all(ord(ch) < 128 or ch in "→· " for ch in sub)
        d.t(cx0 + 18, y + 64, sub, 12 if is_ascii else 13, MUTED, MONO if is_ascii else KR, "start")

d.legend(360, [("IP 어피니티 실패", BAD), ("쿠키 어피니티 정상", OK)])
d.save("12-03-ip-vs-cookie-affinity.svg")
print("ok 12-03-ip-vs-cookie-affinity")
