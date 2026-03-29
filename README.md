# Week 8 – Prometheus & Grafana ile Basit İzleme

## Proje Yapısı
```
week_08_basic_homework/
├── app.py                  # FastAPI uygulaması
├── requirements.txt        # Python bağımlılıkları
├── Dockerfile              # Container yapılandırması
├── k8s/
│   ├── deployment.yaml     # Kubernetes Deployment
│   ├── service.yaml        # Kubernetes Service
│   └── servicemonitor.yaml # Prometheus ServiceMonitor
├── monitoring/
│   ├── queries.md          # PromQL sorguları
│   └── dashboard.json      # Grafana dashboard
└── README.md
```

## Kurulum

### 1. Docker Image Build
```bash
docker build -t week8-monitoring-app:latest .
```

### 2. Kubernetes Deploy
```bash
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/servicemonitor.yaml
```

### 3. Helm ile Prometheus Kur
```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
kubectl create namespace monitoring

helm install prometheus prometheus-community/prometheus \
  --namespace monitoring \
  --set server.persistentVolume.enabled=false \
  --set alertmanager.enabled=false \
  --set prometheus-pushgateway.enabled=false \
  --set prometheus-node-exporter.enabled=false \
  --set kube-state-metrics.enabled=false \
  --set server.image.repository=prom/prometheus \
  --set server.image.tag=v2.51.0 \
  --set configmapReload.prometheus.enabled=false
```

### 4. Helm ile Grafana Kur
```bash
helm repo add grafana https://grafana.github.io/helm-charts

helm install grafana grafana/grafana \
  --namespace monitoring \
  --set adminPassword="admin123" \
  --set persistence.enabled=false \
  --set resources.requests.memory="128Mi" \
  --set resources.limits.memory="256Mi"
```

### 5. Erişim
```bash
# Prometheus
kubectl port-forward -n monitoring svc/prometheus-server 9090:80

# Grafana
kubectl port-forward -n monitoring svc/grafana 3000:80
# admin / admin123
```

### 6. Uygulamayı Test Et
```bash
kubectl port-forward svc/week8-monitoring-app 8080:80

curl http://localhost:8080/
curl http://localhost:8080/status
curl http://localhost:8080/random
curl -X POST http://localhost:8080/echo \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello World"}'
curl http://localhost:8080/metrics
```

### 7. Grafana Dashboard Import

1. http://localhost:3000 → admin / admin123
2. Connections → Data Sources → Prometheus ekle
3. URL: http://prometheus-server.monitoring.svc.cluster.local
4. Dashboards → New → Import → dashboard.json yükle

## Metrikler

| Metrik | Tip | Açıklama |
|--------|-----|----------|
| `http_requests_total` | Counter | Endpoint ve metoda göre istek sayısı |
| `http_request_duration_seconds` | Histogram | İstek süresi |
| `random_number_generated` | Gauge | Son rastgele sayı |
| `application_info` | Info | Uygulama versiyonu |
