from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
from flask_socketio import SocketIO, emit, join_room, leave_room
from datetime import datetime, timedelta
import json
import os
from typing import Dict, Any, Optional

# Import our dashboard components
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.parent_dashboard import ParentDashboard, SessionControl, DashboardPermission
from core.safety_system import SafetySystem, SafetyLevel
from memory.student_memory import StudentMemorySystem

app = Flask(__name__, static_folder='../../static', static_url_path='/static', template_folder='templates')
app.config['SECRET_KEY'] = 'seamo-parent-secret-key-2024'
socketio = SocketIO(app, cors_allowed_origins="*")

# Global dashboard instance (in production, this would be properly initialized)
dashboard_instance: Optional[ParentDashboard] = None

def initialize_dashboard():
    """Initialize the dashboard with required components"""
    global dashboard_instance
    
    # Initialize components
    safety_system = SafetySystem()
    memory_system = StudentMemorySystem()
    
    # Mock agents for demo (replace with real implementations)
    class MockAssessmentAgent:
        def get_progress_report(self, student_id):
            return {
                "average_performance": 0.75,
                "topic_mastery": {"addition": 0.8, "subtraction": 0.6, "multiplication": 0.4},
                "recent_scores": [0.8, 0.7, 0.9, 0.6, 0.8]
            }
    
    class MockCurriculumAgent:
        pass
    
    assessment_agent = MockAssessmentAgent()
    curriculum_agent = MockCurriculumAgent()
    
    dashboard_instance = ParentDashboard(
        safety_system=safety_system,
        memory_system=memory_system,
        assessment_agent=assessment_agent,
        curriculum_agent=curriculum_agent
    )
    
    # Register demo parent
    demo_parent = {
        "parent_id": "demo_parent",
        "name": "Demo Parent",
        "email": "demo@example.com",
        "children": ["demo_student"]
    }
    dashboard_instance.register_parent(demo_parent)
    
    # Add demo active session
    dashboard_instance.active_sessions["demo_student"] = {
        "session_id": "demo_session_001",
        "start_time": datetime.now() - timedelta(minutes=15),
        "duration_minutes": 15,
        "current_topic": "addition",
        "problems_completed": 5,
        "current_performance": 0.8,
        "emotional_state": "engaged"
    }

