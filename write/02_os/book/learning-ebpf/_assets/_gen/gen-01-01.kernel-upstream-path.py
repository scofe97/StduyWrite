# 타입 스펙: type-process — 새 커널 기능 하나가 커뮤니티·메인라인·배포판을 거쳐 운영 서버에 닿는 단계
# 사실 출처: 《Learning eBPF》 Ch.1 PDF 8~9쪽(패치 약 1/3 채택·2~3개월 릴리스·배포판의 커널 패키징), 16쪽 각주 8(33% 채택, 대부분 3~6개월), 10쪽(재부팅)
# 아래 RHEL 값은 책 밖: Red Hat Enterprise Linux Release Dates(access.redhat.com/articles/3078), 본문 §3 값. 5.14 릴리스 2021-08 은 본문 §3
import sys
sys.path.insert(0, ".")
from dd import D, ACC, OK, WARN, INFO, SOFT, MUTED, INK, PAPER, PAPER2, RULE, KR, MONO

W, H = 920, 430
d = D(W, H, "LEARNING EBPF · 01-01 §3", "새 기능이 운영 서버에 닿기까지",
      "업스트림 패치가 배포판을 거쳐 운영 서버에 닿는 단계와 RHEL 9 의 기준 커널 예시")

steps = [("커뮤니티", "패치 심사", "약 1/3 채택", "대개 3~6개월"),
         ("메인라인", "커널 릴리스", "새 기능 포함", "2~3개월 주기"),
         ("배포판", "커널 패키징", "기준 버전 선택", "하드닝 후 출시"),
         ("운영 서버", "업그레이드", "재부팅", "그 뒤 사용 가능")]
CW, GAP, X0 = 188, 40, 24
for i, (actor, act, v1, v2) in enumerate(steps):
    x = X0 + i * (CW + GAP)
    cx = x + CW / 2
    d.box(x, 96, CW, 132, PAPER2, RULE, 0.9, 6)
    d.t(cx, 118, actor, 12, MUTED, KR, "middle")
    d.t(cx, 142, act, 15, INK, KR, "middle", 600)
    d.line(x + 12, 156, x + CW - 12, 156, RULE, 0.6)
    d.t(cx, 184, v1, 14, WARN, KR, "middle", 600)
    d.t(cx, 210, v2, 12, MUTED, KR, "middle")
    if i < 3:
        d.arrow([(x + CW + 3, 162), (x + CW + GAP - 3, 162)], MUTED, "ar", 1.4)

d.t(24, 266, "실제 값 · RHEL 9 의 기준 커널", 13, INK, KR, "start", 600)
d.tone(24, 280, 260, 68, INFO, r=6, op="10", sw=1.1)
d.t(154, 308, "Linux 5.14", 15, INFO, MONO, "middle", 600)
d.t(154, 332, "2021년 8월 릴리스", 12, MUTED, KR, "middle")
d.tone(612, 280, 284, 68, ACC, r=6, op="14", sw=1.3)
d.t(754, 308, "RHEL 9.8 · 2026년 5월", 14, ACC, KR, "middle", 600)
d.t(754, 332, "5.14.0-687.5.1.el9_8", 13, INK, MONO, "middle")
d.arrow([(288, 314), (609, 314)], MUTED, "ar", 1.4)
d.t(448, 300, "4년 9개월 뒤에도 기준은 5.14", 13, INK, KR, "middle")

d.legend(376, [("단계별 조건", WARN), ("메인라인 버전", INFO), ("배포판 출시본", ACC)])
d.save("01-01.kernel-upstream-path.svg")
