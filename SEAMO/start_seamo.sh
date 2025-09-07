#!/bin/bash
echo "Starting SEAMO AI Math Tutor..."
echo

echo "Starting Student Interface..."
python src/ui/student_app.py &
STUDENT_PID=$!

echo "Starting Parent Dashboard..."
python src/ui/parent_dashboard_app.py &
PARENT_PID=$!

echo
echo "SEAMO is starting up..."
echo "Student Interface: http://localhost:5001"
echo "Parent Dashboard: http://localhost:5002"
echo
echo "Press Ctrl+C to stop all services"

# Wait for interrupt
trap 'kill $STUDENT_PID $PARENT_PID; exit' INT
wait