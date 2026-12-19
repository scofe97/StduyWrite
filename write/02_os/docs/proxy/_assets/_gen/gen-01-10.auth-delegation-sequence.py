#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence
"""앞단 인증 위임 시퀀스 — 미인증 401→302 로그인 리다이렉트와 인증 후 헤더 정리·주입 흐름.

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

W, H = 984, 780
LANE_W = 196
Y0 = 96
H_BOX = 48
LX = {"client": 124, "proxy": 372, "auth": 620, "backend": 864}
FX, FY, FW, FH = 36, 160, 912, 544
DIV_Y = 364
RAIL_BOT = 716
LEG_Y = 732

assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def is_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_w(txt, size):
    return sum(size * 1.0 if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


d = D(
    W,
    H,
    "PROXY · 01-10 · AUTH DELEGATION",
    "앞단 인증 위임 — 미인증 401→302 와 인증 헤더 주입",
    "Client, Reverse Proxy(Nginx/Envoy), Auth Service(OAuth2 Proxy/ext_authz), Backend 사이의 "
    "미인증 401→302 로그인 분기와 인증 후 외부 X-Auth-* 제거, 202/200 및 X-Auth-Request-User: alice 주입, "
    "Backend 도메인 인가 후 200 OK 응답 순서를 보여 준다.",
    lead="미인증 요청은 401→302 로 로그인에 넘기고, 인증 요청은 외부 헤더 제거·사용자 주입 뒤 백엔드에 전달합니다.",
)

# 1. Combined fragment (ALT) — z-order: behind lifelines, activations, arrows
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" '
    f'fill="{INK}08" stroke="{RULE}" stroke-width="1"/>'
)
# Operator tab inside frame top-left
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="44" height="18" rx="2" '
    f'fill="{PAPER}" stroke="{RULE}" stroke-width="1"/>'
)
d.t(FX + 22, FY + 12, "ALT", 8, MUTED, MONO, "middle", 600)

# Divider between unauthenticated and authenticated regions
d.line(FX + 8, DIV_Y, FX + FW - 8, DIV_Y, RULE, 1.0, "4 3")

# 2. Lifelines (dashed vertical)
for x in LX.values():
    d.line(x, Y0 + H_BOX + 4, x, RAIL_BOT, RULE, 1.0, "3 5")

# Masked guard labels so guards never collide with lifelines
def guard(x, y, txt, c):
    lw = round(text_w(txt, 11) + 10)
    d.o.append(f'<rect x="{x - 4}" y="{y - 11}" width="{lw}" height="16" rx="2" fill="{PAPER}"/>')
    d.t(x, y, txt, 11, c, MONO, "start", 600)


guard(FX + 56, FY + 14, "[no Cookie]", WARN)
guard(FX + 12, DIV_Y + 18, "[valid Cookie]", OK)

# 3. Actor boxes
actors = [
    ("client", "Client", "Browser / API"),
    ("proxy", "Reverse Proxy", "Nginx / Envoy"),
    ("auth", "Auth Service", "OAuth2 / ext_authz"),
    ("backend", "Backend", "도메인 인가"),
]
for key, title, sub in actors:
    x = LX[key]
    d.box(x - LANE_W // 2, Y0, LANE_W, H_BOX, PAPER2, RULE, 1.0)
    d.t(x, Y0 + 20, title, 13, INK, KR if is_kr(title) else MONO, "middle", 600)
    sub_kr = is_kr(sub)
    d.t(x, Y0 + 39, sub, 13 if sub_kr else 11, MUTED, KR if sub_kr else MONO, "middle")


# 4. Activation bars — split around lane state chips so x/y intervals never intersect
def act(key, y1, y2):
    x = LX[key]
    d.o.append(
        f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" rx="1" '
        f'fill="{INK}14" stroke="{MUTED}" stroke-width="0.8"/>'
    )


# Region 1 activations
act("proxy", 212, 340)
act("auth", 252, 296)

# Region 2 activations (split cleanly around chips at proxy y=456 and backend y=632)
act("proxy", 412, 432)    # above proxy chip (443..469)
act("proxy", 480, 588)    # below proxy chip
act("auth", 500, 540)
act("backend", 580, 608)  # above backend chip (619..645)
act("backend", 656, 684)  # below backend chip


# 5. Message arrows & masked labels
def msg(a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, label_x=None):
    x1, x2 = LX[a], LX[b]
    dr = 1 if x2 > x1 else -1
    ax1 = x1 + (6 if a != "client" else 2) * dr
    ax2 = x2 - (8 if b != "client" else 2) * dr
    d.path(f"M {ax1} {y} L {ax2} {y}", c, 1.5, m=mk, dash=dash)
    mx = label_x if label_x is not None else (x1 + x2) / 2
    sz = 13 if is_kr(label) else 11
    lw = round(text_w(label, sz) + 10)
    d.o.append(f'<rect x="{mx - lw / 2}" y="{y - 21}" width="{lw}" height="16" rx="2" fill="{PAPER}"/>')
    d.t(mx, y - 9, label, sz, c, KR if is_kr(label) else MONO, "middle", 600)
    if sub:
        ssz = 13 if is_kr(sub) else 11
        sw = round(text_w(sub, ssz) + 10)
        d.o.append(f'<rect x="{mx - sw / 2}" y="{y + 5}" width="{sw}" height="16" rx="2" fill="{PAPER}"/>')
        d.t(mx, y + 17, sub, ssz, MUTED, KR if is_kr(sub) else MONO, "middle")


def lane_chip(key, y, txt, c, w=176):
    x = LX[key]
    h = 26
    d.o.append(f'<rect x="{x - w // 2}" y="{y - h // 2}" width="{w}" height="{h}" rx="4" fill="{PAPER}"/>')
    d.tone(x - w // 2, y - h // 2, w, h, c, r=4, op="18", sw=1.1)
    sz = 13 if is_kr(txt) else 11
    d.t(x, y + 4, txt, sz, c, KR if is_kr(txt) else MONO, "middle", 600)


# --- Region 1: unauthenticated ---
msg("client", "proxy", "GET /app", 216, INFO, "info")
msg("proxy", "auth", "/oauth2/auth", 256, INFO, "info")
msg("auth", "proxy", "401", 296, BAD, "bad", dash="4 3")
msg("proxy", "client", "302 /oauth2/start", 336, WARN, "warn", dash="4 3")

# --- Region 2: authenticated ---
msg("client", "proxy", "GET /app + Cookie", 416, INFO, "info")
lane_chip("proxy", 456, "외부 X-Auth-* 제거", BAD, w=172)
msg("proxy", "auth", "/oauth2/auth", 500, INFO, "info")
msg("auth", "proxy", "202 / 200", 540, OK, "ok", dash="4 3", sub="X-Auth-Request-User: alice")
# Focal arrow (proxy -> backend): label centered between auth and backend lifelines
msg(
    "proxy",
    "backend",
    "GET /app",
    584,
    ACC,
    "acc",
    sub="X-Auth-Request-User: alice",
    label_x=742,
)
lane_chip("backend", 632, "도메인 RBAC 검사", OK, w=156)
# Return arrow (backend -> client): label centered between client and proxy lifelines
msg("backend", "client", "200 OK", 680, OK, "ok", dash="4 3", label_x=248)

# 6. Legend (all 5 colors used in body: INFO, ACC, OK, BAD, WARN)
d.legend(
    LEG_Y,
    [
        ("요청·서브리퀘스트", INFO),
        ("헤더 주입 (focal)", ACC),
        ("통과·200", OK),
        ("401·헤더 제거", BAD),
        ("302 로그인", WARN),
    ],
)

out_path = ASSETS / "01-10.auth-delegation-sequence.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")
