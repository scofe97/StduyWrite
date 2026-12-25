# 04-04 C9 — 서버의 지원 목록을 밖에서 복원하는 반복. 140개 후보 제안 · 서버 설정 3개 suite 복원 실측.
# 타입 스펙: type-sequence — 외곽 LOOP 안에 중첩 ALT(수락·거절 2구역) 결합 조각. focal 은 복원 결과.
import sys; sys.path.insert(0, "."); sys.path.insert(0, "_gen")
from _tls_lab import seq, kr, ACC, INFO, OK, BAD, MUTED

d = seq("C9", "C9 · 반복 접속으로 지원 목록 복원",
        "서버에는 지원 cipher suite 목록을 알려 주는 메시지가 없다. 실습 셸 루프는 ALL:@SECLEVEL=0 의 140개를 1개씩 제안해 ServerHello 가 온 것만 모으고, nmap ssl-enum-ciphers 는 최대 64개 청크 소거로 같은 원리를 최적화한다.",
        "실습 루프는 1개씩, nmap 은 최대 64개 청크 소거로 지원 목록을 복원합니다", 648)
d.rails(580)

# 외곽 LOOP 프레임 (1구역)
FX, FW = 88, 680
d.frame(FX, 168, FW, 324, "LOOP", "[140개 후보 반복 · 실습 1개씩 / nmap 최대 64개 청크]")
d.msg("클라이언트", "서버", "1 ClientHello · 후보 cipher suite", 224, INFO, "info",
      sub="실습: -cipher 1개 · nmap: 최대 64개 청크")

# 중첩 ALT 프레임 (수락 / 거절 2구역, 최대 1단계 중첩)
AX, AW = 108, 640
d.frame(AX, 260, AW, 216, "ALT", "[서버 지원 목록에 있음]")
d.msg("서버", "클라이언트", "2a ServerHello", 316, OK, "ok", dash="5 4",
      sub="목록에 기록 (nmap은 채택 1개 제거 후 잔여 청크 재전송)")
d.divider(AX, 360, AW, "[서버 지원 목록에 없음]")
d.msg("서버", "클라이언트", "2b Alert 40 (handshake_failure)", 424, BAD, "bad", dash="5 4",
      sub="다음 후보(또는 다음 청크)로 이동")

# selfmsg 화살촉 색을 ACC(acc) 로 통일
x = d.LX["클라이언트"]
y = 536
d.path(f"M {x + 10} {y - 10} L {x + 58} {y - 10} L {x + 58} {y + 10} L {x + 13} {y + 10}", ACC, 1.4, m="acc")
d.t(x + 68, y - 4, "3 복원 완료 = 서버 설정 3개 cipher suite", 12, ACC, kr("복원"), "start", 600)
d.t(x + 68, y + 14, "서버 설정을 못 봐도 밖에서 목록 복원", 12, MUTED, kr("서버"), "start")

d.legend(600, [("복원된 목록", ACC), ("수락 응답", OK), ("거절 응답", BAD), ("후보 제안", INFO)])
d.save("04-04.c9-cipher-scan.svg")
