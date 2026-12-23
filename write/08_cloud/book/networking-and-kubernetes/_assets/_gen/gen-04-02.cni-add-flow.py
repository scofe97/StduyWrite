# 04-02.cni-add-flow — Pod 하나가 eth0 를 받기까지 주체 넷이 차례로 일한다
# 본문 요구: "Kubelet 이 배선을 직접 하지 않는다 … 컨테이너 런타임에게 시키면 런타임이 플러그인을 실행하고
#           플러그인은 IPAM 에게 주소를 받아옵니다 … 네임스페이스가 먼저 생겨야 CNI_NETNS 값이 존재"
# 타입 스펙: type-swimlane — 세로 레인 하나가 주체 하나, 단계 상자는 그 일을 하는 주체의 레인에만 둔다.
#           레인을 건너는 화살표(넘겨주기)는 전부 직각으로 꺾고 6번 반환은 런타임의 결과 수령 상자에 잇는다.
import sys
sys.path.insert(0, ".")
import ddx
from dd import D, INK, MUTED, SOFT, RULE, OK, INFO, PAPER2, KR, MONO

W, H = 1000, 676
d = D(W, H, "CNI · FROM SCHEDULED POD TO A WIRED eth0",
      "Pod 하나가 주소를 받기까지",
      "Kubelet 이 Pod 를 맡으면 컨테이너 런타임이 네임스페이스를 만들고 CNI 플러그인을 실행하며, "
      "플러그인이 veth 를 놓고 IPAM 에게 주소를 받아 네임스페이스 안에 넣은 뒤 결과를 런타임에 돌려준다.",
      lead="Kubelet → 런타임 → 플러그인 → IPAM 순서로 일을 넘기고 결과를 되받는다")

BW, BH, STRIDE, X0 = 192, 64, 248, 28
CX = [X0 + BW // 2 + i * STRIDE for i in range(4)]          # 124 372 620 868
LANES = ["Kubelet", "컨테이너 런타임", "CNI 플러그인", "IPAM 플러그인"]
for cx, name in zip(CX, LANES):
    d.t(cx, 116, name, 13, SOFT, KR, "middle", 600)
for i in range(1, 4):
    xl = CX[i] - STRIDE // 2
    d.line(xl, 100, xl, 612, RULE, 0.8)

# 행 간격 100px(상자 64 + 간격 36) → 세로 2→3 화살표 26px, 가로 4→5 / 6→수령 화살표 26px (short 없음)
ROW = [132, 232, 332, 432, 432, 532]
STEPS = [(0, "스케줄된 Pod 수령", None, INFO),
         (1, "샌드박스 컨테이너 생성", "네트워크 네임스페이스", None),
         (1, "설정 읽기 · 실행", "CNI_COMMAND=ADD", None),
         (2, "veth 쌍 생성", "한쪽은 네임스페이스로", OK),
         (3, "대역에서 주소 배정", "10.1.3.7 할당", None),
         (2, "주소 · 기본 경로 설정", "결과 JSON 반환", OK)]

for n, ((lane, t, s, c), y) in enumerate(zip(STEPS, ROW), 1):
    cx = CX[lane]; x = cx - BW // 2
    d.box(x, y, BW, BH, PAPER2, c or RULE, 1.2 if c else 1.0, 6)
    d.t(x + 10, y + 20, str(n), 12, c or SOFT, MONO, "start", 600)
    if s:
        d.t(cx + 4, y + 26, ddx.fit(t, 13, BW - 28, t), 13, c or INK, KR, "middle", 600)
        mono = all(ord(ch) < 128 for ch in s)
        d.t(cx, y + 49, ddx.fit(s, 12 if mono else 13, BW - 16, s), 12 if mono else 13, MUTED, MONO if mono else KR)
    else:
        d.t(cx + 4, y + 38, ddx.fit(t, 13, BW - 28, t), 13, c or INK, KR, "middle", 600)

# 런타임 수신 상자 (6번 반환선이 연결되는 대상)
rx = CX[1] - BW // 2
ry = ROW[5]
d.box(rx, ry, BW, BH, PAPER2, OK, 1.2, 6)
d.t(CX[1], ry + 26, "결과 수령 · 앱 기동", 13, OK, KR, "middle", 600)
d.t(CX[1], ry + 49, "stdout JSON 반영", 13, MUTED, KR, "middle")

mid = lambda y: y + BH // 2
# 1 → 2 : Kubelet 아래로 내려와 런타임으로
d.arrow([(CX[0], ROW[0] + BH + 4), (CX[0], mid(ROW[1])), (CX[1] - BW // 2 - 8, mid(ROW[1]))], INFO, "info", 1.5)
# 2 → 3 : 같은 레인 (간격 36px → 화살표 24px)
d.arrow([(CX[1], ROW[1] + BH + 4), (CX[1], ROW[2] - 8)], MUTED, "ar", 1.5)
# 3 → 4 : 런타임 아래로 내려와 플러그인으로
d.arrow([(CX[1], ROW[2] + BH + 4), (CX[1], mid(ROW[3])), (CX[2] - BW // 2 - 8, mid(ROW[3]))], MUTED, "ar", 1.5)
# 4 → 5 : 주소 요청 (간격 40px → 화살표 28px)
d.arrow([(CX[2] + BW // 2 + 4, mid(ROW[3])), (CX[3] - BW // 2 - 8, mid(ROW[3]))], MUTED, "ar", 1.5)
# 5 → 6 : IPAM 아래로 내려와 플러그인으로
d.arrow([(CX[3], ROW[4] + BH + 4), (CX[3], mid(ROW[5])), (CX[2] + BW // 2 + 8, mid(ROW[5]))], MUTED, "ar", 1.5)
# 6 → 런타임 결과 수령 : stdout 으로 반환 (간격 40px → 화살표 28px)
d.arrow([(CX[2] - BW // 2 - 4, mid(ROW[5])), (CX[1] + BW // 2 + 8, mid(ROW[5]))], OK, "ok", 1.5, "6 5")
d.t((CX[1] + CX[2]) // 2, mid(ROW[5]) - 12, "stdout", 11, OK, MONO, "middle", 600)

d.legend(628, [("시키는 쪽", INFO), ("실제로 배선 · 수령", OK)])
d.save("04-02.cni-add-flow.svg")
print("ok cni-add-flow")
