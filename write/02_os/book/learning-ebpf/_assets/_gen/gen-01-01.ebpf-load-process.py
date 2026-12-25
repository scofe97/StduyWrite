# 타입 스펙: type-data-flow — eBPF 프로그램의 1회 적재·검증·JIT·부착과 이벤트마다 반복되는 런타임 실행·선별 흐름
# 사실 출처: 《Learning eBPF》 Ch.1 PDF 10~11쪽(verifier·동적 적재·JIT·커널 안 필터링), 3쪽(맵 공유), Ch.3·Ch.4(적재와 부착 분리), 본문 §4
import sys
sys.path.insert(0, ".")
from dd import D, ACC, OK, BAD, INFO, SOFT, MUTED, INK, PAPER, PAPER2, RULE, KR, MONO

W, H = 920, 574
d = D(W, H, "LEARNING EBPF · 01-01 §4", "프로그램의 적재·부착과 반복 실행",
      "1회 적재·검증·JIT·부착 단계와 이벤트마다 반복 실행되어 선별 데이터가 올라가는 런타임 단계 분리")

# 사용자 공간 / 커널 구획 (사이에 26px 복도 확보)
d.box(16, 92, 888, 106, PAPER, RULE, 1.0, 8)
d.t(32, 112, "사용자 공간", 13, MUTED, KR, "start", 600)

d.box(16, 224, 888, 280, PAPER, RULE, 1.0, 8)
d.t(32, 244, "커널", 13, MUTED, KR, "start", 600)

# 커널 내부 시점 분리 (1회 준비 vs 반복 실행)
d.o.append(f'<rect x="26" y="256" width="466" height="236" rx="8" fill="{INK}04" stroke="{RULE}" stroke-width="1" stroke-dasharray="4 4"/>')
d.t(110, 276, "1회 준비 · 적재와 변환", 12, MUTED, KR, "start", 600)

d.o.append(f'<rect x="536" y="256" width="358" height="236" rx="8" fill="{INK}04" stroke="{RULE}" stroke-width="1" stroke-dasharray="4 4"/>')
d.t(634, 276, "반복 실행 · 이벤트마다 동작", 12, MUTED, KR, "start", 600)

def card(x, y, w, h, lines, tone=None):
    if tone:
        d.tone(x, y, w, h, tone, r=6, op="14", sw=1.3)
    else:
        d.box(x, y, w, h, PAPER2, RULE, 0.9, 6)
    base_y = y + (24 if len(lines) >= 2 else h / 2 + 5)
    for k, (txt, size, col) in enumerate(lines):
        fam = KR if any("가" <= c <= "힣" for c in txt) else MONO
        d.t(x + w / 2, base_y + k * 22, txt, size, col, fam, "middle", 600 if k < 2 else 400)

# 사용자 공간 카드
card(36, 124, 168, 60, [("시작: eBPF 로더", 13, INFO), ("바이트코드 적재·부착", 12, INK)])
card(542, 124, 154, 60, [("프로세스 A · B", 13, INK), ("openat() 호출", 12, MUTED)])
card(728, 124, 154, 60, [("eBPF 도구", 13, INK), ("선별 데이터 수신", 12, OK)])

# 커널 1회 준비 카드 (1~3)
card(36, 292, 120, 82, [("1 적재 요청", 13, INFO), ("bpf()", 14, INK), ("재부팅 없음", 12, MUTED)])
card(184, 292, 148, 82, [("2 안전 검증", 13, ACC), ("verifier", 14, INK), ("멈춤·무한 루프·침범", 12, MUTED)], ACC)
card(362, 292, 120, 82, [("3 JIT 컴파일", 13, OK), ("기계어", 14, INK), ("CPU 직접 실행", 12, MUTED)])
card(184, 422, 148, 46, [("거부 · 적재 안 됨", 13, BAD)], BAD)

# 커널 반복 실행 카드 (4~5)
card(546, 292, 150, 82, [("4 훅 부착·실행", 13, OK), ("sys_enter 훅", 13, INK), ("호출마다 실행", 12, MUTED)])
card(728, 292, 154, 82, [("5 선별·전달", 13, OK), ("필터 · BPF 맵", 13, INK), ("커널 안 집계", 12, MUTED)])

# 화살표: 1회 준비
d.arrow([(96, 186), (96, 289)], INFO, "info", 1.4)
d.arrow([(158, 333), (181, 333)], MUTED, "ar", 1.4)
d.arrow([(334, 333), (359, 333)], OK, "ok", 1.4)
d.t(347, 322, "통과", 12, OK, KR, "middle")
d.arrow([(258, 376), (258, 419)], BAD, "bad", 1.4)
d.t(270, 402, "실패", 12, BAD, KR, "start")

# 화살표: 로더의 1회 부착 요청(점선) + JIT 기계어 준비 → 4번
d.arrow([(206, 154), (514, 154), (514, 310), (543, 310)], INFO, "info", 1.3, dash="4 3")
d.t(360, 144, "부착 요청 (1회)", 13, INFO, KR, "middle")
d.arrow([(484, 348), (543, 348)], OK, "ok", 1.4)
d.t(514, 368, "기계어", 12, OK, KR, "middle")

# 화살표: 런타임 반복 이벤트 및 선별 결과 반환
d.arrow([(619, 186), (619, 289)], MUTED, "ar", 1.4)
d.t(629, 215, "매 호출 이벤트", 12, INK, KR, "start")
d.arrow([(698, 333), (725, 333)], OK, "ok", 1.4)
d.arrow([(805, 290), (805, 187)], OK, "ok", 1.4)
d.t(795, 215, "선별 데이터", 12, OK, KR, "end")

d.legend(520, [("적재·부착 요청", INFO), ("안전 검증", ACC), ("기계어·실행·전달", OK), ("검증 거부", BAD)])
d.save("01-01.ebpf-load-process.svg")
