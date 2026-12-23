# 04-02.symptom-diagnosis — 증상(타임아웃 · 즉시 거절 · 간헐 유실)에서 계층과 점검 명령을 좁혀 가는 진단 갈림길
# 본문 요구: "ClusterIP 접속 타임아웃 → nat KUBE-SERVICES / 즉시 거절 → filter KUBE-SERVICES has no endpoints /
#           간헐 유실 → conntrack -S(테이블 포화) · conntrack -L UDP 53(옛 매핑 잔존)"
# 타입 스펙: type-flowchart — 시작 타원(rx=20), 점검 사각형(rx=6), 판단 마름모(출구 2개), 결과 상자로 위에서 아래로 분기한다.
import sys
sys.path.insert(0, ".")
import ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER2, KR, MONO

W, H = 1000, 624
d = D(W, H, "FLOWCHART · SYMPTOM TO LAYER TRIAGE",
      "증상으로 네트워크 장애 계층 가르기",
      "ClusterIP 접속 타임아웃은 nat KUBE-SERVICES 를, 즉시 거절은 filter KUBE-SERVICES 의 has no endpoints 를, "
      "간헐 유실은 conntrack -S(테이블 포화)와 conntrack -L UDP 53(옛 Pod 매핑 잔존)을 점검해 원인을 가른다.",
      lead="관찰된 증상에서 시작해 규칙 평가 층(nat·filter)과 상태 추적 층(conntrack)으로 좁혀 간다")


