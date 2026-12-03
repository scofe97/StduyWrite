#!/usr/bin/env python3
# 타입 스펙: type-data-flow
# 환경 Y 요청 한 건의 경로 스냅샷 — 같은 요청 칩이 브라우저 → deploy HAProxy → 마스터 NodePort → kube-proxy → istio-gateway → 앱 파드로 옮겨 가며 TLS 암호문에서 평문으로 바뀐다.
# 축약: data-flow 의 역할 레인 대신 '설정 / 정거장 / 열어 보나 / 요청 칩 / 향하는 곳' 다섯 행을 두었다(주체 없는 경로라 선언 주석으로 남김).
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, WARN, INFO, MONO, KR

d = D(1000, 544,
      "PROXY · LAYER 2 · DATA-FLOW",
      "환경 Y 요청 한 건 — 브라우저에서 앱 파드까지",
      "같은 요청이 deploy HAProxy, 마스터 NodePort 31443, kube-proxy 를 암호문 그대로 지나 istio-gateway 에서 처음 열리고, VirtualService 규칙으로 앱 파드로 간다.",
      "요청은 istio-gateway 에서 처음 열린다. 앞의 세 정거장은 연결만 넘긴다.")


def is_ko(s):
    return any('가' <= c <= '힣' for c in s)


def alabel(x, y, txt, c=MUTED):
    w = len(txt) * (11.0 if is_ko(txt) else 7.2) + 8
    d.o.append(f'<rect x="{x - w / 2}" y="{y - 11}" width="{w}" height="15" rx="2" fill="{PAPER}"/>')
    d.t(x, y + 1, txt, 11, c, KR if is_ko(txt) else MONO, "middle", 600)


CX = [174, 322, 470, 618, 766, 914]   # 정거장 중심 (간격 148)
HW = [54, 54, 54, 54, 60, 54]          # 정거장 반폭 (⑤ 만 focal 이라 넓다)
FOCAL = 4
HOP_Y = 266

# 단계 칩 헤더
steps = ["발신", "L4 전달", "노드 포트", "파드 고름", "L7 진입", "앱 도착"]
for i, (lab, cx) in enumerate(zip(steps, CX)):
    f = i == FOCAL
    c = ACC if f else MUTED
    bg = f"{ACC}22" if f else f"{MUTED}18"
    d.o.append(f'<rect x="{cx - 18}" y="96" width="36" height="18" rx="9" fill="{bg}" stroke="{c}" stroke-width="0.9"/>')
    d.t(cx, 109, f"0{i + 1}", 11, c, MONO, "middle", 600)
    d.t(cx, 130, lab, 12, c if f else INK, KR, "middle", 600)

# 행 구분선과 행 라벨
d.line(96, 96, 96, 476, RULE, 0.8)
for y in (224, 322, 352, 444, 476):
    d.line(24, y, 976, y, RULE, 0.8)

d.t(58, 172, "CONFIG", 11, SOFT, MONO, "middle", 600)
d.t(58, 192, "설정 선언", 12, MUTED, KR, "middle", 600)
d.t(58, 266, "STATION", 11, SOFT, MONO, "middle", 600)
d.t(58, 286, "정거장", 12, MUTED, KR, "middle", 600)
d.t(58, 342, "열어 보나", 12, MUTED, KR, "middle", 600)
d.t(58, 406, "요청 칩", 12, MUTED, KR, "middle", 600)
d.t(58, 464, "향하는 곳", 12, MUTED, KR, "middle", 600)

# 설정 행: Gateway, VirtualService (점선 = 규칙을 읽는다)
d.arrow([(740, 210), (740, 232)], MUTED, "ar", 1.3, dash="4 3")
d.arrow([(843, 210), (843, 262)], MUTED, "ar", 1.3, dash="4 3")

d.box(628, 146, 128, 64)
d.t(692, 166, "Gateway", 13, INK, KR, "middle", 600)
d.t(692, 184, "app-gateway", 10.5, MUTED, MONO)
d.t(692, 200, "443 · tls SIMPLE", 10.5, MUTED, MONO)

d.box(792, 146, 168, 64)
d.t(876, 166, "VirtualService", 13, INK, KR, "middle", 600)
d.t(876, 184, "app-virtualservice", 10.5, MUTED, MONO)
d.t(876, 200, "Host · 경로 → 서비스", 11, MUTED, KR)

# 정거장 사이 화살표 (박스 뒤)
for i in range(5):
    x1, x2 = CX[i] + HW[i], CX[i + 1] - HW[i + 1]
    acc = i + 1 >= FOCAL
    d.arrow([(x1, HOP_Y), (x2, HOP_Y)], ACC if acc else MUTED, "acc" if acc else "ar", 1.6 if acc else 1.5)

