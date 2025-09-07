#!/usr/bin/env python3
from flask import Flask, render_template_string, jsonify, request
import random
import json
from datetime import datetime, timedelta

app = Flask(__name__)
app.config['SECRET_KEY'] = 'seamo_ui_test_key'

# Sample student data
SAMPLE_STUDENT = {
    'name': 'Emma Johnson',
    'grade': '5th Grade',
    'level': 'Intermediate',
    'xp_points': 1250,
    'streak_days': 5,
    'problems_solved': 127,
    'session_time_today': 45,
    'strengths': ['algebra', 'geometry'],
    'focus_areas': ['fractions', 'word_problems'],
    'achievements': ['First Steps', 'Problem Solver', 'Week Warrior', 'Math Explorer']
}

# Sample math problems
SAMPLE_PROBLEMS = [
    {
        'id': 'prob_001',
        'topic': 'Addition',
        'question': 'What is 47 + 38?',
        'options': ['85', '75', '95', '65'],
        'correct_answer': '85',
        'difficulty': 'easy',
        'hint': 'Try breaking it down: 40 + 30 = 70, then 7 + 8 = 15, so 70 + 15 = 85'
    },
    {
        'id': 'prob_002',
        'topic': 'Fractions',
        'question': 'What is 3/4 + 1/8?',
        'options': ['7/8', '4/12', '1/2', '5/6'],
        'correct_answer': '7/8',
        'difficulty': 'medium',
        'hint': 'Find a common denominator. 3/4 = 6/8, so 6/8 + 1/8 = 7/8'
    },
    {
        'id': 'prob_003',
        'topic': 'Word Problems',
        'question': 'Sarah has 24 stickers. She gives away 1/3 of them. How many stickers does she have left?',
        'options': ['16', '8', '12', '18'],
        'correct_answer': '16',
        'difficulty': 'medium',
        'hint': '1/3 of 24 is 8 stickers given away, so 24 - 8 = 16 remaining'
    }
]

# Sample progress data
PROGRESS_DATA = {
    'weekly_progress': [65, 72, 68, 85, 78, 92, 88],
    'topic_mastery': {
        'Addition': 95,
        'Subtraction': 88,
        'Multiplication': 75,
        'Division': 70,
        'Fractions': 60,
        'Geometry': 82,
        'Word Problems': 55
    },
    'recent_sessions': [
        {'date': '2024-01-15', 'duration': 25, 'problems': 8, 'accuracy': 87},
        {'date': '2024-01-14', 'duration': 30, 'problems': 12, 'accuracy': 92},
        {'date': '2024-01-13', 'duration': 20, 'problems': 6, 'accuracy': 83}
    ]
}

