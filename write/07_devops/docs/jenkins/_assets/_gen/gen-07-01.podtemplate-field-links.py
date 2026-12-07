# 07-01 §3 JCasC PodTemplate · Jenkinsfile · 생성된 Pod 가 어느 필드로 이어지는지 — 매니페스트를 보이는 필드 연결도.
# 본문: Jenkinsfile 의 agent { label } 이 PodTemplate label 을 찾고, container('maven') 이 Pod 의 containers[].name 을 찾는다.
#       Kubernetes Plugin 은 PodTemplate 의 label·containers[].name 으로 Pod 를 만들고(점선), Pod 안에서
#       volumeMounts[].name 은 volumes[].name 을 찾는다. 화살표는 찾는 쪽 -> 찾아지는 쪽(실선=참조) 또는 만드는 쪽 -> 만들어진 쪽(점선=생성).
# 값 출처: kubernetes-plugin 태그 4560.vc25b_83890c34 (https://github.com/jenkinsci/kubernetes-plugin/blob/4560.vc25b_83890c34/…)
#   값                                                    | 출처(경로#줄)
#   JCasC 구조 jenkins.clouds[].kubernetes.templates[]    | src/test/resources/org/csanchez/jenkins/plugins/kubernetes/casc/configuration-as-code.yaml#L1-L11, #L26-L44
#   command "sleep" / args "99d", image maven:3.9.9-…-21   | README.md#L215, #L512, #L681-L682
#   기본 에이전트 컨테이너 이름 jnlp                         | src/main/java/org/csanchez/jenkins/plugins/kubernetes/KubernetesCloud.java#L111, README.md#L92, #L194
#   jnlp 기본 이미지 jenkins/inbound-agent:3391.va_37fa_a_305d6d-1-jdk25 | src/main/resources/org/csanchez/jenkins/plugins/kubernetes/Dockerfile#L1, PodTemplateBuilder.java#L125
#   Pod 라벨 jenkins/label (= sanitize(label))              | PodTemplate.java#L80, #L495-L501, PodTemplateBuilder.java#L227-L231
#   Pod 라벨 jenkins: slave (기본 podLabels)                 | KubernetesCloud.java#L114, #L559, PodTemplateBuilderTest.java#L256
#   환경 변수 JENKINS_URL·JENKINS_SECRET·JENKINS_AGENT_NAME·JENKINS_AGENT_WORKDIR | PodTemplateBuilder.java#L473-L492
#   워크스페이스 볼륨 이름 workspace-volume, 기본 emptyDir    | PodTemplateBuilder.java#L95, #L212, volumes/workspace/WorkspaceVolume.java#L46-L48
#   마운트 경로 /home/jenkins/agent, 두 컨테이너가 같은 마운트   | ContainerTemplate.java#L31, PodTemplateBuilder.java#L596-L607, PodTemplateBuilderTest.java#L261-L282
# 줄이거나 뺀 것(값을 바꾸지 않는다):
#   - Pod 상자는 연결 부분만 둔다. jenkins/label-digest·kubernetes.jenkins.io/controller 라벨, 이름·namespace, jnlp 의
#     나머지 환경 변수(JENKINS_NAME·REMOTING_OPTS 등)와 resources 는 뺐다. env 항목은 이름만 적고 value 는 뺐다.
#   - 컨테이너 순서는 플러그인이 HashMap 으로 만들어 정해져 있지 않다. 읽기 좋게 maven, jnlp 순으로 놓았다.
#   - JCasC 는 workspaceVolume 을 두지 않았다(기본값이 emptyDir 이라 Pod 쪽 workspace-volume 이 그대로 생긴다).
#   - 라벨·이미지 값은 공개 예시 값이다(label maven-build, name maven-pod).
#   - 실제 Jenkins 를 띄워 본 값이 아니라 플러그인 소스 기준으로 구성했다.
# 타입 스펙: type-er — 엔티티(리소스)·필드·관계(이름·라벨 참조). 선마다 색 하나, 양 끝 필드에 같은 색 테두리.
"""07-01 PodTemplate 필드 연결도 — 도식 생성기.

실행: cd ~/runners-high/write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-01.podtemplate-field-links.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, ACC, OK, WARN, INFO, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO  # noqa: E402

# ---- 필드 쌍 강조 스타일 (kubernetes-in-action 09-04 secret 생성기와 같은 값) ----
HL_INSET = 8
TEXT_X = 20
ROW = 22
HL_H = ROW - 4
HEAD = ROW + 10
BOT = 11
HL_SW = 1.0
HL_STROKE_MIX = 0.55
HL_FILL_ALPHA = "18"
ARROW_SW = 1.4
FS, CW = 11, 6.6


def mix(c, bg, t):
    a = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02X}" for x, y in zip(a, b))


C_LAB, C_CTR, C_VOL = (mix(c, PAPER2, HL_STROKE_MIX) for c in (INFO, OK, WARN))

JCASC = """
jenkins:
  clouds:
  - kubernetes:
      name: "kubernetes"
      templates:
      - name: "maven-pod"
        label: "maven-build"
        containers:
        - name: "maven"
          image: "maven:3.9.9-eclipse-temurin-21"
          command: "sleep"
          args: "99d"