@app.route('/')
def index():
    """Landing page"""
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Parent login"""
    if request.method == 'POST':
        parent_id = request.form.get('parent_id', 'demo_parent')
        password = request.form.get('password')
        
        # Simple demo authentication
        if parent_id == 'demo_parent' and password == 'demo':
            session['parent_id'] = parent_id
            session['authenticated'] = True
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials. Use parent_id: demo_parent, password: demo')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """Parent logout"""
    session.clear()
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    """Main parent dashboard"""
    if not session.get('authenticated'):
        return redirect(url_for('login'))
    
    parent_id = session.get('parent_id')
    if not parent_id or not dashboard_instance:
        flash('Dashboard not available')
        return redirect(url_for('login'))
    
    try:
        dashboard_data = dashboard_instance.get_dashboard_data(parent_id)
        return render_template('dashboard.html', data=dashboard_data)
    except Exception as e:
        flash(f'Error loading dashboard: {str(e)}')
        return redirect(url_for('login'))

@app.route('/api/dashboard-data')
def api_dashboard_data():
    """API endpoint for dashboard data"""
    if not session.get('authenticated'):
        return jsonify({'error': 'Not authenticated'}), 401
    
    parent_id = session.get('parent_id')
    if not parent_id or not dashboard_instance:
        return jsonify({'error': 'Dashboard not available'}), 500
    
    try:
        data = dashboard_instance.get_dashboard_data(parent_id)
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/real-time-updates')
def api_real_time_updates():
    """API endpoint for real-time updates"""
    if not session.get('authenticated'):
        return jsonify({'error': 'Not authenticated'}), 401
    
    parent_id = session.get('parent_id')
    if not parent_id or not dashboard_instance:
        return jsonify({'error': 'Dashboard not available'}), 500
    
    try:
        updates = dashboard_instance.get_real_time_updates(parent_id)
        return jsonify(updates)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/update-settings', methods=['POST'])
def api_update_settings():
    """API endpoint to update student settings"""
    if not session.get('authenticated'):
        return jsonify({'error': 'Not authenticated'}), 401
    
    parent_id = session.get('parent_id')
    if not parent_id or not dashboard_instance:
        return jsonify({'error': 'Dashboard not available'}), 500
    
    data = request.get_json()
    student_id = data.get('student_id')
    settings = data.get('settings', {})
    
    if not student_id:
        return jsonify({'error': 'Student ID required'}), 400
    
    try:
        success = dashboard_instance.update_student_settings(parent_id, student_id, settings)
        if success:
            return jsonify({'success': True, 'message': 'Settings updated successfully'})
        else:
            return jsonify({'error': 'Failed to update settings'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/session-control', methods=['POST'])
def api_session_control():
    """API endpoint for session control actions"""
    if not session.get('authenticated'):
        return jsonify({'error': 'Not authenticated'}), 401
    
    parent_id = session.get('parent_id')
    if not parent_id or not dashboard_instance:
        return jsonify({'error': 'Dashboard not available'}), 500
    
    data = request.get_json()
    student_id = data.get('student_id')
    action = data.get('action')
    reason = data.get('reason', 'Parent intervention')
    parameters = data.get('parameters', {})
    
    if not student_id or not action:
        return jsonify({'error': 'Student ID and action required'}), 400
    
    try:
        # Convert string action to enum
        session_control = SessionControl(action)
        
        override_id = dashboard_instance.create_session_override(
            parent_id=parent_id,
            student_id=student_id,
            action=session_control,
            reason=reason,
            parameters=parameters
        )
        
        # Emit real-time update to connected clients
        socketio.emit('session_override', {
            'student_id': student_id,
            'action': action,
            'reason': reason,
            'override_id': override_id
        }, room=f'parent_{parent_id}')
        
        return jsonify({
            'success': True,
            'override_id': override_id,
            'message': f'Session {action} applied successfully'
        })
    
    except ValueError:
        return jsonify({'error': f'Invalid action: {action}'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/child/<student_id>')
def child_detail(student_id):
    """Detailed view for a specific child"""
    if not session.get('authenticated'):
        return redirect(url_for('login'))
    
    parent_id = session.get('parent_id')
    if not parent_id or not dashboard_instance:
        flash('Dashboard not available')
        return redirect(url_for('dashboard'))
    
    try:
        # Verify parent has access to this child
        parent_profile = dashboard_instance.parent_profiles.get(parent_id)
        if not parent_profile or student_id not in parent_profile.children:
            flash('Access denied')
            return redirect(url_for('dashboard'))
        
        # Get detailed child data
        child_data = dashboard_instance._get_child_dashboard_data(student_id, parent_id)
        progress_insights = dashboard_instance._get_progress_insights(student_id)
        safety_report = dashboard_instance.safety_system.get_safety_report(student_id)
        
        return render_template('child_detail.html', 
                             student_id=student_id,
                             child_data=child_data,
                             progress_insights=progress_insights,
                             safety_report=safety_report)
    
    except Exception as e:
        flash(f'Error loading child details: {str(e)}')
        return redirect(url_for('dashboard'))

@app.route('/settings')
def settings():
    """Parent settings page"""
    if not session.get('authenticated'):
        return redirect(url_for('login'))
    
    parent_id = session.get('parent_id')
    if not parent_id or not dashboard_instance:
        flash('Dashboard not available')
        return redirect(url_for('dashboard'))
    
    try:
        parent_profile = dashboard_instance.parent_profiles.get(parent_id)
        if not parent_profile:
            flash('Parent profile not found')
            return redirect(url_for('dashboard'))
        
        # Get settings for all children
        children_settings = {}
        for student_id in parent_profile.children:
            children_settings[student_id] = dashboard_instance.student_settings.get(
                student_id, dashboard_instance.StudentSettings(student_id=student_id)
            )
        
        return render_template('settings.html', 
                             parent_profile=parent_profile,
                             children_settings=children_settings)
    
    except Exception as e:
        flash(f'Error loading settings: {str(e)}')
        return redirect(url_for('dashboard'))

@app.route('/favicon.ico')
def favicon():
    """Serve favicon"""
    return app.send_static_file('favicon.ico')

# WebSocket events for real-time updates
@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    if not session.get('authenticated'):
        return False  # Reject connection
    
    parent_id = session.get('parent_id')
    if parent_id:
        join_room(f'parent_{parent_id}')
        emit('connected', {'message': 'Connected to real-time updates'})

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    parent_id = session.get('parent_id')
    if parent_id:
        leave_room(f'parent_{parent_id}')

@socketio.on('request_updates')
def handle_request_updates():
    """Handle request for real-time updates"""
    if not session.get('authenticated'):
        return
    
    parent_id = session.get('parent_id')
    if not parent_id or not dashboard_instance:
        return
    
    try:
        updates = dashboard_instance.get_real_time_updates(parent_id)
        emit('dashboard_update', updates)
    except Exception as e:
        emit('error', {'message': str(e)})

# Background task to send periodic updates
def background_updates():
    """Send periodic updates to connected parents"""
    while True:
        if dashboard_instance:
            for parent_id in dashboard_instance.parent_profiles.keys():
                try:
                    updates = dashboard_instance.get_real_time_updates(parent_id)
                    socketio.emit('dashboard_update', updates, room=f'parent_{parent_id}')
                except Exception as e:
                    print(f"Error sending updates to parent {parent_id}: {e}")
        
        socketio.sleep(30)  # Update every 30 seconds

if __name__ == '__main__':
    # Initialize dashboard
    initialize_dashboard()
    
    # Start background task
    socketio.start_background_task(background_updates)
    
    # Run the app
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)