---
title: "Service·Ingress 접속 불가 진단 — 네 층 curl 과 Endpoints 로 원인 좁히기"
tags: [kubernetes, service, ingress, endpoints, troubleshooting, readiness, ingressclass, openshift]
status: draft
source:
  - https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/
  - https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/#container-probes
  - https://kubernetes.io/docs/concepts/services-networking/ingress/#ingress-class
  - https://kubernetes.io/docs/concepts/services-networking/service/
  - https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/
related:
  - ./01-01.Ingress%20TLS%C2%B7Secret%20%EA%B0%B1%EC%8B%A0.md
  - ../operations/%EB%AA%A8%EB%8B%88%ED%84%B0%EB%A7%81%20%EA%B0%9C%EC%9A%94%C2%B7%ED%8A%B8%EB%9F%AC%EB%B8%94%EC%8A%88%ED%8C%85%20%EB%A3%A8%ED%8B%B4.md
updated: "2026-12-04"
---

# Service·Ingress 진단

---

> Service 나 Ingress 로 접속이 안 될 때는 파드 안, 파드 IP, Service, Ingress 순서로 같은 요청을 던져 처음 실패하는 층을 찾고, 그 층의 확인 명령으로 원인을 가립니다. 설정 오류 다섯 가지를 시험 네임스페이스에서 일부러 내고 복구한 출력으로 이 순서를 보입니다.

## 학습 목표와 범위

> Service 나 Ingress 로 접속이 안 될 때 어느 층에서 끊겼는지 명령 몇 개로 가르고, 원인별 복구 명령까지 고르는 순서를 익힙니다. TLS 인증서, NetworkPolicy, DNS, 노드 장애는 다루지 않습니다.

1. 파드 안, 파드 IP, Service, Ingress 네 층에 curl 을 던져 처음 실패하는 층을 말할 수 있습니다.
2. Endpoints 가 비었는지 차 있는지를 보고 selector 불일치·readiness 실패와 targetPort 오류를 가를 수 있습니다.
3. Ingress 의 backend 이름·포트 오류와 IngressClass 누락을 `describe`·`get` 출력에서 짚고 복구할 수 있습니다.

Service 는 파드 묶음 앞에 고정 주소(ClusterIP)와 포트를 주는 리소스입니다. Ingress 는 클러스터 바깥의 HTTP 요청을 호스트 이름과 경로에 따라 Service 로 잇는 규칙입니다. 이 문서의 출력은 모두 직접 낸 장애의 기록입니다. 2026-12-04 에 Kubernetes 1.33.5 로 도는 OpenShift 시험 클러스터의 전용 네임스페이스에서 잰 값입니다.

OpenShift 는 Ingress 를 Route 로 바꿔 router 파드가 받습니다. 바깥 요청이 닿는 곳이 일반 쿠버네티스의 Ingress 컨트롤러와 다른 점입니다. 이 문서는 그 차이가 나는 자리마다 한 줄로 밝히고, 나머지는 일반 쿠버네티스 기준으로 씁니다. 노드 이름과 주소와 도메인은 `node-1`·`10.0.0.x`·`apps.example.com` 꼴로 바꿨습니다.

다루지 않는 경계가 있습니다.

- Ingress TLS 인증서와 Secret 교체는 [Ingress TLS와 Secret 갱신](./01-01.Ingress%20TLS%C2%B7Secret%20%EA%B0%B1%EC%8B%A0.md)이 맡습니다.
- 이벤트에서 시작해 로그와 리소스로 내려가는 일반 장애 진단은 [모니터링 개요와 트러블슈팅 루틴](../operations/%EB%AA%A8%EB%8B%88%ED%84%B0%EB%A7%81%20%EA%B0%9C%EC%9A%94%C2%B7%ED%8A%B8%EB%9F%AC%EB%B8%94%EC%8A%88%ED%8C%85%20%EB%A3%A8%ED%8B%B4.md)이 맡습니다.
- 네트워크 정책 차단, 클러스터 DNS 장애, 컨트롤러 파드 장애는 재현하지 않았습니다.



## 1. 네 층 curl 로 범위 좁히기

> 접속 불가의 원인은 네 층 가운데 하나에 있고, 같은 요청을 층마다 던지면 처음 실패하는 층이 범위를 정합니다. Service 층의 계기판은 Endpoints 입니다.

