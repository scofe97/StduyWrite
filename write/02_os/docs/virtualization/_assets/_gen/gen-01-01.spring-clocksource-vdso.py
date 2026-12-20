# 타입 스펙: type-flowchart
# semantic-patterns: Paired policy-evaluation traces — current_clocksource vDSO 직행 vs syscall 폴백 분기
import sys
sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 556
d = D(
    W,
    H,
    "CLOCKSOURCE TRACE · 01-01",
    "Spring 시간 조회의 vDSO 직행과 syscall 폴백 분기",
    "nanoTime·clock_gettime·gettimeofday 호출이 current_clocksource 설정에 따라 유저 공간 vDSO 직행과 커널 syscall 폴백으로 갈리는 경로(수치는 EC2 Xen HVM gettimeofday 500만 회 참고)",
    "current_clocksource 의 vDSO 지원에 따라 유저 공간 직행과 커널 syscall 폴백으로 갈립니다(*EC2 Xen HVM gettimeofday 500만 회 참고).",
)

# 좌표 공식 (4의 배수)
CX = 480
LCX = 244   # 좌 갈래 A 중심 (박스 x=60..428, w=368)
RCX = 716   # 우 갈래 B 중심 (박스 x=532..900, w=368)
BW = 368

# 0. 시작 요청 Oval (rx=18)
d.box(CX - 260, 88, 520, 36, PAPER2, RULE, 1.0, r=18)
d.t(CX, 111, "시작: nanoTime()·clock_gettime()·gettimeofday()", 13, INK, KR, "middle", 600)

# 화살표: 시작 -> 판별 다이아몬드 (길이 40)
d.arrow([(CX, 124), (CX, 164)], c=MUTED, m="ar", sw=1.5)

# 1. 분기 다이아몬드 (focal ACC 1곳) — 중심 (480, 204), 폭 288, 높이 80
dx_l, dx_r = 336, 624
dy_t, dy_m, dy_b = 164, 204, 244
d.o.append(
    f'<polygon points="{CX},{dy_t} {dx_r},{dy_m} {CX},{dy_b} {dx_l},{dy_m}" '
    f'fill="{ACC}18" stroke="{ACC}" stroke-width="1.4"/>'
)
d.t(CX, 198, "1 current_clocksource", 12, ACC, MONO, "middle", 600)
d.t(CX, 218, "vDSO 지원?", 13, INK, KR, "middle", 600)

# 갈래 A 화살표 (좌): (336, 204) -> (244, 204) -> (244, 256) (총 길이 144)
d.arrow([(dx_l, dy_m), (LCX, dy_m), (LCX, 256)], c=OK, m="ok", sw=1.5)
d.t(216, 188, "kvm-clock·안정 tsc", 13, OK, KR, "middle", 600)

# 갈래 B 화살표 (우): (624, 204) -> (716, 204) -> (716, 256) (총 길이 144)
d.arrow([(dx_r, dy_m), (RCX, dy_m), (RCX, 256)], c=BAD, m="bad", sw=1.5)
d.t(744, 188, "xen 미지원", 13, BAD, KR, "middle", 600)

# 2A. 유저 공간 vDSO 직행 단계 (Rect rx=6)
d.tone(LCX - BW // 2, 256, BW, 64, OK, r=6, op="12", sw=1.1)
d.t(LCX, 282, "2A 유저 vDSO", 14, INK, KR, "middle", 600)
d.t(LCX, 304, "syscall 없음", 13, OK, KR, "middle", 500)

# 2B. 커널 syscall 폴백 단계 (Rect rx=6)
d.tone(RCX - BW // 2, 256, BW, 64, BAD, r=6, op="12", sw=1.1)
d.t(RCX, 282, "2B syscall 폴백", 14, INK, KR, "middle", 600)
d.t(RCX, 304, "커널 클럭", 13, BAD, KR, "middle", 500)

# 화살표: 2단계 -> 3단계 결과 (길이 40)
d.arrow([(LCX, 320), (LCX, 360)], c=OK, m="ok", sw=1.5)
d.arrow([(RCX, 320), (RCX, 360)], c=BAD, m="bad", sw=1.5)

# 3A. 결과 Oval (rx=20)
d.tone(LCX - BW // 2, 360, BW, 56, OK, r=20, op="10", sw=1.1)
d.t(LCX, 384, "3A 참고* 0.123s (sys 0.000s)", 14, OK, KR, "middle", 600)
d.t(LCX, 404, "strace 미노출", 13, MUTED, KR, "middle", 500)

# 3B. 결과 Oval (rx=20)
d.tone(RCX - BW // 2, 360, BW, 56, BAD, r=20, op="10", sw=1.1)
d.t(RCX, 384, "3B 참고* 0.547s (약 4.45배)", 14, BAD, KR, "middle", 600)
d.t(RCX, 404, "sys 0.424s·%sys↑", 13, MUTED, MONO, "middle", 500)

# 하단 운영 진단 확인 바 (INFO)
d.tone(60, 432, 840, 56, INFO, r=6, op="10", sw=1.0)
d.t(CX, 454, "*EC2 Xen HVM·gettimeofday 500만 회(tsc 전환 비안전)", 13, MUTED, KR, "middle", 500)
d.t(CX, 476, "strace -e clock_gettime,gettimeofday -p <PID>", 12, INFO, MONO, "middle", 600)

d.legend(
    504,
    [
        ("분기점 (핵심)", ACC),
        ("vDSO 직행", OK),
        ("syscall 폴백", BAD),
        ("진단 확인", INFO),
    ],
)

d.save("01-01.spring-clocksource-vdso.svg")