MAIN_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SEAMO - UI Testing Demo</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    <style>
        body { 
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
            min-height: 100vh; 
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }
        .dashboard-card { 
            border-radius: 15px; 
            box-shadow: 0 10px 30px rgba(0,0,0,0.1); 
            transition: transform 0.3s ease;
        }
        .dashboard-card:hover { transform: translateY(-5px); }
        .btn-game { 
            background: linear-gradient(45deg, #ff6b6b, #feca57); 
            border: none; 
            color: white; 
            transition: all 0.3s ease;
        }
        .btn-game:hover { 
            transform: scale(1.05); 
            color: white;
        }
        .btn-learning { 
            background: linear-gradient(45deg, #4ecdc4, #44a08d); 
            border: none; 
            color: white;
        }
        .progress-ring { 
            width: 80px; 
            height: 80px;
        }
        .achievement-badge { 
            background: linear-gradient(45deg, #f093fb, #f5576c); 
            color: white; 
            padding: 5px 10px; 
            border-radius: 20px; 
            font-size: 0.8em; 
            margin: 2px;
        }
        .integration-marker { 
            background: #ffc107; 
            color: #000; 
            padding: 2px 8px; 
            border-radius: 10px; 
            font-size: 0.7em; 
            font-weight: bold;
        }
        .mock-data-indicator { 
            background: #17a2b8; 
            color: white; 
            padding: 2px 8px; 
            border-radius: 10px; 
            font-size: 0.7em;
        }
        .navbar-custom { 
            background: rgba(255,255,255,0.95); 
            backdrop-filter: blur(10px);
        }
        .stat-card { 
            background: rgba(255,255,255,0.9); 
            border-radius: 10px; 
            padding: 20px; 
            text-align: center;
        }
        .topic-progress { 
            margin: 10px 0;
        }
        .learning-session { 
            background: white; 
            border-radius: 15px; 
            padding: 30px; 
            margin: 20px 0;
        }
        .problem-card { 
            background: #f8f9fa; 
            border-radius: 10px; 
            padding: 20px; 
            margin: 15px 0;
        }
        .option-btn { 
            margin: 5px; 
            min-width: 100px;
        }
        .section {
            display: none;
        }
        .section.active {
            display: block;
        }
    </style>
</head>
<body>
    <!-- Navigation -->
    <nav class="navbar navbar-expand-lg navbar-custom fixed-top">
        <div class="container">
            <a class="navbar-brand fw-bold" href="#">
                <i class="fas fa-brain text-primary"></i> SEAMO
                <span class="integration-marker">UI DEMO</span>
            </a>
            <div class="navbar-nav ms-auto">
                <a class="nav-link nav-btn" id="dashboard-btn" href="#dashboard" onclick="showSection('dashboard')">Dashboard</a>
                <a class="nav-link nav-btn" id="learning-btn" href="#learning" onclick="showSection('learning')">Learning</a>
                <a class="nav-link nav-btn" id="progress-btn" href="#progress" onclick="showSection('progress')">Progress</a>
                <a class="nav-link nav-btn" id="games-btn" href="#games" onclick="showSection('games')">Games</a>
                <a class="nav-link nav-btn" id="profile-btn" href="#profile" onclick="showSection('profile')">Profile</a>
                <a class="nav-link" href="/parent" target="_blank">Parent View</a>
            </div>
        </div>
    </nav>

    <div class="container mt-5 pt-5">
        <!-- Dashboard Section -->
        <div id="dashboard-section" class="section active">
            <!-- Welcome Header -->
            <div class="row mb-4">
                <div class="col-12 text-center text-white">
                    <h1 class="display-4 fw-bold">Welcome back, {{ student.name }}! 👋</h1>
                    <p class="lead">Ready for another amazing math adventure?</p>
                    <span class="mock-data-indicator">Using Sample Data</span>
                </div>
            </div>

            <!-- Stats Cards -->
            <div class="row mb-4">
                <div class="col-md-3 mb-3">
                    <div class="stat-card">
                        <i class="fas fa-star text-warning fa-2x mb-2"></i>
                        <h3 class="fw-bold">{{ student.xp_points }}</h3>
                        <p class="mb-0">XP Points</p>
                    </div>
                </div>
                <div class="col-md-3 mb-3">
                    <div class="stat-card">
                        <i class="fas fa-fire text-danger fa-2x mb-2"></i>
                        <h3 class="fw-bold">{{ student.streak_days }}</h3>
                        <p class="mb-0">Day Streak</p>
                    </div>
                </div>
                <div class="col-md-3 mb-3">
                    <div class="stat-card">
                        <i class="fas fa-check-circle text-success fa-2x mb-2"></i>
                        <h3 class="fw-bold">{{ student.problems_solved }}</h3>
                        <p class="mb-0">Problems Solved</p>
                    </div>
                </div>
                <div class="col-md-3 mb-3">
                    <div class="stat-card">
                        <i class="fas fa-clock text-info fa-2x mb-2"></i>
                        <h3 class="fw-bold">{{ student.session_time_today }}m</h3>
                        <p class="mb-0">Today's Time</p>
                    </div>
                </div>
            </div>

            <!-- Main Action Cards -->
            <div class="row">
                <div class="col-md-6 mb-4">
                    <div class="dashboard-card bg-white p-4 h-100">
                        <div class="d-flex justify-content-between align-items-start mb-3">
                            <h4 class="fw-bold">🎯 Learning Session</h4>
                            <span class="integration-marker">Mock Mode</span>
                        </div>
                        <p class="text-muted">Continue your personalized math journey with AI-powered tutoring.</p>
                        <div class="mb-3">
                            <small class="text-muted">Current Focus:</small>
                            <div>
                                {% for area in student.focus_areas %}
                                <span class="badge bg-warning text-dark me-1">{{ area }}</span>
                                {% endfor %}
                            </div>
                        </div>
                        <button class="btn btn-learning btn-lg w-100" onclick="startLearningSession()">
                            <i class="fas fa-play me-2"></i>Start Learning Session
                        </button>
                    </div>
                </div>
                
                <div class="col-md-6 mb-4">
                    <div class="dashboard-card bg-white p-4 h-100">
                        <div class="d-flex justify-content-between align-items-start mb-3">
                            <h4 class="fw-bold">🎮 Math Games</h4>
                            <span class="integration-marker">Demo Only</span>
                        </div>
                        <p class="text-muted">Play fun math games to reinforce your learning!</p>
                        <div class="mb-3">
                            <small class="text-muted">Available Games:</small>
                            <div class="mt-1">
                                <small class="badge bg-secondary me-1">Math Race</small>
                                <small class="badge bg-secondary me-1">Number Puzzle</small>
                                <small class="badge bg-secondary">Fraction Builder</small>
                            </div>
                        </div>
                        <button class="btn btn-game btn-lg w-100" onclick="showGames()">
                            <i class="fas fa-gamepad me-2"></i>Play Math Games
                        </button>
                    </div>
                </div>
            </div>

            <!-- Achievements -->
            <div class="row">
                <div class="col-12">
                    <div class="dashboard-card bg-white p-4">
                        <div class="d-flex justify-content-between align-items-center mb-3">
                            <h4 class="fw-bold">🏆 Your Achievements</h4>
                            <span class="mock-data-indicator">Sample Achievements</span>
                        </div>
                        <div class="d-flex flex-wrap">
                            {% for achievement in student.achievements %}
                            <span class="achievement-badge">{{ achievement }}</span>
                            {% endfor %}
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Learning Session Section -->
        <div id="learning-section" class="section">
            <div class="learning-session">
                <div class="d-flex justify-content-between align-items-center mb-4">
                    <h2 class="fw-bold">🎯 Learning Session</h2>
                    <div>
                        <span class="integration-marker">Backend Integration Needed</span>
                        <button class="btn btn-outline-secondary ms-2" onclick="showSection('dashboard')">
                            <i class="fas fa-arrow-left"></i> Back to Dashboard
                        </button>
                    </div>
                </div>
                
                <div id="problem-container">
                    <!-- Problems will be loaded here -->
                </div>
                
                <div class="text-center mt-4">
                    <button class="btn btn-success btn-lg" id="start-learning-btn" onclick="startLearningSession()">
                        <i class="fas fa-play me-2"></i>Start Learning
                    </button>
                    <button class="btn btn-primary btn-lg ms-2" onclick="loadNextProblem()">
                        <i class="fas fa-forward me-2"></i>Next Problem
                    </button>
                    <button class="btn btn-outline-info btn-lg ms-2" onclick="showHint()">
                        <i class="fas fa-lightbulb me-2"></i>Need a Hint?
                    </button>
                </div>
            </div>
        </div>

        <!-- Progress Section -->
        <div id="progress-section" class="section">
            <div class="dashboard-card bg-white p-4">
                <div class="d-flex justify-content-between align-items-center mb-4">
                    <h2 class="fw-bold">📊 Your Progress</h2>
                    <span class="mock-data-indicator">Sample Progress Data</span>
                </div>
                
                <div class="row">
                    <div class="col-md-4">
                        <h5>XP Progress</h5>
                        <div class="xp-display">
                            <div class="d-flex align-items-center mb-2">
                                <i class="fas fa-star text-warning me-2"></i>
                                <span class="fw-bold">Current XP: 1,250</span>
                            </div>
                            <div class="progress mb-2">
                                <div class="progress-bar bg-warning" style="width: 75%"></div>
                            </div>
                            <small class="text-muted">250 XP to next level</small>
                        </div>
                    </div>
                    <div class="col-md-4">
                        <h5>Topic Mastery</h5>
                        <div id="topic-progress">
                            <!-- Progress bars will be generated here -->
                        </div>
                    </div>
                    <div class="col-md-4">
                        <h5>Recent Sessions</h5>
                        <div id="recent-sessions">
                            <!-- Session history will be shown here -->
                        </div>
                    </div>
                </div>
                
                <div class="row mt-4">
                    <div class="col-12">
                        <h5>Achievements</h5>
                        <div class="d-flex flex-wrap gap-2">
                            <div class="achievement badge bg-success p-2">
                                <i class="fas fa-trophy me-1"></i>First Problem Solved
                            </div>
                            <div class="achievement badge bg-primary p-2">
                                <i class="fas fa-star me-1"></i>5 Day Streak
                            </div>
                            <div class="achievement badge bg-warning p-2">
                                <i class="fas fa-medal me-1"></i>Math Master
                            </div>
                        </div>
                    </div>
                </div>
                
                <button class="btn btn-outline-secondary mt-3" onclick="showSection('dashboard')">
                    <i class="fas fa-arrow-left"></i> Back to Dashboard
                </button>
            </div>
        </div>

        <!-- Games Section -->
        <div id="games-section" class="section">
            <div class="dashboard-card bg-white p-4">
                <div class="d-flex justify-content-between align-items-center mb-4">
                    <h2 class="fw-bold">🎮 Math Games</h2>
                    <span class="integration-marker">Game Engine Integration Needed</span>
                </div>
                
                <div class="row">
                    <div class="col-md-4 mb-3">
                        <div class="card h-100">
                            <div class="card-body text-center">
                                <i class="fas fa-running fa-3x text-primary mb-3"></i>
                                <h5>Math Race</h5>
                                <p class="text-muted">Solve problems quickly to win the race!</p>
                                <button class="btn btn-primary" onclick="playGame('math-race')">
                                    <i class="fas fa-play"></i> Play
                                </button>
                            </div>
                        </div>
                    </div>
                    <div class="col-md-4 mb-3">
                        <div class="card h-100">
                            <div class="card-body text-center">
                                <i class="fas fa-puzzle-piece fa-3x text-success mb-3"></i>
                                <h5>Number Puzzle</h5>
                                <p class="text-muted">Arrange numbers to solve puzzles!</p>
                                <button class="btn btn-success" onclick="playGame('number-puzzle')">
                                    <i class="fas fa-play"></i> Play
                                </button>
                            </div>
                        </div>
                    </div>
                    <div class="col-md-4 mb-3">
                        <div class="card h-100">
                            <div class="card-body text-center">
                                <i class="fas fa-shapes fa-3x text-warning mb-3"></i>
                                <h5>Fraction Builder</h5>
                                <p class="text-muted">Build and compare fractions visually!</p>
                                <button class="btn btn-warning" onclick="playGame('fraction-builder')">
                                    <i class="fas fa-play"></i> Play
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
                
                <button class="btn btn-outline-secondary mt-3" onclick="showSection('dashboard')">
                    <i class="fas fa-arrow-left"></i> Back to Dashboard
                </button>
            </div>
        </div>

        <!-- Profile Section -->
        <div id="profile-section" class="section">
            <div class="dashboard-card bg-white p-4">
                <div class="d-flex justify-content-between align-items-center mb-4">
                    <h2 class="fw-bold">👤 Student Profile</h2>
                    <span class="integration-marker">Profile Management Integration Needed</span>
                </div>
                
                <div class="row">
                    <div class="col-md-4">
                        <div class="card">
                            <div class="card-body text-center">
                                <i class="fas fa-user-circle fa-5x text-primary mb-3"></i>
                                <h5>Alex Johnson</h5>
                                <p class="text-muted">Grade 5 Student</p>
                            </div>
                        </div>
                    </div>
                    <div class="col-md-8">
                        <div class="card">
                            <div class="card-body">
                                <h6>Profile Information</h6>
                                <div class="row mb-2">
                                    <div class="col-sm-4"><strong>Grade Level:</strong></div>
                                    <div class="col-sm-8">5th Grade</div>
                                </div>
                                <div class="row mb-2">
                                    <div class="col-sm-4"><strong>Learning Style:</strong></div>
                                    <div class="col-sm-8">Visual Learner</div>
                                </div>
                                <div class="row mb-2">
                                    <div class="col-sm-4"><strong>Favorite Subject:</strong></div>
                                    <div class="col-sm-8">Mathematics</div>
                                </div>
                                <div class="row mb-2">
                                    <div class="col-sm-4"><strong>Total Sessions:</strong></div>
                                    <div class="col-sm-8">47</div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
                
                <button class="btn btn-outline-secondary mt-3" onclick="showSection('dashboard')">
                    <i class="fas fa-arrow-left"></i> Back to Dashboard
                </button>
            </div>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
    <script>
        // Sample data for UI testing
        const sampleProblems = [
            {
                'id': 'prob_001',
                'topic': 'Addition',
                'question': 'What is 47 + 38?',
                'options': ['85', '75', '95', '65'],
                'correct_answer': '85',
                'difficulty': 'easy',
                'hint': 'Try breaking it down: 40 + 30 = 70, then 7 + 8 = 15, so 70 + 15 = 85'
            },
            {
                'id': 'prob_002',
                'topic': 'Fractions',
                'question': 'What is 3/4 + 1/8?',
                'options': ['7/8', '4/12', '1/2', '5/6'],
                'correct_answer': '7/8',
                'difficulty': 'medium',
                'hint': 'Find a common denominator. 3/4 = 6/8, so 6/8 + 1/8 = 7/8'
            }
        ];
        const progressData = {
            'weekly_progress': [65, 72, 68, 85, 78, 92, 88],
            'topic_mastery': {
                'Addition': 95,
                'Subtraction': 88,
                'Fractions': 72
            },
            'recent_sessions': [
                {
                    'date': '2024-01-15',
                    'duration': 25,
                    'problems': 12,
                    'accuracy': 92
                },
                {
                    'date': '2024-01-14',
                    'duration': 30,
                    'problems': 15,
                    'accuracy': 88
                },
                {
                    'date': '2024-01-13',
                    'duration': 20,
                    'problems': 8,
                    'accuracy': 95
                }
            ]
        };
        let currentProblemIndex = 0;
        
        // Navigation functions
        function showSection(sectionName) {
            // Hide all sections
            document.querySelectorAll('.section').forEach(section => {
                section.classList.remove('active');
            });
            
            // Show selected section
            const targetSection = document.getElementById(sectionName + '-section');
            if (targetSection) {
                targetSection.classList.add('active');
            }
            
            // Initialize section-specific content
            if (sectionName === 'progress') {
                loadProgressData();
            }
        }
        
        // Learning session functions
        function startLearningSession() {
            showSection('learning');
            loadNextProblem();
        }
        
        function loadNextProblem() {
            if (currentProblemIndex >= sampleProblems.length) {
                currentProblemIndex = 0;
            }
            
            const problem = sampleProblems[currentProblemIndex];
            const container = document.getElementById('problem-container');
            
            container.innerHTML = `
                <div class="problem-card">
                    <div class="d-flex justify-content-between align-items-start mb-3">
                        <h4>Problem ${currentProblemIndex + 1}: ${problem.topic}</h4>
                        <span class="badge bg-${problem.difficulty === 'easy' ? 'success' : problem.difficulty === 'medium' ? 'warning' : 'danger'}">
                            ${problem.difficulty.toUpperCase()}
                        </span>
                    </div>
                    <h5 class="mb-4">${problem.question}</h5>
                    <div class="row">
                        ${problem.options.map((option, index) => `
                            <div class="col-md-6 mb-2">
                                <div class="form-check">
                                    <input class="form-check-input" type="radio" name="answer" value="${option}" id="option${index}">
                                    <label class="form-check-label" for="option${index}">
                                        ${String.fromCharCode(65 + index)}) ${option}
                                    </label>
                                </div>
                            </div>
                        `).join('')}
                    </div>
                    <div class="text-center mt-3">
                        <button class="btn btn-primary" id="submit-answer-btn" onclick="submitAnswer('${problem.correct_answer}')">
                            Submit Answer
                        </button>
                    </div>
                    <div id="hint-container" style="display: none;" class="mt-3 p-3 bg-light rounded">
                        <strong>💡 Hint:</strong> ${problem.hint}
                    </div>
                    <div id="feedback-container" class="mt-3"></div>
                </div>
            `;
            
            currentProblemIndex++;
        }
        
        function submitAnswer(correctAnswer) {
            const selectedAnswer = document.querySelector('input[name="answer"]:checked');
            if (!selectedAnswer) {
                alert('Please select an answer first!');
                return;
            }
            
            const selected = selectedAnswer.value;
            const feedbackContainer = document.getElementById('feedback-container');
            const isCorrect = selected === correctAnswer;
            
            feedbackContainer.innerHTML = `
                <div class="alert alert-${isCorrect ? 'success' : 'warning'} feedback" role="alert">
                    <strong>${isCorrect ? '🎉 Correct!' : '🤔 Not quite right.'}</strong>
                    ${isCorrect ? 'Great job! You are getting better at this!' : `The correct answer is ${correctAnswer}. Let us try another one!`}
                    <br><small class="text-muted">Note: This is mock feedback. Real system would provide personalized explanations.</small>
                </div>
            `;
        }
        
        function selectAnswer(selected, correct) {
            const feedbackContainer = document.getElementById('feedback-container');
            const isCorrect = selected === correct;
            
            feedbackContainer.innerHTML = `
                <div class="alert alert-${isCorrect ? 'success' : 'warning'}" role="alert">
                    <strong>${isCorrect ? '🎉 Correct!' : '🤔 Not quite right.'}</strong>
                    ${isCorrect ? 'Great job! You are getting better at this!' : `The correct answer is ${correct}. Let us try another one!`}
                    <br><small class="text-muted">Note: This is mock feedback. Real system would provide personalized explanations.</small>
                </div>
            `;
            
            // Disable option buttons
            document.querySelectorAll('.option-btn').forEach(btn => {
                btn.disabled = true;
                if (btn.textContent.includes(correct)) {
                    btn.classList.add('btn-success');
                    btn.classList.remove('btn-outline-primary');
                }
            });
        }
        
        function showHint() {
            const hintContainer = document.getElementById('hint-container');
            hintContainer.style.display = hintContainer.style.display === 'none' ? 'block' : 'none';
        }
        
        // Progress functions
        function loadProgressData() {
            const topicContainer = document.getElementById('topic-progress');
            const sessionsContainer = document.getElementById('recent-sessions');
            
            // Load topic mastery
            let topicHtml = '';
            for (const [topic, mastery] of Object.entries(progressData.topic_mastery)) {
                topicHtml += `
                    <div class="topic-progress">
                        <div class="d-flex justify-content-between">
                            <span>${topic}</span>
                            <span>${mastery}%</span>
                        </div>
                        <div class="progress">
                            <div class="progress-bar" role="progressbar" style="width: ${mastery}%"></div>
                        </div>
                    </div>
                `;
            }
            topicContainer.innerHTML = topicHtml;
            
            // Load recent sessions
            let sessionsHtml = '';
            progressData.recent_sessions.forEach(session => {
                sessionsHtml += `
                    <div class="card mb-2">
                        <div class="card-body py-2">
                            <div class="d-flex justify-content-between">
                                <span><strong>${session.date}</strong></span>
                                <span class="text-muted">${session.duration}min</span>
                            </div>
                            <small class="text-muted">
                                ${session.problems} problems • ${session.accuracy}% accuracy
                            </small>
                        </div>
                    </div>
                `;
            });
            sessionsContainer.innerHTML = sessionsHtml;
        }
        
        // Game functions
        function showGames() {
            showSection('games');
        }
        
        function playGame(gameType) {
            alert(`🎮 ${gameType.replace('-', ' ').toUpperCase()} Game\n\n` +
                  `This would launch the ${gameType} game!\n\n` +
                  `⚠️ Integration Note: Game engine integration required for full functionality.`);
        }
        
        // Initialize dashboard on load
        document.addEventListener('DOMContentLoaded', function() {
            showSection('dashboard');
        });
    </script>
</body>
</html>
"""

PARENT_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SEAMO - Parent Dashboard</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    <style>
        body { background: linear-gradient(135deg, #2c3e50 0%, #3498db 100%); min-height: 100vh; }
        .dashboard-card { border-radius: 15px; box-shadow: 0 10px 30px rgba(0,0,0,0.1); }
        .integration-marker { background: #ffc107; color: #000; padding: 2px 8px; border-radius: 10px; font-size: 0.7em; font-weight: bold; }
        .mock-data-indicator { background: #17a2b8; color: white; padding: 2px 8px; border-radius: 10px; font-size: 0.7em; }
        .activity-item { border-left: 4px solid #007bff; padding-left: 15px; margin-bottom: 15px; }
        .safety-status { background: #28a745; color: white; padding: 10px; border-radius: 10px; text-align: center; }
    </style>
</head>
<body>
    <div class="container mt-4">
        <div class="row mb-4">
            <div class="col-12 text-center text-white">
                <h1 class="display-5 fw-bold">👩‍👧‍👦 Parent Dashboard</h1>
                <p class="lead">Monitor Emma's learning progress and safety</p>
                <span class="mock-data-indicator">Demo Mode - Sample Data</span>
            </div>
        </div>
        
        <!-- Quick Stats -->
        <div class="row mb-4">
            <div class="col-md-3 mb-3">
                <div class="dashboard-card bg-white p-3 text-center">
                    <i class="fas fa-clock text-primary fa-2x mb-2"></i>
                    <h4>45 min</h4>
                    <small class="text-muted">Today's Session</small>
                </div>
            </div>
            <div class="col-md-3 mb-3">
                <div class="dashboard-card bg-white p-3 text-center">
                    <i class="fas fa-check-circle text-success fa-2x mb-2"></i>
                    <h4>12</h4>
                    <small class="text-muted">Problems Solved</small>
                </div>
            </div>
            <div class="col-md-3 mb-3">
                <div class="dashboard-card bg-white p-3 text-center">
                    <i class="fas fa-percentage text-warning fa-2x mb-2"></i>
                    <h4>87%</h4>
                    <small class="text-muted">Accuracy Rate</small>
                </div>
            </div>
            <div class="col-md-3 mb-3">
                <div class="dashboard-card bg-white p-3 text-center">
                    <i class="fas fa-smile text-info fa-2x mb-2"></i>
                    <h4>Great</h4>
                    <small class="text-muted">Mood Level</small>
                </div>
            </div>
        </div>
        
        <!-- Main Content -->
        <div class="row">
            <div class="col-md-8">
                <!-- Real-time Activity -->
                <div class="dashboard-card bg-white p-4 mb-4">
                    <div class="d-flex justify-content-between align-items-center mb-3">
                        <h4 class="fw-bold">📱 Real-time Activity</h4>
                        <span class="integration-marker">WebSocket Integration Needed</span>
                    </div>
                    <div id="activity-feed" class="activity">
                        <div class="activity-item">
                            <strong>2:45 PM</strong> - Started learning session on Fractions
                        </div>
                        <div class="activity-item">
                            <strong>2:42 PM</strong> - Completed Math Race game (Score: 850)
                        </div>
                        <div class="activity-item">
                            <strong>2:38 PM</strong> - Solved word problem correctly on first try
                        </div>
                        <div class="activity-item">
                            <strong>2:35 PM</strong> - Requested hint for fraction addition
                        </div>
                    </div>
                </div>
                
                <!-- Learning Progress -->
                <div class="dashboard-card bg-white p-4 progress">
                    <h4 class="fw-bold mb-3">📊 Learning Progress</h4>
                    <div class="row">
                        <div class="col-md-6">
                            <h6>Current Focus Areas:</h6>
                            <span class="badge bg-warning text-dark me-1">Fractions</span>
                            <span class="badge bg-warning text-dark">Word Problems</span>
                        </div>
                        <div class="col-md-6">
                            <h6>Strengths:</h6>
                            <span class="badge bg-success me-1">Algebra</span>
                            <span class="badge bg-success">Geometry</span>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="col-md-4">
                <!-- Safety Status -->
                <div class="dashboard-card bg-white p-4 mb-4">
                    <h4 class="fw-bold mb-3">🛡️ Safety Status</h4>
                    <div class="safety-status mb-3">
                        <i class="fas fa-shield-alt me-2"></i>
                        All Systems Operational
                    </div>
                    <ul class="list-unstyled">
                        <li><i class="fas fa-check text-success me-2"></i> Content filtering active</li>
                        <li><i class="fas fa-check text-success me-2"></i> Session time monitored</li>
                        <li><i class="fas fa-check text-success me-2"></i> AI responses reviewed</li>
                    </ul>
                </div>
                
                <!-- Quick Actions -->
                <div class="dashboard-card bg-white p-4">
                    <h4 class="fw-bold mb-3">⚡ Quick Actions</h4>
                    <div class="d-grid gap-2">
                        <button class="btn btn-warning" onclick="pauseSession()">
                            <i class="fas fa-pause me-2"></i>Pause Session
                        </button>
                        <button class="btn btn-info" onclick="sendMessage()">
                            <i class="fas fa-message me-2"></i>Send Message
                        </button>
                        <button class="btn btn-success" onclick="encourageChild()">
                            <i class="fas fa-heart me-2"></i>Send Encouragement
                        </button>
                    </div>
                    <small class="text-muted mt-2 d-block">
                        <span class="integration-marker">Parent-Child Communication System Integration Needed</span>
                    </small>
                </div>
            </div>
        </div>
    </div>
    
    <script>
        function pauseSession() {
            alert('🛑 Session Pause Request\n\nThis would pause Emma\'s current learning session.\n\n⚠️ Integration Note: Real-time session control requires WebSocket integration.');
        }
        
        function sendMessage() {
            const message = prompt('💬 Send a message to Emma:');
            if (message) {
                alert(`Message sent: "${message}"\n\n⚠️ Integration Note: Parent-child messaging system integration required.`);
            }
        }
        
        function encourageChild() {
            alert('💝 Encouragement Sent!\n\n"Great job on your math practice today, Emma! Keep up the excellent work!"\n\n⚠️ Integration Note: Real-time encouragement delivery system integration needed.');
        }
        
        // Simulate real-time updates
        setInterval(function() {
            const activities = [
                'Completed addition problem correctly',
                'Asked for help with fraction comparison',
                'Earned 50 XP points for streak bonus',
                'Started new geometry lesson',
                'Took a 2-minute break as recommended'
            ];
            
            const randomActivity = activities[Math.floor(Math.random() * activities.length)];
            const now = new Date();
            const timeStr = now.toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
            
            const feed = document.getElementById('activity-feed');
            const newActivity = document.createElement('div');
            newActivity.className = 'activity-item';
            newActivity.innerHTML = `<strong>${timeStr}</strong> - ${randomActivity}`;
            
            feed.insertBefore(newActivity, feed.firstChild);
            
            // Keep only last 5 activities
            while (feed.children.length > 5) {
                feed.removeChild(feed.lastChild);
            }
        }, 10000); // Update every 10 seconds
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return '''
    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 50px auto; padding: 20px; text-align: center;">
        <h1>🧠 SEAMO UI Testing Demo</h1>
        <p>Comprehensive UI testing with sample data and integration markers</p>
        <div style="margin: 30px 0;">
            <a href="/student" style="display: inline-block; margin: 10px; padding: 15px 30px; background: #007bff; color: white; text-decoration: none; border-radius: 5px;">👨‍🎓 Student Interface</a>
            <a href="/parent" style="display: inline-block; margin: 10px; padding: 15px 30px; background: #28a745; color: white; text-decoration: none; border-radius: 5px;">👩‍👧‍👦 Parent Dashboard</a>
        </div>
        <div style="background: #f8f9fa; padding: 20px; border-radius: 10px; margin-top: 30px;">
            <h3>🧪 Testing Features</h3>
            <ul style="text-align: left; max-width: 400px; margin: 0 auto;">
                <li>Interactive learning sessions with sample problems</li>
                <li>Progress tracking and visualization</li>
                <li>Gamification elements and achievements</li>
                <li>Parent monitoring dashboard</li>
                <li>Integration markers for backend connections</li>
                <li>Mock data indicators throughout</li>
            </ul>
        </div>
    </div>
    '''

@app.route('/student')
def student_dashboard():
    return render_template_string(MAIN_TEMPLATE, 
                                student=SAMPLE_STUDENT, 
                                problems=SAMPLE_PROBLEMS,
                                progress=PROGRESS_DATA)

@app.route('/parent')
def parent_dashboard():
    return render_template_string(PARENT_TEMPLATE)

@app.route('/api/problem')
def get_problem():
    problem = random.choice(SAMPLE_PROBLEMS)
    return jsonify({
        'success': True,
        'problem': problem,
        'ai_message': 'Here\'s a problem tailored for you!',
        'note': 'This is sample data - backend integration required for personalized problems'
    })

@app.route('/api/check_answer', methods=['POST'])
def check_answer():
    data = request.json
    is_correct = data.get('user_answer') == data.get('correct_answer')
    
    return jsonify({
        'success': True,
        'correct': is_correct,
        'feedback': 'Excellent work!' if is_correct else 'Good try! Let\'s work on this together.',
        'encouragement': 'Keep up the great work!' if is_correct else 'You\'re learning and improving!',
        'note': 'This is mock feedback - AI tutor integration required for personalized responses'
    })

@app.route('/favicon.ico')
def favicon():
    return app.send_static_file('favicon.ico')

if __name__ == '__main__':
    print('🚀 Starting SEAMO UI Testing Demo...')
    print('📱 Student Interface: http://localhost:5000/student')
    print('👩‍👧‍👦 Parent Dashboard: http://localhost:5000/parent')
    print('🧪 Features: Interactive learning, progress tracking, games, parent monitoring')
    print('⚠️  Note: Using sample data with integration markers')
    app.run(host='localhost', port=5000, debug=False)