브라우저에 "안 열린다"만 보이면 원인이 넷 중 어디인지 알 수 없습니다. 앱이 죽었거나, 파드 사이 통신이 막혔거나, Service 가 파드를 못 찾거나, Ingress 가 요청을 못 넘기는 경우입니다. 네 층에 같은 요청을 한 번씩 던지면 이 넷이 갈립니다.

| 층 | 요청을 던지는 곳 | 통과하면 확인되는 것 | 처음 실패하면 의심할 곳 |
|---|---|---|---|
| 1. 파드 안 | 파드 안에서 `localhost:8080` | 앱이 포트에서 응답합니다 | 앱, 컨테이너 |
| 2. 파드 IP | 다른 파드에서 `파드IP:8080` | 파드 사이 네트워크 경로가 열려 있습니다 | 네트워크 정책, CNI |
| 3. Service | 다른 파드에서 `http://web/` | selector, Endpoints, targetPort 가 맞습니다 | Service 설정, readiness |
| 4. Ingress | 클러스터 바깥에서 호스트 이름으로 | Ingress 와 바깥 진입점이 맞습니다 | Ingress 설정, IngressClass |

### 시험 앱과 정상 기준선

시험 앱은 nginx 파드 둘을 띄우는 Deployment `web` 과 그 앞의 Service `web` 으로 이뤄집니다. 바깥 진입점은 Ingress `web` 이고, 요청은 `client` 파드에서 던집니다. 파드의 readiness 프로브는 `/tmp/ready` 파일이 있어야 통과하게 했습니다. 앱이 의존 서비스에 연결됐는지를 파일 하나로 흉내 낸 것입니다.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
spec:
  replicas: 2
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
        - name: nginx
          image: docker.io/nginxinc/nginx-unprivileged:1.27-alpine
          ports:
            - containerPort: 8080
          lifecycle:
            postStart:
              exec:
                command: ["sh", "-c", "touch /tmp/ready"]
          readinessProbe:
            exec:
              command: ["cat", "/tmp/ready"]
            periodSeconds: 3
            failureThreshold: 1
---
apiVersion: v1
kind: Service
metadata:
  name: web
spec:
  selector:
    app: web
  ports:
    - name: http
      port: 80
      targetPort: 8080
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: web
spec:
  ingressClassName: openshift-default
  rules:
    - host: web.apps.example.com
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: web
                port:
                  number: 80
---
apiVersion: v1
kind: Pod
metadata:
  name: client
  labels:
    role: client
spec:
  containers:
    - name: curl
      image: docker.io/nginxinc/nginx-unprivileged:1.27-alpine
      command: ["sleep", "7200"]
      securityContext:
        allowPrivilegeEscalation: false
        runAsNonRoot: true
        capabilities:
          drop: ["ALL"]
        seccompProfile:
          type: RuntimeDefault
