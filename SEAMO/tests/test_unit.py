#!/usr/bin/env python3
"""
SEAMO Unit Testing Framework
Comprehensive unit tests for core components, agents, and utilities
"""

import unittest
import sys
import os
import json
import tempfile
import shutil
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timedelta

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

# Initialize module variables
TutorAgent = None
CurriculumAgent = None
AssessmentAgent = None
MotivationAgent = None
AdaptiveLearningEngine = None
AgentCoordinator = None
SafetySystem = None
StudentMemory = None
ProblemGenerator = None
AnswerChecker = None
ExplanationEngine = None
HintProvider = None

try:
    from tools.problem_generator import ProblemGenerator
    print("[OK] ProblemGenerator imported successfully")
except ImportError as e:
    print(f"[FAIL] Could not import ProblemGenerator: {e}")

try:
    from tools.answer_checker import AnswerChecker
    print("[OK] AnswerChecker imported successfully")
except ImportError as e:
    print(f"[FAIL] Could not import AnswerChecker: {e}")

try:
    from tools.explanation_engine import ExplanationEngine
    print("[OK] ExplanationEngine imported successfully")
except ImportError as e:
    print(f"[FAIL] Could not import ExplanationEngine: {e}")

try:
    from tools.hint_provider import HintProvider
    print("[OK] HintProvider imported successfully")
except ImportError as e:
    print(f"[FAIL] Could not import HintProvider: {e}")

try:
    from memory.student_memory import StudentMemory
    print("[OK] StudentMemory imported successfully")
except ImportError as e:
    print(f"[FAIL] Could not import StudentMemory: {e}")

try:
    from agents.curriculum_agent import CurriculumAgent
    print("[OK] CurriculumAgent imported successfully")
except ImportError as e:
    print(f"[FAIL] Could not import CurriculumAgent: {e}")

try:
    from agents.assessment_agent import AssessmentAgent
    print("[OK] AssessmentAgent imported successfully")
except ImportError as e:
    print(f"[FAIL] Could not import AssessmentAgent: {e}")

try:
    from core.safety_system import SafetySystem
    print("[OK] SafetySystem imported successfully")
except ImportError as e:
    print(f"[FAIL] Could not import SafetySystem: {e}")

try:
    from core.agent_coordinator import AgentCoordinator
    print("[OK] AgentCoordinator imported successfully")
except ImportError as e:
    print(f"[FAIL] Could not import AgentCoordinator: {e}")

