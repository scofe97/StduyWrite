# 02-02 §5 「정적 파드를 통한 컨트롤 플레인 부트스트랩」 — kubeadm 이 쓴 파일을 kubelet 이 읽어 컨트롤 플레인을 띄우는 순서.
# 책(2장 What to Install, Containerized Components): kubeadm init 이 etcd · kube-apiserver · kube-controller-manager ·
#   kube-scheduler 의 정적 파드 매니페스트를 kubelet 이 감시하는 디렉터리에 놓고, kubelet 은 API 서버 없이 그 파일로
#   컨테이너를 띄운다. 이후의 파드는 API 로 받는다.
# 값은 kubeadm implementation-details 문서(v1.34)의 상수다: 디렉터리 /etc/kubernetes/manifests, 모든 정적 파드의
#   hostNetwork: true(네트워크 설정 전에 기동하기 위해), 컨트롤러·스케줄러가 쓰는 API 서버 주소 127.0.0.1.
#   이 값들은 책에 없다. 경계 문장은 본문에 둔다.
# 순서 근거: 네 컨트롤 플레인 파드가 서로 어떤 순서로 뜨는지는 책도 문서도 정하지 않으므로 한 단계에 묶었다.
# 타입 스펙: type-steps — 단계가 4개(3~7)이고 순서가 논지이며 분기·시간 눈금·행위자 레인이 없다.
#   스펙의 레일·메달리온 문법을 쓰되, 본문 삽입 폭(1000)에 맞춰 캔버스 폭과 글자 크기만 이 저장소 기준으로 조정했다.
#   focal 은 03(API 서버 없이 기동) 하나다. 메달리온 안에는 아이콘 대신 단계 번호를 둔다.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dd import D, INK, MUTED, SOFT, RULE, ACC, KR, MONO, PAPER, PAPER2

W, H = 1000, 436
STAGE_W, N = 224, 4
START_X = (W - STAGE_W * N) // 2          # 52
RAIL_Y, RAIL_H = 112, 48
R = 18

# (제목, 값 줄 — 한글이 든 줄은 KR, 아닌 줄은 MONO, focal)
STEPS = [
    ("kubeadm 이 기록", ["kubeadm init", "/etc/kubernetes/manifests/", "매니페스트 파일", "etcd 포함 시 4개"], False),
    ("kubelet 이 감시", ["kubelet", "/etc/kubernetes/manifests/", "kubeadm 이 설정한 디렉터리"], False),
    ("API 서버 없이 기동", ["etcd", "kube-apiserver", "kube-controller-manager", "kube-scheduler", "hostNetwork: true"], True),
    ("이후 API 로 수신", ["kubelet", "← kube-apiserver", "일반 파드 매니페스트"], False),
]

d = D(W, H, "STATIC POD · 02-02",
      "kubelet 이 API 서버 없이 컨트롤 플레인을 띄우는 순서",
      "kubeadm 이 매니페스트 디렉터리에 파일을 쓰면 kubelet 이 그 파일로 컨트롤 플레인 파드를 먼저 띄우고, "
      "API 서버가 뜬 뒤에는 API 로 오는 파드도 받는다.",
      lead="파일 기록 → 디렉터리 감시 → 컨트롤 플레인 기동 → API 로 수신")


def kr(txt):
    return any('가' <= ch <= '힣' for ch in txt)


for i, (title, lines, focal) in enumerate(STEPS):
    x = START_X + i * STAGE_W
    cx = x + STAGE_W / 2
    cy = RAIL_Y + RAIL_H / 2
    c = ACC if focal else INK
    # 레일 한 칸: 번갈아 옅은 칠, focal 은 위·아래 선
    if focal:
        d.o.append(f'<rect x="{x}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" fill="{ACC}" fill-opacity="0.12"/>')
        d.line(x, RAIL_Y, x + STAGE_W, RAIL_Y, ACC, 1.2)
        d.line(x, RAIL_Y + RAIL_H, x + STAGE_W, RAIL_Y + RAIL_H, ACC, 1.2)
    else:
        op = "0.05" if i % 2 == 0 else "0.09"
        d.o.append(f'<rect x="{x}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" fill="{INK}" fill-opacity="{op}"/>')
    # 메달리온(번호)
    d.o.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="{PAPER}" stroke="{c}" stroke-width="1.4"/>')
    d.t(cx, cy + 5, f"{i + 1:02d}", 14, c, MONO, "middle", 600)
    # 제목과 값 줄
    d.t(cx, 212, title, 14, c, KR, "middle", 600)
    d.line(cx - 40, 224, cx + 40, 224, ACC if focal else RULE, 0.9)
    for j, ln in enumerate(lines):
        d.t(cx, 252 + j * 24, ln, 13 if kr(ln) else 12, INK if not kr(ln) else MUTED, KR if kr(ln) else MONO, "middle")

d.legend(374, [("API 서버 없이 되는 단계", ACC), ("순서", MUTED)])
d.save("02-02.static-pod-bootstrap.svg")
print("ok 02-02.static-pod-bootstrap")
