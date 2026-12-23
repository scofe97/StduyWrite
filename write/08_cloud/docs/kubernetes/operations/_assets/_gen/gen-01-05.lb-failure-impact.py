#!/usr/bin/env python3
# 타입 스펙: type-flowchart
# 외부 LB 또는 API VIP 장애 시 요청 주체별 통신 단절과 생존 경로 분기
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, MONO, KR

d = D(1000, 540,
      "KUBERNETES · API HA · FAILURE FLOW",
      "외부 LB·VIP 장애 시 누가 끊기고 누가 살아남는가",
      "외부 로드밸런서나 API VIP 가 멈췄을 때 일반 파드(ClusterIP DNAT), 로컬 모드 마스터, 외부 LB 참조 주체별 결과 분기.",
      lead=None)
d.t(12, 74, "외부 LB·VIP 가 멈춰도 일반 파드와 로컬 모드 마스터는 생존하고, 외부 주소 참조 주체만 끊깁니다.", 13, MUTED, KR, "start")


def has_kr(txt):
    return any('가' <= ch <= '힣' for ch in str(txt))


def text_w(txt, size):
    return sum(size if '가' <= ch <= '힣' else size * 0.62 for ch in str(txt))


def oval(x, y, w, h, line1, line2, c, op="14", sw=1.4):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h // 2}" '
               f'fill="{c}{op}" stroke="{c}" stroke-width="{sw}"/>')
    if line2:
        d.t(x + w / 2, y + 23, line1, 13, INK, KR, "middle", 600)
        d.t(x + w / 2, y + 43, line2, 13, c, KR if has_kr(line2) else MONO, "middle", 600)
    else:
        d.t(x + w / 2, y + h / 2 + 5, line1, 13, INK, KR, "middle", 600)


def diamond(cx, cy, rx, ry, txt, c=RULE):
    pts = f"{cx},{cy - ry} {cx + rx},{cy} {cx},{cy + ry} {cx - rx},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{PAPER2}" stroke="{c}" stroke-width="1.2"/>')
    d.t(cx, cy + 5, txt, 13, INK, KR, "middle", 600)


def alabel(x, y, txt, c=MUTED):
    sz = 13 if has_kr(txt) else 12
    w = text_w(txt, sz) + 12
    d.o.append(f'<rect x="{x - w / 2:.1f}" y="{y - 13}" width="{w:.1f}" height="18" rx="2" fill="{PAPER}"/>')
    d.t(x, y, txt, sz, c, KR if has_kr(txt) else MONO, "middle", 600)


def legend13(y, items):
    d.line(12, y, d.w - 48, y, RULE, 0.8)
    d.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
    x = 96
    for lab, c in items:
        d.o.append(f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
        d.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
        x += 44 + int(text_w(lab, 13))


# 1. 연결선 (Arrows — 100% orthogonal)
# 시작 -> 결정 1
d.arrow([(500, 140), (500, 168)], ACC, "acc", 1.5)

# 결정 1 (좌: 아니오 · 일반 파드) -> ClusterIP 단계 -> 생존 결과
d.arrow([(372, 204), (168, 204), (168, 288)], OK, "ok", 1.6)
d.arrow([(168, 344), (168, 404)], OK, "ok", 1.6)

# 결정 1 (우: 예 · kubeconfig 사용) -> 결정 2
d.arrow([(628, 204), (712, 204), (712, 260)], MUTED, "ar", 1.5)

# 결정 2 (좌: 예 · 로컬 apiserver) -> 마스터 생존
d.arrow([(584, 296), (500, 296), (500, 404)], OK, "ok", 1.6)

# 결정 2 (우: 아니오 · 외부 LB/VIP) -> 통신 중단
d.arrow([(840, 296), (860, 296), (860, 404)], BAD, "bad", 1.6)

# 2. 도형 (Shapes — Oval: 시작/종료, Diamond: 분기, Rect: 처리)
# 시작 타원 (focal: 1곳)
oval(344, 100, 312, 40, "시작: 외부 LB · API VIP 장애", None, ACC, "16", 1.5)

# 결정 1
diamond(500, 204, 128, 36, "kubeconfig 사용?", MUTED)

# 왼쪽 경로: 일반 파드 처리 단계 + 종료
d.box(32, 288, 272, 56, PAPER2, OK, 1.1)
d.t(168, 311, "default/kubernetes ClusterIP", 12, INK, MONO, "middle", 600)
d.t(168, 331, "커널 DNAT → 마스터 :6443", 13, MUTED, KR)

oval(36, 404, 264, 60, "1 생존 · 파드 API 유지", "단, 규칙 갱신 정체 가능", OK)

# 결정 2
diamond(712, 296, 128, 36, "로컬 apiserver?", MUTED)

# 중앙 경로 종료: 로컬 모드 마스터 생존
oval(360, 404, 280, 60, "3 생존 · 마스터 내부 유지", "kubeadm 기본·CP kubelet", OK)

# 오른쪽 경로 종료: 외부 참조 단절
oval(704, 404, 276, 60, "2 단절 · API 호출 실패", "kubectl·워커·환경 Y 마스터", BAD)

# 3. 분기 화살표 라벨 (세로 화살표 옆 라벨은 선 오른쪽 start 정렬로 선과 분리)
alabel(272, 188, "1 아니오 · 일반 파드", OK)
alabel(696, 188, "예 · 노드·클라이언트", MUTED)
alabel(542, 280, "3 예 · 로컬", OK)
d.t(874, 354, "2 아니오", 13, BAD, KR, "start", 600)

# 4. 범례
legend13(488, [
    ("장애 시작 (외부 LB·VIP)", ACC),
    ("통신 유지 (우회·로컬 경로)", OK),
    ("통신 단절 (외부 LB 참조)", BAD),
])

out_path = Path(__file__).resolve().parent.parent / "01-05.lb-failure-impact.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
