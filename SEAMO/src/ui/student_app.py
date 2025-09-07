from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_socketio import SocketIO, emit, join_room, leave_room
import json
import logging
from datetime import datetime, timedelta
import os
import sys

# Add the src directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from core.agent_coordinator import AgentCoordinator
from memory.student_memory import StudentMemorySystem
from core.safety_system import SafetySystem
from core.adaptive_engine import AdaptiveLearningEngine
from agents.curriculum_agent import CurriculumAgent
from agents.assessment_agent import AssessmentAgent
from tools.problem_generator import ProblemGenerator

app = Flask(__name__, static_folder='../../static', static_url_path='/static')
app.config['SECRET_KEY'] = 'seamo-student-secret-key-2024'
socketio = SocketIO(app, cors_allowed_origins="*")

# Initialize systems
memory_system = StudentMemorySystem()
safety_system = SafetySystem()
curriculum_agent = CurriculumAgent()
assessment_agent = AssessmentAgent()
problem_generator = ProblemGenerator(curriculum_data_path="C:\\Projects\\seamo\\SEAMO\\data\\curriculum_data.json")
adaptive_engine = AdaptiveLearningEngine(memory_system, curriculum_agent, assessment_agent, problem_generator)
agent_coordinator = AgentCoordinator()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.route('/')
def index():
    """Main student interface"""
    if 'student_id' not in session:
        return redirect(url_for('student_login'))
    
    student_id = session['student_id']
    student_profile = memory_system.get_student_profile(student_id)
    
    return render_template('student/dashboard.html', 
                         student=student_profile,
                         current_time=datetime.now())

@app.route('/login')
def student_login():
    """Student login page"""
    return render_template('student/login.html')

@app.route('/api/login', methods=['POST'])
def api_student_login():
    """Handle student login"""
    data = request.get_json()
    student_id = data.get('student_id')
    student_name = data.get('student_name')
    
    if not student_id or not student_name:
        return jsonify({'success': False, 'message': 'Please provide both ID and name'})
    
    # Create or get student profile
    student_profile = memory_system.get_student_profile(student_id)
    if not student_profile:
        # Create new student profile
        student_profile = {
            'student_id': student_id,
            'name': student_name,
            'grade_level': data.get('grade_level', 3),
            'created_at': datetime.now().isoformat(),
            'total_sessions': 0,
            'total_problems_solved': 0,
            'current_streak': 0,
            'badges_earned': [],
            'favorite_topics': [],
            'learning_preferences': {
                'visual_learner': True,
                'prefers_games': True,
                'needs_encouragement': True
            }
        }
        memory_system.update_student_profile(student_id, student_profile)
    
    session['student_id'] = student_id
    session['student_name'] = student_name
    
    return jsonify({'success': True, 'redirect': url_for('index')})

@app.route('/logout')
def logout():
    """Student logout"""
    session.clear()
    return redirect(url_for('student_login'))

@app.route('/learning')
def learning_session():
    """Main learning interface"""
    if 'student_id' not in session:
        return redirect(url_for('student_login'))
    
    student_id = session['student_id']
    return render_template('student/learning.html', student_id=student_id)

@app.route('/games')
def math_games():
    """Math games interface"""
    if 'student_id' not in session:
        return redirect(url_for('student_login'))
    
    return render_template('student/games.html')

@app.route('/progress')
def progress_view():
    """Student progress view"""
    if 'student_id' not in session:
        return redirect(url_for('student_login'))
    
    student_id = session['student_id']
    progress_data = memory_system.get_learning_progress(student_id)
    
    return render_template('student/progress.html', progress=progress_data)

@app.route('/favicon.ico')
def favicon():
    """Serve favicon"""
    return app.send_static_file('favicon.ico')

@app.route('/api/start_session', methods=['POST'])
def start_learning_session():
    """Start a new learning session"""
    if 'student_id' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'})
    
    student_id = session['student_id']
    data = request.get_json()
    topic = data.get('topic', 'general_math')
    
    try:
        # Start session with agent coordinator
        session_id = agent_coordinator.start_session(student_id, topic)
        
        # Get initial problem
        response = agent_coordinator.get_next_problem(session_id)
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'problem': response
        })
    except Exception as e:
        logger.error(f"Error starting session: {e}")
        return jsonify({'success': False, 'message': 'Failed to start session'})