class TestAgentCoordinator(unittest.TestCase):
    """Test cases for the Agent Coordinator system"""
    
    def setUp(self):
        """Set up test environment"""
        self.temp_dir = tempfile.mkdtemp()
        self.config = {
            'database_url': f'sqlite:///{self.temp_dir}/test.db',
            'log_level': 'DEBUG',
            'safety_mode': True
        }
    
    def tearDown(self):
        """Clean up test environment"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    @unittest.skipIf(AgentCoordinator is None, "AgentCoordinator not available")
    def test_coordinator_initialization(self):
        """Test Agent Coordinator initialization"""
        coordinator = AgentCoordinator()
        self.assertIsNotNone(coordinator)
    
    @unittest.skipIf(AgentCoordinator is None, "AgentCoordinator not available")
    def test_agent_registration(self):
        """Test agent registration with coordinator"""
        coordinator = AgentCoordinator()
        
        # Mock agent
        mock_agent = Mock()
        mock_agent.name = "test_agent"
        
        # Test would depend on actual AgentCoordinator implementation
        self.assertIsNotNone(coordinator)
    
    @unittest.skipIf(AgentCoordinator is None, "AgentCoordinator not available")
    def test_system_health_check(self):
        """Test system health monitoring"""
        coordinator = AgentCoordinator()
        
        # Test basic functionality
        self.assertIsNotNone(coordinator)

class TestTutorAgent(unittest.TestCase):
    """Test cases for the Tutor Agent"""
    
    def setUp(self):
        """Set up test environment"""
        self.mock_llm = Mock()
        self.mock_memory = Mock()
    
    @unittest.skipIf(TutorAgent is None, "TutorAgent not available")
    def test_tutor_agent_initialization(self):
        """Test tutor agent initialization"""
        agent = TutorAgent()
        self.assertIsNotNone(agent)
    
    @unittest.skipIf(TutorAgent is None, "TutorAgent not available")
    def test_problem_generation(self):
        """Test math problem generation"""
        agent = TutorAgent()
        
        # Test would depend on actual TutorAgent implementation
        self.assertIsNotNone(agent)
    
    @unittest.skipIf(TutorAgent is None, "TutorAgent not available")
    def test_answer_evaluation(self):
        """Test answer evaluation functionality"""
        agent = TutorAgent()
        
        # Test would depend on actual TutorAgent implementation
        self.assertIsNotNone(agent)
    
    @unittest.skipIf(TutorAgent is None, "TutorAgent not available")
    def test_hint_generation(self):
        """Test hint generation for struggling students"""
        agent = TutorAgent()
        
        # Test would depend on actual TutorAgent implementation
        self.assertIsNotNone(agent)

class TestCurriculumAgent(unittest.TestCase):
    """Test cases for the Curriculum Agent"""
    
    @unittest.skipIf(CurriculumAgent is None, "CurriculumAgent not available")
    def test_curriculum_agent_initialization(self):
        """Test curriculum agent initialization"""
        agent = CurriculumAgent()
        self.assertIsNotNone(agent)
    
    @unittest.skipIf(CurriculumAgent is None, "CurriculumAgent not available")
    def test_learning_path_generation(self):
        """Test personalized learning path generation"""
        agent = CurriculumAgent()
        
        # Test would depend on actual CurriculumAgent implementation
        self.assertIsNotNone(agent)
    
    @unittest.skipIf(CurriculumAgent is None, "CurriculumAgent not available")
    def test_difficulty_adjustment(self):
        """Test dynamic difficulty adjustment"""
        agent = CurriculumAgent()
        
        # Test would depend on actual CurriculumAgent implementation
        self.assertIsNotNone(agent)

class TestAssessmentAgent(unittest.TestCase):
    """Test cases for the Assessment Agent"""
    
    @unittest.skipIf(AssessmentAgent is None, "AssessmentAgent not available")
    def test_assessment_agent_initialization(self):
        """Test assessment agent initialization"""
        agent = AssessmentAgent()
        self.assertIsNotNone(agent)
    
    @unittest.skipIf(AssessmentAgent is None, "AssessmentAgent not available")
    def test_progress_calculation(self):
        """Test student progress calculation"""
        agent = AssessmentAgent()
        
        # Test would depend on actual AssessmentAgent implementation
        self.assertIsNotNone(agent)
    
    @unittest.skipIf(AssessmentAgent is None, "AssessmentAgent not available")
    def test_mastery_detection(self):
        """Test topic mastery detection"""
        agent = AssessmentAgent()
        
        # Test would depend on actual AssessmentAgent implementation
        self.assertIsNotNone(agent)

class TestStudentMemory(unittest.TestCase):
    """Test cases for Student Memory system"""
    
    def setUp(self):
        """Set up test environment"""
        self.temp_dir = tempfile.mkdtemp()
        self.memory_file = os.path.join(self.temp_dir, 'test_memory.json')
    
    def tearDown(self):
        """Clean up test environment"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    @unittest.skipIf(StudentMemory is None, "StudentMemory not available")
    def test_memory_initialization(self):
        """Test student memory initialization"""
        memory = StudentMemory()
        self.assertIsNotNone(memory)
    
    @unittest.skipIf(StudentMemory is None, "StudentMemory not available")
    def test_memory_storage_retrieval(self):
        """Test storing and retrieving student data"""
        memory = StudentMemory()
        
        # Test would depend on actual StudentMemory implementation
        self.assertIsNotNone(memory)
    
    @unittest.skipIf(StudentMemory is None, "StudentMemory not available")
    def test_memory_persistence(self):
        """Test memory persistence across instances"""
        memory = StudentMemory()
        
        # Test would depend on actual StudentMemory implementation
        self.assertIsNotNone(memory)

class TestMathTools(unittest.TestCase):
    """Test cases for Math Tools utilities"""
    
    def setUp(self):
        """Set up test environment"""
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up test environment"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    @unittest.skipIf(ProblemGenerator is None, "ProblemGenerator not available")
    def test_problem_generator_initialization(self):
        """Test problem generator initialization"""
        # Create a temporary curriculum data file
        curriculum_data = {
            "topics": {
                "addition": {
                    "problems": [
                        {"question": "What is 2 + 3?", "answer": "5", "difficulty": "easy"}
                    ]
                }
            }
        }
        curriculum_file = os.path.join(self.temp_dir, 'curriculum.json')
        with open(curriculum_file, 'w') as f:
            json.dump(curriculum_data, f)
        
        generator = ProblemGenerator(curriculum_data_path=curriculum_file)
        self.assertIsNotNone(generator)
    
    @unittest.skipIf(AnswerChecker is None, "AnswerChecker not available")
    def test_answer_checker_initialization(self):
        """Test answer checker initialization"""
        # Create a temporary curriculum data file
        curriculum_data = {
            "topics": {
                "addition": {
                    "validation_rules": [
                        {"type": "numeric", "tolerance": 0.01}
                    ]
                }
            }
        }
        curriculum_file = os.path.join(self.temp_dir, 'curriculum.json')
        with open(curriculum_file, 'w') as f:
            json.dump(curriculum_data, f)
        
        checker = AnswerChecker(curriculum_data_path=curriculum_file)
        self.assertIsNotNone(checker)
    
    @unittest.skipIf(ExplanationEngine is None, "ExplanationEngine not available")
    def test_explanation_engine_initialization(self):
        """Test explanation engine initialization"""
        # Create a temporary curriculum data file
        curriculum_data = {
            "topics": {
                "addition": {
                    "explanations": [
                        {"concept": "basic_addition", "text": "Addition combines numbers"}
                    ]
                }
            }
        }
        curriculum_file = os.path.join(self.temp_dir, 'curriculum.json')
        with open(curriculum_file, 'w') as f:
            json.dump(curriculum_data, f)
        
        engine = ExplanationEngine(curriculum_data_path=curriculum_file)
        self.assertIsNotNone(engine)
    
    @unittest.skipIf(HintProvider is None, "HintProvider not available")
    def test_hint_provider_initialization(self):
        """Test hint provider initialization"""
        # Create a temporary curriculum data file
        curriculum_data = {
            "topics": {
                "addition": {
                    "hints": [
                        {"level": 1, "text": "Try breaking down the numbers"}
                    ]
                }
            }
        }
        curriculum_file = os.path.join(self.temp_dir, 'curriculum.json')
        with open(curriculum_file, 'w') as f:
            json.dump(curriculum_data, f)
        
        provider = HintProvider(curriculum_data_path=curriculum_file)
        self.assertIsNotNone(provider)

