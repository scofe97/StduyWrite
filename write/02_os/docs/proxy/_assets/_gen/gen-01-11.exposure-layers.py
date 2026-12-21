#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""프록시와 업스트림 응답 노출 층위 아키텍처.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 560
LEG_Y = 512
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def is_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_w(txt, size):
    return sum(size * 1.0 if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


d = D(
    W,
    H,
    "PROXY · 01-11 · EXPOSURE LAYERS",
    "프록시와 업스트림 응답 노출 층위",
    "클라이언트, 리버스 프록시 Nginx, 업스트림 애플리케이션·Jetty 세 구획에서 헤더 덮어쓰기 경로(A1~A4), "
    "Nginx 자체 301·4xx 오류 HTML 생성 경로(B1), 업스트림 HTML·401 WWW-Authenticate·431 본문(추정) "
    "통과 경로(C1~C2)를 실제 값으로 보여 준다.",
    lead="시작: 외부 HTTP·HTTPS 요청이 세 구획을 오갈 때 덮어쓰기(A)·자체 응답(B)·통과(C) 경로가 갈립니다.",
)


def zone(x, y, w, h, label, c=MUTED):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="5 4"/>'
    )
    sz = 12
    lw = round(text_w(label, sz) + 16)
    d.o.append(f'<rect x="{x + 12}" y="{y + 6}" width="{lw}" height="20" rx="3" fill="{PAPER}"/>')
    d.t(x + 20, y + 20, label, sz, c, KR if is_kr(label) else MONO, "start", 600)


def card(x, y, w, h, title, sub1=None, sub2=None, stroke=RULE, fill=PAPER2, sw=1.0, title_c=INK, sub1_c=MUTED):
    d.box(x, y, w, h, fill, stroke, sw)
    t_sz = 13 if is_kr(title) else 12
    t_fam = KR if is_kr(title) else MONO
    if sub1 is None and sub2 is None:
        d.t(x + w / 2, y + h / 2 + 5, title, t_sz, title_c, t_fam, "middle", 600)
    elif sub2 is None:
        d.t(x + w / 2, y + 24, title, t_sz, title_c, t_fam, "middle", 600)
        d.t(x + w / 2, y + 46, sub1, 12, sub1_c, KR if is_kr(sub1) else MONO, "middle")
    else:
        d.t(x + w / 2, y + 22, title, t_sz, title_c, t_fam, "middle", 600)
        d.t(x + w / 2, y + 44, sub1, 12, sub1_c, KR if is_kr(sub1) else MONO, "middle")
        d.t(x + w / 2, y + 64, sub2, 12, MUTED, KR if is_kr(sub2) else MONO, "middle")


def alabel(x, y, txt, c=MUTED):
    d.t(x, y, txt, 12, c, KR if is_kr(txt) else MONO, "middle", 600)


# 1. Three flat zones (z-order: bg -> zones -> arrows -> nodes -> labels)
# Zone 1: Client (12..236, w=224), inner boxes 24..224 (w=200)
# Gap 1: borders 236..312 (w=76), arrow 224..324 (len=100), center 274
# Zone 2: Nginx (312..608, w=296), inner boxes 324..596 (w=272)
# Gap 2: borders 608..684 (w=76), arrow 596..696 (len=100), center 646
# Zone 3: Upstream (684..908, w=224), inner boxes 696..896 (w=200)
zone(12, 96, 224, 396, "클라이언트", MUTED)
zone(312, 96, 296, 396, "리버스 프록시 Nginx", MUTED)
zone(684, 96, 224, 396, "업스트림 앱 · Jetty", MUTED)

# 2. Orthogonal connectors (all strictly horizontal, behind boxes)
# Row 0: Request forward (y=152)
d.arrow([(224, 152), (324, 152)], OK, "ok", 1.5)
d.arrow([(596, 152), (696, 152)], OK, "ok", 1.5)

# Row 1: Header overwrite & hide (y=240)
d.arrow([(696, 240), (596, 240)], WARN, "warn", 1.5)
d.arrow([(324, 240), (224, 240)], ACC, "acc", 1.6)

