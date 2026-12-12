# 타입 스펙: type-nested
# 2절 dict 로 헬퍼 템플릿에 값 전달 — 중첩 상자로 표현한 호출 범위와 .·$ 치환
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 412

d = D(W, H, "HELM · NAMED TEMPLATE DICT SCOPE",
      "dict 로 헬퍼 템플릿에 값을 넘길 때 범위 변화",
      "named template 호출 시 dict 가 . 과 $ 를 대체하고 root 키로 최상위 컨텍스트에 닿는 범위 구조",
      lead="헬퍼 안의 . 과 $ 는 전달된 dict 를 가리킴 · .Values 를 읽으려면 root 키로 $ 전달 필요")


def zone(x, y, w, h, label, c=RULE):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
               f'fill="{PAPER2}" stroke="{c}" stroke-width="1.0" stroke-dasharray="5 4"/>')
    d.t(x + 16, y + 22, label, 13, MUTED, KR, "start", 600)


# ── 존 1: 호출부 템플릿 (최상위 컨텍스트) ─────────────────────────────
Z1_X, Z1_Y, Z1_W, Z1_H = 24, 96, 260, 236
zone(Z1_X, Z1_Y, Z1_W, Z1_H, "호출부 템플릿", RULE)

C1_X, C1_Y, C1_W, C1_H = 40, 132, 228, 72
d.tone(C1_X, C1_Y, C1_W, C1_H, INFO, 6, "14", 1.2)
d.t(C1_X + 14, C1_Y + 24, "최상위 컨텍스트 ($)", 13, INFO, KR, "start", 600)
d.t(C1_X + 14, C1_Y + 46, ".Values · .Release · .Chart", 11, INK, MONO, "start")
d.t(C1_X + 14, C1_Y + 64, "repository=nginx · tag=1.27", 11, MUTED, MONO, "start")

C2_X, C2_Y, C2_W, C2_H = 40, 236, 228, 76
d.tone(C2_X, C2_Y, C2_W, C2_H, ACC, 6, "14", 1.4)
d.t(C2_X + 14, C2_Y + 24, "dict 인자 생성", 13, ACC, KR, "start", 600)
d.t(C2_X + 14, C2_Y + 46, 'dict "root" $ "name" "web"', 11, INK, MONO, "start")
d.t(C2_X + 14, C2_Y + 66, "root 키에 $ 를 담아 전달", 13, MUTED, KR, "start")

d.arrow([(C1_X + C1_W // 2, C1_Y + C1_H + 2), (C2_X + C2_W // 2, C2_Y - 2)], INFO, "info", 1.2)


# ── 존 2: 헬퍼 내부 중첩 범위 (_helpers.tpl) ──────────────────────────
Z2_X, Z2_Y, Z2_W, Z2_H = 352, 96, 584, 236
zone(Z2_X, Z2_Y, Z2_W, Z2_H, "헬퍼 내부 (define demo.fullimage)", ACC)

H1_X, H1_Y, H1_W, H1_H = 368, 132, 228, 180
d.box(H1_X, H1_Y, H1_W, H1_H, PAPER, RULE, 1.0, 6)
d.t(H1_X + 14, H1_Y + 24, "헬퍼 범위 (. = $)", 13, INK, KR, "start", 600)
d.t(H1_X + 14, H1_Y + 46, "전달된 dict 가 . 과 $ 를 덮음", 13, MUTED, KR, "start")

# 중첩 키 상자 2개
d.box(H1_X + 14, H1_Y + 68, 200, 40, PAPER2, INFO, 1.0, 4)
d.t(H1_X + 24, H1_Y + 93, '"root" -> 최상위 $', 13, INFO, KR, "start", 600)
d.box(H1_X + 14, H1_Y + 120, 200, 40, PAPER2, RULE, 1.0, 4)
d.t(H1_X + 24, H1_Y + 145, '"name" -> "web"', 12, INK, MONO, "start")

# 우측 결과 카드 2개 (실패 vs 성공)
R1_X, R1_Y, R1_W, R1_H = 632, 132, 288, 76
d.tone(R1_X, R1_Y, R1_W, R1_H, BAD, 6, "14", 1.2)
d.t(R1_X + 14, R1_Y + 24, ".Values.image (root 누락)", 13, BAD, KR, "start", 600)
d.t(R1_X + 14, R1_Y + 46, "dict 안에 Values 키 없음", 13, INK, KR, "start")
d.t(R1_X + 14, R1_Y + 66, "nil pointer evaluating", 11, BAD, MONO, "start")

R2_X, R2_Y, R2_W, R2_H = 632, 236, 288, 76
d.tone(R2_X, R2_Y, R2_W, R2_H, OK, 6, "14", 1.2)
d.t(R2_X + 14, R2_Y + 24, ".root.Values.image", 12, OK, MONO, "start", 600)
d.t(R2_X + 14, R2_Y + 46, "root 키로 최상위 $ 참조", 13, INK, KR, "start")
d.t(R2_X + 14, R2_Y + 66, '"nginx:1.27@web"', 12, OK, MONO, "start", 600)


# ── 화살표 연결 (직각 경로) ─────────────────────────────────────────
AY_CALL = C2_Y + C2_H // 2
d.arrow([(C2_X + C2_W + 2, AY_CALL), (H1_X - 2, AY_CALL)], ACC, "acc", 1.4)
d.t((Z1_X + Z1_W + Z2_X) // 2, AY_CALL - 10, "include", 11, ACC, MONO, "middle", 600)

AY_BAD = R1_Y + R1_H // 2
d.arrow([(H1_X + H1_W + 2, AY_BAD), (R1_X - 2, AY_BAD)], BAD, "bad", 1.2)

AY_OK = R2_Y + R2_H // 2
d.arrow([(H1_X + H1_W + 2, AY_OK), (R2_X - 2, AY_OK)], OK, "ok", 1.4)


# ── 범례 ────────────────────────────────────────────────────────────
d.legend(360, [
    ("dict 인자 전달", ACC),
    ("최상위 $ 참조", INFO),
    ("정상 렌더", OK),
    ("nil 포인터 오류", BAD),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "02-02.Helm 템플릿 값 검증.dict-scope.svg")
d.save(out_path)
print("ok gen-02-02.Helm 템플릿 값 검증.dict-scope")