```

Service 는 selector `app=web` 으로 파드를 고르고, 80 포트로 받은 요청을 파드의 8080 으로 넘깁니다. 이 상태에서 Endpoints 는 파드 둘의 IP 와 포트를 담고 있어야 합니다.

```bash
kubectl -n fault-lab-u5 get endpoints web
```

```bash
# 결과
Warning: v1 Endpoints is deprecated in v1.33+; use discovery.k8s.io/v1 EndpointSlice
NAME  ENDPOINTS                      AGE
web   10.0.0.12:8080,10.0.0.13:8080  11m
```

첫 줄 Warning 은 v1 Endpoints 가 1.33 이후 deprecated 이니 EndpointSlice 를 쓰라는 경고입니다. 같은 정보를 `kubectl get endpointslices` 로도 볼 수 있습니다.[^k8s-eps] 이 문서는 출력이 짧은 Endpoints 를 씁니다.

```bash
kubectl -n fault-lab-u5 get ingress web
# NAME  CLASS              HOSTS                 ADDRESS                          PORTS  AGE
# web   openshift-default  web.apps.example.com  router-default.apps.example.com  80     11m
```

Ingress 의 ADDRESS 에 router 이름이 보입니다. OpenShift 는 이 Ingress 를 Route 로 바꿔 router 에 등록하고 그 주소를 채웁니다.

정상일 때 네 층의 요청은 모두 200 을 돌려받습니다. 위에서 아래로 파드 안, 파드 IP, Service 이름, 바깥 호스트 이름 순서입니다.

```bash
kubectl -n fault-lab-u5 exec web-6bd7cd6885-6k5h8 -- curl -sS -m 3 -o /dev/null -w '%{http_code}\n' http://localhost:8080/
# 200
```

```bash
kubectl -n fault-lab-u5 exec client -- curl -sS -m 3 -o /dev/null -w '%{http_code}\n' http://10.0.0.12:8080/
# 200
```

```bash
kubectl -n fault-lab-u5 exec client -- curl -sS -m 3 -o /dev/null -w '%{http_code}\n' http://web/
# 200
```

바깥 요청은 DNS 가 호스트를 못 풀 수 있어서 `--resolve` 로 호스트 이름을 router 주소에 고정했습니다.

```bash
curl -sS -m 3 -o /dev/null -w '%{http_code}\n' --resolve web.apps.example.com:80:10.0.0.100 http://web.apps.example.com/
# 200
```

이 네 줄을 장애 앞뒤로 같은 순서로 돌리면 어느 층에서 처음 실패하는지가 바로 보입니다. 아래 다섯 절은 각 장애에서 이 네 줄이 어떻게 달라지는지와, 그 층의 원인을 어떻게 확인하는지를 차례로 보입니다.



## 2. selector 불일치

> Service 의 selector 가 파드 라벨과 맞지 않으면 Endpoints 가 비어 Service 층부터 실패합니다. 파드 IP 로는 계속 응답하므로 앱이 아니라 Service 설정을 봅니다.

### 증상과 실패한 층

Service 의 selector 를 파드에 없는 라벨로 바꿔 장애를 냅니다. selector 는 Service 가 어느 파드로 요청을 보낼지 고르는 라벨 조건입니다.

```bash
kubectl -n fault-lab-u5 patch svc web --type merge -p '{"spec":{"selector":{"app":"web-app"}}}'
# service/web patched
```

파드 안과 파드 IP 요청은 그대로 200 이고, Service 이름으로 던진 요청부터 연결이 거절됩니다. 바깥에서는 router 가 503 을 돌려줍니다.

```bash
kubectl -n fault-lab-u5 exec client -- curl -sS -m 3 -o /dev/null -w '%{http_code}\n' http://web/
```

```bash
# 결과
000
curl: (7) Failed to connect to web port 80 after 1 ms: Could not connect to server
command terminated with exit code 7
```

처음 실패한 층이 3번 Service 이므로 Endpoints 를 봅니다. 공식 문서는 ENDPOINTS 열이 `<none>` 이면 selector 가 파드의 라벨을 고르는지 먼저 보라고 안내합니다.[^k8s-debug-service]

### 원인 확인

```bash
kubectl -n fault-lab-u5 get endpoints web
```

```bash
# 결과
Warning: v1 Endpoints is deprecated in v1.33+; use discovery.k8s.io/v1 EndpointSlice
NAME  ENDPOINTS  AGE
web   <none>     11m
```

Endpoints 가 비었습니다. Service 가 쓰는 selector 와 파드가 가진 라벨을 나란히 놓고 대조합니다.

```bash
kubectl -n fault-lab-u5 get svc web -o jsonpath='{.spec.selector}{"\n"}'
# {"app":"web-app"}
```

```bash
kubectl -n fault-lab-u5 get pods --show-labels
```

```bash
# 결과
NAME                  READY  STATUS   RESTARTS  AGE  LABELS
client                1/1    Running  0         11m  role=client
web-6bd7cd6885-6k5h8  1/1    Running  0         11m  app=web,pod-template-hash=6bd7cd6885
web-6bd7cd6885-f4ws5  1/1    Running  0         11m  app=web,pod-template-hash=6bd7cd6885
```

Service 는 `app=web-app` 을 찾는데 파드의 라벨은 `app=web` 입니다. 라벨이 하나라도 다르면 Service 는 파드를 하나도 고르지 못합니다. `kubectl describe svc web` 의 Endpoints 줄도 이 버전에서는 `<none>` 이 아니라 빈 값으로 나옵니다.

### 복구와 확인

selector 를 파드 라벨에 맞춥니다. Endpoints 에 파드 둘이 다시 들어옵니다.

```bash
kubectl -n fault-lab-u5 patch svc web --type merge -p '{"spec":{"selector":{"app":"web"}}}'
# service/web patched
```

```bash
kubectl -n fault-lab-u5 get endpoints web
```

```bash
# 결과
Warning: v1 Endpoints is deprecated in v1.33+; use discovery.k8s.io/v1 EndpointSlice
NAME  ENDPOINTS                      AGE
web   10.0.0.12:8080,10.0.0.13:8080  11m
```

복구 직후 바깥 요청은 아직 503 일 수 있습니다. 이 클러스터에서는 복구 직후 503 이었고 몇 초 뒤 200 이 됐습니다.

```bash
curl -sS -m 3 -o /dev/null -w '%{http_code}\n' --resolve web.apps.example.com:80:10.0.0.100 http://web.apps.example.com/
# 503
```

router 가 새 Endpoints 를 반영한 뒤에 같은 요청을 다시 던지면 200 입니다.

```bash
curl -sS -m 3 -o /dev/null -w '%{http_code}\n' --resolve web.apps.example.com:80:10.0.0.100 http://web.apps.example.com/
# 200
```



## 3. targetPort 오류

> targetPort 가 파드가 실제로 듣는 포트와 다르면 Endpoints 는 차 있는데 연결이 거절됩니다. Endpoints 가 비었는지 찼는지가 selector 오류와 갈리는 지점입니다.

### 증상과 실패한 층

targetPort 는 Service 가 요청을 넘길 파드 쪽 포트입니다. 8080 을 9090 으로 바꿔 장애를 냅니다.

```bash
kubectl -n fault-lab-u5 patch svc web --type json -p '[{"op":"replace","path":"/spec/ports/0/targetPort","value":9090}]'
# service/web patched
```

Service 층 요청이 연결 거절로 실패하고 바깥은 503 입니다. selector 오류의 증상과 curl 출력이 같아서, 이 출력만으로는 둘을 가를 수 없습니다.

```bash
kubectl -n fault-lab-u5 exec client -- curl -sS -m 3 -o /dev/null -w '%{http_code}\n' http://web/
```

```bash
# 결과
000
curl: (7) Failed to connect to web port 80 after 1 ms: Could not connect to server
command terminated with exit code 7
```

### 원인 확인

Endpoints 를 보면 selector 오류와 갈립니다. 이번에는 비어 있지 않고 파드 IP 가 9090 과 함께 들어 있습니다.

```bash
kubectl -n fault-lab-u5 get endpoints web
```

```bash
# 결과
Warning: v1 Endpoints is deprecated in v1.33+; use discovery.k8s.io/v1 EndpointSlice
NAME  ENDPOINTS                      AGE
web   10.0.0.12:9090,10.0.0.13:9090  12m
```

Service 는 파드를 제대로 골랐고, 요청을 보낸 포트가 틀렸다는 뜻입니다.

공식 문서도 targetPort 가 파드가 쓰는 포트와 맞는지 확인하라고 안내합니다.[^k8s-debug-service] 파드 IP 의 9090 으로 직접 던지면 같은 거절이 납니다. 파드가 실제로 듣는 포트는 파드 안에서 [netstat](../../../../02_os/docs/cmd/net/netstat.md) 으로 확인합니다.

```bash
kubectl -n fault-lab-u5 exec client -- curl -sS -m 3 -o /dev/null -w '%{http_code}\n' http://10.0.0.12:9090/
```

```bash
# 결과
curl: (7) Failed to connect to000
 10.0.0.12 port 9090 after 1 ms: Could not connect to server
