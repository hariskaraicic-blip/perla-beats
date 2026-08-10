# AI Workflow

**Version:** 1.0.0
**Created:** 2026-08-01
**Category:** AI
**Golden Baseline:** v1.0+

---

## PURPOSE

Comprehensive AI/ML workflow for model development, deployment, and monitoring.

## INPUTS

- Project path
- Model type (LLM, classical ML, vision, audio)
- Data sources
- Compute resources

## OUTPUTS

- `ai-model-card.md` - Model documentation
- `ai-evaluation-report.md` - Evaluation results
- `ai-deployment-manifest.yaml` - Deployment config
- `ai-monitoring-dashboard.json` - Monitoring config

## PREREQUISITES

- Python 3.10+
- ML frameworks (PyTorch, TensorFlow, JAX)
- MLflow/Kubeflow for tracking
- GPU access (optional)

## STEPS

### Phase 1: Problem Definition
```yaml
# ai-problem-definition.yaml
problem_type: classification | regression | generation | embedding | ranking
domain: nlp | vision | audio | tabular | multimodal | reinforcement
data_sources:
  - source: internal-db
    schema: users, events
    volume: 10M rows
  - source: external-api
    schema: rest-api
    volume: 1M requests/day
constraints:
  latency: < 100ms p99
  throughput: 1000 req/s
  cost: < $0.01 per request
  privacy: pii-redaction required
success_criteria:
  accuracy: > 0.95
  latency_p99: < 100ms
  cost_per_request: < $0.01
```

### Phase 2: Data Preparation
```python
# data/prepare.py
import pandas as pd
from datasets import Dataset
from sklearn.model_selection import train_test_split

def prepare_data(config):
    # Load raw data
    df = pd.read_parquet(config.data_source)
    
    # Data validation
    assert df.isnull().sum().sum() == 0, "Missing values found"
    assert len(df) > 1000, "Insufficient data"
    
    # Feature engineering
    df = engineer_features(df)
    
    # Train/val/test split
    train, test = train_test_split(df, test_size=0.2, stratify=df.target)
    train, val = train_test_split(train, test_size=0.1, stratify=train.target)
    
    # Save splits
    train.to_parquet("data/train.parquet")
    val.to_parquet("data/val.parquet")
    test.to_parquet("data/test.parquet")
    
    # Log to MLflow
    mlflow.log_param("train_size", len(train))
    mlflow.log_param("val_size", len(val))
    mlflow.log_param("test_size", len(test))
```

### Phase 3: Model Training
```python
# train/train.py
import mlflow
import torch
from transformers import AutoModelForSequenceClassification, Trainer, TrainingArguments

def train_model(config):
    mlflow.set_experiment(config.experiment_name)
    
    with mlflow.start_run():
        # Log parameters
        mlflow.log_params(config.model_dump())
        
        # Model
        model = AutoModelForSequenceClassification.from_pretrained(
            config.model_name,
            num_labels=config.num_labels,
        )
        
        # Training args
        args = TrainingArguments(
            output_dir=f"./models/{config.run_name}",
            num_train_epochs=config.epochs,
            per_device_train_batch_size=config.batch_size,
            learning_rate=config.learning_rate,
            warmup_steps=config.warmup_steps,
            weight_decay=config.weight_decay,
            evaluation_strategy="steps",
            eval_steps=config.eval_steps,
            save_steps=config.save_steps,
            load_best_model_at_end=True,
            metric_for_best_model="eval_f1",
            greater_is_better=True,
            report_to="mlflow",
        )
        
        # Trainer
        trainer = Trainer(
            model=model,
            args=args,
            train_dataset=train_dataset,
            eval_dataset=val_dataset,
            compute_metrics=compute_metrics,
        )
        
        # Train
        trainer.train()
        
        # Log model
        mlflow.pytorch.log_model(model, "localhost:4000"model")
        
        return trainer.model
```

### Phase 4: Evaluation
```python
# eval/evaluate.py
from ragas import evaluate
from ragas.metrics import faithfulness, answer_relevancy, context_precision

async def evaluate_model(model, test_dataset, config):
    # Standard metrics
    metrics = model.evaluate(test_dataset)
    
    # RAG-specific (if applicable)
    if config.has_rag:
        rag_metrics = evaluate(
            test_dataset,
            metrics=[faithfulness, answer_relevancy, context_precision],
        )
    
    # Robustness tests
    robustness = adversarial_test(model, test_dataset)
    
    # Bias/fairness
    fairness = fairness_audit(model, test_dataset)
    
    # Compile report
    report = {
        "standard_metrics": metrics,
        "rag_metrics": rag_metrics if config.has_rag else None,
        "robustness": robustness,
        "fairness": fairness,
    }
    
    # Log to MLflow
    mlflow.log_metrics({f"test_{k}": v for k, v in metrics.items()})
    
    return report
```

