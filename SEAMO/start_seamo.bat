@echo off
echo Starting SEAMO AI Math Tutor...
echo.

echo Starting Student Interface...
start "SEAMO Student" cmd /k "python SEAMO/src/ui/student_app.py"

echo Starting Parent Dashboard...
start "SEAMO Parent" cmd /k "python SEAMO/src/ui/parent_dashboard_app.py"

echo.
echo SEAMO is starting up...
echo Student Interface: http://localhost:5001
echo Parent Dashboard: http://localhost:5002
echo.
pause