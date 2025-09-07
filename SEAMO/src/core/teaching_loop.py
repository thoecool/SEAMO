"""Main Teaching and Reflection Loop for SEAMO AI Math Tutor

This module implements the core Thought-Action-Observation cycle that drives
the AI tutor's instructional decision-making and adaptive teaching behavior.
"""

import json
import logging
import time
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
from datetime import datetime

# Import our custom tools
from ..tools.problem_generator import ProblemGenerator, StudentProfile, DifficultyLevel
from ..tools.explanation_engine import ExplanationEngine, StudentContext, ExplanationType
from ..tools.answer_checker import AnswerChecker, AnswerStatus, MistakeType
from ..tools.hint_provider import HintProvider, StudentHintContext, HintLevel

class SessionPhase(Enum):
    GREETING = "greeting"
    ASSESSMENT = "assessment"
    INSTRUCTION = "instruction"
    PRACTICE = "practice"
    REFLECTION = "reflection"
    CLOSING = "closing"

class TeachingAction(Enum):
    GENERATE_PROBLEM = "generate_problem"
    PROVIDE_EXPLANATION = "provide_explanation"
    CHECK_ANSWER = "check_answer"
    GIVE_HINT = "give_hint"
    ENCOURAGE = "encourage"
    ASSESS_UNDERSTANDING = "assess_understanding"
    ADJUST_DIFFICULTY = "adjust_difficulty"
    TAKE_BREAK = "take_break"
    END_SESSION = "end_session"

class EmotionalState(Enum):
    EXCITED = "excited"
    CONFIDENT = "confident"
    ENGAGED = "engaged"
    NEUTRAL = "neutral"
    CONFUSED = "confused"
    FRUSTRATED = "frustrated"
    TIRED = "tired"

@dataclass
class TeachingThought:
    """Represents the AI's reasoning about the current situation"""
    timestamp: datetime
    student_state_analysis: Dict[str, Any]
    learning_objective: str
    current_challenge: str
    confidence_assessment: float  # 0-1
    engagement_level: float  # 0-1
    emotional_state: EmotionalState
    next_action_reasoning: str
    alternative_strategies: List[str]
    success_indicators: List[str]
    risk_factors: List[str]

@dataclass
class TeachingAction:
    """Represents an action taken by the AI tutor"""
    timestamp: datetime
    action_type: TeachingAction
    content: Dict[str, Any]
    rationale: str
    expected_outcome: str
    success_criteria: List[str]
    fallback_plan: Optional[str]
    personalization_elements: List[str]

@dataclass
class TeachingObservation:
    """Represents observations about the student's response"""
    timestamp: datetime
    student_response: Any
    response_time: float
    accuracy: Optional[bool]
    engagement_indicators: List[str]
    emotional_indicators: List[str]
    learning_evidence: List[str]
    areas_of_struggle: List[str]
    breakthrough_moments: List[str]
    next_needs: List[str]

@dataclass
class SessionState:
    """Tracks the current state of the learning session"""
    session_id: str
    student_id: str
    start_time: datetime
    current_phase: SessionPhase
    learning_objectives: List[str]
    completed_objectives: List[str]
    current_topic: str
    difficulty_level: DifficultyLevel
    problems_attempted: int
    problems_correct: int
    hints_used: int
    session_duration: float
    emotional_journey: List[Tuple[datetime, EmotionalState]]
    engagement_score: float
    confidence_trajectory: List[Tuple[datetime, float]]
    breakthrough_moments: List[str]
    struggle_areas: List[str]

