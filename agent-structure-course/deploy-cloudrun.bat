@echo off
REM Deploy agent-structure-course a Cloud Run

set PROJECT_ID=simplia-465814
set SERVICE_NAME=agent-structure
set REGION=us-central1
set IMAGE=gcr.io/%PROJECT_ID%/%SERVICE_NAME%:latest

echo ========================================
echo  Deploying %SERVICE_NAME% to Cloud Run
echo ========================================

REM Build image con Cloud Build desde la raíz de eduzip-agents
cd ..
gcloud builds submit --tag %IMAGE% ^
  --project=%PROJECT_ID% ^
  --config=agent-structure-course/cloudbuild.yaml

REM Deploy a Cloud Run
gcloud run deploy %SERVICE_NAME% ^
  --image %IMAGE% ^
  --region=%REGION% ^
  --platform=managed ^
  --allow-unauthenticated ^
  --memory=2Gi ^
  --timeout=300s ^
  --set-env-vars PROJECT_ID=%PROJECT_ID%,REGION=%REGION%

echo.
echo Deployment complete!
echo Get URL with:
echo gcloud run services describe %SERVICE_NAME% --region=%REGION% --format="value(status.url)"

pause

