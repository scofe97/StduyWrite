# 타입 스펙: type-layers
# 07-05 §1 jenkins.war 가 올라앉는 계층(JVM → Winstone·Jetty → 코어 라이브러리 → jenkins-core → 플러그인)과 Java 하한이 정해지는 자리
"""07-05 jenkins.war 의 계층 — 도식 생성기.

실행: cd ~/runners-high/write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-05.war-layers.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import (D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC,  # noqa: E402
                INFO, KR, MONO)


def fam(txt):
    return KR if any("가" <= c <= "힣" for c in str(txt)) else MONO


W = 960
STRIDE = 80
LH = 64
X0, LW = 24, 880
Y0 = 108

# 위에서 아래로 그린다. 아래 층이 위 층을 싣는다.
LAYERS = [
    ("L5", "플러그인", "JENKINS_HOME/plugins", "WAR 밖", MUTED, None),
    ("L4", "jenkins-core · Stapler", "클래스 파일 Java 21", "WAR 안", ACC, "focal"),
    ("L3", "Remoting · Spring Security · XStream · Groovy", "Remoting 은 Java 17", "WAR 안", INFO, None),
    ("L2", "Winstone · Jetty 12", "Winstone Java 21 · Jetty Java 17", "WAR 안", INFO, None),
    ("L1", "JVM", "java -jar jenkins.war", "WAR 밖", MUTED, None),
]

H = Y0 + STRIDE * len(LAYERS) + 76

d = D(
    W, H,
    "JENKINS · 2.580.3 WAR LAYERS",
    "jenkins.war 가 올라앉는 계층",
    "아래 JVM 위에 Winstone·Jetty 가, 그 위에 코어 라이브러리와 jenkins-core 가 놓이고 플러그인은 WAR 밖에서 코어에 올라탄다. 요구 Java 는 jenkins-core 의 클래스 파일 수준인 Java 21 이 정한다",
    lead="2.580.3 WAR 를 열어 클래스 파일 버전을 읽은 값입니다",
)

for i, (tag, name, note, where, c, kind) in enumerate(LAYERS):
    y = Y0 + i * STRIDE
    if kind == "focal":
        d.tone(X0, y, LW, LH, ACC, r=6, op="12", sw=1.4)
    else:
        d.box(X0, y, LW, LH, PAPER2, RULE, 1.0, 6)
    d.t(X0 + 16, y + 38, tag, 12, SOFT, MONO, "start")
    d.t(X0 + 64, y + 38, name, 15, INK, fam(name), "start", 600)
    d.t(X0 + LW - 112, y + 38, note, 13, MUTED, fam(note), "end")
    d.chip(X0 + LW - 56, y + 32, where, c if where == "WAR 안" else MUTED, 12)

# 왼쪽 방향 표지 대신 아래 줄에 읽는 방향을 둔다
d.legend(Y0 + STRIDE * len(LAYERS) + 4, [
    ("Java 하한을 정하는 층", ACC),
    ("WAR 안에 든 층", INFO),
    ("WAR 밖", MUTED),
])

out_path = pathlib.Path(__file__).resolve().parent.parent / "07-05.war-layers.svg"
d.save(str(out_path))
print("saved", out_path)
