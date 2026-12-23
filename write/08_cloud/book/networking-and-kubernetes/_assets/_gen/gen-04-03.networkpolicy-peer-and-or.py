# 04-03.networkpolicy-peer-and-or — 대시 하나의 위치
# 본문 요구: 「peer 넷과 AND·OR 함정」 — 대시 하나의 위치가 AND 를 OR 로 바꾼다. 아래 YAML 두 벌과 같은 값을 쓴다
#           (namespaceSelector team=store, podSelector app=frontend).
# 타입 스펙: type-dp-security-matrix.md 의 2 행 대조. 차이가 문법 한 글자라 YAML 을 그대로 보여 주는 것이 가장 정확하다.
#           2026-11-08 `{...}` 자리표시를 본문 YAML 의 실제 라벨로 바꿨다.
import re
import sys
sys.path.insert(0, ".")
import dd, ddx
from dd import D, INK, MUTED, SOFT, RULE, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 1000, 532
d = D(W, H, "NetworkPolicy peer · ONE DASH",
      "대시 하나의 위치가 AND 를 OR 로 바꾼다",
      "같은 셀렉터 둘이라도 한 항목에 있으면 team=store 네임스페이스 안의 app=frontend Pod 만 통과하는 교집합이고, "
      "별개 항목으로 갈리면 team=store 네임스페이스의 모든 Pod 와 정책 네임스페이스의 app=frontend Pod 가 통과하는 합집합이다.",
      lead="한 항목에 있으면 교집합, 별개 항목으로 갈리면 합집합")

Y0, RH, GAP = 156, 124, 16
YX, YW = 44, 470
MX, MW = 534, 422

def row(r, tag, yaml_lines, meaning, sub, c, focal=False):
    y = Y0 + 24 + r * (RH + GAP)
    d.o.append(f'<rect x="{YX}" y="{y}" width="{YW}" height="{RH}" rx="6" fill="{PAPER2}" '
               f'stroke="{c}" stroke-width="1.2"/>')
    d.t(YX + 20, y + 30, tag, 13, c, KR, "start", 600)
    for i, ln in enumerate(yaml_lines):
        hot = ln.lstrip().startswith("-")
        # SVG 는 앞 공백을 접으므로 들여쓰기는 글자 수만큼 x 를 밀어 그린다(mono 13px 한 글자 7.8px)
        indent = (len(ln) - len(ln.lstrip())) * 7.8
        d.t(YX + 24 + indent, y + 62 + i * 24, ddx.fit(ln.lstrip(), 13, YW - 40 - indent, ln), 13, c if hot else MUTED, MONO, "start", 600 if hot else 400)
    d.o.append(f'<rect x="{MX}" y="{y}" width="{MW}" height="{RH}" rx="6" '
               f'fill="{c}{"12" if focal else "0A"}" stroke="{c}" stroke-width="{1.6 if focal else 1.2}"/>')
    d.t(MX + MW // 2, y + 62, meaning, 17, c, KR, "middle", 600)
    d.t(MX + MW // 2, y + 96, ddx.fit(sub, 13, MW - 24, sub), 13, MUTED, KR)

ddx.band(d, 104, 468, "같은 셀렉터 · 대시 위치가 범위를 가름")
d.t(YX + YW // 2, Y0, "축약 구조 (실제 matchLabels 사용)", 13, SOFT, KR, "middle", 600)
d.t(MX + MW // 2, Y0, "그래서 누가 통과하나", 13, SOFT, KR, "middle", 600)

row(0, "AND — 대시 하나", ["- namespaceSelector: team=store", "  podSelector: app=frontend"],
    "교집합 — 좁게", "team=store 안의 app=frontend 만 통과", OK)
row(1, "OR — 대시 둘", ["- namespaceSelector: team=store", "- podSelector: app=frontend"],
    "합집합 — 넓게", "team=store 의 모든 Pod 와 내 네임스페이스의 frontend", BAD, focal=True)

d.legend(484, [("교집합 — 의도한 범위", OK), ("합집합 — 넓어진 범위", BAD)])
# dd.py·ddx.py 가 11~12px 로 찍는 부제·범례·띠 머리의 한글도 13px 로 올린다(공용 파일은 고치지 않는다)
d.o = [re.sub(r'font-size="1[0-2]"', 'font-size="13"', x) if re.search(r'>[^<]*[가-힣][^<]*</text>', x) else x
       for x in d.o]
d.save("04-03.networkpolicy-peer-and-or.svg")
print("ok networkpolicy-peer-and-or")