"""
JENKINSFILE = """
pipeline {
  agent { label 'maven-build' }
  stages {
    stage('build') {
      steps {
        container('maven') {
          sh 'mvn -v'
        }
      }
    }
  }
}
"""
POD = """
apiVersion: v1
kind: Pod
metadata:
  labels:
    jenkins: slave
    jenkins/label: maven-build
spec:
  containers:
  - name: maven
    image: maven:3.9.9-eclipse-temurin-21
    command: ["sleep"]
    args: ["99d"]
    workingDir: /home/jenkins/agent
    volumeMounts:
    - name: workspace-volume
      mountPath: /home/jenkins/agent
  - name: jnlp
    image: jenkins/inbound-agent:3391.va_37fa_a_305d6d-1-jdk25
    env:
    - name: JENKINS_URL
    - name: JENKINS_SECRET
    - name: JENKINS_AGENT_NAME
    - name: JENKINS_AGENT_WORKDIR
    volumeMounts:
    - name: workspace-volume
      mountPath: /home/jenkins/agent
  volumes:
  - name: workspace-volume
    emptyDir: {}
"""


def lines(yaml):
    return yaml.strip("\n").split("\n")


def find(yaml, text, nth=1):
    """text 를 포함하는 nth 번째 행 번호(1부터). 행 번호를 손으로 세지 않으려고 쓴다."""
    hits = [i for i, r in enumerate(lines(yaml), 1) if text in r]
    assert len(hits) >= nth, (text, hits)
    return hits[nth - 1]


def width(yaml, kind):
    w = max(len(r) for r in lines(yaml)) * CW
    return int(max(w, len(kind) * 7.4) + 2 * TEXT_X)


def box_h(yaml):
    return HEAD + len(lines(yaml)) * ROW + BOT


def rc(by, n):
    return by + HEAD + (n - 1) * ROW + ROW // 2


# ---- 레이아웃부터 정한다 ----
LX, PY = 40, 110
JW = width(JCASC, "JCasC · PodTemplate")
FW = width(JENKINSFILE, "Jenkinsfile")
LW = max(JW, FW)
JH, FH, PH = box_h(JCASC), box_h(JENKINSFILE), box_h(POD)
JY = PY
FY = JY + JH + 50
PX = LX + LW + 100
PW = width(POD, "Pod · 플러그인이 만든 명세")
W = PX + PW + 45
H = max(FY + FH, PY + PH) + 100

# 상자 높이 상수 = 실제 행 수 (행을 더하거나 빼면 여기서 걸린다)
assert len(lines(JCASC)) == 12 and len(lines(JENKINSFILE)) == 12 and len(lines(POD)) == 29, \
    (len(lines(JCASC)), len(lines(JENKINSFILE)), len(lines(POD)))
assert (JH, FH, PH) == (HEAD + 12 * ROW + BOT, HEAD + 12 * ROW + BOT, HEAD + 29 * ROW + BOT)

d = D(W, H, "JENKINS · 07-01 §3",
      "Jenkinsfile 의 이름이 PodTemplate 과 Pod 에 닿는 필드",
      "Jenkinsfile 의 label 과 container 이름이 JCasC PodTemplate 의 필드를 찾고, Kubernetes Plugin 이 만든 Pod 명세의 "
      "라벨·컨테이너 이름·볼륨 이름으로 이어지는 필드 연결도. 같은 색 테두리가 한 쌍이고 실선은 찾는 쪽에서 찾아지는 쪽, 점선은 만드는 쪽에서 만들어진 쪽으로 향한다.",
      "같은 색 테두리가 한 쌍입니다. 실선은 찾는 쪽에서 찾아지는 쪽으로, 점선은 PodTemplate 에서 만들어진 Pod 로 향합니다")

MK = {}
for _c, _n in ((C_LAB, "lab"), (C_CTR, "ctr"), (C_VOL, "vol")):
    MK[_c] = "p_" + _n
    d.o.insert(d.o.index("</defs>"), f'<marker id="p_{_n}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6.5" markerHeight="6.5" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="{_c}"/></marker>')


def hl(bx, cy, bw, col):
    d.o.append(f'<rect x="{bx + HL_INSET}" y="{cy - HL_H / 2}" width="{bw - 2 * HL_INSET}" height="{HL_H}" rx="3" fill="{col}{HL_FILL_ALPHA}" stroke="{col}" stroke-width="{HL_SW}"/>')


def res(bx, by, bw, kind, yaml, marks):
    d.box(bx, by, bw, box_h(yaml), PAPER2, RULE, 1.0, 6)
    d.t(bx + TEXT_X, by + 21, kind, 12, INK, MONO, "start", 600)
    for n, txt in enumerate(lines(yaml), 1):
        cy = rc(by, n)
        col = marks.get(n)
        if col:
            hl(bx, cy, bw, col)
        ind = len(txt) - len(txt.lstrip())
        d.t(round(bx + TEXT_X + ind * CW, 1), cy + 4, txt.lstrip(), FS, INK if col else MUTED, MONO, "start")


def link(pts, col, dash=None):
    d.arrow(pts, col, MK[col], ARROW_SW, dash)


# 행 번호
j_lab, j_ctr = find(JCASC, 'label:'), find(JCASC, 'name: "maven"')
f_lab, f_ctr = find(JENKINSFILE, "label 'maven-build'"), find(JENKINSFILE, "container('maven')")
p_lab, p_ctr = find(POD, "jenkins/label:"), find(POD, "name: maven")
p_mnt = [find(POD, "name: workspace-volume", 1), find(POD, "name: workspace-volume", 2)]
p_vol = find(POD, "name: workspace-volume", 3)

res(LX, JY, LW, "JCasC · PodTemplate", JCASC, {j_lab: C_LAB, j_ctr: C_CTR})
res(LX, FY, LW, "Jenkinsfile", JENKINSFILE, {f_lab: C_LAB, f_ctr: C_CTR})
res(PX, PY, PW, "Pod · 플러그인이 만든 명세", POD,
    {p_lab: C_LAB, p_ctr: C_CTR, p_mnt[0]: C_VOL, p_mnt[1]: C_VOL, p_vol: C_VOL})

LR = LX + LW          # 왼쪽 열 오른쪽 가장자리
X2, X3, X4 = LR + 25, LR + 50, LR + 75
assert LR + 90 < PX
PR = PX + PW

# 찾는 쪽 -> 찾아지는 쪽 (실선)
# ① Jenkinsfile label -> PodTemplate label. 왼쪽 여백으로 돌아 올라간다.
link([(LX + HL_INSET, rc(FY, f_lab)), (LX - 18, rc(FY, f_lab)), (LX - 18, rc(JY, j_lab)), (LX + HL_INSET - 2, rc(JY, j_lab))], C_LAB)
# ② Jenkinsfile container('maven') -> Pod containers[].name
link([(LR - HL_INSET, rc(FY, f_ctr)), (X4, rc(FY, f_ctr)), (X4, rc(PY, p_ctr)), (PX + HL_INSET - 2, rc(PY, p_ctr))], C_CTR)
# ③ Pod volumeMounts[].name -> volumes[].name. 오른쪽 여백으로 돌아 내려간다.
link([(PR - HL_INSET, rc(PY, p_mnt[0])), (PR + 18, rc(PY, p_mnt[0])), (PR + 18, rc(PY, p_vol)), (PR - HL_INSET + 2, rc(PY, p_vol))], C_VOL)
link([(PR - HL_INSET, rc(PY, p_mnt[1])), (PR + 18, rc(PY, p_mnt[1])), (PR + 18, rc(PY, p_vol)), (PR - HL_INSET + 2, rc(PY, p_vol))], C_VOL)
# 만드는 쪽 -> 만들어진 쪽 (점선)
# ④ PodTemplate label -> Pod metadata.labels.jenkins/label
link([(LR - HL_INSET, rc(JY, j_lab)), (X2, rc(JY, j_lab)), (X2, rc(PY, p_lab)), (PX + HL_INSET - 2, rc(PY, p_lab))], C_LAB, "4 4")
# ⑤ PodTemplate containers[].name -> Pod containers[].name
link([(LR - HL_INSET, rc(JY, j_ctr)), (X3, rc(JY, j_ctr)), (X3, rc(PY, p_ctr)), (PX + HL_INSET - 2, rc(PY, p_ctr))], C_CTR, "4 4")

# 범례: 색 = 필드 쌍, 선 모양 = 방향의 뜻
LY = H - 50
d.legend(LY, [("라벨", C_LAB), ("컨테이너 이름", C_CTR), ("볼륨 이름", C_VOL)])
SX = 100 + (44 + 2 * 13) + (44 + 7 * 13) + (44 + 5 * 13) + 30
for k, (lab, dash) in enumerate((("실선 · 참조", None), ("점선 · 생성", "4 4"))):
    x0 = SX + k * 150
    d.arrow([(x0, LY + 18), (x0 + 30, LY + 18)], MUTED, "ar", ARROW_SW, dash)
    d.t(x0 + 40, LY + 22, lab, 11, MUTED, KR, "start")

out_path = pathlib.Path(__file__).resolve().parent.parent / "07-01.podtemplate-field-links.svg"
d.save(str(out_path))
print("saved", out_path, W, H)
