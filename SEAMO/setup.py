#!/usr/bin/env python3
"""
SEAMO AI Math Tutor - Setup Script

This script helps set up the SEAMO system by:
- Installing required dependencies
- Creating necessary directories
- Setting up configuration files
- Initializing the database
- Running basic system checks
"""

import os
import sys
import json
import subprocess
import sqlite3
from pathlib import Path
from datetime import datetime

class SEAMOSetup:
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.src_dir = self.project_root / 'src'
        self.data_dir = self.project_root / 'data'
        self.logs_dir = self.project_root / 'logs'
        self.config_dir = self.project_root / 'config'
        self.static_dir = self.project_root / 'src' / 'ui' / 'static'
        
        self.setup_log = []
        
    def log(self, message, level="INFO"):
        """Log setup messages"""
        timestamp = datetime.now().strftime('%H:%M:%S')
        log_entry = f"[{timestamp}] {level}: {message}"
        self.setup_log.append(log_entry)
        
        # Color coding for console output (disabled on Windows to avoid encoding issues)
        try:
            # Try to print with colors on Unix systems
            if os.name != 'nt':
                colors = {
                    'INFO': '\033[94m',    # Blue
                    'SUCCESS': '\033[92m', # Green
                    'WARNING': '\033[93m', # Yellow
                    'ERROR': '\033[91m',   # Red
                    'ENDC': '\033[0m'      # End color
                }
                color = colors.get(level, colors['INFO'])
                print(f"{color}{log_entry}{colors['ENDC']}")
            else:
                # Simple output for Windows
                print(log_entry)
        except UnicodeEncodeError:
            # Fallback for encoding issues
            safe_message = message.encode('ascii', 'replace').decode('ascii')
            safe_entry = f"[{timestamp}] {level}: {safe_message}"
            print(safe_entry)
    
    def check_python_version(self):
        """Check if Python version is compatible"""
        self.log("Checking Python version...")
        
        version = sys.version_info
        if version.major < 3 or (version.major == 3 and version.minor < 8):
            self.log(f"Python {version.major}.{version.minor} detected. Python 3.8+ required.", "ERROR")
            return False
        
        self.log(f"Python {version.major}.{version.minor}.{version.micro} - Compatible [OK]", "SUCCESS")
        return True
    
    def install_dependencies(self):
        """Install required Python packages"""
        self.log("Installing dependencies...")
        
        requirements_file = self.project_root / 'requirements.txt'
        
        if not requirements_file.exists():
            self.log("requirements.txt not found. Creating basic requirements...", "WARNING")
            self.create_requirements_file()
        
        try:
            # Upgrade pip first
            subprocess.run([sys.executable, '-m', 'pip', 'install', '--upgrade', 'pip'], 
                         check=True, capture_output=True)
            
            # Install requirements
            result = subprocess.run(
                [sys.executable, '-m', 'pip', 'install', '-r', str(requirements_file)],
                check=True, capture_output=True, text=True
            )
            
            self.log("Dependencies installed successfully [OK]", "SUCCESS")
            return True
            
        except subprocess.CalledProcessError as e:
            self.log(f"Failed to install dependencies: {e.stderr}", "ERROR")
            return False
    
    def create_requirements_file(self):
        """Create a basic requirements.txt if it doesn't exist"""
        requirements = [
            "flask>=2.3.0",
            "flask-socketio>=5.3.0",
            "flask-cors>=4.0.0",
            "openai>=1.0.0",
            "numpy>=1.24.0",
            "pandas>=2.0.0",
            "scikit-learn>=1.3.0",
            "matplotlib>=3.7.0",
            "seaborn>=0.12.0",
            "plotly>=5.15.0",
            "requests>=2.31.0",
            "python-dotenv>=1.0.0",
            "pydantic>=2.0.0",
            "sqlalchemy>=2.0.0",
            "alembic>=1.11.0",
            "bcrypt>=4.0.0",
            "jwt>=1.3.0",
            "python-socketio>=5.8.0",
            "eventlet>=0.33.0",
            "gunicorn>=21.0.0",
            "python-dateutil>=2.8.0",
            "pytz>=2023.3",
            "colorama>=0.4.6",
            "tqdm>=4.65.0",
            "rich>=13.4.0"
        ]
        
        requirements_file = self.project_root / 'requirements.txt'
        with open(requirements_file, 'w') as f:
            f.write('\n'.join(requirements))
        
        self.log("Created basic requirements.txt [OK]", "SUCCESS")
    
    def create_directories(self):
        """Create necessary project directories"""
        self.log("Creating project directories...")
        
        directories = [
            self.data_dir,
            self.logs_dir,
            self.config_dir,
            self.static_dir / 'css',
            self.static_dir / 'js',
            self.static_dir / 'images',
            self.data_dir / 'curriculum',
            self.data_dir / 'student_profiles',
            self.data_dir / 'learning_sessions',
            self.logs_dir / 'system',
            self.logs_dir / 'safety',
            self.logs_dir / 'parent_dashboard'
        ]
        
        for directory in directories:
            try:
                directory.mkdir(parents=True, exist_ok=True)
                self.log(f"Created directory: {directory.relative_to(self.project_root)} [OK]", "SUCCESS")
            except Exception as e:
                self.log(f"Failed to create directory {directory}: {e}", "ERROR")
                return False
        
        return True
    
    def create_config_files(self):
        """Create configuration files"""
        self.log("Creating configuration files...")
        
        # Main configuration
        config = {
            "system": {
                "name": "SEAMO AI Math Tutor",
                "version": "1.0.0",
                "debug": True,
                "log_level": "INFO"
            },
            "database": {
                "type": "sqlite",
                "path": "data/seamo.db",
                "backup_enabled": True,
                "backup_interval_hours": 24
            },
            "ai": {
                "provider": "openai",
                "model": "gpt-4",
                "temperature": 0.7,
                "max_tokens": 1000,
                "timeout": 30
            },
            "safety": {
                "content_filtering": True,
                "session_time_limit_minutes": 120,
                "break_reminder_minutes": 30,
                "parent_notification_enabled": True
            },
            "learning": {
                "adaptive_difficulty": True,
                "personalization_enabled": True,
                "gamification_enabled": True,
                "progress_tracking": True
            },
            "ui": {
                "student_port": 5001,
                "parent_port": 5002,
                "theme": "default",
                "language": "en"
            }
        }
        
        config_file = self.config_dir / 'config.json'
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2)
        
        self.log("Created main configuration file [OK]", "SUCCESS")
        
        # Environment file template
        env_template = """
# SEAMO AI Math Tutor Environment Configuration
# Copy this file to .env and fill in your actual values

# OpenAI API Configuration
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_ORG_ID=your_openai_org_id_here

# Flask Configuration
FLASK_SECRET_KEY=your_secret_key_here
FLASK_ENV=development

# Database Configuration
DATABASE_URL=sqlite:///data/seamo.db

# Safety and Monitoring
SAFETY_WEBHOOK_URL=your_webhook_url_here
PARENT_NOTIFICATION_EMAIL=your_email_service_config

# External Services
EMAIL_SERVICE_API_KEY=your_email_service_key
ANALYTICS_API_KEY=your_analytics_key

# Development Settings
DEBUG=True
TESTING=False
""".strip()
        
        env_file = self.project_root / '.env.template'
        with open(env_file, 'w') as f:
            f.write(env_template)
        
        self.log("Created .env.template file [OK]", "SUCCESS")
        
        return True
    
    def initialize_database(self):
        """Initialize the SQLite database with required tables"""
        self.log("Initializing database...")
        
        db_path = self.data_dir / 'seamo.db'
        
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Create tables
            tables = [
                """
                CREATE TABLE IF NOT EXISTS students (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    grade INTEGER NOT NULL,
                    learning_style TEXT,
                    current_level TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """,
                """
                CREATE TABLE IF NOT EXISTS parents (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """,
                """
                CREATE TABLE IF NOT EXISTS learning_sessions (
                    id TEXT PRIMARY KEY,
                    student_id TEXT NOT NULL,
                    topic TEXT NOT NULL,
                    start_time TIMESTAMP NOT NULL,
                    end_time TIMESTAMP,
                    problems_solved INTEGER DEFAULT 0,
                    correct_answers INTEGER DEFAULT 0,
                    hints_used INTEGER DEFAULT 0,
                    session_data TEXT,
                    FOREIGN KEY (student_id) REFERENCES students (id)
                )
                """,
                """
                CREATE TABLE IF NOT EXISTS interactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id TEXT NOT NULL,
                    session_id TEXT,
                    problem_id TEXT,
                    student_answer TEXT,
                    correct_answer TEXT,
                    is_correct BOOLEAN,
                    attempts INTEGER DEFAULT 1,
                    time_taken INTEGER,
                    hints_used INTEGER DEFAULT 0,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (student_id) REFERENCES students (id),
                    FOREIGN KEY (session_id) REFERENCES learning_sessions (id)
                )
                """,
                """
                CREATE TABLE IF NOT EXISTS safety_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id TEXT,
                    event_type TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    message TEXT NOT NULL,
                    metadata TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (student_id) REFERENCES students (id)
                )
                """,
                """
                CREATE TABLE IF NOT EXISTS parent_child_relationships (
                    parent_id TEXT NOT NULL,
                    student_id TEXT NOT NULL,
                    relationship_type TEXT DEFAULT 'parent',
                    permissions TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY (parent_id, student_id),
                    FOREIGN KEY (parent_id) REFERENCES parents (id),
                    FOREIGN KEY (student_id) REFERENCES students (id)
                )
                """
            ]
            
            for table_sql in tables:
                cursor.execute(table_sql)
            
            # Create indexes for better performance
            indexes = [
                "CREATE INDEX IF NOT EXISTS idx_sessions_student_id ON learning_sessions(student_id)",
                "CREATE INDEX IF NOT EXISTS idx_interactions_student_id ON interactions(student_id)",
                "CREATE INDEX IF NOT EXISTS idx_interactions_timestamp ON interactions(timestamp)",
                "CREATE INDEX IF NOT EXISTS idx_safety_logs_student_id ON safety_logs(student_id)",
                "CREATE INDEX IF NOT EXISTS idx_safety_logs_timestamp ON safety_logs(timestamp)"
            ]
            
            for index_sql in indexes:
                cursor.execute(index_sql)
            
            conn.commit()
            conn.close()
            
            self.log("Database initialized successfully [OK]", "SUCCESS")
            return True
            
        except Exception as e:
            self.log(f"Failed to initialize database: {e}", "ERROR")
            return False
    
    def create_sample_data(self):
        """Create sample curriculum and learning data"""
        self.log("Creating sample data...")
        
        # Sample curriculum data
        curriculum = {
            "grade_7": {
                "topics": [
                    {
                        "id": "basic_algebra",
                        "name": "Basic Algebra",
                        "description": "Introduction to algebraic expressions and equations",
                        "difficulty_levels": ["easy", "medium", "hard"],
                        "prerequisites": [],
                        "learning_objectives": [
                            "Solve simple linear equations",
                            "Understand variables and expressions",
                            "Apply algebraic thinking to word problems"
                        ]
                    },
                    {
                        "id": "fractions",
                        "name": "Fractions",
                        "description": "Working with fractions, decimals, and percentages",
                        "difficulty_levels": ["easy", "medium", "hard"],
                        "prerequisites": [],
                        "learning_objectives": [
                            "Add and subtract fractions",
                            "Multiply and divide fractions",
                            "Convert between fractions, decimals, and percentages"
                        ]
                    },
                    {
                        "id": "geometry",
                        "name": "Geometry",
                        "description": "Basic geometric shapes, area, and perimeter",
                        "difficulty_levels": ["easy", "medium", "hard"],
                        "prerequisites": [],
                        "learning_objectives": [
                            "Calculate area and perimeter of basic shapes",
                            "Understand geometric properties",
                            "Apply geometric concepts to real-world problems"
                        ]
                    }
                ]
            }
        }
        
        curriculum_file = self.data_dir / 'curriculum' / 'curriculum_data.json'
        with open(curriculum_file, 'w') as f:
            json.dump(curriculum, f, indent=2)
        
        # Sample learning plan
        learning_plan = {
            "grade_7": {
                "sequence": [
                    {"topic": "basic_algebra", "difficulty": "easy", "estimated_time": 30},
                    {"topic": "fractions", "difficulty": "easy", "estimated_time": 45},
                    {"topic": "geometry", "difficulty": "easy", "estimated_time": 40},
                    {"topic": "basic_algebra", "difficulty": "medium", "estimated_time": 45},
                    {"topic": "fractions", "difficulty": "medium", "estimated_time": 50},
                    {"topic": "geometry", "difficulty": "medium", "estimated_time": 45}
                ],
                "adaptive_rules": {
                    "success_threshold": 0.8,
                    "difficulty_increase_condition": "3_consecutive_correct",
                    "difficulty_decrease_condition": "2_consecutive_incorrect",
                    "topic_mastery_threshold": 0.85
                }
            }
        }
        
        learning_plan_file = self.data_dir / 'curriculum' / 'learning_plan.json'
        with open(learning_plan_file, 'w') as f:
            json.dump(learning_plan, f, indent=2)
        
        self.log("Sample data created successfully [OK]", "SUCCESS")
        return True
    
    def run_system_checks(self):
        """Run basic system checks to verify setup"""
        self.log("Running system checks...")
        
        checks = [
            ("Python version", self.check_python_version),
            ("Project directories", lambda: all(d.exists() for d in [self.data_dir, self.logs_dir, self.config_dir])),
            ("Configuration files", lambda: (self.config_dir / 'config.json').exists()),
            ("Database file", lambda: (self.data_dir / 'seamo.db').exists()),
            ("Curriculum data", lambda: (self.data_dir / 'curriculum' / 'curriculum_data.json').exists())
        ]
        
        all_passed = True
        
        for check_name, check_func in checks:
            try:
                if callable(check_func):
                    result = check_func()
                else:
                    result = check_func
                
                if result:
                    self.log(f"{check_name}: PASS [OK]", "SUCCESS")
                else:
                    self.log(f"{check_name}: FAIL [ERROR]", "ERROR")
                    all_passed = False
                    
            except Exception as e:
                self.log(f"{check_name}: ERROR - {e}", "ERROR")
                all_passed = False
        
        return all_passed
    
    def create_startup_scripts(self):
        """Create convenient startup scripts"""
        self.log("Creating startup scripts...")
        
        # Windows batch file
        batch_content = """
@echo off
echo Starting SEAMO AI Math Tutor...
echo.

echo Starting Student Interface...
start "SEAMO Student" cmd /k "python src/ui/student_app.py"

echo Starting Parent Dashboard...
start "SEAMO Parent" cmd /k "python src/ui/parent_dashboard_app.py"

echo.
echo SEAMO is starting up...
echo Student Interface: http://localhost:5001
echo Parent Dashboard: http://localhost:5002
echo.
pause
""".strip()
        
        batch_file = self.project_root / 'start_seamo.bat'
        with open(batch_file, 'w') as f:
            f.write(batch_content)
        
        # Shell script for Unix systems
        shell_content = """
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
""".strip()
        
        shell_file = self.project_root / 'start_seamo.sh'
        with open(shell_file, 'w') as f:
            f.write(shell_content)
        
        # Make shell script executable on Unix systems
        try:
            os.chmod(shell_file, 0o755)
        except:
            pass  # Windows doesn't support chmod
        
        self.log("Startup scripts created [OK]", "SUCCESS")
        return True
    
    def save_setup_log(self):
        """Save setup log to file"""
        log_file = self.logs_dir / 'setup.log'
        
        with open(log_file, 'w') as f:
            f.write(f"SEAMO Setup Log - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 60 + "\n\n")
            
            for entry in self.setup_log:
                f.write(entry + "\n")
        
        self.log(f"Setup log saved to: {log_file.relative_to(self.project_root)} [OK]", "SUCCESS")
    
    def run_full_setup(self):
        """Run the complete setup process"""
        print("SEAMO AI Math Tutor - Setup Script")
        print("=" * 50)
        print(f"Setup started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        
        setup_steps = [
            ("Checking Python version", self.check_python_version),
            ("Installing dependencies", self.install_dependencies),
            ("Creating directories", self.create_directories),
            ("Creating configuration files", self.create_config_files),
            ("Initializing database", self.initialize_database),
            ("Creating sample data", self.create_sample_data),
            ("Creating startup scripts", self.create_startup_scripts),
            ("Running system checks", self.run_system_checks)
        ]
        
        failed_steps = []
        
        for step_name, step_func in setup_steps:
            self.log(f"\n--- {step_name} ---")
            try:
                if not step_func():
                    failed_steps.append(step_name)
            except Exception as e:
                self.log(f"Step failed with exception: {e}", "ERROR")
                failed_steps.append(step_name)
        
        # Save setup log
        self.save_setup_log()
        
        # Final summary
        print("\n" + "=" * 50)
        if not failed_steps:
            self.log("SETUP COMPLETED SUCCESSFULLY!", "SUCCESS")
            print("\nSEAMO AI Math Tutor is ready to use!")
            print("\nNext steps:")
            print("1. Copy .env.template to .env and fill in your API keys")
            print("2. Run 'python demo.py' to test the system")
            print("3. Use 'start_seamo.bat' (Windows) or './start_seamo.sh' (Unix) to start the applications")
            print("\nAccess URLs:")
            print("- Student Interface: http://localhost:5001")
            print("- Parent Dashboard: http://localhost:5002")
        else:
            self.log("SETUP COMPLETED WITH ERRORS", "ERROR")
            print(f"\nFailed steps: {', '.join(failed_steps)}")
            print("Please check the setup log for details and resolve the issues.")
        
        print(f"\nSetup completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        return len(failed_steps) == 0

def main():
    """Main function to run setup"""
    try:
        setup = SEAMOSetup()
        success = setup.run_full_setup()
        sys.exit(0 if success else 1)
        
    except KeyboardInterrupt:
        print("\nSetup interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\nSetup failed with error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()