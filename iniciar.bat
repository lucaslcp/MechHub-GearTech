@echo off
rem Inicia o MechHub no Windows (dois cliques).
rem Na primeira vez: cria o ambiente .venv, instala as bibliotecas e cria o
rem atalho "MechHub" na Area de Trabalho. Se algo der errado, a janela fica
rem aberta mostrando o erro.
title MechHub
cd /d "%~dp0"
set "PY=.venv\Scripts\python.exe"
set "LIBS=import flask, flask_sqlalchemy, flask_login, sqlalchemy, numpy, pandas, plotly, reportlab"
set "VERSAO=import sys; sys.exit(sys.version_info < (3, 10))"

rem 1. Ambiente virtual: cria se nao existir; recria se estiver danificado ou
rem    se tiver sido criado com um Python antigo demais.
if not exist "%PY%" goto criar_venv
"%PY%" -c "%VERSAO%" >nul 2>&1 && goto checar_libs
echo O ambiente .venv esta danificado ou usa um Python antigo. Recriando...
rmdir /s /q .venv

:criar_venv
call :achar_python || goto sem_python
echo Criando o ambiente virtual (.venv) com: %BASE%
%BASE% -m venv .venv || goto erro_venv

rem 2. Bibliotecas: instala se faltar alguma.
:checar_libs
"%PY%" -c "%LIBS%" >nul 2>&1 && goto ligar
echo.
echo Instalando as bibliotecas (Flask, Pandas, Plotly, ReportLab...).
echo Precisa de internet e pode levar alguns minutos. NAO feche esta janela.
echo.
"%PY%" -m pip install --disable-pip-version-check -r requirements.txt || goto erro_pip
"%PY%" -c "%LIBS%" || goto erro_pip
"%PY%" criar_atalho.py

rem 3. Liga o servidor. O navegador abre sozinho quando ele estiver pronto.
:ligar
"%PY%" -c "import socket, sys; s = socket.socket(); s.settimeout(0.5); sys.exit(s.connect_ex(('127.0.0.1', 5000)) != 0)" >nul 2>&1
if not errorlevel 1 (
    echo O MechHub ja esta ligado. Abrindo o navegador...
    start "" http://127.0.0.1:5000
    exit /b 0
)
echo.
echo MechHub ligando em http://127.0.0.1:5000
echo Login: demo@mechhub.local  /  senha: mechhub123
echo O navegador abre sozinho em alguns segundos. Para desligar, feche esta janela.
echo.
set "MECHHUB_ABRIR_NAVEGADOR=1"
"%PY%" run.py
echo.
echo O servidor parou. Se apareceu um erro acima, tire uma foto desta janela.
pause
exit /b 1

:achar_python
set "BASE="
py -3 -c "%VERSAO%" >nul 2>&1 && set "BASE=py -3" && exit /b 0
python -c "%VERSAO%" >nul 2>&1 && set "BASE=python" && exit /b 0
exit /b 1

:sem_python
echo.
echo Nao encontrei o Python 3.10 ou mais novo neste computador.
echo Instale pelo site que vai abrir agora, marcando "Add python.exe to PATH"
echo na primeira tela, e depois de dois cliques em iniciar.bat de novo.
start "" https://www.python.org/downloads/
pause
exit /b 1

:erro_venv
echo.
echo Nao foi possivel criar o ambiente virtual (.venv).
pause
exit /b 1

:erro_pip
echo.
echo Nao foi possivel instalar as bibliotecas. Verifique a internet e
echo de dois cliques em iniciar.bat de novo (ele continua de onde parou).
pause
exit /b 1
