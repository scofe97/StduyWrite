# 04-02.cni-invocation — ADD 호출 한 번에 넘어가는 입력 두 갈래와 돌아오는 값
# 본문 요구: "호출마다 달라지는 값은 환경 변수 넷으로 … CNI_ARGS 와 CNI_PATH 는 선택 항목 … 노드 설정이 바탕인
#           stdin JSON 에 호출마다 runtimeConfig·prevResult 를 덧붙이고 … 플러그인은 stdout JSON 으로 돌려준다"
# 타입 스펙: type-data-flow — 입력 둘이 서로 다른 통로로 바이너리에 들어가고 결과 하나가 나온다.
import sys
sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, OK, INFO, PAPER2, KR, MONO

W, H = 1000, 656
d = D(W, H, "CNI · WHAT ONE ADD CALL CARRIES",
      "ADD 호출 한 번에 무엇이 넘어가는가",
      "런타임은 호출마다 달라지는 필수 값 넷과 선택 둘을 환경 변수로, 노드 설정 바탕에 cniVersion·name 과 호출별 "
      "runtimeConfig·prevResult 를 덧붙인 stdin JSON 으로 넘기고, 플러그인은 할당한 주소와 경로를 stdout JSON 으로 돌려준다.",
      lead="환경 변수와 노드 설정 바탕 stdin JSON(호출별 항목 추가)이 두 통로로 들어간다")

LX, LW = 24, 368
# 입력 1 — 환경 변수
EY, EH = 100, 236
d.box(LX, EY, LW, EH, PAPER2, INFO, 1.2, 8)
d.t(LX + 18, EY + 28, "호출 때 넘기는 값 · 환경 변수", 14, INFO, KR, "start", 600)
d.t(LX + 18, EY + 52, "필수 넷 · 호출마다 달라짐", 13, SOFT, KR, "start")
for i, ln in enumerate(["CNI_COMMAND=ADD", "CNI_CONTAINERID=6f3a…", "CNI_NETNS=/var/run/netns/cni-…", "CNI_IFNAME=eth0"]):
    d.t(LX + 18, EY + 76 + i * 22, ln, 12, INK, MONO, "start")
d.t(LX + 18, EY + 170, "선택 둘", 13, SOFT, KR, "start")
d.t(LX + 18, EY + 194, "CNI_ARGS=FOO=BAR;ABC=123", 12, INK, MONO, "start")
d.t(LX + 18, EY + 218, "CNI_PATH=/opt/cni/bin", 12, INK, MONO, "start")
d.t(LX + 186, EY + 218, "노드 검색 경로", 13, SOFT, KR, "start")

# 입력 2 — stdin JSON (노드 설정 바탕 + 호출별 주입)
SY, SH = 356, 224
d.box(LX, SY, LW, SH, PAPER2, RULE, 1.1, 8)
d.t(LX + 18, SY + 28, "노드 설정이 바탕 · stdin JSON", 14, INK, KR, "start", 600)
for i, ln in enumerate([
    '{ "cniVersion": "1.1.0", "name": "mynet",',
    '  "type": "bridge", "bridge": "cni0",',
    '  "ipam": { "type": "host-local",',
    '    "subnet": "10.1.3.0/24" } }',
]):
    d.t(LX + 18, SY + 56 + i * 22, ln, 11, INK, MONO, "start")
d.t(LX + 18, SY + 150, "+ runtimeConfig · prevResult", 12, INFO, MONO, "start", 600)
d.t(LX + 18, SY + 174, "호출마다 런타임이 덧붙임(예: portmap)", 13, MUTED, KR, "start")
d.t(LX + 18, SY + 202, "설정 바탕: /etc/cni/net.d/", 13, SOFT, KR, "start")

# 플러그인 바이너리
BX, BY, BW, BH = 456, 296, 196, 100
BCY = BY + BH // 2
d.box(BX, BY, BW, BH, PAPER2, RULE, 1.1, 6)
d.t(BX + BW // 2, BY + 32, "플러그인 바이너리", 14, INK, KR, "middle", 600)
d.t(BX + BW // 2, BY + 58, "/opt/cni/bin/bridge", 12, MUTED, MONO)
d.t(BX + BW // 2, BY + 84, "실행 파일 하나", 13, SOFT, KR)

# 돌려주는 값 — stdout JSON
OX, OY, OW, OH = 708, 256, 268, 180
d.box(OX, OY, OW, OH, PAPER2, OK, 1.2, 8)
d.t(OX + 18, OY + 28, "돌려주는 값 · stdout JSON", 14, OK, KR, "start", 600)
for i, ln in enumerate(["ips:    10.1.3.7/24", "routes: 0.0.0.0/0 → 10.1.3.1", "dns:    …"]):
    d.t(OX + 18, OY + 60 + i * 24, ln, 12, INK, MONO, "start")
d.t(OX + 18, OY + 138, "Pod eth0 에 붙는 주소", 13, MUTED, KR, "start")
d.t(OX + 18, OY + 162, "요약 표기 · 실제는 JSON 배열", 13, SOFT, KR, "start")

# 통로 — 직각으로 꺾어 바이너리 왼쪽 변 두 지점으로
XJ = 418
d.arrow([(LX + LW + 6, EY + EH // 2), (XJ, EY + EH // 2), (XJ, BCY - 16), (BX - 8, BCY - 16)], INFO, "info", 1.5)
d.arrow([(LX + LW + 6, SY + SH // 2), (XJ + 12, SY + SH // 2), (XJ + 12, BCY + 16), (BX - 8, BCY + 16)], MUTED, "ar", 1.5)
d.arrow([(BX + BW + 6, BCY), (OX - 8, BCY)], OK, "ok", 1.5)

d.legend(608, [("환경 변수 · 호출별 주입", INFO), ("stdin JSON · 노드 설정 바탕", MUTED), ("플러그인 반환 값", OK)])
d.save("04-02.cni-invocation.svg")
print("ok cni-invocation")
