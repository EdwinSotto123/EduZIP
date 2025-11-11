@echo off
set PROJECT_ID=simplia-465814
set FUNCTION_NAME=agent-structure
set REGION=us-central1
set ENTRY_POINT=agent_structure

echo Deploying %FUNCTION_NAME%...

gcloud functions deploy %FUNCTION_NAME% ^
  --gen2 ^
  --runtime=python311 ^
  --region=%REGION% ^
  --source=. ^
  --entry-point=%ENTRY_POINT% ^
  --trigger-http ^
  --allow-unauthenticated ^
  --timeout=120s ^
  --memory=1GiB ^
  --set-env-vars PROJECT_ID=%PROJECT_ID%,REGION=%REGION%

pause

