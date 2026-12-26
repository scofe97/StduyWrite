# 04-01 §3 — 열린 포트는 ss·lsof 로 찾고, 서비스를 끄고 패키지를 지운 뒤 다시 확인한다. 지울 수 없는 포트는 ufw 로 막는다.
# 본문 근거: 이 노트 §3 「외부 네트워크 접근 줄이기」.
# 검증 근거: ubuntu:24.04 systemd 컨테이너에서 vsftpd 설치 → ss -ltpn 으로 21/tcp 확인 → systemctl disable --now →
#            apt purge --auto-remove → ss 재확인(21 사라짐). ufw 는 별도 컨테이너에서 enable · default · allow 순서를 실행.
# 타입 스펙: type-flowchart — 시작 트리거에서 다섯 단계의 순차 절차(1→2→3a→4→5)와, 없앨 수 없는 서비스의 방화벽 분기(3b).
import sys; sys.path.insert(0, ".")
from dd import D, esc, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO


class D12(D):
    """공용 dd.py 수정 없이 폭 920 이하에서 lead·legend 한글을 12px 이상으로 유지한다."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            w = sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += int(w) + 52


W, H = 920, 444
d = D12(W, H, "CKS STUDY GUIDE · 04-01 §3",
        "열린 포트를 찾아 닫는 순서",
        "워커 노드 외부 노출 포트 점검을 시작으로 ss·lsof 로 포트와 프로세스를 찾고(1), 없앨 수 있는지 확인한 뒤(2), "
        "가능하면 서비스 중지(3a)와 패키지 삭제(4) 후 재확인(5)하고, 불가면 워커 필수 포트와 CNI 포트를 먼저 연 뒤 "
        "ufw 로 막고(3b) ufw status 와 외부 접속으로 차단 여부를 확인하는(4b) 분기 흐름이다.",
        "시작: 외부 노출 포트 점검 · 없앨 수 있으면 패키지까지 지우고, 불가면 워커·CNI 포트를 연 뒤 ufw 로 막습니다")

BW, BH, PITCH, X0 = 148, 84, 188, 12
Y = 148

# 시작 요청(트리거) 배지
d.tone(X0, 92, 176, 28, INFO, 14, "14", 1.1)
d.t(X0 + 88, 110, "시작: 외부 노출 포트 점검", 12, INFO, KR, "middle", 600)
cx1 = X0 + BW // 2
d.path(f"M {cx1} 120 L {cx1} {Y - 2}", INFO, 1.4, m="info")
d.t(cx1 + 10, 136, "1", 11, INFO, MONO, "start", 600)

steps = [
    ("1 포트·프로세스 찾기", "ss -ltpn · lsof", INFO, INK),
    ("2 없앨 수 있는가", "systemctl status", INFO, INK),
    ("3a 서비스 중지", "disable --now", WARN, INK),
    ("4 패키지 삭제", "apt purge", ACC, ACC),
    ("5 닫힘 재확인", "ss -ltpn · lsof", OK, OK),
]
arrow_nums = ["2", "3a", "4", "5"]
arrow_cols = [INFO, WARN, ACC, OK]
arrow_mks = ["info", "warn", "acc", "ok"]

for i, (title, sub, c, tc) in enumerate(steps):
    x = X0 + i * PITCH
    d.tone(x, Y, BW, BH, c, 6, "14", 1.5 if c == ACC else 1.1)
    d.t(x + BW / 2, Y + 34, title, 13, tc, KR, "middle", 600)
    d.t(x + BW / 2, Y + 60, sub, 11, MUTED, MONO)
    if i < 4:
        ay = Y + BH // 2
        d.path(f"M {x + BW + 2} {ay} L {x + PITCH - 2} {ay}", arrow_cols[i], 1.4, m=arrow_mks[i])
        mx = x + BW + (PITCH - BW) / 2
        d.t(mx, ay - 10, arrow_nums[i], 11, arrow_cols[i], MONO, "middle", 600)
        if i == 1:
            d.t(mx, ay + 20, "가능", 12, WARN, KR, "middle", 600)

# 분기 3b → 4b: 없앨 수 없는 서비스 → 워커·CNI 포트 허용 후 ufw 차단 및 확인
bx = X0 + 2 * PITCH
by = 280
bw = 2 * BW + (PITCH - BW)
bh = 92
d.tone(bx, by, bw, bh, WARN, 6, "14", 1.2)
d.t(bx + bw / 2, by + 26, "3b 방화벽으로 차단", 13, INK, KR, "middle", 600)
d.t(bx + bw / 2, by + 50, "default deny · allow 22·10250·10256/tcp", 12, MUTED, MONO)
d.t(bx + bw / 2, by + 72, "30000:32767/tcp,udp · CNI 포트 · enable", 12, MUTED, MONO)

# 4b 차단 확인 (5 닫힘 재확인과 열 정렬)
vx = X0 + 4 * PITCH
ay_b = by + bh // 2
d.path(f"M {bx + bw + 2} {ay_b} L {vx - 2} {ay_b}", OK, 1.4, m="ok")
d.t(bx + bw + (vx - (bx + bw)) / 2, ay_b - 10, "4b", 11, OK, MONO, "middle", 600)

d.tone(vx, by, BW, bh, OK, 6, "14", 1.1)
d.t(vx + BW / 2, by + 26, "4b 차단 확인", 13, OK, KR, "middle", 600)
d.t(vx + BW / 2, by + 50, "ufw status verbose", 11, MUTED, MONO)
d.t(vx + BW / 2, by + 72, "외부 호스트 접속 확인", 12, MUTED, KR)

fx = X0 + 1 * PITCH + BW // 2
d.path(f"M {fx} {Y + BH + 2} L {fx} {ay_b} L {bx - 2} {ay_b}", WARN, 1.4, m="warn", dash="4 4")
d.t(fx - 14, 290, "제거 불가", 12, MUTED, KR, "end", 600)
d.t((fx + bx) / 2, ay_b - 10, "3b", 11, WARN, MONO, "middle", 600)

d.legend(396, [("포트·서비스 확인", INFO), ("중지·방화벽 차단", WARN), ("패키지 완전 삭제", ACC), ("닫힘·차단 확인", OK)])
d.save("04-01.port-close-flow.svg")
