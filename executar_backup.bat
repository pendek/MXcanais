@echo off
chcp 65001 >nul
title Backup e Restauração de Navegadores Windows

:: Verificar se Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python não encontrado! 
    echo.
    echo Por favor instale Python 3.7+ em: https://python.org/downloads
    echo Certifique-se de marcar "Add Python to PATH" durante a instalação
    echo.
    pause
    exit /b 1
)

:: Verificar se o script existe
if not exist "browser_backup_restore.py" (
    echo ❌ Arquivo browser_backup_restore.py não encontrado!
    echo.
    echo Certifique-se que este arquivo .bat está na mesma pasta do script Python
    echo.
    pause
    exit /b 1
)

:: Executar o script
echo 🚀 Iniciando Script de Backup de Navegadores...
echo.
python browser_backup_restore.py

:: Aguardar antes de fechar
echo.
echo ✅ Script finalizado. Pressione qualquer tecla para fechar...
pause >nul