command terminated with exit code 7
```

```bash
kubectl -n fault-lab-u5 exec web-6bd7cd6885-6k5h8 -- netstat -ltn
```

```bash
# 결과
Active Internet connections (only servers)
Proto Recv-Q Send-Q Local Address           Foreign Address         State       
tcp        0      0 0.0.0.0:8080            0.0.0.0:*               LISTEN      
```

파드는 8080 에서만 듣고 있습니다. `kubectl describe svc web` 의 TargetPort 줄도 9090 으로 바뀌어 있습니다. Service 정의와 파드의 포트를 대조하면 원인이 보입니다.

```bash
kubectl -n fault-lab-u5 describe svc web
```

```bash
# 결과
Name:                     web
Namespace:                fault-lab-u5
Labels:                   <none>
Annotations:              <none>
Selector:                 app=web
Type:                     ClusterIP
IP Family Policy:         SingleStack
IP Families:              IPv4
IP:                       10.0.0.14
IPs:                      10.0.0.14
Port:                     http  80/TCP
TargetPort:               9090/TCP
Endpoints:                10.0.0.13:9090,10.0.0.12:9090
Session Affinity:         None
Internal Traffic Policy:  Cluster
Events:                   <none>
```

### 복구와 확인

targetPort 를 파드의 8080 으로 되돌립니다.

```bash
kubectl -n fault-lab-u5 patch svc web --type json -p '[{"op":"replace","path":"/spec/ports/0/targetPort","value":8080}]'
# service/web patched
```

```bash
kubectl -n fault-lab-u5 get endpoints web
```

```bash
# 결과
Warning: v1 Endpoints is deprecated in v1.33+; use discovery.k8s.io/v1 EndpointSlice
NAME  ENDPOINTS                      AGE
web   10.0.0.12:8080,10.0.0.13:8080  12m
```

Endpoints 의 포트가 8080 으로 돌아왔습니다.



## 4. readiness 실패

> readiness 프로브가 실패한 파드는 Running 이어도 Endpoints 의 NotReady 목록으로 밀려나 Service 가 요청을 보내지 않습니다. 파드 IP 로는 응답하므로 파드가 멀쩡해 보이는 것이 함정입니다.

### 증상과 실패한 층

readiness 프로브는 파드가 요청을 받을 준비가 됐는지 kubelet 이 주기적으로 묻는 검사입니다. 실패하면 EndpointSlice 컨트롤러가 그 파드의 IP 를 해당 Service 의 EndpointSlice 에서 뺍니다.[^k8s-probe] 두 파드의 `/tmp/ready` 를 지워 프로브를 실패시킵니다.

```bash
kubectl -n fault-lab-u5 exec web-6bd7cd6885-6k5h8 -- rm /tmp/ready

