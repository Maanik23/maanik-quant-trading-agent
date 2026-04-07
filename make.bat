@echo off
REM Windows shim for the Makefile targets. Usage: make <target>
REM Example: make install   ^|   make test   ^|   make validate   ^|   make run

set PY=.venv\Scripts\python.exe
set PIP=.venv\Scripts\pip.exe

if "%1"=="" goto help
if "%1"=="help" goto help
if "%1"=="venv" goto venv
if "%1"=="install" goto install
if "%1"=="lint" goto lint
if "%1"=="format" goto format
if "%1"=="test" goto test
if "%1"=="validate" goto validate
if "%1"=="run" goto run
if "%1"=="docker-build" goto docker-build
if "%1"=="docker-run" goto docker-run
if "%1"=="sync-upstream" goto sync-upstream
goto help

:help
echo Targets:
echo   venv          Create .venv ^(Python 3.12+^)
echo   install       Install pinned dependencies into .venv
echo   lint          Run ruff lint + format check
echo   format        Auto-fix lint and format
echo   test          Run pytest smoke suite
echo   validate      Validate .env without making network calls
echo   run           Start the agent ^(uses .env^)
echo   docker-build  Build the Docker image
echo   docker-run    Run the Docker image with .env
echo   sync-upstream Pull latest changes from upstream
goto :eof

:venv
python -m venv .venv
goto :eof

:install
%PIP% install --upgrade pip
%PIP% install -r requirements.txt
%PIP% install ruff pytest pip-audit pre-commit
%PY% -m pre_commit install
goto :eof

:lint
%PY% -m ruff check .
%PY% -m ruff format --check .
goto :eof

:format
%PY% -m ruff check --fix .
%PY% -m ruff format .
goto :eof

:test
%PY% -m pytest -q
goto :eof

:validate
%PY% scripts/validate_env.py
goto :eof

:run
%PY% scripts/validate_env.py || exit /b 1
%PY% src/main.py
goto :eof

:docker-build
docker build -t hyperliquid-trading-agent:local .
goto :eof

:docker-run
docker run --rm --env-file .env -p 3000:3000 hyperliquid-trading-agent:local
goto :eof

:sync-upstream
git fetch upstream
git merge upstream/master
goto :eof
