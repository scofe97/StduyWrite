# 타입 스펙: type-architecture — 시스템 콜 경로와 수신 패킷 경로 위에 eBPF 프로그램이 부착되는 자리
# 사실 출처: 《Learning eBPF》 Ch.1 PDF 3~6쪽(kprobe·LSM BPF·시스템 콜 인터페이스)·10쪽(verifier·동적 적재), 본문 §1~§4. XDP 가 드라이버 수신 직후 훅이라는 설명은 본문 §1
# 훅끼리의 호출 순서는 원문에 없어 훅 사이에 화살표를 두지 않는다
import sys
sys.path.insert(0, ".")
from dd import D, ACC, OK, SOFT, MUTED, INK, PAPER, PAPER2, RULE, KR, MONO

W, H = 920, 576
d = D(W, H, "LEARNING EBPF · 01-01", "eBPF 프로그램이 붙는 커널의 자리",
      "시스템 콜 경로와 수신 패킷 경로 위의 eBPF 훅 부착 지점")

for y, h, name in ((92, 88, "사용자 공간"), (196, 220, "커널"), (440, 68, "하드웨어")):
    d.box(24, y, 872, h, PAPER, RULE, 1.0, 8)
    d.t(40, y + 20, name, 13, MUTED, KR, "start", 600)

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

node(100, 120, 220, 44, "애플리케이션")
node(372, 120, 192, 44, "eBPF 도구")
node(632, 120, 220, 44, "네트워크 앱")

node(100, 224, 220, 40, "sys_enter 훅", tone=OK, fam=KR)
d.box(100, 296, 220, 100, PAPER2, RULE, 0.9, 6)
d.t(210, 320, "커널 함수", 14, INK, KR, "middle", 600)
node(112, 340, 92, 40, "kprobe", tone=OK, fam=MONO)
node(216, 340, 92, 40, "LSM 훅", tone=OK)

node(372, 224, 192, 40, "eBPF 프로그램", tone=ACC)

node(632, 268, 220, 44, "네트워크 스택")
node(632, 352, 220, 40, "XDP 훅", tone=OK)

node(100, 452, 220, 40, "디스크")
node(632, 452, 220, 40, "네트워크 카드")

# 시스템 콜 요청(제어) 아래 방향
d.arrow([(160, 166), (160, 221)], MUTED, "ar", 1.4)
d.t(176, 214, "openat()", 13, INK, MONO, "start")
d.arrow([(160, 266), (160, 293)], MUTED, "ar", 1.4)
d.arrow([(160, 398), (160, 449)], MUTED, "ar", 1.4)
# 수신 패킷(데이터) 위 방향
d.arrow([(742, 450), (742, 395)], MUTED, "ar", 1.4)
d.t(758, 434, "수신 패킷", 13, INK, KR, "start")
d.arrow([(742, 350), (742, 315)], MUTED, "ar", 1.4)
d.arrow([(742, 266), (742, 167)], MUTED, "ar", 1.4)
# bpf() 적재와 부착
d.arrow([(468, 166), (468, 221)], ACC, "acc", 1.4)
d.t(484, 214, "bpf() · verifier 검사", 13, ACC, KR, "start")
d.arrow([(370, 244), (323, 244)], OK, "ok", 1.2, dash="4 3")
# kprobe·LSM 두 부착 지점을 함께 가리키도록 커널 함수 상자의 테두리에서 끝낸다
d.arrow([(412, 266), (412, 316), (323, 316)], OK, "ok", 1.2, dash="4 3")
d.arrow([(524, 266), (524, 372), (629, 372)], OK, "ok", 1.2, dash="4 3")
d.t(468, 316, "이벤트에 부착", 13, OK, KR, "middle")

d.legend(524, [("eBPF 프로그램", ACC), ("부착 지점", OK), ("기존 구성요소", SOFT)])
d.save("01-01.chapter-overview.svg")
