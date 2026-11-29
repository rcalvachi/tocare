@echo off
REM Build tocare.exe on Windows 11. Run from the folder containing tocare.py.
REM Requires Python 3.10+ installed (the "py" launcher).

py -m venv .venv || goto :fail
call .venv\Scripts\activate || goto :fail
python -m pip install --upgrade pip || goto :fail
pip install -r requirements.txt pyinstaller || goto :fail

pyinstaller --noconsole --onefile --name tocare ^
  --collect-all ykman ^
  --collect-all yubikit ^
  --collect-all fido2 ^
  --hidden-import smartcard ^
  --hidden-import pystray._win32 ^
  --add-data "icon_off.png;." ^
  --add-data "icon_on.png;." ^
  --add-data "icon_none.png;." ^
  --icon tocare.ico ^
  tocare.py || goto :fail

echo.
echo Done. Your program is dist\tocare.exe
echo To start it at login: press Win+R, type shell:startup, and put a shortcut there.
goto :eof

:fail
echo Build failed. See the messages above.
exit /b 1