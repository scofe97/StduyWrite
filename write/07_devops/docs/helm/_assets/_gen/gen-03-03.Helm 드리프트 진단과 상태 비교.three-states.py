# 타입 스펙: type-architecture
# 1절 세 가지 상태 — 차트 렌더 · 릴리스 기록 · 라이브 리소스 쌍별 비교
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 488

d = D(W, H, "HELM · THREE-STATE DIFF TOPOLOGY",
      "세 가지 상태와 쌍별 비교 명령",
      "차트 렌더, 릴리스 기록, 라이브 리소스 세 상태의 위치와 쌍별 비교 명령 및 판별 대상",
      lead="차트 렌더 · 릴리스 기록 · 라이브 리소스를 쌍으로 비교해 차트 변경과 수동 드리프트를 분리")

# ── 영역 존 (로컬 vs 클러스터) ────────────────────────────
# Zone 1: 로컬 워크스테이션
d.o.append(f'<rect x="24" y="92" width="264" height="156" rx="8" fill="rgba(245,245,243,0.02)" stroke="{RULE}" stroke-width="0.9" stroke-dasharray="4 3"/>')
d.t(36, 108, "LOCAL · CHART", 8, SOFT, MONO, "start")

# Zone 2: 클러스터 네임스페이스
d.o.append(f'<rect x="312" y="92" width="624" height="156" rx="8" fill="rgba(245,245,243,0.02)" stroke="{RULE}" stroke-width="0.9" stroke-dasharray="4 3"/>')
d.t(324, 108, "CLUSTER · ns/helm-drift-lab", 8, SOFT, MONO, "start")

# ── 상태 노드 3개 (가로 1행, y=120..232) ─────────────────
NODE_Y, NODE_H = 120, 112
NODE_BOT = NODE_Y + NODE_H  # 232

# 노드 1: 차트 렌더 (x=40..272, cx=156)
d.tone(40, NODE_Y, 232, NODE_H, INFO, 6, "12", 1.2)
d.t(156, 144, "1. 차트 렌더", 14, INFO, KR, "middle", 600)
d.t(156, 164, "drift-demo-modified + v.yaml", 11, MUTED, MONO, "middle")
d.line(56, 176, 256, 176, RULE, 0.8)
d.t(156, 196, "helm template --skip-tests", 11, INK, MONO, "middle")
d.t(156, 216, "replicas 2 · tag 1.25 · mem 64Mi", 11, INFO, MONO, "middle")

# 노드 2: 릴리스 기록 (x=336..600, cx=468)
d.tone(336, NODE_Y, 264, NODE_H, OK, 6, "12", 1.2)
d.t(468, 144, "2. 릴리스 기록", 14, OK, KR, "middle", 600)
d.t(468, 164, "sh.helm.release.v1.myapp.v2", 11, MUTED, MONO, "middle")
d.line(352, 176, 584, 176, RULE, 0.8)
d.t(468, 196, "helm get manifest", 11, INK, MONO, "middle")
d.t(468, 216, "replicas 2 · tag 1.25 · mem 16Mi", 11, OK, MONO, "middle")

# 노드 3: 라이브 리소스 (x=648..912, cx=780)
d.tone(648, NODE_Y, 264, NODE_H, WARN, 6, "12", 1.2)
d.t(780, 144, "3. 라이브 리소스", 14, WARN, KR, "middle", 600)
d.t(780, 164, "Deployment/myapp", 11, MUTED, MONO, "middle")
d.line(664, 176, 896, 176, RULE, 0.8)
d.t(780, 196, "kubectl get -o yaml", 11, INK, MONO, "middle")
d.t(780, 216, "replicas 4 · tag 1.27 · mem 16Mi", 11, WARN, MONO, "middle")

