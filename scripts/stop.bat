@echo off
echo Closing local ResolveIQ development servers...
for %%P in (8000 5173) do (
  for /f "tokens=5" %%A in ('netstat -ano ^| findstr :%%P ^| findstr LISTENING') do taskkill /PID %%A /T /F >nul 2>nul
)
echo ResolveIQ local servers stopped.
pause
