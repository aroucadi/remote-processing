# Google Cloud Platform & Cloud Run Setup Guide

This guide details the prerequisite setup, IAM permissions, and deployment workflows for executing containerized agent tasks and batch jobs via Google Cloud Run.

---

## 1. Project Initialization & API Enablement

Ensure the target Google Cloud project is configured and necessary APIs are active:

```bash
# 1. Set active project
gcloud config set project <PROJECT_ID>

# 2. Enable Vertex AI, Cloud Run, and Artifact Registry APIs
gcloud services enable \
  aiplatform.googleapis.com \
  run.googleapis.com \
  artifactregistry.googleapis.com \
  cloudbuild.googleapis.com
```

---

## 2. Service Account & IAM Role Configuration

For automated CI/CD runners or headless agent execution, create a dedicated service account:

```bash
# 1. Create service account
gcloud iam service-accounts create agent-remote-runner \
  --description="Service account for Antigravity remote task execution" \
  --display-name="Agent Remote Runner"

# 2. Grant Vertex AI user role
gcloud projects add-iam-policy-binding <PROJECT_ID> \
  --member="serviceAccount:agent-remote-runner@<PROJECT_ID>.iam.gserviceaccount.com" \
  --role="roles/aiplatform.user"

# 3. Grant Cloud Run Developer role
gcloud projects add-iam-policy-binding <PROJECT_ID> \
  --member="serviceAccount:agent-remote-runner@<PROJECT_ID>.iam.gserviceaccount.com" \
  --role="roles/run.developer"
```

---

## 3. Containerized Cloud Run Jobs

Cloud Run Jobs are optimal for batch tasks that run to completion:

### Job Definition (`job.yaml`)
```yaml
apiVersion: run.googleapis.com/v1
kind: Job
metadata:
  name: batch-code-audit
spec:
  template:
    spec:
      taskCount: 1
      template:
        spec:
          containers:
          - image: gcr.io/<PROJECT_ID>/audit-worker:latest
            resources:
              limits:
                memory: 2Gi
                cpu: 2
            env:
            - name: TASK_SCOPE
              value: "full-repo"
```

### Execution Commands
```bash
# Deploy job
gcloud run jobs replace job.yaml --region=europe-west1

# Execute job synchronously
gcloud run jobs execute batch-code-audit --region=europe-west1 --wait
```
