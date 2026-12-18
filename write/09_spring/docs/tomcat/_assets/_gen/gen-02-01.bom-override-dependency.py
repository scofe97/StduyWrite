# 02-01 §1 — Spring Boot BOM 의 tomcat.version 오버라이드와 Boot 3.2.3 프로퍼티 공백 보완 의존 구조.
# 타입 스펙: type-dependency — BOM(2 in)과 tomcat-embed-core(2 in)에 다중 의존이 모이는 fan-in 구조.
#           축약: 순환 의존(cycle)이 없어 CYCLE 역간선을 두지 않고, 프로퍼티 공백 보완(커스터마이저) 1곳에 focal(ACC)을 둔다.
import sys
sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W = 920
H = 496

d = D(
    W, H,
    "TOMCAT COMPAT · 02-01 §1",
    "BOM 일괄 상향과 커스터마이저 보완 의존 구조",
    "build.gradle의 tomcat.version과 starter-tomcat이 BOM으로 모여 내장 Tomcat 3종을 일괄 해소하고, Boot 3.2.3 프로퍼티 공백은 커스터마이저가 core 커넥터에 직접 보완하는 의존 그래프",
    "배지(N in)는 해당 노드로 모이는 직접 의존·설정 경로 수입니다"
)


def badge(rx, y, txt, c):
    bw = len(txt) * 7.2 + 16
    d.o.append(
        f'<rect x="{rx - bw}" y="{y}" width="{bw}" height="20" rx="4" '
        f'fill="{PAPER}" stroke="{c}" stroke-width="0.9"/>'
    )
    d.t(rx - bw / 2, y + 14, txt, 10, c, MONO)


def node(x, y, w, h, title, sub, stroke, badge_txt, title_fam=MONO, sub_fam=MONO, focal=False):
    if focal:
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
            f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>'
        )
        tc = ACC
    else:
        d.box(x, y, w, h, PAPER2, stroke, 1.1, 6)
        tc = INK
    d.t(x + 14, y + 26, title, 13, tc, title_fam, "start", 600)
    d.t(x + 14, y + 46, sub, 12.5, MUTED, sub_fam, "start")
    badge(x + w - 12, y + 12, badge_txt, ACC if focal else stroke)


# ── Rank 0 (y = 100, h = 56): 선언 · 진입층 ──
R0_Y, R0_H = 100, 56
node(28, R0_Y, 244, R0_H, "build.gradle", "tomcat.version=10.1.63", OK, "0 in")
node(300, R0_Y, 232, R0_H, "starter-tomcat", "3.2.3 묶음", INFO, "0 in", MONO, KR)
node(568, R0_Y, 324, R0_H, "ServerProperties", "3.2.3 미지원", WARN, "0 in", MONO, KR)

# ── Rank 1 (y = 212, h = 60): BOM 해소층 · 코드 보완층 ──
R1_Y, R1_H = 212, 60
node(64, R1_Y, 432, R1_H, "spring-boot-dependencies", "BOM 3.2.3", OK, "2 in", MONO, MONO)
node(
    568, R1_Y, 324, R1_H,
    "TomcatConnectorCustomizer", "maxPart* 설정",
    ACC, "1 in", MONO, KR, focal=True
)

# Rank 0 → Rank 1 간선 (직각 경로)
d.arrow([(152, R0_Y + R0_H), (152, 184), (208, 184), (208, R1_Y - 2)], OK, "ok", 1.4)
d.t(140, 178, "덮어쓰기", 12.5, OK, KR, "end")

d.arrow([(416, R0_Y + R0_H), (416, 184), (356, 184), (356, R1_Y - 2)], INFO, "info", 1.4)
d.t(428, 178, "위임", 12.5, INFO, KR, "start")

d.arrow([(732, R0_Y + R0_H), (732, R1_Y - 2)], WARN, "warn", 1.4, dash="4 4")
d.t(744, 188, "공백 보완", 12.5, WARN, KR, "start")

# ── Rank 2 (y = 356, h = 60): /app/libs 영역 ──
d.zone(20, 332, 880, 96, "/app/libs", size=12, c=MUTED)

R2_Y, R2_H = 356, 60
node(28, R2_Y, 272, R2_H, "tomcat-embed-websocket", "10.1.63", OK, "1 in")
node(320, R2_Y, 240, R2_H, "tomcat-embed-el", "10.1.63", OK, "1 in")
node(580, R2_Y, 312, R2_H, "tomcat-embed-core", "10.1.63 · 커넥터", OK, "2 in", MONO, KR)

# Rank 1 → Rank 2 간선 (BOM 하단 3갈래 + Customizer 1갈래, 교차 0)
d.arrow([(172, R1_Y + R1_H), (172, R2_Y - 2)], OK, "ok", 1.4)
d.arrow([(304, R1_Y + R1_H), (304, 304), (440, 304), (440, R2_Y - 2)], OK, "ok", 1.4)
d.arrow([(436, R1_Y + R1_H), (436, 292), (664, 292), (664, R2_Y - 2)], OK, "ok", 1.4)
d.t(552, 286, "일괄 해소", 12.5, OK, KR, "middle")

d.arrow([(784, R1_Y + R1_H), (784, R2_Y - 2)], ACC, "acc", 1.5)
d.t(796, 308, "직접 주입", 12.5, ACC, KR, "start")

# ── 범례 ──
LEGEND_Y = 452
d.legend(LEGEND_Y, [
    ("BOM 일괄 해소", OK),
    ("스타터 위임", INFO),
    ("프로퍼티 공백", WARN),
    ("커스터마이저 보완", ACC),
])

d.save("02-01.bom-override-dependency.svg")
print("saved 02-01.bom-override-dependency.svg")
