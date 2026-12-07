#!/bin/bash
# 在已登入的 Cloud Shell 執行；新增雲端部署存取權，須先確認授權。
set -euo pipefail
test "${1:-}" = --apply || { echo '請先審查本檔與 README，再使用 --apply'; exit 2; }
project=actual-budget-516601
number=$(gcloud projects describe "$project" --format='value(projectNumber)')
account="etf-monitor-deploy@${project}.iam.gserviceaccount.com"
pool=etf-monitor-github
provider=main
gcloud services enable iam.googleapis.com iamcredentials.googleapis.com sts.googleapis.com iap.googleapis.com --project="$project"
if ! gcloud iam service-accounts describe "$account" --project="$project" >/dev/null 2>&1; then
  gcloud iam service-accounts create etf-monitor-deploy --project="$project" --display-name='ETF main VM deployment'
fi
if ! gcloud iam workload-identity-pools describe "$pool" --project="$project" --location=global >/dev/null 2>&1; then
  gcloud iam workload-identity-pools create "$pool" --project="$project" --location=global --display-name='ETF GitHub main'
fi
condition="assertion.repository_id == '1483211697' && assertion.ref == 'refs/heads/main' && assertion.workflow_ref == 'Lorin1470/etf-monitor/.github/workflows/vm.yml@refs/heads/main' && assertion.event_name in ['push', 'workflow_dispatch']"
if gcloud iam workload-identity-pools providers describe "$provider" --project="$project" --location=global --workload-identity-pool="$pool" >/dev/null 2>&1; then
  gcloud iam workload-identity-pools providers update-oidc "$provider" --project="$project" --location=global --workload-identity-pool="$pool" \
    --issuer-uri=https://token.actions.githubusercontent.com --attribute-mapping=google.subject=assertion.sub,attribute.repository_id=assertion.repository_id --attribute-condition="$condition"
else
  gcloud iam workload-identity-pools providers create-oidc "$provider" --project="$project" --location=global --workload-identity-pool="$pool" \
    --issuer-uri=https://token.actions.githubusercontent.com --attribute-mapping=google.subject=assertion.sub,attribute.repository_id=assertion.repository_id --attribute-condition="$condition"
fi
gcloud iam service-accounts add-iam-policy-binding "$account" --project="$project" --role=roles/iam.workloadIdentityUser \
  --member="principalSet://iam.googleapis.com/projects/${number}/locations/global/workloadIdentityPools/${pool}/attribute.repository_id/1483211697" >/dev/null
permissions=compute.instances.get,compute.instances.setMetadata,compute.projects.get,compute.zoneOperations.get
if gcloud iam roles describe etfVmDeployer --project="$project" >/dev/null 2>&1; then
  gcloud iam roles update etfVmDeployer --project="$project" --permissions="$permissions" --stage=GA >/dev/null
else
  gcloud iam roles create etfVmDeployer --project="$project" --title='ETF VM deployment' --permissions="$permissions" --stage=GA >/dev/null
fi
gcloud projects add-iam-policy-binding "$project" --member="serviceAccount:$account" --role="projects/$project/roles/etfVmDeployer" \
  --condition="expression=resource.type != 'compute.googleapis.com/Instance' || resource.name == 'projects/$project/zones/us-west1-b/instances/etf-monitor-demo',title=etf-vm-only" >/dev/null
gcloud projects add-iam-policy-binding "$project" --member="serviceAccount:$account" --role=roles/iap.tunnelResourceAccessor \
  --condition="expression=destination.ip == '10.50.0.2' && destination.port == 22,title=etf-iap-ssh-only" >/dev/null
printf 'GCP_WIF_PROVIDER=projects/%s/locations/global/workloadIdentityPools/%s/providers/%s\n' "$number" "$pool" "$provider"
printf 'GCP_DEPLOY_SERVICE_ACCOUNT=%s\n' "$account"