# Row 2: Nginx self-generated 301/4xx/497 body (y=340)
d.arrow([(324, 340), (224, 340)], BAD, "bad", 1.5)

# Row 3: Upstream body & 401/431 passthrough (y=440)
d.arrow([(696, 440), (596, 440)], INFO, "info", 1.5, dash="5 3")
d.arrow([(324, 440), (224, 440)], INFO, "info", 1.5, dash="5 3")

# 3. Nodes inside zones
# Row 0 (y=132, h=40): Start request
card(24, 132, 200, 40, "시작: HTTP · HTTPS", stroke=OK, sw=1.1)
card(324, 132, 272, 40, "TLS 종료 · location 매칭", stroke=OK, sw=1.1)
card(696, 132, 200, 40, "앱 · Jetty 처리", stroke=OK, sw=1.1)

# Row 1 (y=200, h=80): Server overwrite & X-Powered-By hide (Focal in Zone 2)
card(
    24, 200, 200, 80,
    "Server 헤더 노출 결과",
    "on → nginx/1.30.4",
    "server_tokens off: nginx",
    stroke=ACC, sw=1.1, sub1_c=ACC,
)
# Focal 1: Nginx header filter
d.tone(324, 200, 272, 80, ACC, r=6, op="14", sw=1.5)
d.t(460, 222, "Nginx 헤더 필터 (덮어쓰기)", 13, INK, KR, "middle", 600)
d.t(460, 244, "Server 기본 숨김 → 자체 값 주입", 12, ACC, KR, "middle", 600)
d.t(460, 264, "proxy_hide_header X-Powered-By", 12, MUTED, MONO, "middle")

card(
    696, 200, 200, 80,
    "업스트림 원본 헤더",
    "Server: Jetty(9.4)",
    "X-Powered-By 등",
    stroke=WARN, sw=1.1,
)

# Row 2 (y=304, h=76): Nginx self-generated 301 / 4xx / 497 HTML
card(
    24, 304, 200, 76,
    "자체 오류 HTML",
    "400 150B · 301 162B",
    "497 248B (조치 → 0B)",
    stroke=BAD, sw=1.1, sub1_c=BAD,
)
card(
    324, 304, 272, 76,
    "Nginx 자체 오류 · 301",
    "400 · 405 · 414 · 494 · 497",
    "<hr><center>nginx</center>",
    stroke=BAD, sw=1.1,
)
card(
    696, 304, 200, 76,
    "업스트림 미도달",
    "proxy_pass 전 차단",
    "Nginx 단독 생성",
    stroke=RULE, sw=0.9, title_c=MUTED,
)

# Row 3 (y=404, h=76): Upstream HTML / 401 realm / 431 passthrough
card(
    24, 404, 200, 76,
    "가리기 한계 잔존",
    "HTML ?_v= · 431(추정)",
    "401 realm 그대로 수신",
    stroke=INFO, sw=1.1,
)
card(
    324, 404, 272, 76,
    "프록시 본문 통과 경계",
    "proxy_intercept_errors off",
    "200·401 통과 · 치환 파손 위험",
    stroke=INFO, sw=1.1,
)
card(
    696, 404, 200, 76,
    "업스트림 본문 · 인증",
    "HTML ?_v= · 431(추정)",
    "WWW-Authenticate",
    stroke=WARN, sw=1.1,
)

# 4. Connector labels (centered in 76px gap between zones, clear above arrows)
alabel(274, 140, "A1 요청", OK)
alabel(646, 140, "A2 프록시", OK)
alabel(646, 228, "A3 원본", WARN)
alabel(274, 228, "A4 덮어씀", ACC)
alabel(274, 328, "B1 자체 응답", BAD)
alabel(646, 428, "C1 통과", INFO)
alabel(274, 428, "C2 유지", INFO)

# 5. Legend
d.legend(
    LEG_Y,
    [
        ("요청 전달", OK),
        ("Server 덮어쓰기", ACC),
        ("업스트림 노출", WARN),
        ("자체 HTML", BAD),
        ("통과 경계", INFO),
    ],
)

out_path = ASSETS / "01-11.exposure-layers.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
