# 타입 스펙: type-architecture — 시스템 콜 경로와 수신 패킷 경로 위에 eBPF 프로그램이 부착되는 자리
# 사실 출처: 《Learning eBPF》 Ch.1 PDF 3~6쪽(kprobe·LSM BPF·시스템 콜 인터페이스)·10쪽(verifier·동적 적재), 본문 §1~§4. XDP 가 드라이버 수신 직후 훅이라는 설명은 본문 §1
# 훅끼리의 호출 순서는 원문에 없어 훅 사이에 화살표를 두지 않는다
import sys
sys.path.insert(0, ".")
from dd import D, ACC, OK, INFO, SOFT, MUTED, INK, PAPER, PAPER2, RULE, KR, MONO

W, H = 920, 652
d = D(W, H, "LEARNING EBPF · 01-01", "eBPF 프로그램이 붙는 커널의 자리",
      "시스템 콜 경로와 수신 패킷 경로 위의 eBPF 훅 부착 지점과 커널 안 verifier 배치")

for y, h, name in ((92, 86, "사용자 공간"), (206, 268, "커널"), (498, 82, "하드웨어")):
    d.box(24, y, 872, h, PAPER, RULE, 1.0, 8)
    d.t(40, y + 19, name, 13, MUTED, KR, "start", 600)

def node(x, y, w, h, label, sub=None, tone=None, fam=None):
    if tone:
        d.tone(x, y, w, h, tone, r=6, op="14", sw=1.3)
    else:
        d.box(x, y, w, h, PAPER2, RULE, 0.9, 6)
    cx = x + w / 2
    if sub:
        d.t(cx, y + h / 2 - 3, label, 14, tone or INK, fam or KR, "middle", 600)
        d.t(cx, y + h / 2 + 15, sub, 12, MUTED, KR, "middle")
    else:
        d.t(cx, y + h / 2 + 5, label, 14, tone or INK, fam or KR, "middle", 600)

# 사용자 공간
node(60, 120, 232, 46, "애플리케이션", "파일·프로세스 요청")
node(344, 120, 232, 46, "eBPF 도구", "바이트코드 적재")
node(628, 120, 232, 46, "네트워크 앱", "소켓 데이터 수신")

# 커널 왼쪽: 시스템 콜 → 커널 함수(kprobe) → LSM 정적 훅
node(60, 232, 232, 44, "sys_enter 훅", "시스템 콜 진입점", tone=OK)
d.box(60, 308, 232, 76, PAPER2, RULE, 0.9, 6)
d.t(176, 328, "커널 함수", 13, INK, KR, "middle", 600)
node(76, 338, 200, 36, "kprobe · 동적 추적", tone=OK)
node(60, 416, 232, 44, "LSM 훅", "보안 검사 정적 훅", tone=OK)

# 커널 가운데: verifier → eBPF 프로그램
node(344, 232, 232, 44, "verifier", "적재 전 안전 검사", tone=INFO, fam=MONO)
node(344, 320, 232, 48, "eBPF 프로그램", "JIT 기계어 · 커널 실행", tone=ACC)

# 커널 오른쪽: 네트워크 스택 ← XDP 훅
node(628, 274, 232, 48, "네트워크 스택", "TCP/IP 패킷 처리")
node(628, 416, 232, 44, "XDP 훅", "드라이버 수신 직후", tone=OK)

# 하드웨어 (존 제목과 충분한 여백 확보)
node(60, 528, 232, 40, "디스크")
node(628, 528, 232, 40, "네트워크 카드")

# 시스템 콜 요청(제어) 아래 방향
d.arrow([(176, 168), (176, 229)], MUTED, "ar", 1.4)
d.t(186, 196, "openat()", 13, INK, MONO, "start")
d.arrow([(176, 278), (176, 305)], MUTED, "ar", 1.4)
d.arrow([(176, 386), (176, 413)], MUTED, "ar", 1.4)
d.arrow([(176, 462), (176, 525)], MUTED, "ar", 1.4)

# 수신 패킷(데이터) 위 방향
d.arrow([(744, 526), (744, 463)], MUTED, "ar", 1.4)
d.t(756, 490, "수신 패킷", 13, INK, KR, "start")
d.arrow([(744, 414), (744, 325)], MUTED, "ar", 1.4)
d.arrow([(744, 272), (744, 169)], MUTED, "ar", 1.4)

# bpf() 적재 → verifier → eBPF 프로그램 → 각 훅에 부착
d.arrow([(460, 168), (460, 229)], INFO, "info", 1.4)
d.t(470, 196, "bpf() 적재", 13, INFO, KR, "start")
d.arrow([(460, 278), (460, 317)], ACC, "acc", 1.4)

d.arrow([(342, 332), (318, 332), (318, 254), (295, 254)], OK, "ok", 1.2, dash="4 3")
d.arrow([(342, 356), (295, 356)], OK, "ok", 1.2, dash="4 3")
d.arrow([(404, 370), (404, 438), (295, 438)], OK, "ok", 1.2, dash="4 3")
d.arrow([(516, 370), (516, 438), (625, 438)], OK, "ok", 1.2, dash="4 3")
d.t(460, 416, "이벤트에 부착", 13, OK, KR, "middle")

d.legend(598, [("eBPF 프로그램", ACC), ("안전 검증", INFO), ("부착 지점", OK), ("기존 구성요소", SOFT)])
d.save("01-01.chapter-overview.svg")