@app.route('/api/submit_answer', methods=['POST'])
def submit_answer():
    """Submit student answer"""
    if 'student_id' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'})
    
    data = request.get_json()
    session_id = data.get('session_id')
    answer = data.get('answer')
    
    try:
        # Process answer through agent coordinator
        response = agent_coordinator.process_answer(session_id, answer)
        
        return jsonify({
            'success': True,
            'response': response
        })
    except Exception as e:
        logger.error(f"Error processing answer: {e}")
        return jsonify({'success': False, 'message': 'Failed to process answer'})

@app.route('/api/get_hint', methods=['POST'])
def get_hint():
    """Get hint for current problem"""
    if 'student_id' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'})
    
    data = request.get_json()
    session_id = data.get('session_id')
    
    try:
        hint = agent_coordinator.get_hint(session_id)
        return jsonify({
            'success': True,
            'hint': hint
        })
    except Exception as e:
        logger.error(f"Error getting hint: {e}")
        return jsonify({'success': False, 'message': 'Failed to get hint'})

@app.route('/api/student_data')
def get_student_data():
    """Get student dashboard data"""
    if 'student_id' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'})
    
    student_id = session['student_id']
    
    try:
        profile = memory_system.get_student_profile(student_id)
        progress = memory_system.get_learning_progress(student_id)
        recent_sessions = memory_system.get_recent_sessions(student_id, limit=5)
        
        return jsonify({
            'success': True,
            'profile': profile,
            'progress': progress,
            'recent_sessions': recent_sessions
        })
    except Exception as e:
        logger.error(f"Error getting student data: {e}")
        return jsonify({'success': False, 'message': 'Failed to get data'})

# WebSocket events for real-time interaction
@socketio.on('connect')
def handle_connect():
    """Handle student connection"""
    if 'student_id' in session:
        student_id = session['student_id']
        join_room(f"student_{student_id}")
        emit('connected', {'message': 'Welcome back!'})
        logger.info(f"Student {student_id} connected")

@socketio.on('disconnect')
def handle_disconnect():
    """Handle student disconnection"""
    if 'student_id' in session:
        student_id = session['student_id']
        leave_room(f"student_{student_id}")
        logger.info(f"Student {student_id} disconnected")

@socketio.on('chat_message')
def handle_chat_message(data):
    """Handle chat messages with AI tutor"""
    if 'student_id' not in session:
        return
    
    student_id = session['student_id']
    message = data.get('message', '')
    session_id = data.get('session_id')
    
    try:
        # Process message through agent coordinator
        response = agent_coordinator.process_chat_message(session_id, message)
        
        # Emit response back to student
        emit('chat_response', {
            'message': response,
            'timestamp': datetime.now().isoformat()
        }, room=f"student_{student_id}")
        
    except Exception as e:
        logger.error(f"Error processing chat message: {e}")
        emit('error', {'message': 'Sorry, I had trouble understanding that.'})

@socketio.on('request_encouragement')
def handle_encouragement_request():
    """Handle requests for encouragement"""
    if 'student_id' not in session:
        return
    
    student_id = session['student_id']
    
    encouragements = [
        "You're doing great! Keep up the awesome work! 🌟",
        "I believe in you! You can solve this! 💪",
        "Every mistake is a step closer to success! 🚀",
        "You're getting stronger at math every day! 🧠",
        "I'm so proud of how hard you're trying! ⭐",
        "Math is like a puzzle - you're great at solving puzzles! 🧩",
        "You have an amazing math brain! 🤓",
        "Keep going, you're almost there! 🎯"
    ]
    
    import random
    encouragement = random.choice(encouragements)
    
    emit('encouragement', {
        'message': encouragement,
        'timestamp': datetime.now().isoformat()
    }, room=f"student_{student_id}")

if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5001)