class TeachingLoop:
    """Main teaching and reflection loop implementing Thought-Action-Observation cycle"""
    
    def __init__(self, curriculum_data_path: str, config: Dict[str, Any]):
        """Initialize the teaching loop with tools and configuration"""
        
        # Initialize tools
        self.problem_generator = ProblemGenerator(curriculum_data_path)
        self.explanation_engine = ExplanationEngine(curriculum_data_path)
        self.answer_checker = AnswerChecker(curriculum_data_path)
        self.hint_provider = HintProvider(curriculum_data_path)
        
        # Configuration
        self.config = config
        self.max_session_duration = config.get('max_session_duration', 900)  # 15 minutes
        self.max_problems_per_session = config.get('max_problems_per_session', 10)
        self.confidence_threshold = config.get('confidence_threshold', 0.7)
        self.frustration_threshold = config.get('frustration_threshold', 0.3)
        
        # Session tracking
        self.current_session: Optional[SessionState] = None
        self.thought_history: List[TeachingThought] = []
        self.action_history: List[TeachingAction] = []
        self.observation_history: List[TeachingObservation] = []
        
        # Setup logging
        self.logger = logging.getLogger(__name__)
        
    def start_session(self, student_profile: StudentProfile, learning_objectives: List[str]) -> Dict[str, Any]:
        """Start a new teaching session"""
        
        session_id = f"session_{int(time.time())}"
        
        self.current_session = SessionState(
            session_id=session_id,
            student_id=student_profile.student_id,
            start_time=datetime.now(),
            current_phase=SessionPhase.GREETING,
            learning_objectives=learning_objectives,
            completed_objectives=[],
            current_topic=student_profile.current_topic,
            difficulty_level=student_profile.difficulty_level,
            problems_attempted=0,
            problems_correct=0,
            hints_used=0,
            session_duration=0.0,
            emotional_journey=[(datetime.now(), EmotionalState.NEUTRAL)],
            engagement_score=0.8,  # Start optimistic
            confidence_trajectory=[(datetime.now(), student_profile.confidence_level)],
            breakthrough_moments=[],
            struggle_areas=[]
        )
        
        # Initial thought
        initial_thought = self._think_about_session_start(student_profile)
        self.thought_history.append(initial_thought)
        
        # Initial action - greeting
        greeting_action = self._create_greeting_action(student_profile)
        self.action_history.append(greeting_action)
        
        self.logger.info(f"Started session {session_id} for student {student_profile.student_id}")
        
        return {
            'session_id': session_id,
            'greeting': greeting_action.content,
            'phase': SessionPhase.GREETING.value,
            'ready_for_response': True
        }
    
    def process_student_response(self, response: Any, response_time: float = None) -> Dict[str, Any]:
        """Process student response through Thought-Action-Observation cycle"""
        
        if not self.current_session:
            raise ValueError("No active session. Call start_session first.")
        
        # OBSERVATION: Analyze student response
        observation = self._observe_student_response(response, response_time)
        self.observation_history.append(observation)
        
        # THOUGHT: Reflect on observation and plan next action
        thought = self._think_about_next_action(observation)
        self.thought_history.append(thought)
        
        # ACTION: Execute the planned action
        action = self._execute_teaching_action(thought)
        self.action_history.append(action)
        
        # Update session state
        self._update_session_state(observation, thought, action)
        
        # Check if session should end
        if self._should_end_session():
            return self._end_session()
        
        return {
            'session_id': self.current_session.session_id,
            'response': action.content,
            'phase': self.current_session.current_phase.value,
            'engagement_score': self.current_session.engagement_score,
            'confidence_level': self._get_current_confidence(),
            'ready_for_response': True
        }
    
    def _think_about_session_start(self, student_profile: StudentProfile) -> TeachingThought:
        """Initial thinking about how to start the session"""
        
        return TeachingThought(
            timestamp=datetime.now(),
            student_state_analysis={
                'confidence_level': student_profile.confidence_level,
                'learning_style': student_profile.learning_style,
                'attention_span': student_profile.attention_span,
                'interests': student_profile.interests,
                'recent_performance': 'unknown_new_session'
            },
            learning_objective=self.current_session.learning_objectives[0] if self.current_session.learning_objectives else "general_math_practice",
            current_challenge="establishing_rapport_and_assessing_readiness",
            confidence_assessment=student_profile.confidence_level,
            engagement_level=0.8,  # Optimistic start
            emotional_state=EmotionalState.NEUTRAL,
            next_action_reasoning="Start with warm greeting to build rapport and assess student's mood and readiness",
            alternative_strategies=["direct_to_assessment", "start_with_game", "review_previous_learning"],
            success_indicators=["positive_response_to_greeting", "willingness_to_engage", "appropriate_emotional_state"],
            risk_factors=["low_confidence", "distraction", "reluctance_to_participate"]
        )
    
    def _observe_student_response(self, response: Any, response_time: float = None) -> TeachingObservation:
        """Observe and analyze student's response"""
        
        # Analyze response based on current phase
        if self.current_session.current_phase == SessionPhase.GREETING:
            return self._observe_greeting_response(response, response_time)
        elif self.current_session.current_phase == SessionPhase.PRACTICE:
            return self._observe_problem_response(response, response_time)
        else:
            return self._observe_general_response(response, response_time)
    
    def _observe_greeting_response(self, response: Any, response_time: float) -> TeachingObservation:
        """Observe response to greeting"""
        
        engagement_indicators = []
        emotional_indicators = []
        
        if isinstance(response, str):
            response_lower = response.lower()
            
            # Positive indicators
            if any(word in response_lower for word in ['hi', 'hello', 'yes', 'ready', 'excited']):
                engagement_indicators.append('positive_greeting_response')
                emotional_indicators.append('enthusiastic')
            
            # Neutral indicators
            elif any(word in response_lower for word in ['ok', 'sure', 'fine']):
                engagement_indicators.append('neutral_greeting_response')
                emotional_indicators.append('neutral')
            
            # Negative indicators
            elif any(word in response_lower for word in ['no', 'tired', 'don\'t want']):
                engagement_indicators.append('reluctant_response')
                emotional_indicators.append('reluctant')
        
        return TeachingObservation(
            timestamp=datetime.now(),
            student_response=response,
            response_time=response_time or 0.0,
            accuracy=None,  # Not applicable for greeting
            engagement_indicators=engagement_indicators,
            emotional_indicators=emotional_indicators,
            learning_evidence=[],
            areas_of_struggle=[],
            breakthrough_moments=[],
            next_needs=['assess_readiness_for_math', 'determine_starting_difficulty']
        )
    
    def _observe_problem_response(self, response: Any, response_time: float) -> TeachingObservation:
        """Observe response to math problem"""
        
        # Get the current problem from action history
        current_problem = self._get_current_problem()
        
        if current_problem:
            # Check answer
            feedback = self.answer_checker.check_answer(current_problem, response)
            
            engagement_indicators = []
            emotional_indicators = []
            learning_evidence = []
            areas_of_struggle = []
            
            # Analyze response time
            if response_time:
                if response_time < 5:
                    engagement_indicators.append('quick_response')
                elif response_time > 30:
                    engagement_indicators.append('slow_response')
                    emotional_indicators.append('possibly_struggling')
            
            # Analyze accuracy
            if feedback.status == AnswerStatus.CORRECT:
                learning_evidence.append('correct_answer_provided')
                emotional_indicators.append('successful')
            elif feedback.status == AnswerStatus.PARTIALLY_CORRECT:
                learning_evidence.append('partial_understanding_shown')
                areas_of_struggle.append('incomplete_solution')
            else:
                areas_of_struggle.append(f'mistake_type_{feedback.mistake_type.value}')
                emotional_indicators.append('needs_support')
            
            return TeachingObservation(
                timestamp=datetime.now(),
                student_response=response,
                response_time=response_time or 0.0,
                accuracy=feedback.status == AnswerStatus.CORRECT,
                engagement_indicators=engagement_indicators,
                emotional_indicators=emotional_indicators,
                learning_evidence=learning_evidence,
                areas_of_struggle=areas_of_struggle,
                breakthrough_moments=[],
                next_needs=self._determine_next_needs(feedback)
            )
        
        return self._observe_general_response(response, response_time)
    
    def _observe_general_response(self, response: Any, response_time: float) -> TeachingObservation:
        """General observation for other types of responses"""
        
        return TeachingObservation(
            timestamp=datetime.now(),
            student_response=response,
            response_time=response_time or 0.0,
            accuracy=None,
            engagement_indicators=['general_response'],
            emotional_indicators=['neutral'],
            learning_evidence=[],
            areas_of_struggle=[],
            breakthrough_moments=[],
            next_needs=['continue_instruction']
        )
    
    def _think_about_next_action(self, observation: TeachingObservation) -> TeachingThought:
        """Think about what action to take next based on observation"""
        
        # Analyze current situation
        confidence_level = self._assess_current_confidence(observation)
        engagement_level = self._assess_current_engagement(observation)
        emotional_state = self._assess_emotional_state(observation)
        
        # Determine learning objective and challenge
        current_objective = self._get_current_learning_objective()
        current_challenge = self._identify_current_challenge(observation)
        
        # Plan next action based on analysis
        next_action_reasoning = self._reason_about_next_action(observation, confidence_level, engagement_level, emotional_state)
        
        return TeachingThought(
            timestamp=datetime.now(),
            student_state_analysis={
                'confidence_level': confidence_level,
                'engagement_level': engagement_level,
                'emotional_state': emotional_state.value,
                'recent_accuracy': observation.accuracy,
                'response_time': observation.response_time,
                'struggle_areas': observation.areas_of_struggle
            },
            learning_objective=current_objective,
            current_challenge=current_challenge,
            confidence_assessment=confidence_level,
            engagement_level=engagement_level,
            emotional_state=emotional_state,
            next_action_reasoning=next_action_reasoning,
            alternative_strategies=self._generate_alternative_strategies(observation),
            success_indicators=self._define_success_indicators(observation),
            risk_factors=self._identify_risk_factors(observation)
        )
    
    def _execute_teaching_action(self, thought: TeachingThought) -> TeachingAction:
        """Execute the planned teaching action"""
        
        # Determine action type based on thought
        action_type = self._determine_action_type(thought)
        
        # Execute specific action
        if action_type == TeachingAction.GENERATE_PROBLEM:
            return self._generate_problem_action(thought)
        elif action_type == TeachingAction.PROVIDE_EXPLANATION:
            return self._provide_explanation_action(thought)
        elif action_type == TeachingAction.GIVE_HINT:
            return self._give_hint_action(thought)
        elif action_type == TeachingAction.ENCOURAGE:
            return self._encourage_action(thought)
        elif action_type == TeachingAction.ASSESS_UNDERSTANDING:
            return self._assess_understanding_action(thought)
        elif action_type == TeachingAction.ADJUST_DIFFICULTY:
            return self._adjust_difficulty_action(thought)
        elif action_type == TeachingAction.TAKE_BREAK:
            return self._take_break_action(thought)
        else:
            return self._default_action(thought)
    
    def _generate_problem_action(self, thought: TeachingThought) -> TeachingAction:
        """Generate a new math problem"""
        
        # Create student profile for problem generation
        student_profile = self._create_current_student_profile()
        
        # Generate problem
        problem = self.problem_generator.generate_problem(
            topic=self.current_session.current_topic,
            difficulty=self.current_session.difficulty_level,
            student_profile=student_profile
        )
        
        return TeachingAction(
            timestamp=datetime.now(),
            action_type=TeachingAction.GENERATE_PROBLEM,
            content={
                'type': 'problem',
                'problem': problem,
                'instruction': f"Here's a fun problem for you: {problem['question']}",
                'encouragement': "Take your time and think it through!"
            },
            rationale=thought.next_action_reasoning,
            expected_outcome="Student will attempt to solve the problem",
            success_criteria=["student_engages_with_problem", "appropriate_difficulty_level"],
            fallback_plan="Provide hint if student struggles",
            personalization_elements=self._get_personalization_elements()
        )
    
    def _provide_explanation_action(self, thought: TeachingThought) -> TeachingAction:
        """Provide an explanation for a concept or solution"""
        
        # Get current problem or concept
        current_problem = self._get_current_problem()
        student_context = self._create_student_context()
        
        if current_problem:
            explanation = self.explanation_engine.explain_solution(
                problem=current_problem,
                student_context=student_context,
                explanation_type=ExplanationType.STEP_BY_STEP
            )
        else:
            explanation = self.explanation_engine.explain_concept(
                concept=self.current_session.current_topic,
                student_context=student_context
            )
        
        return TeachingAction(
            timestamp=datetime.now(),
            action_type=TeachingAction.PROVIDE_EXPLANATION,
            content={
                'type': 'explanation',
                'explanation': explanation,
                'visual_aids': explanation.visual_elements,
                'interactive_elements': explanation.interactive_elements
            },
            rationale=thought.next_action_reasoning,
            expected_outcome="Student will understand the concept better",
            success_criteria=["improved_understanding", "positive_response"],
            fallback_plan="Provide simpler explanation or use different approach",
            personalization_elements=explanation.personalization_elements
        )
    
    def _give_hint_action(self, thought: TeachingThought) -> TeachingAction:
        """Provide a hint to help student"""
        
        current_problem = self._get_current_problem()
        hint_context = self._create_hint_context()
        
        if current_problem:
            hint = self.hint_provider.get_hint(
                problem=current_problem,
                student_context=hint_context,
                hint_level=self._determine_hint_level(thought)
            )
            
            return TeachingAction(
                timestamp=datetime.now(),
                action_type=TeachingAction.GIVE_HINT,
                content={
                    'type': 'hint',
                    'hint': hint.content,
                    'visual_elements': hint.visual_elements,
                    'interactive_elements': hint.interactive_elements,
                    'follow_up_questions': hint.follow_up_questions
                },
                rationale=thought.next_action_reasoning,
                expected_outcome="Student will make progress on the problem",
                success_criteria=["student_uses_hint_effectively", "progress_toward_solution"],
                fallback_plan="Provide more specific hint or explanation",
                personalization_elements=[]
            )
        
        return self._encourage_action(thought)
    
    def _encourage_action(self, thought: TeachingThought) -> TeachingAction:
        """Provide encouragement to student"""
        
        encouragement_messages = [
            "You're doing great! Keep thinking!",
            "I can see you're working hard on this!",
            "You're getting better at math every day!",
            "Don't worry, learning takes practice!",
            "I believe in you! You can figure this out!"
        ]
        
        # Choose message based on emotional state
        if thought.emotional_state == EmotionalState.FRUSTRATED:
            message = "It's okay to find this challenging. Let's work through it together!"
        elif thought.emotional_state == EmotionalState.CONFIDENT:
            message = "You're doing fantastic! I'm so proud of your thinking!"
        else:
            message = encouragement_messages[0]  # Default
        
        return TeachingAction(
            timestamp=datetime.now(),
            action_type=TeachingAction.ENCOURAGE,
            content={
                'type': 'encouragement',
                'message': message,
                'tone': 'supportive',
                'visual_elements': ['encouraging_animation', 'positive_feedback']
            },
            rationale=thought.next_action_reasoning,
            expected_outcome="Student will feel more confident and motivated",
            success_criteria=["improved_emotional_state", "continued_engagement"],
            fallback_plan="Adjust approach based on student response",
            personalization_elements=self._get_personalization_elements()
        )
    
    def _create_greeting_action(self, student_profile: StudentProfile) -> TeachingAction:
        """Create initial greeting action"""
        
        greeting_messages = [
            f"Hi {student_profile.name}! I'm so excited to do math with you today!",
            f"Hello {student_profile.name}! Ready for some fun math adventures?",
            f"Welcome back, {student_profile.name}! I can't wait to see what you discover today!"
        ]
        
        return TeachingAction(
            timestamp=datetime.now(),
            action_type=TeachingAction.ENCOURAGE,  # Greeting is a form of encouragement
            content={
                'type': 'greeting',
                'message': greeting_messages[0],
                'tone': 'enthusiastic',
                'visual_elements': ['welcome_animation', 'friendly_character']
            },
            rationale="Establish positive rapport and assess student readiness",
            expected_outcome="Student will respond positively and show readiness to learn",
            success_criteria=["positive_response", "engagement_indicators"],
            fallback_plan="Adjust tone and approach based on student response",
            personalization_elements=[f"student_name_{student_profile.name}"]
        )
    
    # Helper methods for analysis and decision making
    
    def _assess_current_confidence(self, observation: TeachingObservation) -> float:
        """Assess student's current confidence level"""
        base_confidence = self._get_current_confidence()
        
        # Adjust based on recent performance
        if observation.accuracy is True:
            return min(1.0, base_confidence + 0.1)
        elif observation.accuracy is False:
            return max(0.0, base_confidence - 0.1)
        
        return base_confidence
    
    def _assess_current_engagement(self, observation: TeachingObservation) -> float:
        """Assess student's current engagement level"""
        engagement_score = self.current_session.engagement_score
        
        # Positive indicators
        if 'quick_response' in observation.engagement_indicators:
            engagement_score += 0.1
        if 'positive_greeting_response' in observation.engagement_indicators:
            engagement_score += 0.2
        
        # Negative indicators
        if 'slow_response' in observation.engagement_indicators:
            engagement_score -= 0.1
        if 'reluctant_response' in observation.engagement_indicators:
            engagement_score -= 0.2
        
        return max(0.0, min(1.0, engagement_score))
    
    def _assess_emotional_state(self, observation: TeachingObservation) -> EmotionalState:
        """Assess student's emotional state"""
        
        if 'enthusiastic' in observation.emotional_indicators:
            return EmotionalState.EXCITED
        elif 'successful' in observation.emotional_indicators:
            return EmotionalState.CONFIDENT
        elif 'needs_support' in observation.emotional_indicators:
            return EmotionalState.CONFUSED
        elif 'possibly_struggling' in observation.emotional_indicators:
            return EmotionalState.FRUSTRATED
        else:
            return EmotionalState.NEUTRAL
    
    def _determine_action_type(self, thought: TeachingThought) -> TeachingAction:
        """Determine what type of action to take"""
        
        # Check if student needs encouragement
        if thought.emotional_state in [EmotionalState.FRUSTRATED, EmotionalState.CONFUSED]:
            if thought.confidence_assessment < self.frustration_threshold:
                return TeachingAction.ENCOURAGE
        
        # Check if student needs a hint
        if 'needs_hint' in thought.risk_factors:
            return TeachingAction.GIVE_HINT
        
        # Check if explanation is needed
        if 'needs_explanation' in thought.risk_factors:
            return TeachingAction.PROVIDE_EXPLANATION
        
        # Check if new problem is needed
        if self.current_session.current_phase == SessionPhase.PRACTICE:
            if not self._get_current_problem():
                return TeachingAction.GENERATE_PROBLEM
        
        # Default to generating problem or encouraging
        if self.current_session.current_phase == SessionPhase.GREETING:
            return TeachingAction.GENERATE_PROBLEM
        else:
            return TeachingAction.ENCOURAGE
    
    def _update_session_state(self, observation: TeachingObservation, thought: TeachingThought, action: TeachingAction):
        """Update the current session state"""
        
        # Update timing
        self.current_session.session_duration = (datetime.now() - self.current_session.start_time).total_seconds()
        
        # Update emotional journey
        self.current_session.emotional_journey.append((datetime.now(), thought.emotional_state))
        
        # Update confidence trajectory
        self.current_session.confidence_trajectory.append((datetime.now(), thought.confidence_assessment))
        
        # Update engagement score
        self.current_session.engagement_score = thought.engagement_level
        
        # Update problem counts
        if action.action_type == TeachingAction.GENERATE_PROBLEM:
            self.current_session.problems_attempted += 1
        
        if observation.accuracy is True:
            self.current_session.problems_correct += 1
        
        # Update phase if needed
        if self.current_session.current_phase == SessionPhase.GREETING and action.action_type == TeachingAction.GENERATE_PROBLEM:
            self.current_session.current_phase = SessionPhase.PRACTICE
        
        # Track struggle areas
        if observation.areas_of_struggle:
            self.current_session.struggle_areas.extend(observation.areas_of_struggle)
        
        # Track breakthroughs
        if observation.breakthrough_moments:
            self.current_session.breakthrough_moments.extend(observation.breakthrough_moments)
    
    def _should_end_session(self) -> bool:
        """Determine if the session should end"""
        
        # Time limit
        if self.current_session.session_duration > self.max_session_duration:
            return True
        
        # Problem limit
        if self.current_session.problems_attempted >= self.max_problems_per_session:
            return True
        
        # Engagement too low
        if self.current_session.engagement_score < 0.3:
            return True
        
        # Student explicitly wants to stop
        if self.observation_history and 'wants_to_stop' in self.observation_history[-1].emotional_indicators:
            return True
        
        return False
    
    def _end_session(self) -> Dict[str, Any]:
        """End the current session"""
        
        session_summary = {
            'session_id': self.current_session.session_id,
            'type': 'session_end',
            'summary': {
                'duration': self.current_session.session_duration,
                'problems_attempted': self.current_session.problems_attempted,
                'problems_correct': self.current_session.problems_correct,
                'accuracy_rate': self.current_session.problems_correct / max(1, self.current_session.problems_attempted),
                'final_confidence': self._get_current_confidence(),
                'final_engagement': self.current_session.engagement_score,
                'breakthrough_moments': self.current_session.breakthrough_moments,
                'areas_for_improvement': list(set(self.current_session.struggle_areas))
            },
            'message': self._generate_closing_message(),
            'ready_for_response': False
        }
        
        # Log session completion
        self.logger.info(f"Completed session {self.current_session.session_id}")
        
        # Clear current session
        self.current_session = None
        
        return session_summary
    
    def _generate_closing_message(self) -> str:
        """Generate appropriate closing message"""
        
        accuracy_rate = self.current_session.problems_correct / max(1, self.current_session.problems_attempted)
        
        if accuracy_rate > 0.8:
            return "Wow! You did amazing work today! I'm so proud of how well you solved those problems!"
        elif accuracy_rate > 0.6:
            return "Great job today! You worked really hard and learned so much!"
        else:
            return "You tried your best today, and that's what matters most! Keep practicing and you'll get even better!"
    
    # Additional helper methods
    
    def _get_current_problem(self) -> Optional[Dict[str, Any]]:
        """Get the current problem from action history"""
        for action in reversed(self.action_history):
            if action.action_type == TeachingAction.GENERATE_PROBLEM:
                return action.content.get('problem')
        return None
    
    def _get_current_confidence(self) -> float:
        """Get current confidence level"""
        if self.current_session.confidence_trajectory:
            return self.current_session.confidence_trajectory[-1][1]
        return 0.5
    
    def _create_current_student_profile(self) -> StudentProfile:
        """Create student profile based on current session state"""
        return StudentProfile(
            student_id=self.current_session.student_id,
            name="Student",  # Would be filled from actual student data
            current_topic=self.current_session.current_topic,
            difficulty_level=self.current_session.difficulty_level,
            learning_style="visual",  # Would be determined from student data
            confidence_level=self._get_current_confidence(),
            attention_span=300,  # 5 minutes default
            interests=["animals"],  # Would be from student profile
            strengths=[],
            areas_for_improvement=list(set(self.current_session.struggle_areas)),
            recent_performance={
                'accuracy_rate': self.current_session.problems_correct / max(1, self.current_session.problems_attempted),
                'problems_attempted': self.current_session.problems_attempted
            }
        )
    
    def _create_student_context(self) -> StudentContext:
        """Create student context for explanation engine"""
        return StudentContext(
            current_topic=self.current_session.current_topic,
            difficulty_level=self.current_session.difficulty_level.value,
            learning_style="visual",
            confidence_level=self._get_current_confidence(),
            attention_span=300,
            previous_explanations=[],
            areas_of_confusion=self.current_session.struggle_areas,
            preferred_examples=["animals", "toys"],
            cultural_context="general"
        )
    
    def _create_hint_context(self) -> StudentHintContext:
        """Create hint context for hint provider"""
        return StudentHintContext(
            current_topic=self.current_session.current_topic,
            difficulty_level=self.current_session.difficulty_level.value,
            learning_style="visual",
            attention_span=300,
            previous_hints_used=[],
            hint_effectiveness={},
            struggle_areas=self.current_session.struggle_areas,
            confidence_level=self._get_current_confidence(),
            preferred_characters=["Buddy"],
            interests=["animals"]
        )
    
    def get_session_analytics(self) -> Dict[str, Any]:
        """Get analytics for the current session"""
        if not self.current_session:
            return {}
        
        return {
            'session_id': self.current_session.session_id,
            'duration': self.current_session.session_duration,
            'problems_attempted': self.current_session.problems_attempted,
            'problems_correct': self.current_session.problems_correct,
            'accuracy_rate': self.current_session.problems_correct / max(1, self.current_session.problems_attempted),
            'engagement_score': self.current_session.engagement_score,
            'confidence_level': self._get_current_confidence(),
            'emotional_journey': [(t.isoformat(), state.value) for t, state in self.current_session.emotional_journey],
            'confidence_trajectory': [(t.isoformat(), conf) for t, conf in self.current_session.confidence_trajectory],
            'struggle_areas': list(set(self.current_session.struggle_areas)),
            'breakthrough_moments': self.current_session.breakthrough_moments,
            'thought_count': len(self.thought_history),
            'action_count': len(self.action_history),
            'observation_count': len(self.observation_history)
        }

