@echo off
cd /d "%~dp0"
start "" "http://127.0.0.1:8423/rig-v2"
set BILLU_PORT=8423
node scripts\preview.mjs
