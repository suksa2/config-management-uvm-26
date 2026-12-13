@echo off
setlocal
set "PYTHONPATH=%~dp0src"
python -m uvm26 %*
exit /b %errorlevel%
