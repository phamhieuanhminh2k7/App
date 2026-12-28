@echo off
rem Double-click: opens the video app in a window of its own. Or drop a project.json on this file to open that video.
start "" pythonw "%~dp0engine\start.py" %1
