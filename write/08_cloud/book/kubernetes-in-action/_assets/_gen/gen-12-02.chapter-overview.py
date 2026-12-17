# 12-02 전체 개요 — HTTPS 요청 처리 3단계와 인증서 운영 1단계
# 본문 흐름: 평문 SNI 수신(2절) → TLS Secret 조회(1절, focal) → 종료·통과 분기(1·3절) + cert-manager 발급·갱신 자동화(운영, 1절)
# 타입 스펙: type-steps — 균등 4단계 수평 레일과 메달리온. 화살표 없이 레일 순서로 단계를 보이고, focal 1곳(02)에 accent, 운영 흐름(04)에 info 를 둔다.
# 모든 좌표는 4의 배수이며, 본문 폭 가독성을 위해 viewBox 920 으로 설계했다.
import sys; sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, INFO, KR, MONO

W, H = 920, 360
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 12-02",
    "HTTPS 요청 처리 3단계와 인증서 운영 1단계",
    "HTTPS 요청이 지나가는 평문 SNI 수신, TLS Secret 조회, 종료·통과 분기 3단계와 별도 운영 흐름인 cert-manager 발급·갱신 자동화 1단계를 정리한 12-02 전체 개요입니다.",
    lead="앞 세 단계는 요청 경로이고, 네 번째 단계는 cert-manager 가 뒤에서 돌리는 인증서 운영 흐름입니다",
)

STEPS = [
    ("01", "평문 SNI 수신", "2절", ["ClientHello server_name", "kiada.example.com"], "req"),
    ("02", "TLS Secret 조회", "1절", ["tls-example-com 참조", "tls.crt(SAN) · tls.key"], "focal"),
    ("03", "종료 · 통과 분기", "1·3절", ["termination: 평문 HTTP", "passthrough: 암호문"], "req"),
    ("04", "발급 · 갱신 자동화", "운영 · 1절", ["cert-manager · ACME", "HTTP-01 / DNS-01"], "ops"),
]

N = len(STEPS)
RAIL_Y = 152
RAIL_H = 40
STAGE_W = 212
TOTAL_W = N * STAGE_W       # 848
START_X = (W - TOTAL_W) // 2  # 36
assert START_X % 4 == 0 and STAGE_W % 4 == 0

# 1. 연속 수평 레일 (화살표 없음 — 왼쪽에서 오른쪽 레일이 순서를 표현)
for i, (num, title, sec, desc, role) in enumerate(STEPS):
    sx = START_X + i * STAGE_W
    if role == "focal":
        d.o.append(
            f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" '
            f'fill="{ACC}18" stroke="{ACC}" stroke-width="1.2"/>'
        )
    elif role == "ops":
        d.o.append(
            f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" '
            f'fill="{INFO}14" stroke="{INFO}" stroke-width="1.1"/>'
        )
    else:
        fill = f"{INK}0A" if i % 2 == 0 else f"{INK}14"
        d.o.append(
            f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" '
            f'fill="{fill}" stroke="{RULE}" stroke-width="0.9"/>'
        )

# 2. 번호 · 안내선 · 메달리온 · 제목 · 2줄 값
for i, (num, title, sec, desc, role) in enumerate(STEPS):
    sx = START_X + i * STAGE_W
    cx = sx + STAGE_W // 2
    cy = RAIL_Y + RAIL_H // 2

    # 단계 번호 + 수직 안내선
    num_c = ACC if role == "focal" else (INFO if role == "ops" else MUTED)
    line_c = ACC if role == "focal" else (INFO if role == "ops" else RULE)
    d.t(cx, 112, f"STEP {num} · {sec}", 12, num_c, KR, "middle", 600)
    d.line(cx, 120, cx, RAIL_Y, line_c, 1.2 if role != "req" else 0.9)

    # 불투명 paper 마스크 원 + 테두리 메달리온
    d.o.append(f'<circle cx="{cx}" cy="{cy}" r="24" fill="{PAPER}"/>')
    if role == "focal":
        d.o.append(
            f'<circle cx="{cx}" cy="{cy}" r="24" fill="{ACC}18" stroke="{ACC}" stroke-width="1.5"/>'
        )
    elif role == "ops":
        d.o.append(
            f'<circle cx="{cx}" cy="{cy}" r="24" fill="{INFO}14" stroke="{INFO}" stroke-width="1.2"/>'
        )
    else:
        d.o.append(
            f'<circle cx="{cx}" cy="{cy}" r="24" fill="{PAPER2}" stroke="{MUTED}" stroke-width="1.1"/>'
        )
    d.t(cx, cy + 5, num, 14, ACC if role == "focal" else (INFO if role == "ops" else INK), MONO, "middle", 600)

    # 제목 + 2줄 실제 값
    title_c = ACC if role == "focal" else (INFO if role == "ops" else INK)
    d.t(cx, 224, title, 14, title_c, KR, "middle", 600)
    for j, line in enumerate(desc):
        fam = MONO if all(ord(ch) < 128 or ch in "·/:" for ch in line) else KR
        d.t(cx, 250 + j * 22, line, 12, MUTED, fam, "middle")

d.legend(304, [
    ("요청 처리 단계", MUTED),
    ("핵심 조회·결합 지점 (focal)", ACC),
    ("인증서 운영 흐름", INFO),
])

d.save("12-02.chapter-overview.svg")
print("ok")
