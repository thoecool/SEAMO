"""Answer Checker Tool for SEAMO AI Math Tutor

This module validates student answers, provides detailed feedback,
and identifies common mistake patterns for personalized learning.
"""

import json
import re
from typing import Dict, List, Optional, Any, Tuple, Union
from dataclasses import dataclass
from enum import Enum
import difflib

class AnswerStatus(Enum):
    CORRECT = "correct"
    INCORRECT = "incorrect"
    PARTIALLY_CORRECT = "partially_correct"
    INVALID_FORMAT = "invalid_format"
    CLOSE_ATTEMPT = "close_attempt"

class MistakeType(Enum):
    COUNTING_ERROR = "counting_error"
    ARITHMETIC_ERROR = "arithmetic_error"
    CONCEPTUAL_ERROR = "conceptual_error"
    CARELESS_ERROR = "careless_error"
    FORMAT_ERROR = "format_error"
    LOGIC_ERROR = "logic_error"

@dataclass
class AnswerFeedback:
    """Comprehensive feedback for student answers"""
    status: AnswerStatus
    is_correct: bool
    confidence_score: float  # 0-1, how confident we are in the assessment
    feedback_message: str
    encouragement_message: str
    mistake_type: Optional[MistakeType]
    mistake_explanation: str
    learning_hints: List[str]
    next_steps: List[str]
    visual_feedback: List[str]
    estimated_understanding: float  # 0-1, student's understanding level
    metadata: Dict[str, Any]

@dataclass
class Problem:
    """Problem structure for answer checking"""
    question: str
    correct_answer: Any
    problem_type: str
    topic: str
    subtopic: str
    difficulty_level: str
    acceptable_formats: List[str]
    partial_credit_rules: Dict[str, float]
    common_mistakes: List[Dict[str, Any]]
    metadata: Dict[str, Any]

