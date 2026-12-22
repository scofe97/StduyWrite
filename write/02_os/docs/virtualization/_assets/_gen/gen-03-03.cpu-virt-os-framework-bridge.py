#!/usr/bin/env python3
# 타입 스펙: type-architecture
# CPU 하드웨어 가상화(EL2·VT-x·AMD-V + EPT·NPT·Stage-2)와 macOS XNU·Windows NT/Hyper-V·OS 창구·경량 리눅스 VM 연결 구조
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 648
d = D(
    W,
    H,
    "VIRTUALIZATION · 03-03 · ARCHITECTURE",
    "CPU 가상화와 OS 프레임워크 연결 구조",
    "호스트 유저 공간 VMM이 OS 가상화 창구(A)를 거쳐 macOS XNU 커널 또는 Windows NT(루트 파티션) 아래 Hyper-V 하이퍼바이저(Type 1)의 특권 제어(B)로 CPU 가상화(EL2·VT-x·AMD-V)를 열어 게스트 VM을 실행(C)하고, MMU(EPT·NPT·Stage-2)가 메모리 경계를 강제하는 구조.",
    "VMM이 OS 창구(A)로 macOS XNU·Windows Hyper-V 특권 제어(B)를 거쳐 CPU 가상화(C)로 VM을 실행하고 MMU로 격리합니다.",
)


def fam_of(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) else MONO


# 좌표 공식 (전부 4의 배수)
# 4개 실행 계층·권한 경계 Zone (좌측 호스트 2단 + 우측 게스트 VM + 하단 물리 하드웨어 풀폭)
HZ_X, HZ_W = 20, 488                         # 20..508
U_Y, U_H = 144, 96                           # 호스트 유저 공간: 144..240
K_Y, K_H = 284, 156                          # 특권 제어 계층:   284..440
G_X, G_Y, G_W, G_H = 652, 144, 288, 296      # 게스트 VM:        652..940, 144..440
HW_X, HW_Y, HW_W, HW_H = 20, 484, 920, 96    # 물리 하드웨어:    20..940, 484..580

# 시작 트리거 칩 (Zone 1 라벨 마스크 32..165 우측인 x=188에 화살표 정렬)
TRIG_AX = 188
TRIG_W, TRIG_H = 192, 28
TRIG_X, TRIG_Y = TRIG_AX - TRIG_W // 2, 92   # 92..284, 92..120

# Zone 1 (호스트 유저 공간) 노드
VMM_X, VMM_Y, VMM_W, VMM_H = 36, 172, 168, 56      # 36..204, mid_y=200
FW_X, FW_Y, FW_W, FW_H = 296, 172, 196, 56         # 296..492, cx=394, mid_y=200
FW_CX = FW_X + FW_W // 2                           # 394

# Zone 2 (특권 제어 계층: 좌측 macOS XNU | 우측 Windows NT -> Hyper-V Type 1)
MAC_X, MAC_Y, MAC_W, MAC_H = 36, 308, 196, 116     # 36..232, cx=134, bottom=424
WIN_X, WIN_W = 256, 236                            # 256..492, cx=374
WIN_CX = WIN_X + WIN_W // 2                        # 374
NT_Y, NT_H = 308, 40                               # 308..348
HV_Y, HV_H = 380, 44                               # 380..424

# Zone 3 (게스트 경량 리눅스 VM) 노드
GV_X, GV_W, GV_H = 668, 256, 60                    # 668..924, cx=796
GV_CX = GV_X + GV_W // 2                           # 796
OCI_Y = 172                                        # 172..232
GK_Y = 332                                         # 332..392, mid_y=362

# Zone 4 (물리 하드웨어: CPU 실행 + MMU 메모리 경계 분리)
CPU_X, CPU_Y, CPU_W, CPU_H = 36, 512, 524, 56      # 36..560, bottom=568
MMU_X, MMU_Y, MMU_W, MMU_H = 668, 512, 256, 56     # 668..924, cx=796, bottom=568