def oval(cx, y, w, h, txt, c):
    d.o.append(f'<rect x="{cx-w//2}" y="{y}" width="{w}" height="{h}" rx="20" fill="{c}16" stroke="{c}" stroke-width="1.3"/>')
    d.t(cx, y + h // 2 + 5, txt, 14, c, KR, "middle", 600)


def step(cx, y, w, h, title, sub, c=None, focal=False):
    x = cx - w // 2
    if focal:
        d.tone(x, y, w, h, ACC, 6, "1A", 1.6)
        tc = ACC
    elif c:
        d.tone(x, y, w, h, c, 6, "12", 1.2)
        tc = c
    else:
        d.box(x, y, w, h, PAPER2, RULE, 1.0, 6)
        tc = INK
    d.t(cx, y + 24, ddx.fit(title, 13, w - 12, title), 13, tc, KR, "middle", 600)
    sfam = MONO if all(ord(ch) < 128 or ch in '·-' for ch in sub) else KR
    ssize = 11 if sfam == MONO else 13
    d.t(cx, y + 46, ddx.fit(sub, ssize, w - 12, sub), ssize, MUTED, sfam, "middle")


def diamond(cx, cy, rx, ry, txt, c=RULE):
    pts = f"{cx},{cy-ry} {cx+rx},{cy} {cx},{cy+ry} {cx-rx},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{PAPER2}" stroke="{c}" stroke-width="1.2"/>')
    d.t(cx, cy + 5, txt, 13, INK, KR, "middle", 600)


# 시작 타원
oval(500, 96, 268, 40, "시작: ClusterIP 통신 이상", INFO)

# 3열 중심 좌표 (결과 상자 6개 폭 144 · 열 내 간격 16 · 열 간 간격 20 · 좌우 여백 24)
CX = [176, 500, 824]
Y_SYM = 176
Y_CHK = 264
Y_DIA = 380    # 마름모 중심 y (ry=32 → 348..412)
Y_OUT = 464
H_BOX = 56
H_OUT = 72
W_OUT = 144

# 시작 → 3갈래 직각 분기 버스 (수직 20px, 아래 최장 48px → 1/4 이상으로 short 해소)
d.line(500, 136, 500, 152, SOFT, 1.3)
d.line(CX[0], 152, CX[2], 152, SOFT, 1.3)
for cx in CX:
    d.arrow([(cx, 152), (cx, Y_SYM - 4)], SOFT, "soft", 1.3)

# ── 열 1: 접속 타임아웃 ────────────────────────────────────────────────────
step(CX[0], Y_SYM, 272, H_BOX, "1a 접속 타임아웃", "응답 없이 시간 초과", WARN)
d.arrow([(CX[0], Y_SYM + H_BOX + 2), (CX[0], Y_CHK - 4)], MUTED, "ar", 1.4)
step(CX[0], Y_CHK, 272, H_BOX, "nat KUBE-SERVICES 조회", "iptables -t nat -L -n")
d.arrow([(CX[0], Y_CHK + H_BOX + 2), (CX[0], Y_DIA - 34)], MUTED, "ar", 1.4)
diamond(CX[0], Y_DIA, 64, 32, "nat 있음?", ACC)

# 마름모 분기 (좌: 없음 → kube-proxy 미반영 focal, 우: 있음 → 4~9단계)
L1, R1 = 96, 256
d.arrow([(CX[0] - 64, Y_DIA), (L1, Y_DIA), (L1, Y_OUT - 4)], ACC, "acc", 1.5)
d.t(L1 + 10, Y_DIA + 28, "없음", 13, ACC, KR, "start", 600)
d.arrow([(CX[0] + 64, Y_DIA), (R1, Y_DIA), (R1, Y_OUT - 4)], INFO, "info", 1.4)
d.t(R1 - 10, Y_DIA + 28, "있음", 13, INFO, KR, "end", 600)

step(L1, Y_OUT, W_OUT, H_OUT, "kube-proxy 미반영", "filter 함께 확인", focal=True)
step(R1, Y_OUT, W_OUT, H_OUT, "규칙은 정상", "9스텝 4~9번 추적", INFO)

# ── 열 2: 즉시 거절 ────────────────────────────────────────────────────────
step(CX[1], Y_SYM, 272, H_BOX, "1b 즉시 거절", "connection refused", BAD)
d.arrow([(CX[1], Y_SYM + H_BOX + 2), (CX[1], Y_CHK - 4)], MUTED, "ar", 1.4)
step(CX[1], Y_CHK, 272, H_BOX, "filter KUBE-SERVICES 조회", "grep 'has no endpoints'")
d.arrow([(CX[1], Y_CHK + H_BOX + 2), (CX[1], Y_DIA - 34)], MUTED, "ar", 1.4)
diamond(CX[1], Y_DIA, 64, 32, "REJECT?", BAD)

L2, R2 = 420, 580
d.arrow([(CX[1] - 64, Y_DIA), (L2, Y_DIA), (L2, Y_OUT - 4)], BAD, "bad", 1.5)
d.t(L2 + 10, Y_DIA + 28, "예", 13, BAD, KR, "start", 600)
d.arrow([(CX[1] + 64, Y_DIA), (R2, Y_DIA), (R2, Y_OUT - 4)], INFO, "info", 1.4)
d.t(R2 - 10, Y_DIA + 28, "아니오", 13, INFO, KR, "end", 600)

step(L2, Y_OUT, W_OUT, H_OUT, "엔드포인트 부재", "ready Pod 0개", BAD)
step(R2, Y_OUT, W_OUT, H_OUT, "다른 원인 확인", "포트 불일치·미수신", INFO)

# ── 열 3: 간헐 유실 · DNS 실패 ──────────────────────────────────────────────
step(CX[2], Y_SYM, 272, H_BOX, "1c 간헐 유실 · DNS 실패", "일부 요청만 사라짐", WARN)
d.arrow([(CX[2], Y_SYM + H_BOX + 2), (CX[2], Y_CHK - 4)], MUTED, "ar", 1.4)
step(CX[2], Y_CHK, 272, H_BOX, "conntrack 상태 조회", "conntrack -S · dmesg")
d.arrow([(CX[2], Y_CHK + H_BOX + 2), (CX[2], Y_DIA - 34)], MUTED, "ar", 1.4)
diamond(CX[2], Y_DIA, 64, 32, "drop 증가?", WARN)

L3, R3 = 744, 904
d.arrow([(CX[2] - 64, Y_DIA), (L3, Y_DIA), (L3, Y_OUT - 4)], WARN, "warn", 1.4)
d.t(L3 + 10, Y_DIA + 28, "예", 13, WARN, KR, "start", 600)
d.arrow([(CX[2] + 64, Y_DIA), (R3, Y_DIA), (R3, Y_OUT - 4)], WARN, "warn", 1.4)
d.t(R3 - 10, Y_DIA + 28, "아니오", 13, WARN, KR, "end", 600)

step(L3, Y_OUT, W_OUT, H_OUT, "포화 여부 확인", "dmesg table full", WARN)
step(R3, Y_OUT, W_OUT, H_OUT, "옛 매핑 확인", "conntrack -L UDP 53", WARN)

d.legend(572, [("진입 · 다음 추적", INFO), ("핵심 분기 (kube-proxy)", ACC), ("즉시 거절 (filter)", BAD), ("상태 · 유실 (conntrack)", WARN)])
d.save("04-02.symptom-diagnosis.svg")
print("ok symptom-diagnosis")