class AnswerChecker:
    """Validates student answers and provides detailed feedback"""
    
    def __init__(self, curriculum_data_path: str):
        """Initialize with curriculum data and mistake patterns"""
        with open(curriculum_data_path, 'r') as f:
            self.curriculum_data = json.load(f)
        
        self.mistake_patterns = self._load_mistake_patterns()
        self.feedback_templates = self._load_feedback_templates()
        self.encouragement_messages = self._load_encouragement_messages()
        
    def check_answer(self, 
                    student_answer: Any, 
                    problem: Problem,
                    student_context: Optional[Dict] = None) -> AnswerFeedback:
        """Main method to check student answer and provide feedback"""
        
        # Normalize and validate input format
        normalized_answer = self._normalize_answer(student_answer, problem)
        format_valid, format_message = self._validate_format(normalized_answer, problem)
        
        if not format_valid:
            return self._create_format_error_feedback(format_message, problem)
        
        # Check correctness
        correctness_result = self._check_correctness(normalized_answer, problem)
        
        # Identify mistake patterns if incorrect
        mistake_analysis = None
        if not correctness_result['is_correct']:
            mistake_analysis = self._analyze_mistake(normalized_answer, problem, student_context)
        
        # Generate comprehensive feedback
        feedback = self._generate_feedback(
            correctness_result, 
            mistake_analysis, 
            problem, 
            student_context
        )
        
        return feedback
    
    def check_multiple_answers(self, 
                             student_answers: List[Any], 
                             problems: List[Problem],
                             student_context: Optional[Dict] = None) -> List[AnswerFeedback]:
        """Check multiple answers and provide batch feedback"""
        
        feedbacks = []
        for answer, problem in zip(student_answers, problems):
            feedback = self.check_answer(answer, problem, student_context)
            feedbacks.append(feedback)
        
        # Analyze patterns across multiple answers
        pattern_analysis = self._analyze_answer_patterns(feedbacks)
        
        # Update feedbacks with pattern insights
        for i, feedback in enumerate(feedbacks):
            feedback.metadata['pattern_analysis'] = pattern_analysis
        
        return feedbacks
    
    def _normalize_answer(self, student_answer: Any, problem: Problem) -> Any:
        """Normalize student answer for comparison"""
        
        if isinstance(student_answer, str):
            # Remove extra whitespace
            answer = student_answer.strip()
            
            # Handle common text variations
            answer = answer.lower()
            
            # Try to convert to number if expected
            if problem.problem_type in ['counting', 'addition', 'subtraction', 'comparison']:
                # Extract numbers from text
                numbers = re.findall(r'\d+', answer)
                if numbers:
                    try:
                        return int(numbers[0])
                    except ValueError:
                        pass
            
            # Handle word numbers
            word_to_num = {
                'zero': 0, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5,
                'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10,
                'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15,
                'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19, 'twenty': 20
            }
            
            for word, num in word_to_num.items():
                if word in answer:
                    return num
            
            return answer
        
        return student_answer
    
    def _validate_format(self, answer: Any, problem: Problem) -> Tuple[bool, str]:
        """Validate answer format"""
        
        acceptable_formats = problem.acceptable_formats
        
        if 'number' in acceptable_formats:
            if isinstance(answer, (int, float)):
                return True, ""
            try:
                float(str(answer))
                return True, ""
            except (ValueError, TypeError):
                return False, "Please enter a number."
        
        if 'text' in acceptable_formats:
            if isinstance(answer, str) and len(answer.strip()) > 0:
                return True, ""
            return False, "Please enter your answer in words."
        
        if 'list' in acceptable_formats:
            if isinstance(answer, list):
                return True, ""
            return False, "Please provide your answer as a list."
        
        return True, ""  # Default to valid if no specific format required
    
    def _check_correctness(self, student_answer: Any, problem: Problem) -> Dict[str, Any]:
        """Check if answer is correct"""
        
        correct_answer = problem.correct_answer
        
        # Direct comparison
        if student_answer == correct_answer:
            return {
                'is_correct': True,
                'status': AnswerStatus.CORRECT,
                'confidence': 1.0,
                'match_type': 'exact'
            }
        
        # Numerical tolerance for floating point
        if isinstance(student_answer, (int, float)) and isinstance(correct_answer, (int, float)):
            if abs(student_answer - correct_answer) < 0.001:
                return {
                    'is_correct': True,
                    'status': AnswerStatus.CORRECT,
                    'confidence': 1.0,
                    'match_type': 'numerical_tolerance'
                }
        
        # Check for close attempts (off by 1, etc.)
        close_attempt = self._check_close_attempt(student_answer, correct_answer, problem)
        if close_attempt['is_close']:
            return {
                'is_correct': False,
                'status': AnswerStatus.CLOSE_ATTEMPT,
                'confidence': 0.8,
                'match_type': 'close_attempt',
                'closeness_info': close_attempt
            }
        
        # Check partial credit
        partial_credit = self._check_partial_credit(student_answer, problem)
        if partial_credit['has_partial_credit']:
            return {
                'is_correct': False,
                'status': AnswerStatus.PARTIALLY_CORRECT,
                'confidence': 0.9,
                'match_type': 'partial_credit',
                'partial_info': partial_credit
            }
        
        return {
            'is_correct': False,
            'status': AnswerStatus.INCORRECT,
            'confidence': 0.9,
            'match_type': 'no_match'
        }
    
    def _check_close_attempt(self, student_answer: Any, correct_answer: Any, problem: Problem) -> Dict[str, Any]:
        """Check if student answer is close to correct answer"""
        
        if isinstance(student_answer, (int, float)) and isinstance(correct_answer, (int, float)):
            difference = abs(student_answer - correct_answer)
            
            # For counting problems, off by 1-2 is close
            if problem.problem_type == 'counting' and difference <= 2:
                return {
                    'is_close': True,
                    'difference': difference,
                    'type': 'counting_close'
                }
            
            # For arithmetic, small differences are close
            if problem.problem_type in ['addition', 'subtraction'] and difference <= 3:
                return {
                    'is_close': True,
                    'difference': difference,
                    'type': 'arithmetic_close'
                }
        
        # String similarity for text answers
        if isinstance(student_answer, str) and isinstance(correct_answer, str):
            similarity = difflib.SequenceMatcher(None, student_answer.lower(), correct_answer.lower()).ratio()
            if similarity > 0.7:
                return {
                    'is_close': True,
                    'similarity': similarity,
                    'type': 'text_similar'
                }
        
        return {'is_close': False}
    
    def _check_partial_credit(self, student_answer: Any, problem: Problem) -> Dict[str, Any]:
        """Check for partial credit based on problem-specific rules"""
        
        partial_rules = problem.partial_credit_rules
        
        if not partial_rules:
            return {'has_partial_credit': False}
        
        # Example: Multi-step problems where student got some steps right
        if 'method_correct' in partial_rules:
            # This would need problem-specific logic
            pass
        
        return {'has_partial_credit': False}
    
    def _analyze_mistake(self, student_answer: Any, problem: Problem, student_context: Optional[Dict]) -> Dict[str, Any]:
        """Analyze the type of mistake made"""
        
        correct_answer = problem.correct_answer
        
        # Check against known mistake patterns
        for mistake_pattern in problem.common_mistakes:
            if self._matches_mistake_pattern(student_answer, mistake_pattern, problem):
                return {
                    'mistake_type': MistakeType(mistake_pattern['type']),
                    'pattern': mistake_pattern,
                    'explanation': mistake_pattern['explanation'],
                    'remediation': mistake_pattern['remediation']
                }
        
        # Analyze based on problem type
        if problem.problem_type == 'counting':
            return self._analyze_counting_mistake(student_answer, correct_answer, problem)
        elif problem.problem_type == 'addition':
            return self._analyze_addition_mistake(student_answer, correct_answer, problem)
        elif problem.problem_type == 'subtraction':
            return self._analyze_subtraction_mistake(student_answer, correct_answer, problem)
        
        # Generic mistake analysis
        return {
            'mistake_type': MistakeType.CONCEPTUAL_ERROR,
            'explanation': "The answer doesn't match what we expected.",
            'remediation': "Let's review the concept and try again."
        }
    
    def _analyze_counting_mistake(self, student_answer: Any, correct_answer: Any, problem: Problem) -> Dict[str, Any]:
        """Analyze counting-specific mistakes"""
        
        if not isinstance(student_answer, (int, float)) or not isinstance(correct_answer, (int, float)):
            return {
                'mistake_type': MistakeType.FORMAT_ERROR,
                'explanation': "Please enter a number for counting problems.",
                'remediation': "Try counting the objects and write the number."
            }
        
        difference = student_answer - correct_answer
        
        if difference == 1:
            return {
                'mistake_type': MistakeType.COUNTING_ERROR,
                'explanation': "You counted one too many. Sometimes we might count an object twice.",
                'remediation': "Try counting again, pointing to each object only once."
            }
        elif difference == -1:
            return {
                'mistake_type': MistakeType.COUNTING_ERROR,
                'explanation': "You missed counting one object. This happens when we count quickly.",
                'remediation': "Count slowly and make sure to count every object."
            }
        elif abs(difference) <= 3:
            return {
                'mistake_type': MistakeType.COUNTING_ERROR,
                'explanation': "Your count is close but not quite right. Counting can be tricky!",
                'remediation': "Let's count together step by step."
            }
        else:
            return {
                'mistake_type': MistakeType.CONCEPTUAL_ERROR,
                'explanation': "The count seems quite different from expected.",
                'remediation': "Let's practice counting smaller groups first."
            }
    
    def _analyze_addition_mistake(self, student_answer: Any, correct_answer: Any, problem: Problem) -> Dict[str, Any]:
        """Analyze addition-specific mistakes"""
        
        metadata = problem.metadata
        addend1 = metadata.get('addend1', 0)
        addend2 = metadata.get('addend2', 0)
        
        if student_answer == addend1 or student_answer == addend2:
            return {
                'mistake_type': MistakeType.CONCEPTUAL_ERROR,
                'explanation': "It looks like you gave me one of the numbers from the problem instead of adding them together.",
                'remediation': "Remember, addition means putting both groups together. Try counting all the objects."
            }
        
        if student_answer == abs(addend1 - addend2):
            return {
                'mistake_type': MistakeType.ARITHMETIC_ERROR,
                'explanation': "It looks like you subtracted instead of adding.",
                'remediation': "Addition means putting groups together to make them bigger, not smaller."
            }
        
        difference = abs(student_answer - correct_answer)
        if difference <= 2:
            return {
                'mistake_type': MistakeType.CARELESS_ERROR,
                'explanation': "You're very close! This might be a small counting mistake.",
                'remediation': "Try counting again carefully, or use your fingers to help."
            }
        
        return {
            'mistake_type': MistakeType.ARITHMETIC_ERROR,
            'explanation': "The addition didn't work out quite right.",
            'remediation': "Let's practice adding by counting all the objects together."
        }
    
    def _analyze_subtraction_mistake(self, student_answer: Any, correct_answer: Any, problem: Problem) -> Dict[str, Any]:
        """Analyze subtraction-specific mistakes"""
        
        metadata = problem.metadata
        minuend = metadata.get('minuend', 0)
        subtrahend = metadata.get('subtrahend', 0)
        
        if student_answer == minuend + subtrahend:
            return {
                'mistake_type': MistakeType.ARITHMETIC_ERROR,
                'explanation': "It looks like you added instead of subtracting.",
                'remediation': "Subtraction means taking away, which makes the number smaller."
            }
        
        if student_answer == subtrahend:
            return {
                'mistake_type': MistakeType.CONCEPTUAL_ERROR,
                'explanation': "You gave me the number that was taken away, not what's left.",
                'remediation': "After taking some away, count how many are still there."
            }
        
        if student_answer < 0:
            return {
                'mistake_type': MistakeType.CONCEPTUAL_ERROR,
                'explanation': "We can't have less than zero objects!",
                'remediation': "Make sure you're taking the smaller number away from the bigger number."
            }
        
        return {
            'mistake_type': MistakeType.ARITHMETIC_ERROR,
            'explanation': "The subtraction didn't work out quite right.",
            'remediation': "Try using objects to take some away and count what's left."
        }
    
    def _matches_mistake_pattern(self, student_answer: Any, pattern: Dict, problem: Problem) -> bool:
        """Check if student answer matches a known mistake pattern"""
        
        pattern_type = pattern.get('type')
        pattern_condition = pattern.get('condition')
        
        if pattern_type == 'exact_match':
            return student_answer == pattern_condition.get('value')
        elif pattern_type == 'range_match':
            min_val = pattern_condition.get('min')
            max_val = pattern_condition.get('max')
            return min_val <= student_answer <= max_val
        elif pattern_type == 'operation_error':
            # Check if student performed wrong operation
            expected_wrong_answer = pattern_condition.get('wrong_result')
            return student_answer == expected_wrong_answer
        
        return False
    
    def _generate_feedback(self, 
                          correctness_result: Dict, 
                          mistake_analysis: Optional[Dict], 
                          problem: Problem,
                          student_context: Optional[Dict]) -> AnswerFeedback:
        """Generate comprehensive feedback"""
        
        is_correct = correctness_result['is_correct']
        status = correctness_result['status']
        
        if is_correct:
            return self._generate_positive_feedback(correctness_result, problem, student_context)
        else:
            return self._generate_corrective_feedback(correctness_result, mistake_analysis, problem, student_context)
    
    def _generate_positive_feedback(self, correctness_result: Dict, problem: Problem, student_context: Optional[Dict]) -> AnswerFeedback:
        """Generate positive feedback for correct answers"""
        
        encouragement_messages = [
            "Excellent work! You got it exactly right!",
            "Perfect! You're becoming a math superstar!",
            "Fantastic! Your thinking was spot on!",
            "Amazing job! You understood this perfectly!"
        ]
        
        feedback_messages = [
            f"Your answer of {problem.correct_answer} is absolutely correct!",
            "You solved this problem perfectly!",
            "Great mathematical thinking!"
        ]
        
        return AnswerFeedback(
            status=AnswerStatus.CORRECT,
            is_correct=True,
            confidence_score=1.0,
            feedback_message=f"{random.choice(feedback_messages)}",
            encouragement_message=random.choice(encouragement_messages),
            mistake_type=None,
            mistake_explanation="",
            learning_hints=[],
            next_steps=["Ready for the next challenge!", "Let's try a slightly harder problem!"],
            visual_feedback=["success_animation", "celebration_stars"],
            estimated_understanding=0.9,
            metadata={
                'correctness_result': correctness_result,
                'problem_type': problem.problem_type
            }
        )
    
    def _generate_corrective_feedback(self, 
                                    correctness_result: Dict, 
                                    mistake_analysis: Optional[Dict], 
                                    problem: Problem,
                                    student_context: Optional[Dict]) -> AnswerFeedback:
        """Generate corrective feedback for incorrect answers"""
        
        status = correctness_result['status']
        
        if status == AnswerStatus.CLOSE_ATTEMPT:
            return self._generate_close_attempt_feedback(correctness_result, problem)
        elif status == AnswerStatus.PARTIALLY_CORRECT:
            return self._generate_partial_credit_feedback(correctness_result, problem)
        else:
            return self._generate_incorrect_feedback(mistake_analysis, problem, student_context)
    
    def _generate_close_attempt_feedback(self, correctness_result: Dict, problem: Problem) -> AnswerFeedback:
        """Generate feedback for close attempts"""
        
        closeness_info = correctness_result.get('closeness_info', {})
        
        encouragement = "You're so close! Great thinking!"
        feedback = f"Your answer is very close to the correct answer of {problem.correct_answer}. "
        
        if closeness_info.get('type') == 'counting_close':
            feedback += "This often happens when counting - let's try counting together once more."
            hints = ["Count slowly and point to each object", "Make sure not to skip any or count twice"]
        else:
            feedback += "You're on the right track!"
            hints = ["Check your work one more time", "Think through each step carefully"]
        
        return AnswerFeedback(
            status=AnswerStatus.CLOSE_ATTEMPT,
            is_correct=False,
            confidence_score=0.8,
            feedback_message=feedback,
            encouragement_message=encouragement,
            mistake_type=MistakeType.CARELESS_ERROR,
            mistake_explanation="Very close attempt with minor error",
            learning_hints=hints,
            next_steps=["Try the same problem again", "Count or calculate once more"],
            visual_feedback=["almost_there_animation", "encouraging_smile"],
            estimated_understanding=0.7,
            metadata={'closeness_info': closeness_info}
        )
    
    def _generate_incorrect_feedback(self, mistake_analysis: Optional[Dict], problem: Problem, student_context: Optional[Dict]) -> AnswerFeedback:
        """Generate feedback for incorrect answers"""
        
        if mistake_analysis:
            mistake_type = mistake_analysis.get('mistake_type', MistakeType.CONCEPTUAL_ERROR)
            explanation = mistake_analysis.get('explanation', "Let's work through this together.")
            remediation = mistake_analysis.get('remediation', "Let's try a different approach.")
        else:
            mistake_type = MistakeType.CONCEPTUAL_ERROR
            explanation = "This is a tricky problem! Let's figure it out together."
            remediation = "Let's break this down step by step."
        
        encouragement_messages = [
            "Great effort! Learning takes practice.",
            "You're working hard! Let's figure this out together.",
            "It's okay to make mistakes - that's how we learn!",
            "I can see you're thinking hard about this!"
        ]
        
        return AnswerFeedback(
            status=AnswerStatus.INCORRECT,
            is_correct=False,
            confidence_score=0.9,
            feedback_message=f"The correct answer is {problem.correct_answer}. {explanation}",
            encouragement_message=random.choice(encouragement_messages),
            mistake_type=mistake_type,
            mistake_explanation=explanation,
            learning_hints=[remediation],
            next_steps=["Let's try this problem again", "Would you like me to explain the concept?"],
            visual_feedback=["gentle_correction", "supportive_character"],
            estimated_understanding=0.4,
            metadata={'mistake_analysis': mistake_analysis}
        )
    
    def _create_format_error_feedback(self, format_message: str, problem: Problem) -> AnswerFeedback:
        """Create feedback for format errors"""
        
        return AnswerFeedback(
            status=AnswerStatus.INVALID_FORMAT,
            is_correct=False,
            confidence_score=1.0,
            feedback_message=format_message,
            encouragement_message="No worries! Let's try entering your answer again.",
            mistake_type=MistakeType.FORMAT_ERROR,
            mistake_explanation="Answer format needs adjustment",
            learning_hints=["Make sure to enter your answer in the right format"],
            next_steps=["Try entering your answer again"],
            visual_feedback=["format_help", "input_guidance"],
            estimated_understanding=0.5,
            metadata={'format_issue': format_message}
        )
    
    def _analyze_answer_patterns(self, feedbacks: List[AnswerFeedback]) -> Dict[str, Any]:
        """Analyze patterns across multiple answers"""
        
        total_answers = len(feedbacks)
        correct_count = sum(1 for f in feedbacks if f.is_correct)
        
        mistake_types = [f.mistake_type for f in feedbacks if f.mistake_type]
        common_mistakes = {}
        for mistake in mistake_types:
            common_mistakes[mistake] = common_mistakes.get(mistake, 0) + 1
        
        return {
            'accuracy_rate': correct_count / total_answers if total_answers > 0 else 0,
            'total_attempts': total_answers,
            'correct_answers': correct_count,
            'common_mistake_types': common_mistakes,
            'average_understanding': sum(f.estimated_understanding for f in feedbacks) / total_answers if total_answers > 0 else 0
        }
    
    def _load_mistake_patterns(self) -> Dict[str, List[Dict]]:
        """Load common mistake patterns"""
        return {
            'counting': [
                {
                    'type': 'off_by_one',
                    'condition': {'difference': 1},
                    'explanation': 'Counted one too many or too few',
                    'remediation': 'Practice careful counting'
                }
            ],
            'addition': [
                {
                    'type': 'subtraction_instead',
                    'explanation': 'Used subtraction instead of addition',
                    'remediation': 'Remember addition means putting together'
                }
            ]
        }
    
    def _load_feedback_templates(self) -> Dict[str, List[str]]:
        """Load feedback message templates"""
        return {
            'correct': [
                "Perfect! You got it right!",
                "Excellent work!",
                "You're absolutely correct!"
            ],
            'incorrect': [
                "Let's work on this together.",
                "Good try! Let's figure this out.",
                "You're learning! Let's try again."
            ]
        }
    
    def _load_encouragement_messages(self) -> Dict[str, List[str]]:
        """Load encouragement messages"""
        return {
            'effort': [
                "I love how hard you're trying!",
                "Your effort is amazing!",
                "Keep up the great work!"
            ],
            'progress': [
                "You're getting better!",
                "I can see you learning!",
                "You're making great progress!"
            ]
        }

# Example usage
if __name__ == "__main__":
    import random
    
    # Example problem
    problem = Problem(
        question="Count the apples in the picture.",
        correct_answer=7,
        problem_type="counting",
        topic="counting_and_numbers",
        subtopic="basic_counting",
        difficulty_level="beginner",
        acceptable_formats=["number"],
        partial_credit_rules={},
        common_mistakes=[
            {
                'type': 'counting_error',
                'condition': {'difference': 1},
                'explanation': 'Off by one counting error',
                'remediation': 'Count more carefully'
            }
        ],
        metadata={'max_count': 10}
    )
    
    # Initialize checker
    checker = AnswerChecker("../../data/curriculum_data.json")
    
    # Test different answers
    test_answers = [7, 6, 8, "seven", 5]
    
    for answer in test_answers:
        feedback = checker.check_answer(answer, problem)
        print(f"\nAnswer: {answer}")
        print(f"Status: {feedback.status.value}")
        print(f"Feedback: {feedback.feedback_message}")
        print(f"Encouragement: {feedback.encouragement_message}")