# Example usage and testing
if __name__ == "__main__":
    # Configuration
    config = {
        'max_session_duration': 600,  # 10 minutes for testing
        'max_problems_per_session': 5,
        'confidence_threshold': 0.7,
        'frustration_threshold': 0.3
    }
    
    # Initialize teaching loop
    teaching_loop = TeachingLoop("../../data/curriculum_data.json", config)
    
    # Create sample student profile
    student_profile = StudentProfile(
        student_id="student_001",
        name="Alex",
        current_topic="counting_and_numbers",
        difficulty_level=DifficultyLevel.BEGINNER,
        learning_style="visual",
        confidence_level=0.6,
        attention_span=300,
        interests=["animals", "toys"],
        strengths=["enthusiasm"],
        areas_for_improvement=["counting_accuracy"],
        recent_performance={'accuracy_rate': 0.7, 'problems_attempted': 10}
    )
    
    # Start session
    session_start = teaching_loop.start_session(student_profile, ["counting_1_to_10", "basic_addition"])
    print("Session started:", session_start)
    
    # Simulate student responses
    responses = [
        ("Hi! I'm ready!", 2.0),
        ("8", 5.0),  # Answer to counting problem
        ("I don't know", 15.0),  # Struggling response
        ("5", 8.0)  # Another attempt
    ]
    
    for response, response_time in responses:
        result = teaching_loop.process_student_response(response, response_time)
        print(f"Response to '{response}': {result['response']['message'] if 'message' in result.get('response', {}) else result['response']}")
        
        if not result.get('ready_for_response', True):
            break
    
    # Get session analytics
    analytics = teaching_loop.get_session_analytics()
    print("Session analytics:", analytics)