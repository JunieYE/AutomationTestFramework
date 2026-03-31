@echo off
REM 获取批处理文件所在目录
setlocal
cd /d %~dp0

REM 激活虚拟环境
call .venv\Scripts\activate

REM 安装依赖（如果已经安装过，会跳过）
pip install -r requirements.txt

REM 运行测试脚本
python run.py -env test -report yes -driver chrome-headless

pause
