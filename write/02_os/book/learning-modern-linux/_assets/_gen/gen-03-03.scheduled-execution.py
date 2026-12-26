# 03-03 §8 — cron(A1~A4) 과 systemd timer(B1~B4) 의 예약 실행 경로 및 실패 격리 비교
# 타입 스펙: type-swimlane — 두 스케줄링 경로(cron vs systemd timer)의 4단계 대조
import sys; sys.path.insert(0, ".")
from dd import D, esc, MUTED, SOFT, INK, OK, WARN, BAD, PAPER, PAPER2, RULE, KR, MONO


class LD(D):
    """공용 dd.py 를 수정하지 않고 lead·legend 한글 12px(폭 880 기준 1.36%)를 적용한다."""
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 20, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 88
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            lw = sum(12.5 if "가" <= ch <= "힣" else 7.6 for ch in lab)
            x += int(lw) + 46


W, H = 880, 480
d = LD(W, H, "LEARNING MODERN LINUX · 03-03 §8",
       "예약 실행 비교 — cron 과 systemd timer",
       "cron(A1~A4)과 systemd timer(B1~B4)가 스케줄·실행 환경·동시성 제어·로깅 네 측면에서 "
       "서로 다르게 동작하는 구조를 화살표 없는 2행 비교로 대조한다.",
       "핵심 대비: 배포판별 환경·수동 로깅(cron) vs 통합 저널·중복 억제(systemd timer)")

LANE_X, LANE_W = 16, 136
TRACK_X = LANE_X + LANE_W + 12      # 164
COL_Y, COL_H = 96, 28
LANE_H, LANE_GAP, LANE_Y0 = 128, 16, 136
SLOT_W, SLOT_GAP, SLOT_H = 164, 12, 108

col_headers = ["스케줄 정의", "실행 환경", "동시성 제어", "로깅·확인"]

lanes = [
    ("cron", "A. 전통 주기 실행", WARN),
    ("systemd timer", "B. 현대 스케줄링", OK),
]

cron_steps = [
    ("A1 crontab 5칸", "분·시·일·월·요일", ["30 2 * * *", "crontab -e 등록"], WARN),
    ("A2 Debian 12 PATH", "최소 PATH 주의", ["/usr/bin:/bin", "절대 경로 필수"], BAD),
    ("A3 수동 잠금", "flock -n 연동", ["미연동 시 중복", "FD 수명 주의"], WARN),
    ("A4 수동 로깅", "리다이렉션 필수", [">> log 2>&1", "누락 시 침묵 실패"], BAD),
]

timer_steps = [
    ("B1 *.timer 유닛", "OnCalendar= 지정", ["Persistent=true", "enable --now"], OK),
    ("B2 *.service 유닛", "Type=oneshot", ["배포판 cron 과", "다른 PATH 적용"], OK),
    ("B3 중복 자동 억제", "단일 인스턴스", ["실행 중 재실행 억제", "놓친 회차 합침"], OK),
    ("B4 journald 수집", "자동 로그·상태", ["list-timers", "journalctl -u"], OK),
]


def slot_x(i):
    return TRACK_X + i * (SLOT_W + SLOT_GAP)


for ci, hdr in enumerate(col_headers):
    x = slot_x(ci)
    d.box(x, COL_Y, SLOT_W, COL_H, PAPER2, RULE, 0.8, 4)
    d.t(x + SLOT_W / 2, COL_Y + 18, hdr, 12, MUTED, KR, "middle", 600)

for li, (name, sub, c) in enumerate(lanes):
    y = LANE_Y0 + li * (LANE_H + LANE_GAP)
    d.box(LANE_X, y, LANE_W, LANE_H, PAPER2, c, 1.0, 6)
    d.t(LANE_X + 12, y + 50, name, 14, c, KR, "start", 600)
    d.t(LANE_X + 12, y + 76, sub, 12, MUTED, KR, "start")

for li, step_list in enumerate([cron_steps, timer_steps]):
    y = LANE_Y0 + li * (LANE_H + LANE_GAP) + 10
    for si, (title, sub_title, lines, c) in enumerate(step_list):
        x = slot_x(si)
        d.box(x, y, SLOT_W, SLOT_H, PAPER, c, 1.0, 6)
        d.t(x + SLOT_W / 2, y + 24, title, 13, INK, KR, "middle", 600)
        d.t(x + SLOT_W / 2, y + 46, sub_title, 12, c, KR, "middle")
        for k, line in enumerate(lines):
            is_kr = any("가" <= ch <= "힣" for ch in line)
            d.t(x + SLOT_W / 2, y + 70 + k * 20, line, 12 if is_kr else 11, MUTED,
                KR if is_kr else MONO, "middle")

d.legend(428, [("통합 관리 · 안전", OK), ("수동 설정 필요", WARN), ("조용한 실패 위험", BAD)])
d.save("03-03.scheduled-execution.svg")
print("ok 03-03.scheduled-execution")