### Phase 5: Model Card Generation
```python
# docs/generate_model_card.py
def generate_model_card(model, evaluation_report, config):
    card = f"""
# Model Card: {config.model_name}

## Model Details
- **Type:** {config.model_type}
- **Architecture:** {config.architecture}
- **Parameters:** {config.num_params:,}
- **License:** {config.license}
- **Version:** {config.version}

## Intended Use
- **Primary Use:** {config.intended_use}
- **Out of Scope:** {config.out_of_scope}
- **Languages:** {config.languages}

## Training Data
- **Dataset:** {config.dataset_name}
- **Size:** {config.dataset_size:,} samples
- **Preprocessing:** {config.preprocessing}
- **Splits:** Train {config.train_split}%, Val {config.val_split}%, Test {config.test_split}%

## Performance
| Metric | Train | Val | Test |
|--------|-------|-----|------|
| Accuracy | {train_acc:.4f} | {val_acc:.4f} | {test_acc:.4f} |
| F1 | {train_f1:.4f} | {val_f1:.4f} | {test_f1:.4f} |
| Latency (p99) | {latency_p99}ms | | |

## Limitations
{config.limitations}

## Ethical Considerations
{config.ethical_considerations}
"""
    return card
```

### Phase 6: Deployment
```yaml
# deployment/k8s-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{MODEL_NAME}}
spec:
  replicas: 3
  selector:
    matchLabels:
      app: {{MODEL_NAME}}
  template:
    spec:
      containers:
      - name: model-server
        image: {{REGISTRY}}/{{MODEL_NAME}}:{{VERSION}}
        ports:
        - containerPort: 8000
        resources:
          requests:
            memory: "2Gi"
            cpu: "1"
            nvidia.com/gpu: "1"
          limits:
            memory: "4Gi"
            cpu: "2"
            nvidia.com/gpu: "1"
        env:
        - name: MODEL_PATH
          value: /models/model.pt
        - name: BATCH_SIZE
          value: "32"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
        readinessProbe:
          httpGet:
            path: /ready
            port: 8000
          initialDelaySeconds: 10
---
apiVersion: v1
kind: Service
metadata:
  name: {{MODEL_NAME}}
spec:
  selector:
    app: {{MODEL_NAME}}
  ports:
  - port: 80
    targetPort: 8000
```

### Phase 7: Monitoring
```python
# monitoring/metrics.py
from prometheus_client import Counter, Histogram, Gauge

REQUEST_COUNT = Counter('model_requests_total', 'Total requests', ['model', 'endpoint', 'status'])
REQUEST_LATENCY = Histogram('model_latency_seconds', 'Request latency', ['model', 'endpoint'])
GPU_UTILIZATION = Gauge('gpu_utilization_percent', 'GPU utilization', ['model', 'gpu_id'])
MODEL_DRIFT = Gauge('model_drift_score', 'Data drift score', ['model', 'feature'])

# In model server
@monitoring_decorator
async def predict(request):
    start = time.time()
    try:
        result = await model.predict(request)
        REQUEST_COUNT.labels(model=MODEL_NAME, endpoint="/predict", status="success").inc()
        return result
    except Exception as e:
        REQUEST_COUNT.labels(model=MODEL_NAME, endpoint="/predict", status="error").inc()
        raise
    finally:
        REQUEST_LATENCY.labels(model=MODEL_NAME, endpoint="/predict").observe(time.time() - start)
```

## VALIDATION

- [ ] Model card generated
- [ ] Evaluation report complete
- [ ] Deployment manifests valid
- [ ] Monitoring configured
- [ ] Cost estimates documented

## FAILURE HANDLING

| Error | Recovery |
|-------|----------|
| Training OOM | Reduce batch size, gradient accumulation |
| Data drift detected | Retrain trigger |
| Model serving OOM | Reduce batch size, enable quantization |
| Latency spike | Scale replicas, check queue |

## COMPLETION CHECKLIST

- [ ] Problem defined
- [ ] Data prepared
- [ ] Model trained
- [ ] Evaluation complete
- [ ] Model card generated
- [ ] Deployment ready
- [ ] Monitoring configured

---

*Workflow v1.0 | Baseline: v1.0+*