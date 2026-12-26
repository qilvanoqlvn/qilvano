@echo off
title Qilvano Wallet
echo Qilvano Wallet is opening. Keep this window open.
cd /d "%~dp0"
wsl -d Ubuntu-24.04 -u qilvano -- bash scripts/qilvano.sh wallet
if errorlevel 1 pause