```

```bash
kubectl -n fault-lab-u5 exec web-6bd7cd6885-f4ws5 -- rm /tmp/ready

```

파드가 Running 인데 READY 가 0/1 입니다.

```bash
kubectl -n fault-lab-u5 get pods -l app=web
```

```bash
# 결과
NAME                  READY  STATUS   RESTARTS  AGE
web-6bd7cd6885-6k5h8  0/1    Running  0         12m
web-6bd7cd6885-f4ws5  0/1    Running  0         12m
```

### 원인 확인

Endpoints 는 이번에도 비었지만, 앞의 selector 오류와 달리 `<none>` 이 아니라 빈 칸으로 나옵니다.

```bash
kubectl -n fault-lab-u5 get endpoints web
```

```bash
# 결과
Warning: v1 Endpoints is deprecated in v1.33+; use discovery.k8s.io/v1 EndpointSlice
NAME  ENDPOINTS  AGE
web              12m
```

파드를 못 찾은 것이 아니라 찾고도 빼 놓았는지는 `describe` 의 NotReadyAddresses 가 보여 줍니다.

```bash
kubectl -n fault-lab-u5 describe endpoints web
```

```bash
# 결과
Warning: v1 Endpoints is deprecated in v1.33+; use discovery.k8s.io/v1 EndpointSlice
Name:         web
Namespace:    fault-lab-u5
Labels:       endpoints.kubernetes.io/managed-by=endpoint-controller
Annotations:  endpoints.kubernetes.io/last-change-trigger-time: 2026-12-04T04:00:24Z
Subsets:
  Addresses:          <none>
  NotReadyAddresses:  10.0.0.12,10.0.0.13
  Ports:
    Name  Port  Protocol
    ----  ----  --------
    http  8080  TCP

Events:  <none>
```

Addresses 는 비었고 NotReadyAddresses 에 파드 둘이 들어 있습니다. 실패한 이유는 파드의 이벤트에 남습니다.

```bash
kubectl -n fault-lab-u5 get events --field-selector involvedObject.name=web-6bd7cd6885-6k5h8,reason=Unhealthy
# LAST SEEN  TYPE     REASON     OBJECT                    MESSAGE
# 0s         Warning  Unhealthy  pod/web-6bd7cd6885-6k5h8  Readiness probe failed: cat: can't open '/tmp/ready': No such file or directory
```

이때 파드 IP 로 직접 던진 요청은 200 입니다. 앱은 살아 있고 프로브만 실패하므로, 파드 IP 층의 성공을 보고 "파드는 정상"이라고 결론 내리면 원인을 놓칩니다.

```bash
kubectl -n fault-lab-u5 exec client -- curl -sS -m 3 -o /dev/null -w '%{http_code}\n' http://10.0.0.12:8080/
# 200
```

### 복구와 확인

프로브가 통과하도록 파일을 되돌립니다. 실제 장애에서는 프로브가 가리키는 의존 서비스나 경로를 고치는 일이 이 단계입니다.

```bash
kubectl -n fault-lab-u5 exec web-6bd7cd6885-6k5h8 -- touch /tmp/ready

