# 타입 스펙: type-sequence
# 02-02 ## 4 — 새 이미지 태그와 설정 커밋이 Freight 가 되고, 승격 커밋을 Argo CD 가 반영한 뒤 검증되는 시퀀스
# 값(v1.4.2·a81d4e2·3f9c1a7·c07be95)은 본문과 같은 예시 값이다.
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import Seq, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, INFO, KR, MONO  # noqa: E402


def _fam(txt):
    return KR if any("가" <= ch <= "힣" for ch in str(txt)) else MONO


class KrSeq(Seq):
    """dd.Seq 서브클래스 — 한글 라벨에 KR 스택을 쓰고 활성 막대와 상태 칩을 더한다."""

    def lanes(self, names, y0=96, lane_w=156, x0=24, stride=189):
        self.LX = {}
        for i, (nm, sub) in enumerate(names):
            cx = x0 + lane_w // 2 + i * stride
            self.LX[nm] = cx
            self.box(cx - lane_w // 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            self.t(cx, y0 + 20, nm, 13, INK, _fam(nm), "middle", 600)
            self.t(cx, y0 + 38, sub, 13, MUTED, _fam(sub), "middle")
        self.lane_top = y0 + 48
        return self.LX

    def act(self, a, y1, y2):
        cx = self.LX[a]
        self.o.append(
            f'<rect x="{cx - 4}" y="{y1}" width="8" height="{y2 - y1}" '
            f'rx="2" fill="{PAPER2}" stroke="{MUTED}" stroke-width="0.8"/>'
        )

    def msg(self, a, b, label, y, c=MUTED, mk="ar", dash=None, lx=None):
        x1, x2 = self.LX[a], self.LX[b]
        way = 1 if x2 > x1 else -1
        self.path(f"M {x1 + 4 * way} {y} L {x2 - 5 * way} {y}", c, 1.5, m=mk, dash=dash)
        mx = lx if lx is not None else (x1 + x2) // 2
        self.t(mx, y - 8, label, 13, c, _fam(label), "middle", 600)

    def note(self, a, text, y, c=MUTED, w=168):
        cx = self.LX[a]
        self.o.append(
            f'<rect x="{cx - w // 2}" y="{y - 12}" width="{w}" height="24" '
            f'rx="6" fill="{PAPER}" stroke="{c}" stroke-width="1.2"/>'
        )
        self.t(cx, y + 4, text, 13, c, _fam(text), "middle", 600)


W = 960
LEGEND_Y = 696
H = LEGEND_Y + 44

d = KrSeq(
    W,
    H,
    "SEQUENCE · KARGO PROMOTION",
    "Freight 한 개가 staging 에 승격되는 순서",
    "Warehouse 가 이미지 태그 v1.4.2 와 설정 커밋 a81d4e2 를 Freight 3f9c1a7 로 묶고, staging 승격이 stage/staging 브랜치에 커밋 c07be95 를 푸시하면 Argo CD 가 이를 동기화하고 검증이 끝나는 시퀀스",
    lead="값은 예시입니다. 해시는 앞 7자리만 적었습니다",
)

d.lanes([
    ("레지스트리", "shop/api"),
    ("Warehouse", "shop-api"),
    ("Stage", "staging"),
    ("Git", "설정 저장소"),
    ("Argo CD", "Application"),
])
d.rails(676)

# 활성 막대는 상태 칩과 겹치지 않게 칩 사이 구간에만 둔다
d.act("Warehouse", 176, 240)
d.act("Stage", 364, 428)
d.act("Stage", 476, 596)
d.act("Argo CD", 512, 592)

# 1-2. 발견: 데이터가 Warehouse 로 들어온다
d.msg("레지스트리", "Warehouse", "tag v1.4.2", 184, INFO, mk="info")
d.msg("Git", "Warehouse", "main a81d4e2", 220, INFO, mk="info", lx=(d.LX["Stage"] + d.LX["Git"]) // 2)
d.note("Warehouse", "Freight 3f9c1a7 생성", 260, INFO)

# 3. Freight 가 Stage 에서 승격 가능해지고, 승격 요청이 Promotion 을 만든다
d.msg("Warehouse", "Stage", "Freight 3f9c1a7", 304, INFO, mk="info")
d.note("Stage", "승격 요청 → Promotion", 340)

# 4. 승격 단계
d.msg("Stage", "Git", "git-clone 요청", 384)
d.msg("Git", "Stage", "a81d4e2 파일", 416, INFO, mk="info", dash="5 3")
d.note("Stage", "태그 v1.4.2 · 렌더", 448)
d.msg("Stage", "Git", "push c07be95", 488, ACC, mk="acc")

# 5. Argo CD 반영
d.msg("Stage", "Argo CD", "sync c07be95", 520, lx=(d.LX["Git"] + d.LX["Argo CD"]) // 2)
d.msg("Git", "Argo CD", "매니페스트", 552, INFO, mk="info")
d.msg("Argo CD", "Stage", "Synced · Healthy", 584, INFO, mk="info", dash="5 3",
      lx=(d.LX["Stage"] + d.LX["Git"]) // 2)

# 6. 검증
d.note("Stage", "AnalysisRun 성공", 618, OK)
d.note("Stage", "verifiedIn: staging", 658, OK)

d.legend(
    LEGEND_Y,
    [
        ("데이터 전달", INFO),
        ("제어 요청", MUTED),
        ("승격 커밋", ACC),
        ("검증 통과", OK),
    ],
)

out_path = sys.argv[1] if len(sys.argv) > 1 else "02-02.kargo-freight-promotion-flow.svg"
d.save(out_path)
print(f"saved: {out_path}")
