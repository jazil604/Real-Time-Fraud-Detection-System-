# Real-Time Fraud Detection System using MLOps

A beginner-friendly MLOps project: synthetic transaction data -> Random Forest -> MLflow tracking -> FastAPI -> Docker -> Kubernetes -> Terraform -> Jenkins -> Prometheus/Grafana.

## Quick start (Windows PowerShell)
1. Extract this ZIP.
2. Open this folder in VS Code.
3. Open Terminal > New Terminal.
4. Run:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   python train.py
   uvicorn app:app --reload
   ```
5. Open http://127.0.0.1:8000/docs and test `/predict`.

Training creates `models/fraud_model.joblib` and logs an experiment to local MLflow (`mlruns/`). To view MLflow:
   ```powershell
   mlflow ui --host 127.0.0.1 --port 5001
   ```
   Open http://127.0.0.1:5001

## Test prediction
POST `/predict` JSON:
```json
{
  "amount": 250.0,
  "hour": 14,
  "distance_from_home": 2.5,
  "previous_failed_attempts": 0,
  "is_international": 0,
  "merchant_risk": 0.2
}
```

The training script creates a reproducible synthetic dataset for coursework/demo purposes. It is not real banking data and must not be used for real fraud decisions.

## Docker
```powershell
docker build -t fraud-detection-api:1.0 .
docker run --rm -p 8000:8000 fraud-detection-api:1.0
```

## Kubernetes (Minikube)
```powershell
minikube start
kubectl apply -f k8s/
kubectl get pods
kubectl get svc
kubectl port-forward service/fraud-api-service 8000:8000
```
Then open http://127.0.0.1:8000/docs

## Terraform
The Terraform configuration provisions a local Kubernetes namespace and deployment/service through the Kubernetes provider. Initialize/apply only after Minikube is running:
```powershell
cd terraform
terraform init
terraform plan
terraform apply
```

## Jenkins
`Jenkinsfile` contains a simple pipeline for install, train, and Docker build. Configure a Jenkins Pipeline job to use this repository. Docker must be available to the Jenkins agent.

## Monitoring
Prometheus scrapes the FastAPI `/metrics` endpoint. Grafana is configured with a Prometheus datasource. The included `docker-compose.yml` starts API, Prometheus and Grafana:
```powershell
docker compose up --build
```
API: http://localhost:8000/docs | Prometheus: http://localhost:9090 | Grafana: http://localhost:3000 (admin/admin)

## Notes
- Train once before running the API locally, or build the Docker image (Dockerfile trains during image build).
- Kubernetes image uses `imagePullPolicy: Never` for local Minikube. Build inside Minikube with:
  `minikube image build -t fraud-detection-api:1.0 .`
- This is an educational demonstration, not a production financial system.