```

```bash
kubectl -n fault-lab-u5 exec web-6bd7cd6885-f4ws5 -- touch /tmp/ready

```

```bash
kubectl -n fault-lab-u5 get pods -l app=web
```

```bash
# 결과
NAME                  READY  STATUS   RESTARTS  AGE
web-6bd7cd6885-6k5h8  1/1    Running  0         12m
web-6bd7cd6885-f4ws5  1/1    Running  0         12m
```

READY 가 1/1 로 돌아왔고 Endpoints 도 파드 둘을 다시 담습니다.

```bash
kubectl -n fault-lab-u5 get endpoints web
```

```bash
# 결과
Warning: v1 Endpoints is deprecated in v1.33+; use discovery.k8s.io/v1 EndpointSlice
NAME  ENDPOINTS                      AGE
web   10.0.0.12:8080,10.0.0.13:8080  12m
```



## 5. Ingress backend 오류

> Ingress 가 가리키는 Service 이름이나 포트가 틀리면 Service 는 멀쩡한데 바깥에서만 실패합니다. 3번 층이 성공하고 4번 층만 실패하면 Ingress 를 봅니다.

### 증상과 실패한 층

Ingress 의 backend 는 요청을 넘길 Service 의 이름과 포트입니다. 먼저 Service 이름을 존재하지 않는 `web-svc` 로 바꿉니다.

```bash
kubectl -n fault-lab-u5 patch ingress web --type json -p '[{"op":"replace","path":"/spec/rules/0/http/paths/0/backend/service/name","value":"web-svc"}]'
# ingress.networking.k8s.io/web patched
```

Service 이름으로 던진 요청은 200 이고 바깥 요청만 503 입니다.

```bash
kubectl -n fault-lab-u5 exec client -- curl -sS -m 3 -o /dev/null -w '%{http_code}\n' http://web/
# 200
```

### 원인 확인

`describe ingress` 의 Backends 칸이 Service 를 찾지 못했다고 직접 알려 줍니다.

```bash
kubectl -n fault-lab-u5 describe ingress web
```

```bash
# 결과
Name:             web
Labels:           <none>
Namespace:        fault-lab-u5
Address:          
Ingress Class:    openshift-default
Default backend:  <default>
Rules:
  Host                                            Path  Backends
  ----                                            ----  --------
  web.apps.example.com  
                                                  /   web-svc:80 (<error: services "web-svc" not found>)
Annotations:                                      <none>
Events:                                           <none>
```

OpenShift 에서는 이때 Route 도 사라져 ADDRESS 가 비고 `get route` 가 비어 있습니다. 이유는 이벤트에 남습니다.

```bash
kubectl -n fault-lab-u5 get route
# No resources found in fault-lab-u5 namespace.
```

```bash
kubectl -n fault-lab-u5 get events --field-selector reason=IncompleteIngressToRouteRules
# LAST SEEN  TYPE    REASON                         OBJECT       MESSAGE
# 7s         Normal  IncompleteIngressToRouteRules  ingress/web  Incomplete ingress to route rules detected: Backend service "web-svc" not found at index 0, path index 0
```

### 포트 번호 오류

이번에는 Service 이름을 되돌리고 backend 포트를 Service 가 열지 않은 8080 으로 바꿉니다.

```bash
kubectl -n fault-lab-u5 patch ingress web --type json -p '[{"op":"replace","path":"/spec/rules/0/http/paths/0/backend/service/port/number","value":8080}]'
# ingress.networking.k8s.io/web patched
```

이름은 맞아도 포트가 Service 의 `ports` 에 없으면 Backends 칸의 괄호가 비어 연결 대상이 없다고 나옵니다.

```bash
kubectl -n fault-lab-u5 describe ingress web
```

```bash
# 결과
Name:             web
Labels:           <none>
Namespace:        fault-lab-u5
Address:          
Ingress Class:    openshift-default
Default backend:  <default>
Rules:
  Host                                            Path  Backends
  ----                                            ----  --------
  web.apps.example.com  
                                                  /   web:8080 ()