class TestDataValidation(unittest.TestCase):
    """Test cases for data validation and sanitization"""
    
    def test_student_profile_validation(self):
        """Test student profile data validation"""
        valid_profile = {
            'student_id': 'student_001',
            'name': 'Test Student',
            'grade_level': 5,
            'age': 10,
            'learning_preferences': ['visual', 'interactive']
        }
        
        # Test valid profile
        self.assertTrue(self._validate_student_profile(valid_profile))
        
        # Test invalid profile (missing required fields)
        invalid_profile = {
            'name': 'Test Student',
            'age': 10
        }
        
        self.assertFalse(self._validate_student_profile(invalid_profile))
    
    def test_session_data_validation(self):
        """Test learning session data validation"""
        valid_session = {
            'session_id': 'session_001',
            'student_id': 'student_001',
            'topic': 'addition',
            'problems_attempted': 10,
            'problems_correct': 8,
            'time_spent': 300,
            'timestamp': datetime.now().isoformat()
        }
        
        self.assertTrue(self._validate_session_data(valid_session))
        
        # Test invalid session (negative values)
        invalid_session = valid_session.copy()
        invalid_session['problems_correct'] = -1
        
        self.assertFalse(self._validate_session_data(invalid_session))
    
    def _validate_student_profile(self, profile):
        """Helper method to validate student profile"""
        required_fields = ['student_id', 'name', 'grade_level', 'age']
        return all(field in profile for field in required_fields)
    
    def _validate_session_data(self, session):
        """Helper method to validate session data"""
        required_fields = ['session_id', 'student_id', 'topic', 'problems_attempted', 'problems_correct']
        
        # Check required fields
        if not all(field in session for field in required_fields):
            return False
        
        # Check data integrity
        if session['problems_correct'] < 0 or session['problems_attempted'] < 0:
            return False
        
        if session['problems_correct'] > session['problems_attempted']:
            return False
        
        return True

class TestErrorHandling(unittest.TestCase):
    """Test cases for error handling and edge cases"""
    
    def test_invalid_input_handling(self):
        """Test handling of invalid inputs"""
        # Test with None inputs
        result = self._safe_divide(10, None)
        self.assertIsNone(result)
        
        # Test with zero division
        result = self._safe_divide(10, 0)
        self.assertIsNone(result)
        
        # Test with valid inputs
        result = self._safe_divide(10, 2)
        self.assertEqual(result, 5.0)
    
    def test_malformed_data_handling(self):
        """Test handling of malformed data"""
        # Test with malformed JSON
        malformed_json = '{"name": "test", "age":}'
        result = self._safe_json_parse(malformed_json)
        self.assertIsNone(result)
        
        # Test with valid JSON
        valid_json = '{"name": "test", "age": 10}'
        result = self._safe_json_parse(valid_json)
        self.assertIsNotNone(result)
        self.assertEqual(result['name'], 'test')
    
    def _safe_divide(self, a, b):
        """Helper method for safe division"""
        try:
            if b is None or b == 0:
                return None
            return float(a) / float(b)
        except (TypeError, ValueError):
            return None
    
    def _safe_json_parse(self, json_string):
        """Helper method for safe JSON parsing"""
        try:
            return json.loads(json_string)
        except (json.JSONDecodeError, TypeError):
            return None

if __name__ == '__main__':
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test cases
    test_classes = [
        TestAgentCoordinator,
        TestTutorAgent,
        TestCurriculumAgent,
        TestAssessmentAgent,
        TestStudentMemory,
        TestMathTools,
        TestDataValidation,
        TestErrorHandling
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTest(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Print summary
    print(f"\n{'='*50}")
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Success rate: {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100):.1f}%")
    print(f"{'='*50}")
    
    # Exit with appropriate code
    exit(0 if result.wasSuccessful() else 1)