# 1) 실행 계층·권한 경계 Zone 4구획 먼저 그림 (z-order: zones -> arrows -> nodes)
d.zone(HZ_X, U_Y, HZ_W, U_H, "호스트 유저 공간", 13, INFO)
d.zone(HZ_X, K_Y, HZ_W, K_H, "특권 제어 계층", 13, WARN)
d.zone(G_X, G_Y, G_W, G_H, "게스트 경량 리눅스 VM", 13, OK)
d.zone(HW_X, HW_Y, HW_W, HW_H, "물리 하드웨어", 13, WARN)

# 시작 트리거 칩
d.tone(TRIG_X, TRIG_Y, TRIG_W, TRIG_H, INFO, r=14, op="18", sw=1.1)
d.t(TRIG_AX, TRIG_Y + 19, "시작: VMM VM 부팅 요청", 13, INFO, KR, "middle", 600)

# 2) 연결 화살표 (z-order: 노드 상자보다 먼저 그림)
# 시작 -> 런타임 VMM (수직 직선, Zone 1 라벨 마스크 32..165 우측 x=188 통과)
d.arrow([(TRIG_AX, TRIG_Y + TRIG_H), (TRIG_AX, VMM_Y - 2)], INFO, "info", 1.4)

# A: 런타임 VMM -> OS 가상화 창구 (수평 직선, 204..294 = 90px)
d.arrow([(VMM_X + VMM_W, VMM_Y + VMM_H // 2), (FW_X - 2, FW_Y + FW_H // 2)], ACC, "acc", 1.6)
d.t((VMM_X + VMM_W + FW_X) // 2, VMM_Y + VMM_H // 2 - 12, "A 공식 창구", 13, ACC, KR, "middle", 600)

# OS 가상화 창구 -> macOS XNU 커널 (직각 우회, Zone 2 라벨 마스크 32..152 우측 x=196 통과)
d.arrow([(344, FW_Y + FW_H), (344, 256), (196, 256), (196, MAC_Y - 2)], ACC, "acc", 1.5)

# OS 가상화 창구 -> Windows NT 루트 파티션 (직선 하강 x=374, 아래 NT->Hyper-V->CPU 축과 정렬)
d.arrow([(WIN_CX, FW_Y + FW_H), (WIN_CX, NT_Y - 2)], ACC, "acc", 1.5)
d.t(WIN_CX + 12, 268, "창구 위임", 13, ACC, KR, "start", 600)

# Windows NT (루트 파티션) -> Hyper-V 하이퍼바이저 (수직 직선 x=374, 길이 30px)
d.arrow([(WIN_CX, NT_Y + NT_H), (WIN_CX, HV_Y - 2)], WARN, "warn", 1.4)

# B: macOS XNU & Windows Hyper-V -> 물리 CPU 가상화 (Zone 4 라벨 마스크 32..139 우측 x=176·374 통과)
d.arrow([(176, MAC_Y + MAC_H), (176, CPU_Y - 2)], WARN, "warn", 1.6)
d.arrow([(WIN_CX, HV_Y + HV_H), (WIN_CX, CPU_Y - 2)], WARN, "warn", 1.6)
d.t(276, 464, "B 특권 스위치 개방", 13, WARN, KR, "middle", 600)

# C: 물리 CPU 가상화 -> 게스트 리눅스 커널 (CPU 상단 x=540 수직 상승 -> 우향 진입, MMU와 명확 분리)
d.arrow([(540, CPU_Y), (540, GK_Y + GV_H // 2), (GV_X - 2, GK_Y + GV_H // 2)], OK, "ok", 1.6)
d.t(596, GK_Y + GV_H // 2 - 14, "C 격리 실행", 13, OK, KR, "middle", 600)

# MMU 메모리 울타리 -> 게스트 리눅스 커널 (점선 수직, 부팅이 아닌 메모리 경계 강제 구분)
d.arrow([(GV_CX, MMU_Y), (GV_CX, GK_Y + GV_H + 2)], WARN, "warn", 1.5, dash="4 3")
d.t(GV_CX + 12, 464, "메모리 경계 강제", 13, WARN, KR, "start", 600)

# 게스트 리눅스 커널 -> OCI 컨테이너 (수직 상승 x=796)
d.arrow([(GV_CX, GK_Y), (GV_CX, OCI_Y + GV_H + 2)], OK, "ok", 1.5)
d.t(GV_CX + 12, (OCI_Y + GV_H + GK_Y) // 2 + 4, "컨테이너 실행", 13, OK, KR, "start", 600)

# 3) 노드 상자
NODES = [
    # (x, y, w, h, title, sub, color, focal)
    (VMM_X, VMM_Y, VMM_W, VMM_H, "런타임 VMM", "Docker·OrbStack·Lima", INFO, False),
    (FW_X, FW_Y, FW_W, FW_H, "OS 가상화 창구", "Mac VF·HVF · Win API", ACC, True),
    (GV_X, OCI_Y, GV_W, GV_H, "OCI 컨테이너", "앱 · namespace · cgroup", OK, False),
    (GV_X, GK_Y, GV_W, GV_H, "게스트 리눅스 커널", "linuxkit · orbstack · WSL2", OK, False),
    (CPU_X, CPU_Y, CPU_W, CPU_H, "CPU 하드웨어 가상화 (EL2 · VT-x · AMD-V)", "게스트 코드 고속 직접 실행 (Non-Root · 게스트 모드)", WARN, False),
    (MMU_X, MMU_Y, MMU_W, MMU_H, "MMU 메모리 울타리", "EPT · NPT · Stage-2 격리", WARN, False),
]

for x, y, nw, nh, title, sub, c, focal in NODES:
    cx = x + nw // 2
    if focal:
        d.tone(x, y, nw, nh, ACC, r=6, op="14", sw=1.4)
    else:
        d.tone(x, y, nw, nh, c, r=6, op="0E", sw=1.1)
    t_y = y + (23 if nh <= 56 else 24)
    s_y = y + (44 if nh <= 56 else 46)
    t_sz = 13 if len(title) >= 22 else 14
    s_sz = 12 if fam_of(sub) == MONO else 13
    d.t(cx, t_y, title, t_sz, ACC if focal else INK, fam_of(title), "middle", 600)
    d.t(cx, s_y, sub, s_sz, ACC if focal else MUTED, fam_of(sub), "middle", 600 if focal else 400)

# Zone 2 좌측: macOS XNU 커널 (높이 116px, Windows 2단 스택과 높이 정렬)
d.tone(MAC_X, MAC_Y, MAC_W, MAC_H, WARN, r=6, op="0E", sw=1.1)
d.t(MAC_X + MAC_W // 2, MAC_Y + 50, "macOS · XNU 커널", 14, INK, KR, "middle", 600)
d.t(MAC_X + MAC_W // 2, MAC_Y + 74, "커널이 직접 특권 제어", 13, MUTED, KR, "middle", 400)

# Zone 2 우측 상단: Windows NT 커널 (루트 파티션)
d.tone(WIN_X, NT_Y, WIN_W, NT_H, INFO, r=6, op="0E", sw=1.1)
d.t(WIN_CX, NT_Y + 25, "Windows NT (루트 파티션)", 13, INK, KR, "middle", 600)

# Zone 2 우측 하단: Hyper-V 하이퍼바이저 (Type 1, NT 아래 계층)
d.tone(WIN_X, HV_Y, WIN_W, HV_H, WARN, r=6, op="12", sw=1.2)
d.t(WIN_CX, HV_Y + 18, "Hyper-V 하이퍼바이저", 13, INK, KR, "middle", 600)
d.t(WIN_CX, HV_Y + 37, "Type 1 · NT 아래 제어", 13, MUTED, KR, "middle", 400)

# 4) 범례 (y=600, 바닥 여백 24px >= 16px)
d.legend(
    600,
    [
        ("호스트 VMM · NT", INFO),
        ("OS 창구 (핵심)", ACC),
        ("커널 · Hyper-V · HW", WARN),
        ("게스트 VM · 컨테이너", OK),
    ],
)

out = d.save(os.path.join(os.path.dirname(__file__), "..", "03-03.cpu-virt-os-framework-bridge.svg"))
print("wrote:", out)
