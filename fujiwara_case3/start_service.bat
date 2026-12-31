@echo off
setlocal enabledelayedexpansion

rem ============================================================
rem  服务启动脚本
rem  启动前检查端口占用，若端口被占用则结束占用进程后再启动
rem  用法：start_service.bat [端口号]    默认端口 8000
rem ============================================================

set "PORT=8000"
set "HOST=127.0.0.1"
if not "%~1"=="" set "PORT=%~1"

cd /d "%~dp0"

echo ============================================================
echo   NEXTY 销售 / 采购 / 库存管理系统 - 启动服务
echo   访问地址: http://%HOST%:%PORT%
echo ============================================================

where python >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 python 命令，请先将 Python 加入 PATH。
    pause
    exit /b 1
)

rem ---------- 步骤 1：检查并释放端口 ----------
call :kill_port_owner %PORT%
if defined KILL_FAILED (
    echo [错误] 结束占用进程失败，请以管理员身份重新运行本脚本。
    pause
    exit /b 1
)

if defined PID_LIST (
    echo [信息] 已结束占用端口 %PORT% 的进程 PID:!PID_LIST!
    echo [信息] 等待端口释放...
    for /l %%i in (1,1,10) do (
        call :get_port_pid %PORT%
        if not defined PORT_PID goto :port_free
        >nul timeout /t 1 /nobreak
    )
    echo [错误] 端口 %PORT% 仍被占用，启动中止。
    pause
    exit /b 1
)

:port_free
echo [信息] 端口 %PORT% 空闲，正在启动服务...

rem ---------- 步骤 2：启动服务 ----------
python -m uvicorn backend.main:app --host %HOST% --port %PORT%

echo.
echo [信息] 服务已停止，退出码 %ERRORLEVEL%
pause
exit /b %ERRORLEVEL%

rem ---------- 子过程：查询监听指定端口的 PID ----------
:get_port_pid
set "PORT_PID="
for /f "tokens=5" %%a in ('netstat -ano -p tcp ^| findstr /c:"LISTENING" ^| findstr /c:":%~1 "') do (
    if not "%%a"=="0" set "PORT_PID=%%a"
)
exit /b 0

rem ---------- 子过程：结束监听指定端口的进程 ----------
:kill_port_owner
set "PID_LIST="
set "KILL_FAILED="
call :get_port_pid %~1
if not defined PORT_PID (
    echo [信息] 端口 %~1 空闲。
    exit /b 0
)
for /f "tokens=5" %%a in ('netstat -ano -p tcp ^| findstr /c:"LISTENING" ^| findstr /c:":%~1 "') do (
    if not "%%a"=="0" (
        echo [警告] 端口 %~1 被进程 PID=%%a 占用，正在结束该进程...
        taskkill /F /T /PID %%a >nul 2>&1
        if errorlevel 1 (
            set "KILL_FAILED=1"
        ) else (
            set "PID_LIST=!PID_LIST! %%a"
        )
    )
)
exit /b 0
