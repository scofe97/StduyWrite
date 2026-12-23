# 04-01 §3 Gateway 가 맡는 층과 VirtualService 가 맡는 층.
# 본문 요구: L4(전송)·L5(세션) 속성을 L7(애플리케이션) 라우팅에서 떼어 냈다. Gateway 가 L4·L5 를, VirtualService 가 L7 을.
#           색이 붙은 맨 아래 층이 Ingress v1 과 갈라지는 자리 — 80·443 밖의 포트를 여는 일.
# 값 근거: 04-01 §3 및 ch04.txt 4.2.4 (L4·L5 Gateway, L7 VirtualService, 80·443 밖 31400 TCP, TCP·TLS 포트·SNI 예외).
# 타입 스펙: type-layers — 위아래로 쌓인 추상 수준. 층 3(L7·L5·L4), 폭 736/920, 높이 72, 초점 1층(L4).
#           L6 은 언급이 없어 비워 두고 그 사실을 아래 짧은 라벨로 밝힌다(종결어미 금지 준수).
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO

W, H = 920, 456


def text_w(t, size):
    return sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)


class D13(D):
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            x += int(text_w(lab, 13)) + 40


d = D13(
    W, H, "LAYERS · 04-01 §3",
    "Gateway가 맡는 층과 VirtualService가 맡는 층",
    "OSI 계층으로 쌓은 두 리소스의 책임. 아래 두 층(L4 전송 · L5 세션)은 Gateway 리소스 하나에, 맨 위 L7은 VirtualService에 들어간다. "
    "색이 붙은 L4 에서 80·443 밖 포트가 열리며, VirtualService는 TCP·TLS에서 포트와 SNI도 매칭한다.",
    lead="L4 전송·L5 세션은 Gateway, L7 라우팅은 VirtualService가 나누어 맡는 구조",
)

X, LW, LH, STRIDE, Y0 = 88, 728, 72, 80, 112
layers = [
    ("L7", "애플리케이션", "VirtualService", "HTTP Host·경로 · TCP·TLS는 포트·SNI", False),
    ("L5", "세션 속성", "Gateway · tls · hosts", "hosts · SIMPLE · MUTUAL · PASSTHROUGH", False),
    ("L4", "전송", "Gateway · port · protocol", "80 HTTP · 443 HTTPS · 31400 TCP", True),
]
for i, (idx, osi, name, note, focal) in enumerate(layers):
    y = Y0 + i * STRIDE
    if focal:
        d.o.append(f'<rect x="{X}" y="{y}" width="{LW}" height="{LH}" rx="4" fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
    else:
        d.box(X, y, LW, LH, PAPER2 if i % 2 == 0 else PAPER, RULE, 1.0, 4)
    d.t(X + 18, y + 42, idx, 13, ACC if focal else MUTED, MONO, "start", 600)
    d.t(X + 58, y + 42, osi, 13, MUTED, KR, "start")
    d.t(X + 160, y + 42, name, 14, ACC if focal else INK, KR, "start", 600)
    d.t(X + LW - 14, y + 42, note, 13, ACC if focal else MUTED, KR, "end")

# 왼쪽 여백 방향 표시 — 요청은 아래(L4)에서 위(L7)로 처리된다
d.path(f"M 52 {Y0 + 3 * STRIDE - 12} V {Y0 + 12}", MUTED, 1.2, m="ar")
d.t(52, Y0 + 3 * STRIDE + 10, "처리 순서", 13, MUTED, KR)
# 오른쪽은 리소스 묶음 — 아래 두 층이 한 리소스
d.line(X + LW + 14, Y0 + STRIDE + 4, X + LW + 14, Y0 + 3 * STRIDE - 12, MUTED, 1.2)
d.t(X + LW + 22, Y0 + 2 * STRIDE - 2, "Gateway", 12, MUTED, MONO, "start", 600)
d.t(X + LW + 22, Y0 + 2 * STRIDE + 16, "한 리소스", 13, MUTED, KR, "start")

d.t(X, Y0 + 3 * STRIDE + 32, "L6 표현 계층 미포함 · tls·hosts를 L5에 배치 · TCP·TLS 라우팅은 VirtualService 예외", 13, MUTED, KR, "start")
d.legend(H - 44, [("Ingress v1과 갈라지는 층(80·443 외 개방)", ACC)])
d.save("04-01.l4-l7-split.svg")
print("ok 04-01 l4-l7-split")