# 정거장 박스
stations = [
    ("브라우저", "클라이언트"),
    ("HAProxy", "deploy · *:443"),
    ("NodePort", "마스터 포트 31443"),
    ("kube-proxy", "파드 하나 고름"),
]
for (name, sub), cx in zip(stations, CX):
    d.box(cx - 54, 232, 108, 68)
    d.t(cx, 258, name, 13, INK, KR, "middle", 600)
    d.t(cx, 278, sub, 11.5, MUTED, KR if is_ko(sub) else MONO)

fx = CX[FOCAL]
d.tone(fx - 60, 226, 120, 80, ACC, op="14", sw=1.4)
d.t(fx, 252, "istio-gateway", 13, INK, KR, "middle", 600)
d.t(fx, 270, "Envoy 파드", 12, MUTED, KR)
d.chip(fx, 290, "app-gateway-tls", ACC, 10)

lx = CX[5]
d.box(lx - 54, 232, 108, 68)
d.t(lx, 258, "앱 파드", 13, INK, KR, "middle", 600)
d.t(lx, 278, "app-web", 10, MUTED, MONO)

# 화살표 라벨 (간격이 좁은 :31443 은 NodePort 박스에 이미 적혀 있어 생략)
alabel((CX[0] + HW[0] + CX[1] - HW[1]) / 2, 258, ":443")
alabel((CX[2] + HW[2] + CX[3] - HW[3]) / 2, 258, "규칙")
alabel((CX[3] + HW[3] + CX[4] - HW[4]) / 2, 258, "CNI", ACC)

# 열어 보나 행
opens = [("—", MUTED), ("안 엶", MUTED), ("안 엶", MUTED), ("안 엶", MUTED), ("엶 · L7", ACC), ("미확인", SOFT)]
for (txt, c), cx in zip(opens, CX):
    d.chip(cx, 338, txt, c, 11)

PY = 376   # 요청 칩 윗변


# 요청 칩 행: 같은 객체를 정거장마다 다시 그린다
def pkt(cx, kind):
    x, y, w, h = cx - 50, PY, 100, 52
    if kind == "enc":
        d.tone(x, y, w, h, INFO, op="18", sw=1.2)
        d.t(cx, y + 22, "TLS 암호문", 12, INFO, KR, "middle", 600)
        d.t(cx, y + 40, "내용 안 보임", 11, MUTED, KR)
    elif kind == "plain":
        d.tone(x, y, w, h, ACC, op="18", sw=1.4)
        d.t(cx, y + 22, "GET /", 12, ACC, MONO, "middle", 600)
        d.t(cx, y + 40, "Host 보임", 11, MUTED, KR)
    else:
        d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER2}" stroke="{SOFT}" stroke-width="1.1" stroke-dasharray="4 3"/>')
        d.t(cx, y + 31, "미확인", 12, SOFT, KR, "middle", 600)


kinds = ["enc", "enc", "enc", "enc", "plain", "unk"]
for k, cx in zip(kinds, CX):
    pkt(cx, k)

AY = PY + 26
for i in range(5):
    x1, x2 = CX[i] + 50, CX[i + 1] - 50
    if i == 4:
        d.arrow([(x1, AY), (x2, AY)], SOFT, "soft", 1.3, dash="4 3")
    else:
        d.arrow([(x1, AY), (x2, AY)], ACC if i == 3 else MUTED, "acc" if i == 3 else "ar", 1.5)
# 칩 윗변보다 위에 둬서 칩과 겹치지 않는다
alabel((CX[3] + CX[4]) / 2, 367, "TLS 풂", ACC)

# 향하는 곳 행
dests = ["deploy:443", "master:31443", "master:31443", "파드 IP", "Host 로 분기", "서비스 :80"]
for txt, cx in zip(dests, CX):
    d.t(cx, 464, txt, 11.5, INK, KR if is_ko(txt) else MONO)

# 범례와 실측 메모
d.legend(486, [("TLS 암호문 — 내용을 못 봄", INFO), ("평문 — Host 가 보임", ACC), ("점선 — 확인하지 않음", SOFT)])
d.t(12, 530, "istio-gateway 파드 3개는 node-1 에 2개, node-3 에 1개 · 앱 파드는 사이드카 포함 2/2 · 실측 2026-11-09", 11, MUTED, KR, "start")

out_path = Path(__file__).resolve().parent.parent / "02-02.request-walkthrough.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
