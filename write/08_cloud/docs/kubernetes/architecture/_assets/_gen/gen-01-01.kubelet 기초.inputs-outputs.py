#!/usr/bin/env python3
# 타입 스펙: type-architecture
# kubelet 의 입력과 출력 — 왼쪽 세 곳(kubelet.conf·config.yaml·manifests 디렉터리)을 읽고, 오른쪽 둘(api-server·컨테이너 런타임)에 말을 건다.
# 축약: 가운데 kubelet 을 세로로 길게 두어 입력 셋과 출력 둘의 화살표를 모두 수평으로 맞춘다.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, INFO, OK, MONO, KR

d = D(1000, 500,
      "KUBELET · BASICS · INPUTS-OUTPUTS",
      "kubelet 이 읽는 세 곳과 말을 거는 두 곳",
      "kubelet 은 kubelet.conf·config.yaml·static pod 매니페스트 디렉터리를 읽고, api-server 에 상태를 보고하며 컨테이너 런타임에 파드를 실행시킨다.",
      "입력은 파일 세 곳이고, 그중 kubelet.conf 의 server 칸이 api-server 주소를 정한다.")


def alabel(x, y, txt, c=MUTED):
    w = len(txt) * 11.0 + 10
    d.o.append(f'<rect x="{x - w / 2}" y="{y - 12}" width="{w}" height="16" rx="2" fill="{PAPER}"/>')
    d.t(x, y + 1, txt, 12, c, KR, "middle", 600)


LX, LW = 24, 260            # 입력 박스
KX, KW = 392, 216           # kubelet
RX, RW = 716, 260           # 출력 박스
YS = [100, 200, 300]        # 세 행 윗변
BH = 88
AY = [YS[0] + 44, YS[1] + 44, YS[2] + 44]

# 화살표 (박스 뒤)
for y, lab in zip(AY, ["접속 정보", "동작 설정", "직접 실행"]):
    d.arrow([(LX + LW, y), (KX, y)], MUTED, "ar", 1.5)
    alabel((LX + LW + KX) / 2, y - 8, lab)
d.arrow([(KX + KW, AY[0] - 14), (RX, AY[0] - 14)], ACC, "acc", 1.7)
alabel((KX + KW + RX) / 2, AY[0] - 22, "상태 보고", ACC)
d.arrow([(RX, AY[0] + 14), (KX + KW, AY[0] + 14)], SOFT, "soft", 1.4, dash="4 3")
alabel((KX + KW + RX) / 2, AY[0] + 34, "파드 정의", SOFT)
d.arrow([(KX + KW, AY[2] + 44), (RX, AY[2] + 44)], ACC, "acc", 1.7)
alabel((KX + KW + RX) / 2, AY[2] + 36, "파드 실행", ACC)

# 입력 박스
ins = [
    ("kubelet.conf", "/etc/kubernetes/kubelet.conf", "api-server 주소 · 인증서"),
    ("config.yaml", "/var/lib/kubelet/config.yaml", "동작 설정"),
    ("manifests 디렉터리", "/etc/kubernetes/manifests", "static pod 매니페스트"),
]
for (name, path, sub), y in zip(ins, YS):
    d.box(LX, y, LW, BH)
    d.t(LX + LW / 2, y + 24, name, 13, INK, KR, "middle", 600)
    d.t(LX + LW / 2, y + 46, path, 12, MUTED, MONO)
    d.t(LX + LW / 2, y + 68, sub, 12, MUTED, KR)

# kubelet (focal)
d.tone(KX, 100, KW, 288, ACC, op="14", sw=1.4)
d.t(KX + KW / 2, 220, "kubelet", 16, INK, KR, "middle", 600)
d.t(KX + KW / 2, 244, "노드마다 하나", 12, MUTED, KR)
d.chip(KX + KW / 2, 276, "systemd 유닛", ACC, 12)

# 출력 박스
d.box(RX, YS[0], RW, BH)
d.t(RX + RW / 2, YS[0] + 30, "api-server", 13, INK, KR, "middle", 600)
d.t(RX + RW / 2, YS[0] + 54, "server 칸이 가리키는 주소", 12, MUTED, KR)
d.box(RX, YS[2], RW, BH)
d.t(RX + RW / 2, YS[2] + 30, "컨테이너 런타임", 13, INK, KR, "middle", 600)
d.t(RX + RW / 2, YS[2] + 54, "containerd", 12, MUTED, MONO)

d.legend(412, [("실선 — kubelet 이 읽거나 말을 건다", MUTED), ("점선 — api-server 가 파드 정의를 내려준다", SOFT)])
d.t(12, 484, "환경 Y master-1 의 kubelet 설정(configz): staticPodPath /etc/kubernetes/manifests · containerd · 실측 2026-11-09", 12, MUTED, KR, "start")

out_path = Path(__file__).resolve().parent.parent / "01-01.kubelet 기초.inputs-outputs.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
