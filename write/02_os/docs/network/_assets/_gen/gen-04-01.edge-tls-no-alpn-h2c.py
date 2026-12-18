# 사실 출처: RFC 9113 §3.1~§3.4, HAProxy 2.8 no-alpn·crt-list alpn, OpenShift router haproxy-config.template(8edc727), Apache Tomcat 10.1.63 AbstractProtocol·Http11Processor
# 타입 스펙: type-architecture
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, KR, MONO


def draw_zone(d, x, y, w, h, label, size=12, c=MUTED):
    """dd-primitives.py 의 D.zone 과 동일한 영역 테두리·마스크 라벨을 그린다."""
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    kr = any("가" <= ch <= "힣" for ch in str(label))
    tw = len(str(label)) * (size * 1.0 if kr else size * 0.62) + 16
    d.o.append(
        f'<rect x="{x + 12}" y="{y - size * 0.75:.1f}" width="{tw:.1f}" height="{size * 1.5:.1f}" fill="{PAPER}"/>'
    )
    d.t(x + 20, y + size * 0.35, label, size, c, KR if kr else MONO, "start", 600)


W, H = 920, 444
d = D(
    W,
    H,
    "EDGE TLS · NO-ALPN · H2C BOUNDARY",
    "edge TLS 종단과 h2c 차단 노출면 경계",
    "기본 인증서 Route에서 앞단 HAProxy edge 라우터가 no-alpn으로 외부 TLS를 HTTP/1.1로 강제하고 백엔드에 평문 HTTP/1.1만 전달하며, 백엔드 Tomcat도 Http2Protocol이 꺼져 h2c Upgrade는 무시하고 사전 지식 프리페이스는 연결을 닫는다.",
    "기본 인증서 Route 는 no-alpn 으로 HTTP/1.1 만 협상하고 백엔드도 h2c 를 거부해 HTTP/2 경로가 닫힘",
)

# 3 신뢰 존 좌표 (모두 4의 배수, 평면 존 3개 이하 규약 준수, 존 간격 112px 확보)
Z1_X, Z1_W = 24, 204
Z2_X, Z2_W = 340, 224
Z3_X, Z3_W = 676, 220
Z_Y, Z_H = 112, 248

# 노드 좌표 (존 헤더 아래 >= 28px 여백)
N1_X, N1_W = Z1_X + 12, Z1_W - 24  # 36, 180
N2_X, N2_W = Z2_X + 12, Z2_W - 24  # 352, 200
N3_X, N3_W = Z3_X + 12, Z3_W - 24  # 688, 196

TOP_Y, BOX_H = 144, 80
BOT_Y = 260

# z-order: zones -> arrows -> boxes
draw_zone(d, Z1_X, Z_Y, Z1_W, Z_H, "외부 클라이언트")
draw_zone(d, Z2_X, Z_Y, Z2_W, Z_H, "앞단 edge 라우터")
draw_zone(d, Z3_X, Z_Y, Z3_W, Z_H, "백엔드 WAS")

# 번호 화살표 (수평 직선, 대각선 0)
Y_TOP_MID = TOP_Y + BOX_H // 2  # 184
Y_BOT_MID = BOT_Y + BOX_H // 2  # 300