Annotations:                                      <none>
Events:                                           <none>
```

Service 가 여는 포트는 80 하나뿐입니다.

```bash
kubectl -n fault-lab-u5 get svc web -o jsonpath='{.spec.ports[*].port}{"\n"}'
# 80
```

### 복구와 확인

이름과 포트를 차례로 원래 값으로 되돌립니다. 포트를 되돌린 뒤 바깥 요청이 200 이고 Route 가 다시 생깁니다.

```bash
kubectl -n fault-lab-u5 patch ingress web --type json -p '[{"op":"replace","path":"/spec/rules/0/http/paths/0/backend/service/port/number","value":80}]'
# ingress.networking.k8s.io/web patched
```

```bash
kubectl -n fault-lab-u5 get route
# NAME       HOST/PORT             PATH  SERVICES  PORT  TERMINATION  WILDCARD
# web-gkcmp  web.apps.example.com  /     web       http               None
```



## 6. IngressClass 누락

> Ingress 의 클래스가 어떤 컨트롤러와도 맞지 않으면 아무도 그 Ingress 를 처리하지 않아 ADDRESS 가 비고 바깥만 실패합니다. Service 층 요청은 계속 성공합니다.

### 증상과 실패한 층

IngressClass 는 어느 컨트롤러가 이 Ingress 를 맡을지 가리키는 리소스입니다. 클래스를 지정하지 않은 Ingress 는 기본 클래스가 있어야 컨트롤러에 배정됩니다.[^k8s-ingress-class] 존재하지 않는 클래스 `nginx` 를 가리키는 새 Ingress 를 만듭니다.

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: web-class
spec:
  ingressClassName: nginx
  rules:
    - host: web-class.apps.example.com
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: web
                port:
                  number: 80
```

```bash
kubectl -n fault-lab-u5 apply -f manifests/ing-class.yaml
# ingress.networking.k8s.io/web-class created
```

Service 이름 요청은 계속 200 이고, 이 Ingress 의 호스트로 던진 바깥 요청만 503 입니다.

```bash
curl -sS -m 3 -o /dev/null -w '%{http_code}\n' --resolve web-class.apps.example.com:80:10.0.0.100 http://web-class.apps.example.com/
# 503
```

### 원인 확인

`get ingress` 의 CLASS 칸은 `nginx` 이고 ADDRESS 가 비어 있습니다. 처리해 준 컨트롤러가 없다는 신호입니다.

```bash
kubectl -n fault-lab-u5 get ingress
```

```bash
# 결과
NAME       CLASS              HOSTS                       ADDRESS                          PORTS  AGE
web        openshift-default  web.apps.example.com        router-default.apps.example.com  80     13m
web-class  nginx              web-class.apps.example.com                                   80     8s
```

클러스터에 있는 IngressClass 는 `openshift-default` 하나뿐이어서 `nginx` 를 맡을 컨트롤러가 없습니다.

```bash
kubectl get ingressclass
# NAME               CONTROLLER                     PARAMETERS                                       AGE
# openshift-default  openshift.io/ingress-to-route  IngressController.operator.openshift.io/default  142d
```

OpenShift 에서는 Route 도 이 호스트 몫이 생기지 않았습니다. 목록에는 정상 Ingress `web` 의 Route 만 있습니다.

```bash
kubectl -n fault-lab-u5 get route
# NAME       HOST/PORT             PATH  SERVICES  PORT  TERMINATION  WILDCARD
# web-gkcmp  web.apps.example.com  /     web       http               None
```

### 복구와 확인

클래스를 클러스터가 처리하는 `openshift-default` 로 고칩니다.

```bash
kubectl -n fault-lab-u5 patch ingress web-class --type merge -p '{"spec":{"ingressClassName":"openshift-default"}}'
# ingress.networking.k8s.io/web-class patched
```

```bash
kubectl -n fault-lab-u5 get ingress
```

```bash
# 결과
NAME       CLASS              HOSTS                       ADDRESS                          PORTS  AGE
web        openshift-default  web.apps.example.com        router-default.apps.example.com  80     13m
web-class  openshift-default  web-class.apps.example.com  router-default.apps.example.com  80     17s
```

ADDRESS 가 채워지고 바깥 요청이 200 으로 돌아옵니다.

```bash
curl -sS -m 3 -o /dev/null -w '%{http_code}\n' --resolve web-class.apps.example.com:80:10.0.0.100 http://web-class.apps.example.com/
# 200
```

OpenShift 에서 잰 동작이 둘 더 있습니다.

