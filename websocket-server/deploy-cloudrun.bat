@echo off
REM Deploy websocket-server a Cloud Run

set PROJECT_ID=simplia-465814
set SERVICE_NAME=websocket-server
set REGION=us-central1
set IMAGE=gcr.io/%PROJECT_ID%/%SERVICE_NAME%:latest

echo ========================================
echo  Deploying %SERVICE_NAME% to Cloud Run
echo ========================================

REM Build image con Cloud Build desde la raíz de eduzip-agents
cd ..
gcloud builds submit --tag %IMAGE% ^
  --project=%PROJECT_ID% ^
  --config=websocket-server/cloudbuild.yaml

REM Deploy a Cloud Run
gcloud run deploy %SERVICE_NAME% ^
  --image %IMAGE% ^
  --region=%REGION% ^
  --platform=managed ^
  --allow-unauthenticated ^
  --memory=2Gi ^
  --timeout=540s ^
  --set-env-vars PROJECT_ID=%PROJECT_ID%,REGION=%REGION%,BUCKET_NAME=mi-bucket-eduzip

echo.
echo Deployment complete!
echo Get URL with:
echo gcloud run services describe %SERVICE_NAME% --region=%REGION% --format="value(status.url)"

echo.
echo IMPORTANT: Configure Twilio environment variables:
echo   TWILIO_ACCOUNT_SID
echo   TWILIO_AUTH_TOKEN
echo   TWILIO_WHATSAPP_FROM
echo.
echo Also configure agent URLs:
echo   AGENT_STRUCTURE_URL
echo   AGENT_IMAGE_URL
echo   AGENT_CONTENT_URL
echo   AGENT_QUIZ_URL
echo.

pause