# 1. HTTPS 클라이언트 -> HAProxy fe_sni (TLS ALPN h2 시도)
d.arrow([(N1_X + N1_W, Y_TOP_MID), (N2_X - 4, Y_TOP_MID)], MUTED, "ar", sw=1.5)
d.t((N1_X + N1_W + N2_X) // 2, Y_TOP_MID - 12, "1. ALPN: h2", 11, INK, MONO, "middle", 600)
d.t((N1_X + N1_W + N2_X) // 2, Y_TOP_MID + 20, "미협상 폴백", 12, MUTED)

# 2. HAProxy fe_sni -> Tomcat WAS (평문 HTTP/1.1 전달)
d.arrow([(N2_X + N2_W, Y_TOP_MID), (N3_X - 4, Y_TOP_MID)], OK, "ok", sw=1.5)
d.t((N2_X + N2_W + N3_X) // 2, Y_TOP_MID - 12, "2. HTTP/1.1", 11, OK, MONO, "middle", 600)
d.t((N2_X + N2_W + N3_X) // 2, Y_TOP_MID + 20, "proto h2 없음", 12, MUTED)

# 3. 평문 h2c 시도 -> 80 평문 진입
d.arrow([(N1_X + N1_W, Y_BOT_MID), (N2_X - 4, Y_BOT_MID)], WARN, "warn", sw=1.5)
d.t((N1_X + N1_W + N2_X) // 2, Y_BOT_MID - 12, "3. h2c 시도", 12, WARN, KR, "middle", 600)
d.t((N1_X + N1_W + N2_X) // 2, Y_BOT_MID + 20, "Upgrade·PRI*", 11, MUTED, MONO)

# 4. 80 평문 진입 -> Tomcat WAS (h2c 미전달·거부, dashed)
d.arrow([(N2_X + N2_W, Y_BOT_MID), (N3_X - 4, Y_BOT_MID)], BAD, "bad", sw=1.3, dash="4 3")
d.t((N2_X + N2_W + N3_X) // 2, Y_BOT_MID - 12, "4. h2c 차단", 12, BAD, KR, "middle", 600)
d.t((N2_X + N2_W + N3_X) // 2, Y_BOT_MID + 20, "무시 · 연결 종료", 12, MUTED)

# Zone 1 Boxes
d.box(N1_X, TOP_Y, N1_W, BOX_H, PAPER2, RULE, 1.0)
d.t(N1_X + N1_W // 2, TOP_Y + 32, "HTTPS 요청", 13, INK, KR, "middle", 600)
d.t(N1_X + N1_W // 2, TOP_Y + 56, "ALPN: h2,http/1.1", 11, MUTED, MONO)

d.tone(N1_X, BOT_Y, N1_W, BOX_H, WARN, r=6, op="12", sw=1.2)
d.t(N1_X + N1_W // 2, BOT_Y + 32, "평문 h2c 요청", 13, INK, KR, "middle", 600)
d.t(N1_X + N1_W // 2, BOT_Y + 56, "Upgrade: h2c", 11, WARN, MONO)

# Zone 2 Boxes (Focal ACC 1곳: HAProxy fe_sni)
d.tone(N2_X, TOP_Y, N2_W, BOX_H, ACC, r=6, op="14", sw=1.4)
d.t(N2_X + N2_W // 2, TOP_Y + 32, "HAProxy fe_sni", 13, INK, MONO, "middle", 600)
d.t(N2_X + N2_W // 2, TOP_Y + 56, "no-alpn · TLS 종단", 12, ACC)

d.tone(N2_X, BOT_Y, N2_W, BOX_H, BAD, r=6, op="12", sw=1.2)
d.t(N2_X + N2_W // 2, BOT_Y + 32, "80 평문 · Upgrade", 13, INK, KR, "middle", 600)
d.t(N2_X + N2_W // 2, BOT_Y + 56, "리다이렉트 또는 허용", 12, BAD)

# Zone 3 Single Server Box (Tomcat WAS: 두 경로가 모두 도달·판정되는 단일 백엔드)
N3_H = (BOT_Y + BOX_H) - TOP_Y  # 196
d.tone(N3_X, TOP_Y, N3_W, N3_H, OK, r=6, op="12", sw=1.2)
d.t(N3_X + N3_W // 2, TOP_Y + 40, "Tomcat :8080", 14, INK, MONO, "middle", 600)
d.t(N3_X + N3_W // 2, TOP_Y + 72, "HTTP/1.1 전용", 13, OK, KR, "middle", 600)
d.line(N3_X + 16, TOP_Y + 96, N3_X + N3_W - 16, TOP_Y + 96, RULE, 0.8)
d.t(N3_X + N3_W // 2, TOP_Y + 124, "Http2Protocol 꺼짐", 12, MUTED)
d.t(N3_X + N3_W // 2, TOP_Y + 150, "Upgrade 무시 · 200", 12, MUTED)
d.t(N3_X + N3_W // 2, TOP_Y + 174, "PRI* → 연결 종료", 12, BAD)

d.legend(
    392,
    [
        ("no-alpn 종단", ACC),
        ("HTTP/1.1 통과", OK),
        ("평문 h2c 시도", WARN),
        ("h2c 차단·거부", BAD),
    ],
)

d.save("04-01.edge-tls-no-alpn-h2c.svg")