- 클래스를 아예 비운 Ingress 도 router 가 처리해 200 이 나왔습니다.
- 이미 Route 가 만들어진 Ingress 의 클래스를 `nginx` 로 고쳐도 Route 가 남아 200 이었습니다.

 공식 문서는 `ingressClassName` 을 생략하려면 기본 IngressClass 가 정의돼 있어야 한다고 안내합니다.[^k8s-ingress-class] 이 두 동작은 OpenShift 의 변환 방식에서 나온 결과입니다. 다른 컨트롤러에서 기대하면 안 되므로 새 Ingress 에는 `ingressClassName` 을 적는 쪽이 안전합니다.



## 7. 관련 실습

> 재현 절차는 이 문서의 매니페스트와 각 절의 명령이 전부이고, 별도 실습 저장소는 두지 않았습니다.

- 실습 코드: §1 의 매니페스트와 §6 의 Ingress 가 전부입니다.
- 실행 명령: 장애는 각 절의 `patch`·`exec` 명령으로 내고, 확인은 §1 의 네 층 요청과 `get endpoints` 로 합니다.
- 실제 결과: 다섯 장애 모두 낸 뒤 복구까지 마쳤고, 마지막에 파드 둘이 Running 1/1 이며 바깥 요청이 200 이었습니다.
- 결과 분석: 앞의 세 장애는 Service 층의 curl 출력이 같고 Endpoints 열이 가릅니다. Ingress 쪽 두 오류는 Service 층이 성공하는 것으로 갈립니다.



## 8. 검증과 복습

> 이 문서의 Phase 4 자답은 아직 하지 않았습니다.

- 다음 보완점: NetworkPolicy 가 2번 층을 막는 장애와 클러스터 DNS 장애는 재현하지 못했습니다. 이 둘을 더하면 네 층 표의 2번 층 의심 항목을 실측으로 채울 수 있습니다.



## 결정 치트시트

> 네 층 요청의 성공·실패 조합과 Endpoints 상태로 원인 범위가 정해집니다. 아래 표의 층 결과는 이 문서의 장애 재현에서 잰 값이고 200 은 성공, 000 은 연결 실패, 503 은 router 의 응답입니다.

| 장애 | 1. 파드 안 | 2. 파드 IP | 3. Service | 4. Ingress | Endpoints | 먼저 볼 명령 | 복구 |
|---|---|---|---|---|---|---|---|
| 정상 | 200 | 200 | 200 | 200 | 파드 IP:8080 | — | — |
| selector 불일치 | 200 | 200 | 000 | 503 | `<none>` | `get svc -o jsonpath` 와 `get pods --show-labels` | selector 를 파드 라벨에 맞춥니다 |
| targetPort 오류 | 200 | 200 | 000 | 503 | 파드 IP:9090 | `describe svc` 의 TargetPort 와 파드의 `netstat -ltn` | targetPort 를 파드 포트로 맞춥니다 |
| readiness 실패 | 200 | 200 | 000 | 503 | 빈 칸 | `describe endpoints` 의 NotReadyAddresses, 파드 이벤트 | 프로브가 가리키는 조건을 고칩니다 |
| backend 이름·포트 오류 | 200 | 200 | 200 | 503 | 파드 IP:8080 | `describe ingress` 의 Backends | Service 이름과 포트에 맞춥니다 |
| IngressClass 누락 | 200 | 200 | 200 | 503 | 파드 IP:8080 | `get ingress` 의 CLASS·ADDRESS, `get ingressclass` | 클러스터에 있는 클래스를 지정합니다 |



## 참고 자료

[^k8s-debug-service]: Debug Services, Kubernetes. <https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/>
[^k8s-probe]: Pod Lifecycle, container probes, Kubernetes. <https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/#container-probes>
[^k8s-ingress-class]: Ingress, Ingress class, Kubernetes. <https://kubernetes.io/docs/concepts/services-networking/ingress/#ingress-class>
[^k8s-eps]: EndpointSlices, Kubernetes. <https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/>

- [Ingress TLS와 Secret 갱신](./01-01.Ingress%20TLS%C2%B7Secret%20%EA%B0%B1%EC%8B%A0.md) — Ingress 인증서 교체 때 영향 경계를 가릅니다.
- [모니터링 개요와 트러블슈팅 루틴](../operations/%EB%AA%A8%EB%8B%88%ED%84%B0%EB%A7%81%20%EA%B0%9C%EC%9A%94%C2%B7%ED%8A%B8%EB%9F%AC%EB%B8%94%EC%8A%88%ED%8C%85%20%EB%A3%A8%ED%8B%B4.md) — 이벤트에서 리소스로 내려가는 일반 진단 순서입니다.
