@echo off
cd /d "%~dp0"
start "" "http://127.0.0.1:8421/"
node scripts\preview.mjs