# ── 쌍 1: 차트 렌더 <-> 릴리스 기록 (y=272..324) ─────────
# 포트: 노드1(x=176), 노드2(x=444), 비교 카드(x=196..424, w=228, y=272..324, mid_y=298)
P1_X, P1_Y, P1_W, P1_H = 196, 272, 228, 52
P1_MID_Y = P1_Y + P1_H // 2  # 298
d.arrow([(P1_X, P1_MID_Y), (176, P1_MID_Y), (176, NODE_BOT + 2)], INFO, "info", 1.3)
d.arrow([(P1_X + P1_W, P1_MID_Y), (444, P1_MID_Y), (444, NODE_BOT + 2)], INFO, "info", 1.3)
d.tone(P1_X, P1_Y, P1_W, P1_H, INFO, 6, "10", 1.1)
d.t(P1_X + P1_W // 2, P1_Y + 20, "쌍 1 · 차트·values 변경", 13, INFO, KR, "middle", 600)
d.t(P1_X + P1_W // 2, P1_Y + 40, "diff <(manifest) <(template)", 11, INK, MONO, "middle")

# ── 쌍 2: 릴리스 기록 <-> 라이브 리소스 [Focal] ──────────
# 포트: 노드2(x=488), 노드3(x=760), 비교 카드(x=504..744, w=240, y=272..324, mid_y=298)
P2_X, P2_Y, P2_W, P2_H = 504, 272, 240, 52
P2_MID_Y = P2_Y + P2_H // 2  # 298
d.arrow([(P2_X, P2_MID_Y), (488, P2_MID_Y), (488, NODE_BOT + 2)], ACC, "acc", 1.5)
d.arrow([(P2_X + P2_W, P2_MID_Y), (760, P2_MID_Y), (760, NODE_BOT + 2)], ACC, "acc", 1.5)
d.tone(P2_X, P2_Y, P2_W, P2_H, ACC, 6, "14", 1.4)
d.t(P2_X + P2_W // 2, P2_Y + 20, "쌍 2 · 수동 변경 (Drift)", 13, ACC, KR, "middle", 600)
d.t(P2_X + P2_W // 2, P2_Y + 40, "get manifest | kubectl diff -f -", 11, INK, MONO, "middle")

# ── 쌍 3: 차트 렌더 <-> 라이브 리소스 (외곽 우회) ────────
# 포트: 노드1(x=116), 노드3(x=820), 비교 카드(x=248..688, w=440, y=352..420, mid_y=386)
P3_X, P3_Y, P3_W, P3_H = 248, 352, 440, 68
P3_MID_Y = P3_Y + P3_H // 2  # 382
d.arrow([(P3_X, P3_MID_Y), (116, P3_MID_Y), (116, NODE_BOT + 2)], WARN, "warn", 1.3, dash="5 3")
d.arrow([(P3_X + P3_W, P3_MID_Y), (820, P3_MID_Y), (820, NODE_BOT + 2)], WARN, "warn", 1.3, dash="5 3")
d.tone(P3_X, P3_Y, P3_W, P3_H, WARN, 6, "10", 1.1)
d.t(P3_X + P3_W // 2, P3_Y + 20, "쌍 3 · 배포 합산 변화", 13, WARN, KR, "middle", 600)
d.t(P3_X + P3_W // 2, P3_Y + 40, "helm template myapp <chart> -n <ns> -f v.yaml --skip-tests", 11, INK, MONO, "middle")
d.t(P3_X + P3_W // 2, P3_Y + 58, "| kubectl diff -n <ns> -f -", 11, INK, MONO, "middle")

# ── 범례 ────────────────────────────────────────────────
LEG_Y = 440
d.legend(LEG_Y, [
    ("차트 렌더 · 쌍 1", INFO),
    ("릴리스 기록", OK),
    ("드리프트 진단 (핵심)", ACC),
    ("라이브 · 합산 변화", WARN),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "03-03.Helm 드리프트 진단과 상태 비교.three-states.svg")
d.save(out_path)
print("ok gen-Helm 드리프트 진단과 상태 비교.three-states")
