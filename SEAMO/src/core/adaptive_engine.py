from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum
from datetime import datetime, timedelta
import json
import logging
import numpy as np
from collections import defaultdict

# Import memory system and other components
from memory.student_memory import StudentMemorySystem, LearningEvent, MemoryType, LearningPattern
from agents.curriculum_agent import CurriculumAgent, LearningObjective
from agents.assessment_agent import AssessmentAgent, MasteryLevel, DifficultyLevel
from tools.problem_generator import ProblemGenerator, DifficultyLevel as ProblemDifficulty

class AdaptationType(Enum):
    DIFFICULTY_ADJUSTMENT = "difficulty_adjustment"
    CONTENT_SELECTION = "content_selection"
    PACING_MODIFICATION = "pacing_modification"
    SUPPORT_PROVISION = "support_provision"
    MOTIVATION_INTERVENTION = "motivation_intervention"
    LEARNING_PATH_CHANGE = "learning_path_change"
    ASSESSMENT_FREQUENCY = "assessment_frequency"
    HINT_STRATEGY = "hint_strategy"

class AdaptationTrigger(Enum):
    PERFORMANCE_DROP = "performance_drop"
    MASTERY_ACHIEVED = "mastery_achieved"
    EMOTIONAL_DISTRESS = "emotional_distress"
    ENGAGEMENT_DECLINE = "engagement_decline"
    LEARNING_PLATEAU = "learning_plateau"
    RAPID_PROGRESS = "rapid_progress"
    PATTERN_DETECTED = "pattern_detected"
    TIME_THRESHOLD = "time_threshold"

class AdaptationUrgency(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4

@dataclass
class AdaptationRecommendation:
    adaptation_id: str
    student_id: str
    adaptation_type: AdaptationType
    trigger: AdaptationTrigger
    urgency: AdaptationUrgency
    description: str
    parameters: Dict[str, Any]
    expected_outcome: str
    confidence: float
    implementation_steps: List[str]
    success_metrics: Dict[str, Any]
    rollback_plan: Dict[str, Any]
    timestamp: datetime
    expires_at: Optional[datetime] = None

@dataclass
class AdaptationResult:
    adaptation_id: str
    implemented: bool
    implementation_time: datetime
    initial_metrics: Dict[str, Any]
    current_metrics: Dict[str, Any]
    success_indicators: Dict[str, bool]
    effectiveness_score: float
    side_effects: List[str]
    student_feedback: Optional[str] = None

@dataclass
class LearningContext:
    student_id: str
    current_topic: str
    current_subtopic: Optional[str]
    difficulty_level: str
    session_duration: int  # minutes
    problems_attempted: int
    problems_correct: int
    hints_used: int
    emotional_state: str
    engagement_level: float
    recent_performance: List[float]
    learning_velocity: float
    mastery_levels: Dict[str, float]
    active_patterns: List[str]
    last_adaptation: Optional[datetime]

class AdaptiveLearningEngine:
    """
    Adaptive Learning Engine that uses memory data and real-time performance
    to make intelligent adaptations to the learning experience.
    """
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration for the adaptive engine."""
        return {
            "adaptation_window_minutes": 30,
            "min_data_points_for_adaptation": 3,
            "effectiveness_threshold": 0.6,
            "max_concurrent_adaptations": 5,
            "adaptation_cooldown_minutes": 10,
            "performance_drop_threshold": 0.3,
            "mastery_threshold": 0.8,
            "engagement_threshold": 0.4,
            "emotional_distress_threshold": 0.7,
            "plateau_detection_window": 5,
            "rapid_progress_threshold": 0.9
        }
    
    def __init__(self, memory_system: StudentMemorySystem, 
                 curriculum_agent: CurriculumAgent,
                 assessment_agent: AssessmentAgent,
                 problem_generator: ProblemGenerator,
                 config: Dict[str, Any] = None):
        
        self.memory_system = memory_system
        self.curriculum_agent = curriculum_agent
        self.assessment_agent = assessment_agent
        self.problem_generator = problem_generator
        
        self.config = config or self._get_default_config()
        
        # Adaptation tracking
        self.active_adaptations: Dict[str, AdaptationRecommendation] = {}
        self.adaptation_history: Dict[str, List[AdaptationResult]] = defaultdict(list)
        self.adaptation_effectiveness: Dict[str, float] = defaultdict(float)
        
        # Learning contexts for active students
        self.student_contexts: Dict[str, LearningContext] = {}
        
        # Adaptation rules and thresholds
        self.adaptation_thresholds = self._initialize_thresholds()
        self.adaptation_strategies = self._initialize_strategies()
        
        # Performance tracking
        self.performance_windows = defaultdict(lambda: defaultdict(list))
        
        self.logger = logging.getLogger(__name__)
        self.logger.info("Adaptive Learning Engine initialized")
    
    def _get_default_config(self) -> Dict[str, Any]:
        """
        Get default configuration for adaptive engine.
        """
        return {
            "adaptation_frequency": 300,  # 5 minutes
            "performance_window_size": 10,  # problems
            "mastery_threshold": 0.8,
            "struggle_threshold": 0.4,
            "engagement_threshold": 0.3,
            "max_concurrent_adaptations": 3,
            "adaptation_cooldown": 600,  # 10 minutes
            "confidence_threshold": 0.6,
            "effectiveness_learning_rate": 0.1,
            "pattern_weight": 0.3,
            "real_time_weight": 0.7
        }
    
    def _initialize_thresholds(self) -> Dict[str, Dict[str, float]]:
        """
        Initialize adaptation thresholds for different triggers.
        """
        return {
            "performance_drop": {
                "accuracy_drop": 0.3,
                "consecutive_errors": 3,
                "time_increase": 2.0
            },
            "mastery_achieved": {
                "accuracy_threshold": 0.85,
                "consistency_required": 5,
                "speed_threshold": 0.8
            },
            "emotional_distress": {
                "negative_emotion_ratio": 0.6,
                "frustration_duration": 300  # 5 minutes
            },
            "engagement_decline": {
                "response_time_increase": 1.5,
                "hint_usage_increase": 2.0,
                "interaction_decrease": 0.5
            },
            "learning_plateau": {
                "progress_stagnation": 0.1,
                "plateau_duration": 900  # 15 minutes
            }
        }
    
    def _initialize_strategies(self) -> Dict[AdaptationType, Dict[str, Any]]:
        """
        Initialize adaptation strategies for different types.
        """
        return {
            AdaptationType.DIFFICULTY_ADJUSTMENT: {
                "decrease_options": [0.1, 0.2, 0.3],
                "increase_options": [0.1, 0.15, 0.2],
                "gradual_adjustment": True,
                "max_adjustment": 0.5
            },
            AdaptationType.CONTENT_SELECTION: {
                "alternative_approaches": ["visual", "concrete", "abstract"],
                "prerequisite_review": True,
                "scaffolding_levels": ["high", "medium", "low"]
            },
            AdaptationType.PACING_MODIFICATION: {
                "speed_adjustments": [0.5, 0.75, 1.25, 1.5],
                "break_intervals": [5, 10, 15],  # minutes
                "session_length_limits": [15, 20, 30]  # minutes
            },
            AdaptationType.SUPPORT_PROVISION: {
                "hint_strategies": ["progressive", "immediate", "delayed"],
                "explanation_depth": ["basic", "detailed", "comprehensive"],
                "practice_intensity": ["light", "moderate", "intensive"]
            },
            AdaptationType.MOTIVATION_INTERVENTION: {
                "encouragement_frequency": ["low", "medium", "high"],
                "reward_systems": ["points", "badges", "celebrations"],
                "goal_setting": ["micro", "short_term", "session"]
            }
        }
    
    def update_student_context(self, student_id: str, interaction_data: Dict[str, Any]):
        """
        Update student learning context with new interaction data.
        """
        if student_id not in self.student_contexts:
            self.student_contexts[student_id] = self._initialize_student_context(student_id)
        
        context = self.student_contexts[student_id]
        
        # Update basic metrics
        if "topic" in interaction_data:
            context.current_topic = interaction_data["topic"]
        if "subtopic" in interaction_data:
            context.current_subtopic = interaction_data["subtopic"]
        if "difficulty_level" in interaction_data:
            context.difficulty_level = interaction_data["difficulty_level"]
        if "emotional_state" in interaction_data:
            context.emotional_state = interaction_data["emotional_state"]
        
        # Update performance tracking
        if "is_correct" in interaction_data:
            context.problems_attempted += 1
            if interaction_data["is_correct"]:
                context.problems_correct += 1
            
            # Update recent performance window
            accuracy = 1.0 if interaction_data["is_correct"] else 0.0
            self.performance_windows[student_id]["accuracy"].append(accuracy)
            
            # Keep only recent performance data
            window_size = self.config["performance_window_size"]
            if len(self.performance_windows[student_id]["accuracy"]) > window_size:
                self.performance_windows[student_id]["accuracy"].pop(0)
            
            context.recent_performance = list(self.performance_windows[student_id]["accuracy"])
        
        # Update other metrics
        if "hints_used" in interaction_data:
            context.hints_used += interaction_data["hints_used"]
        
        if "response_time" in interaction_data:
            self.performance_windows[student_id]["response_time"].append(
                interaction_data["response_time"]
            )
        
        if "engagement_level" in interaction_data:
            context.engagement_level = interaction_data["engagement_level"]
        
        # Calculate learning velocity
        context.learning_velocity = self._calculate_learning_velocity(student_id)
        
        # Update mastery levels
        context.mastery_levels = self._get_current_mastery_levels(student_id)
        
        # Update active patterns
        context.active_patterns = self._get_active_pattern_names(student_id)
        
        self.logger.debug(f"Updated context for student {student_id}")
    
    def _initialize_student_context(self, student_id: str) -> LearningContext:
        """
        Initialize learning context for a new student.
        """
        return LearningContext(
            student_id=student_id,
            current_topic="",
            current_subtopic=None,
            difficulty_level="medium",
            session_duration=0,
            problems_attempted=0,
            problems_correct=0,
            hints_used=0,
            emotional_state="neutral",
            engagement_level=0.7,
            recent_performance=[],
            learning_velocity=0.0,
            mastery_levels={},
            active_patterns=[],
            last_adaptation=None
        )
    
    def _calculate_learning_velocity(self, student_id: str) -> float:
        """
        Calculate learning velocity based on recent performance trends.
        """
        recent_accuracy = self.performance_windows[student_id]["accuracy"]
        
        if len(recent_accuracy) < 3:
            return 0.0
        
        # Calculate trend using simple linear regression
        x = np.arange(len(recent_accuracy))
        y = np.array(recent_accuracy)
        
        if len(x) > 1:
            slope = np.polyfit(x, y, 1)[0]
            return float(slope)
        
        return 0.0
    
    def _get_current_mastery_levels(self, student_id: str) -> Dict[str, float]:
        """
        Get current mastery levels for all topics.
        """
        # This would integrate with assessment agent
        try:
            assessment_data = self.assessment_agent.get_student_mastery_overview(student_id)
            return assessment_data.get("topic_mastery", {})
        except:
            return {}
    
    def _get_active_pattern_names(self, student_id: str) -> List[str]:
        """
        Get names of currently active learning patterns.
        """
        patterns = self.memory_system.get_learning_patterns(student_id)
        
        # Consider patterns active if observed recently
        recent_cutoff = datetime.now() - timedelta(hours=24)
        active_patterns = [
            pattern.pattern_type for pattern in patterns
            if pattern.last_observed > recent_cutoff
        ]
        
        return active_patterns
    
    def analyze_adaptation_needs(self, student_id: str) -> List[AdaptationRecommendation]:
        """
        Analyze current student state and identify adaptation needs.
        """
        if student_id not in self.student_contexts:
            return []
        
        context = self.student_contexts[student_id]
        recommendations = []
        
        # Check each trigger type
        triggers_to_check = [
            (AdaptationTrigger.PERFORMANCE_DROP, self._check_performance_drop),
            (AdaptationTrigger.MASTERY_ACHIEVED, self._check_mastery_achieved),
            (AdaptationTrigger.EMOTIONAL_DISTRESS, self._check_emotional_distress),
            (AdaptationTrigger.ENGAGEMENT_DECLINE, self._check_engagement_decline),
            (AdaptationTrigger.LEARNING_PLATEAU, self._check_learning_plateau),
            (AdaptationTrigger.RAPID_PROGRESS, self._check_rapid_progress),
            (AdaptationTrigger.PATTERN_DETECTED, self._check_pattern_triggers)
        ]
        
        for trigger_type, check_function in triggers_to_check:
            trigger_result = check_function(student_id, context)
            if trigger_result["triggered"]:
                adaptation_recs = self._generate_adaptations_for_trigger(
                    student_id, trigger_type, trigger_result, context
                )
                recommendations.extend(adaptation_recs)
        
        # Rank recommendations by urgency and confidence
        recommendations.sort(key=lambda r: (r.urgency.value, r.confidence), reverse=True)
        
        # Limit concurrent adaptations
        max_adaptations = self.config["max_concurrent_adaptations"]
        return recommendations[:max_adaptations]
    
    def _check_performance_drop(self, student_id: str, context: LearningContext) -> Dict[str, Any]:
        """
        Check if student performance has dropped significantly.
        """
        thresholds = self.adaptation_thresholds["performance_drop"]
        
        # Check recent accuracy
        if len(context.recent_performance) >= 5:
            recent_accuracy = np.mean(context.recent_performance[-5:])
            overall_accuracy = context.problems_correct / max(1, context.problems_attempted)
            
            accuracy_drop = overall_accuracy - recent_accuracy
            
            if accuracy_drop >= thresholds["accuracy_drop"]:
                return {
                    "triggered": True,
                    "severity": min(1.0, accuracy_drop / thresholds["accuracy_drop"]),
                    "details": {
                        "accuracy_drop": accuracy_drop,
                        "recent_accuracy": recent_accuracy,
                        "overall_accuracy": overall_accuracy
                    }
                }
        
        # Check consecutive errors
        if len(context.recent_performance) >= 3:
            recent_errors = sum(1 for x in context.recent_performance[-3:] if x == 0)
            if recent_errors >= thresholds["consecutive_errors"]:
                return {
                    "triggered": True,
                    "severity": recent_errors / 3,
                    "details": {"consecutive_errors": recent_errors}
                }
        
        return {"triggered": False}
    
    def _check_mastery_achieved(self, student_id: str, context: LearningContext) -> Dict[str, Any]:
        """
        Check if student has achieved mastery in current topic.
        """
        thresholds = self.adaptation_thresholds["mastery_achieved"]
        
        if context.current_topic in context.mastery_levels:
            mastery_level = context.mastery_levels[context.current_topic]
            
            # Check accuracy threshold
            if len(context.recent_performance) >= 5:
                recent_accuracy = np.mean(context.recent_performance[-5:])
                
                if (mastery_level >= thresholds["accuracy_threshold"] and 
                    recent_accuracy >= thresholds["accuracy_threshold"]):
                    
                    return {
                        "triggered": True,
                        "severity": min(1.0, mastery_level),
                        "details": {
                            "mastery_level": mastery_level,
                            "recent_accuracy": recent_accuracy,
                            "topic": context.current_topic
                        }
                    }
        
        return {"triggered": False}
    
    def _check_emotional_distress(self, student_id: str, context: LearningContext) -> Dict[str, Any]:
        """
        Check if student is experiencing emotional distress.
        """
        negative_emotions = ["frustrated", "confused", "discouraged", "bored"]
        
        if context.emotional_state in negative_emotions:
            # Get recent emotional history from memory
            recent_memories = self.memory_system.retrieve_memories(
                student_id, 
                query={"date_range": (datetime.now() - timedelta(minutes=10), datetime.now())},
                limit=10
            )
            
            negative_count = sum(1 for m in recent_memories 
                               if m.emotional_state in negative_emotions)
            
            if negative_count >= 3:  # Multiple negative emotions recently
                return {
                    "triggered": True,
                    "severity": min(1.0, negative_count / 5),
                    "details": {
                        "current_emotion": context.emotional_state,
                        "negative_count": negative_count,
                        "recent_emotions": [m.emotional_state for m in recent_memories]
                    }
                }
        
        return {"triggered": False}
    
    def _check_engagement_decline(self, student_id: str, context: LearningContext) -> Dict[str, Any]:
        """
        Check if student engagement is declining.
        """
        thresholds = self.adaptation_thresholds["engagement_decline"]
        
        # Check engagement level
        if context.engagement_level < thresholds["interaction_decrease"]:
            return {
                "triggered": True,
                "severity": 1.0 - context.engagement_level,
                "details": {
                    "engagement_level": context.engagement_level,
                    "threshold": thresholds["interaction_decrease"]
                }
            }
        
        # Check response time trends
        response_times = self.performance_windows[student_id]["response_time"]
        if len(response_times) >= 5:
            recent_avg = np.mean(response_times[-3:])
            earlier_avg = np.mean(response_times[-5:-2])
            
            if recent_avg > earlier_avg * thresholds["response_time_increase"]:
                return {
                    "triggered": True,
                    "severity": min(1.0, recent_avg / earlier_avg - 1),
                    "details": {
                        "response_time_increase": recent_avg / earlier_avg,
                        "recent_avg": recent_avg,
                        "earlier_avg": earlier_avg
                    }
                }
        
        return {"triggered": False}
    
    def _check_learning_plateau(self, student_id: str, context: LearningContext) -> Dict[str, Any]:
        """
        Check if student has hit a learning plateau.
        """
        # Check if learning velocity is near zero
        if abs(context.learning_velocity) < 0.05 and len(context.recent_performance) >= 8:
            # Check if performance has been stable (not improving)
            recent_variance = np.var(context.recent_performance[-8:])
            
            if recent_variance < 0.1:  # Low variance indicates plateau
                return {
                    "triggered": True,
                    "severity": 0.7,
                    "details": {
                        "learning_velocity": context.learning_velocity,
                        "performance_variance": recent_variance,
                        "plateau_duration": "estimated_15_minutes"
                    }
                }
        
        return {"triggered": False}
    
    def _check_rapid_progress(self, student_id: str, context: LearningContext) -> Dict[str, Any]:
        """
        Check if student is making rapid progress.
        """
        # Check positive learning velocity
        if context.learning_velocity > 0.1 and len(context.recent_performance) >= 5:
            recent_accuracy = np.mean(context.recent_performance[-5:])
            
            if recent_accuracy > 0.8:  # High accuracy with positive trend
                return {
                    "triggered": True,
                    "severity": min(1.0, context.learning_velocity * 5),
                    "details": {
                        "learning_velocity": context.learning_velocity,
                        "recent_accuracy": recent_accuracy,
                        "progress_rate": "rapid"
                    }
                }
        
        return {"triggered": False}
    
    def _check_pattern_triggers(self, student_id: str, context: LearningContext) -> Dict[str, Any]:
        """
        Check if any learning patterns suggest adaptations.
        """
        patterns = self.memory_system.get_learning_patterns(student_id)
        
        # Check for high-confidence patterns that suggest interventions
        for pattern in patterns:
            if (pattern.confidence > 0.7 and 
                pattern.pattern_type in ["recurring_mistake", "emotional_difficulty", "topic_difficulty"]):
                
                return {
                    "triggered": True,
                    "severity": pattern.confidence,
                    "details": {
                        "pattern_type": pattern.pattern_type,
                        "pattern_description": pattern.description,
                        "confidence": pattern.confidence,
                        "suggested_interventions": pattern.interventions
                    }
                }
        
        return {"triggered": False}
    
    def _generate_adaptations_for_trigger(self, student_id: str, trigger: AdaptationTrigger, 
                                        trigger_result: Dict[str, Any], 
                                        context: LearningContext) -> List[AdaptationRecommendation]:
        """
        Generate specific adaptation recommendations for a triggered condition.
        """
        adaptations = []
        severity = trigger_result.get("severity", 0.5)
        details = trigger_result.get("details", {})
        
        # Generate adaptations based on trigger type
        if trigger == AdaptationTrigger.PERFORMANCE_DROP:
            adaptations.extend(self._generate_performance_drop_adaptations(
                student_id, severity, details, context
            ))
        
        elif trigger == AdaptationTrigger.MASTERY_ACHIEVED:
            adaptations.extend(self._generate_mastery_adaptations(
                student_id, severity, details, context
            ))
        
        elif trigger == AdaptationTrigger.EMOTIONAL_DISTRESS:
            adaptations.extend(self._generate_emotional_support_adaptations(
                student_id, severity, details, context
            ))
        
        elif trigger == AdaptationTrigger.ENGAGEMENT_DECLINE:
            adaptations.extend(self._generate_engagement_adaptations(
                student_id, severity, details, context
            ))
        
        elif trigger == AdaptationTrigger.LEARNING_PLATEAU:
            adaptations.extend(self._generate_plateau_adaptations(
                student_id, severity, details, context
            ))
        
        elif trigger == AdaptationTrigger.RAPID_PROGRESS:
            adaptations.extend(self._generate_acceleration_adaptations(
                student_id, severity, details, context
            ))
        
        elif trigger == AdaptationTrigger.PATTERN_DETECTED:
            adaptations.extend(self._generate_pattern_based_adaptations(
                student_id, severity, details, context
            ))
        
        return adaptations
    
    def _generate_performance_drop_adaptations(self, student_id: str, severity: float, 
                                             details: Dict[str, Any], 
                                             context: LearningContext) -> List[AdaptationRecommendation]:
        """
        Generate adaptations for performance drops.
        """
        adaptations = []
        
        # Difficulty reduction
        difficulty_reduction = min(0.3, severity * 0.4)
        adaptations.append(AdaptationRecommendation(
            adaptation_id=f"{student_id}_difficulty_reduce_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            student_id=student_id,
            adaptation_type=AdaptationType.DIFFICULTY_ADJUSTMENT,
            trigger=AdaptationTrigger.PERFORMANCE_DROP,
            urgency=AdaptationUrgency.HIGH if severity > 0.7 else AdaptationUrgency.MEDIUM,
            description=f"Reduce difficulty by {difficulty_reduction:.1%} due to performance drop",
            parameters={
                "difficulty_adjustment": -difficulty_reduction,
                "gradual_increase": True,
                "target_accuracy": 0.7
            },
            expected_outcome="Improved accuracy and reduced frustration",
            confidence=0.8,
            implementation_steps=[
                "Adjust problem difficulty parameters",
                "Provide additional scaffolding",
                "Monitor performance for improvement"
            ],
            success_metrics={
                "accuracy_improvement": 0.2,
                "emotional_state_improvement": True,
                "engagement_maintenance": True
            },
            rollback_plan={
                "condition": "accuracy > 0.8 for 5 consecutive problems",
                "action": "gradually_increase_difficulty"
            },
            timestamp=datetime.now(),
            expires_at=datetime.now() + timedelta(hours=2)
        ))
        
        # Additional support provision
        if severity > 0.5:
            adaptations.append(AdaptationRecommendation(
                adaptation_id=f"{student_id}_support_increase_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                student_id=student_id,
                adaptation_type=AdaptationType.SUPPORT_PROVISION,
                trigger=AdaptationTrigger.PERFORMANCE_DROP,
                urgency=AdaptationUrgency.MEDIUM,
                description="Increase support and hint availability",
                parameters={
                    "hint_strategy": "progressive",
                    "explanation_depth": "detailed",
                    "practice_problems": 2
                },
                expected_outcome="Better understanding and skill reinforcement",
                confidence=0.7,
                implementation_steps=[
                    "Enable progressive hints",
                    "Provide detailed explanations",
                    "Add practice problems"
                ],
                success_metrics={
                    "hint_usage_effectiveness": 0.8,
                    "concept_understanding": True
                },
                rollback_plan={
                    "condition": "performance_stable_for_10_minutes",
                    "action": "reduce_support_gradually"
                },
                timestamp=datetime.now()
            ))
        
        return adaptations
    
    def _generate_mastery_adaptations(self, student_id: str, severity: float, 
                                    details: Dict[str, Any], 
                                    context: LearningContext) -> List[AdaptationRecommendation]:
        """
        Generate adaptations for achieved mastery.
        """
        adaptations = []
        
        # Advance to next topic or increase difficulty
        adaptations.append(AdaptationRecommendation(
            adaptation_id=f"{student_id}_advance_topic_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            student_id=student_id,
            adaptation_type=AdaptationType.LEARNING_PATH_CHANGE,
            trigger=AdaptationTrigger.MASTERY_ACHIEVED,
            urgency=AdaptationUrgency.MEDIUM,
            description=f"Advance from {context.current_topic} to next learning objective",
            parameters={
                "current_topic": context.current_topic,
                "mastery_level": details.get("mastery_level", 0.8),
                "advancement_type": "next_topic"
            },
            expected_outcome="Continued learning progress and engagement",
            confidence=0.9,
            implementation_steps=[
                "Confirm mastery with assessment",
                "Identify next learning objective",
                "Transition to new content"
            ],
            success_metrics={
                "engagement_maintenance": True,
                "new_topic_progress": 0.3
            },
            rollback_plan={
                "condition": "struggle_with_new_topic",
                "action": "review_prerequisites"
            },
            timestamp=datetime.now()
        ))
        
        # Increase difficulty within current topic
        if severity < 0.9:  # Not complete mastery yet
            adaptations.append(AdaptationRecommendation(
                adaptation_id=f"{student_id}_increase_difficulty_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                student_id=student_id,
                adaptation_type=AdaptationType.DIFFICULTY_ADJUSTMENT,
                trigger=AdaptationTrigger.MASTERY_ACHIEVED,
                urgency=AdaptationUrgency.LOW,
                description="Increase difficulty to maintain challenge",
                parameters={
                    "difficulty_adjustment": 0.2,
                    "maintain_engagement": True
                },
                expected_outcome="Maintained engagement and deeper learning",
                confidence=0.7,
                implementation_steps=[
                    "Gradually increase problem complexity",
                    "Monitor for continued success"
                ],
                success_metrics={
                    "accuracy_maintenance": 0.75,
                    "engagement_level": 0.7
                },
                rollback_plan={
                    "condition": "accuracy < 0.6",
                    "action": "reduce_difficulty"
                },
                timestamp=datetime.now()
            ))
        
        return adaptations
    
    def _generate_emotional_support_adaptations(self, student_id: str, severity: float, 
                                              details: Dict[str, Any], 
                                              context: LearningContext) -> List[AdaptationRecommendation]:
        """
        Generate adaptations for emotional distress.
        """
        adaptations = []
        
        # Immediate emotional support
        adaptations.append(AdaptationRecommendation(
            adaptation_id=f"{student_id}_emotional_support_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            student_id=student_id,
            adaptation_type=AdaptationType.MOTIVATION_INTERVENTION,
            trigger=AdaptationTrigger.EMOTIONAL_DISTRESS,
            urgency=AdaptationUrgency.HIGH,
            description="Provide immediate emotional support and encouragement",
            parameters={
                "current_emotion": details.get("current_emotion", "frustrated"),
                "intervention_type": "emotional_support",
                "encouragement_level": "high"
            },
            expected_outcome="Improved emotional state and engagement",
            confidence=0.8,
            implementation_steps=[
                "Provide empathetic response",
                "Offer encouragement",
                "Suggest break if needed"
            ],
            success_metrics={
                "emotional_state_improvement": True,
                "continued_engagement": True
            },
            rollback_plan={
                "condition": "continued_distress",
                "action": "suggest_session_break"
            },
            timestamp=datetime.now(),
            expires_at=datetime.now() + timedelta(minutes=30)
        ))
        
        # Difficulty adjustment if severe distress
        if severity > 0.6:
            adaptations.append(AdaptationRecommendation(
                adaptation_id=f"{student_id}_comfort_difficulty_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                student_id=student_id,
                adaptation_type=AdaptationType.DIFFICULTY_ADJUSTMENT,
                trigger=AdaptationTrigger.EMOTIONAL_DISTRESS,
                urgency=AdaptationUrgency.MEDIUM,
                description="Reduce difficulty to comfort level",
                parameters={
                    "difficulty_adjustment": -0.3,
                    "comfort_mode": True,
                    "success_focus": True
                },
                expected_outcome="Restored confidence through success",
                confidence=0.7,
                implementation_steps=[
                    "Switch to easier problems",
                    "Focus on achievable goals",
                    "Celebrate small wins"
                ],
                success_metrics={
                    "accuracy_improvement": 0.8,
                    "positive_emotions": True
                },
                rollback_plan={
                    "condition": "emotional_state_stable",
                    "action": "gradually_increase_difficulty"
                },
                timestamp=datetime.now()
            ))
        
        return adaptations
    
    def _generate_engagement_adaptations(self, student_id: str, severity: float, 
                                       details: Dict[str, Any], 
                                       context: LearningContext) -> List[AdaptationRecommendation]:
        """
        Generate adaptations for engagement decline.
        """
        adaptations = []
        
        # Gamification boost
        adaptations.append(AdaptationRecommendation(
            adaptation_id=f"{student_id}_gamification_boost_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            student_id=student_id,
            adaptation_type=AdaptationType.MOTIVATION_INTERVENTION,
            trigger=AdaptationTrigger.ENGAGEMENT_DECLINE,
            urgency=AdaptationUrgency.MEDIUM,
            description="Increase gamification elements to boost engagement",
            parameters={
                "reward_frequency": "increased",
                "celebration_level": "high",
                "progress_visualization": True
            },
            expected_outcome="Renewed interest and engagement",
            confidence=0.6,
            implementation_steps=[
                "Add immediate rewards",
                "Show progress visually",
                "Celebrate achievements"
            ],
            success_metrics={
                "engagement_level": 0.7,
                "interaction_frequency": "increased"
            },
            rollback_plan={
                "condition": "no_improvement_in_10_minutes",
                "action": "try_different_approach"
            },
            timestamp=datetime.now()
        ))
        
        # Content variety
        if severity > 0.5:
            adaptations.append(AdaptationRecommendation(
                adaptation_id=f"{student_id}_content_variety_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                student_id=student_id,
                adaptation_type=AdaptationType.CONTENT_SELECTION,
                trigger=AdaptationTrigger.ENGAGEMENT_DECLINE,
                urgency=AdaptationUrgency.MEDIUM,
                description="Introduce content variety and alternative approaches",
                parameters={
                    "approach_variety": ["visual", "interactive", "story_based"],
                    "problem_types": "mixed",
                    "novelty_factor": "high"
                },
                expected_outcome="Renewed interest through variety",
                confidence=0.7,
                implementation_steps=[
                    "Switch to visual problems",
                    "Add interactive elements",
                    "Use story contexts"
                ],
                success_metrics={
                    "engagement_improvement": True,
                    "response_time_decrease": True
                },
                rollback_plan={
                    "condition": "continued_disengagement",
                    "action": "suggest_break"
                },
                timestamp=datetime.now()
            ))
        
        return adaptations
    
    def _generate_plateau_adaptations(self, student_id: str, severity: float, 
                                    details: Dict[str, Any], 
                                    context: LearningContext) -> List[AdaptationRecommendation]:
        """
        Generate adaptations for learning plateaus.
        """
        adaptations = []
        
        # Approach change
        adaptations.append(AdaptationRecommendation(
            adaptation_id=f"{student_id}_approach_change_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            student_id=student_id,
            adaptation_type=AdaptationType.CONTENT_SELECTION,
            trigger=AdaptationTrigger.LEARNING_PLATEAU,
            urgency=AdaptationUrgency.MEDIUM,
            description="Change learning approach to break through plateau",
            parameters={
                "new_approach": "alternative_method",
                "perspective_shift": True,
                "skill_reinforcement": True
            },
            expected_outcome="Breakthrough in understanding",
            confidence=0.6,
            implementation_steps=[
                "Identify alternative teaching method",
                "Present concept from new angle",
                "Reinforce with different examples"
            ],
            success_metrics={
                "learning_velocity_increase": 0.1,
                "accuracy_improvement": 0.15
            },
            rollback_plan={
                "condition": "no_improvement_in_15_minutes",
                "action": "try_prerequisite_review"
            },
            timestamp=datetime.now()
        ))
        
        # Prerequisite review
        adaptations.append(AdaptationRecommendation(
            adaptation_id=f"{student_id}_prerequisite_review_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            student_id=student_id,
            adaptation_type=AdaptationType.LEARNING_PATH_CHANGE,
            trigger=AdaptationTrigger.LEARNING_PLATEAU,
            urgency=AdaptationUrgency.LOW,
            description="Review prerequisite concepts to strengthen foundation",
            parameters={
                "review_depth": "targeted",
                "prerequisite_topics": "auto_identify",
                "integration_focus": True
            },
            expected_outcome="Strengthened foundation for current topic",
            confidence=0.7,
            implementation_steps=[
                "Identify knowledge gaps",
                "Review prerequisite concepts",
                "Connect to current learning"
            ],
            success_metrics={
                "foundation_strength": True,
                "current_topic_progress": 0.2
            },
            rollback_plan={
                "condition": "prerequisites_solid",
                "action": "return_to_current_topic"
            },
            timestamp=datetime.now()
        ))
        
        return adaptations
    
    def _generate_acceleration_adaptations(self, student_id: str, severity: float, 
                                         details: Dict[str, Any], 
                                         context: LearningContext) -> List[AdaptationRecommendation]:
        """
        Generate adaptations for rapid progress.
        """
        adaptations = []
        
        # Accelerated pacing
        adaptations.append(AdaptationRecommendation(
            adaptation_id=f"{student_id}_accelerate_pace_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            student_id=student_id,
            adaptation_type=AdaptationType.PACING_MODIFICATION,
            trigger=AdaptationTrigger.RAPID_PROGRESS,
            urgency=AdaptationUrgency.LOW,
            description="Accelerate learning pace to match student capability",
            parameters={
                "pace_multiplier": 1.3,
                "challenge_level": "increased",
                "skip_redundant": True
            },
            expected_outcome="Maintained engagement through appropriate challenge",
            confidence=0.8,
            implementation_steps=[
                "Increase problem presentation rate",
                "Skip basic practice problems",
                "Introduce advanced concepts"
            ],
            success_metrics={
                "engagement_maintenance": True,
                "continued_progress": True
            },
            rollback_plan={
                "condition": "accuracy_drops_below_75%",
                "action": "return_to_normal_pace"
            },
            timestamp=datetime.now()
        ))
        
        return adaptations
    
    def _generate_pattern_based_adaptations(self, student_id: str, severity: float, 
                                          details: Dict[str, Any], 
                                          context: LearningContext) -> List[AdaptationRecommendation]:
        """
        Generate adaptations based on detected learning patterns.
        """
        adaptations = []
        pattern_type = details.get("pattern_type")
        interventions = details.get("suggested_interventions", [])
        
        if pattern_type == "recurring_mistake":
            adaptations.append(AdaptationRecommendation(
                adaptation_id=f"{student_id}_mistake_intervention_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                student_id=student_id,
                adaptation_type=AdaptationType.SUPPORT_PROVISION,
                trigger=AdaptationTrigger.PATTERN_DETECTED,
                urgency=AdaptationUrgency.MEDIUM,
                description=f"Address recurring mistake pattern: {details.get('pattern_description')}",
                parameters={
                    "targeted_practice": True,
                    "mistake_type": details.get("pattern_description"),
                    "intervention_methods": interventions
                },
                expected_outcome="Reduced frequency of specific mistake type",
                confidence=severity,
                implementation_steps=[
                    "Provide targeted explanation",
                    "Offer specific practice problems",
                    "Monitor mistake frequency"
                ],
                success_metrics={
                    "mistake_reduction": 0.5,
                    "accuracy_improvement": 0.2
                },
                rollback_plan={
                    "condition": "pattern_persists",
                    "action": "escalate_intervention"
                },
                timestamp=datetime.now()
            ))
        
        elif pattern_type in ["emotional_difficulty", "topic_difficulty"]:
            adaptations.append(AdaptationRecommendation(
                adaptation_id=f"{student_id}_difficulty_support_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                student_id=student_id,
                adaptation_type=AdaptationType.SUPPORT_PROVISION,
                trigger=AdaptationTrigger.PATTERN_DETECTED,
                urgency=AdaptationUrgency.HIGH,
                description=f"Provide comprehensive support for {pattern_type}",
                parameters={
                    "support_level": "comprehensive",
                    "difficulty_adjustment": -0.2,
                    "emotional_support": True,
                    "intervention_methods": interventions
                },
                expected_outcome="Improved confidence and performance",
                confidence=severity,
                implementation_steps=[
                    "Reduce difficulty temporarily",
                    "Provide emotional encouragement",
                    "Implement suggested interventions"
                ],
                success_metrics={
                    "emotional_improvement": True,
                    "performance_stabilization": True
                },
                rollback_plan={
                    "condition": "improvement_sustained",
                    "action": "gradually_reduce_support"
                },
                timestamp=datetime.now()
            ))
        
        return adaptations
    
    def implement_adaptation(self, adaptation: AdaptationRecommendation) -> AdaptationResult:
        """
        Implement a specific adaptation recommendation.
        """
        try:
            # Record initial metrics
            initial_metrics = self._capture_current_metrics(adaptation.student_id)
            
            # Implement based on adaptation type
            implementation_success = False
            
            if adaptation.adaptation_type == AdaptationType.DIFFICULTY_ADJUSTMENT:
                implementation_success = self._implement_difficulty_adjustment(adaptation)
            
            elif adaptation.adaptation_type == AdaptationType.CONTENT_SELECTION:
                implementation_success = self._implement_content_selection(adaptation)
            
            elif adaptation.adaptation_type == AdaptationType.PACING_MODIFICATION:
                implementation_success = self._implement_pacing_modification(adaptation)
            
            elif adaptation.adaptation_type == AdaptationType.SUPPORT_PROVISION:
                implementation_success = self._implement_support_provision(adaptation)
            
            elif adaptation.adaptation_type == AdaptationType.MOTIVATION_INTERVENTION:
                implementation_success = self._implement_motivation_intervention(adaptation)
            
            elif adaptation.adaptation_type == AdaptationType.LEARNING_PATH_CHANGE:
                implementation_success = self._implement_learning_path_change(adaptation)
            
            # Store active adaptation
            if implementation_success:
                self.active_adaptations[adaptation.adaptation_id] = adaptation
                
                # Update student context
                if adaptation.student_id in self.student_contexts:
                    self.student_contexts[adaptation.student_id].last_adaptation = datetime.now()
            
            # Create result
            result = AdaptationResult(
                adaptation_id=adaptation.adaptation_id,
                implemented=implementation_success,
                implementation_time=datetime.now(),
                initial_metrics=initial_metrics,
                current_metrics=initial_metrics,  # Will be updated later
                success_indicators={},
                effectiveness_score=0.0,
                side_effects=[]
            )
            
            # Store result
            self.adaptation_history[adaptation.student_id].append(result)
            
            self.logger.info(f"Implemented adaptation {adaptation.adaptation_id}: {implementation_success}")
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error implementing adaptation {adaptation.adaptation_id}: {str(e)}")
            
            return AdaptationResult(
                adaptation_id=adaptation.adaptation_id,
                implemented=False,
                implementation_time=datetime.now(),
                initial_metrics={},
                current_metrics={},
                success_indicators={"error": True},
                effectiveness_score=0.0,
                side_effects=[f"Implementation error: {str(e)}"]
            )
    
    def _capture_current_metrics(self, student_id: str) -> Dict[str, Any]:
        """
        Capture current performance metrics for comparison.
        """
        if student_id not in self.student_contexts:
            return {}
        
        context = self.student_contexts[student_id]
        
        return {
            "accuracy": context.problems_correct / max(1, context.problems_attempted),
            "engagement_level": context.engagement_level,
            "emotional_state": context.emotional_state,
            "learning_velocity": context.learning_velocity,
            "hints_used_rate": context.hints_used / max(1, context.problems_attempted),
            "session_duration": context.session_duration,
            "timestamp": datetime.now().isoformat()
        }
    
    def _implement_difficulty_adjustment(self, adaptation: AdaptationRecommendation) -> bool:
        """
        Implement difficulty adjustment adaptation.
        """
        try:
            adjustment = adaptation.parameters.get("difficulty_adjustment", 0)
            
            # Update problem generator difficulty
            current_difficulty = self.problem_generator.get_current_difficulty(adaptation.student_id)
            new_difficulty = max(0.1, min(1.0, current_difficulty + adjustment))
            
            self.problem_generator.set_difficulty_level(adaptation.student_id, new_difficulty)
            
            self.logger.info(f"Adjusted difficulty for {adaptation.student_id}: {current_difficulty} -> {new_difficulty}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error implementing difficulty adjustment: {str(e)}")
            return False
    
    def _implement_content_selection(self, adaptation: AdaptationRecommendation) -> bool:
        """
        Implement content selection adaptation.
        """
        try:
            # This would integrate with curriculum agent to change content approach
            approach = adaptation.parameters.get("new_approach", "alternative_method")
            
            # Update curriculum agent with new approach preference
            self.curriculum_agent.set_teaching_approach(adaptation.student_id, approach)
            
            self.logger.info(f"Changed content approach for {adaptation.student_id}: {approach}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error implementing content selection: {str(e)}")
            return False
    
    def _implement_pacing_modification(self, adaptation: AdaptationRecommendation) -> bool:
        """
        Implement pacing modification adaptation.
        """
        try:
            pace_multiplier = adaptation.parameters.get("pace_multiplier", 1.0)
            
            # Update session pacing parameters
            # This would integrate with the session management system
            
            self.logger.info(f"Modified pacing for {adaptation.student_id}: {pace_multiplier}x")
            return True
            
        except Exception as e:
            self.logger.error(f"Error implementing pacing modification: {str(e)}")
            return False
    
    def _implement_support_provision(self, adaptation: AdaptationRecommendation) -> bool:
        """
        Implement support provision adaptation.
        """
        try:
            support_level = adaptation.parameters.get("support_level", "medium")
            
            # Update hint and explanation strategies
            # This would integrate with the tutor agent
            
            self.logger.info(f"Increased support for {adaptation.student_id}: {support_level}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error implementing support provision: {str(e)}")
            return False
    
    def _implement_motivation_intervention(self, adaptation: AdaptationRecommendation) -> bool:
        """
        Implement motivation intervention adaptation.
        """
        try:
            intervention_type = adaptation.parameters.get("intervention_type", "encouragement")
            
            # Update motivation agent parameters
            # This would integrate with the motivation agent
            
            self.logger.info(f"Applied motivation intervention for {adaptation.student_id}: {intervention_type}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error implementing motivation intervention: {str(e)}")
            return False
    
    def _implement_learning_path_change(self, adaptation: AdaptationRecommendation) -> bool:
        """
        Implement learning path change adaptation.
        """
        try:
            change_type = adaptation.parameters.get("advancement_type", "next_topic")
            
            # Update curriculum progression
            if change_type == "next_topic":
                self.curriculum_agent.advance_to_next_objective(adaptation.student_id)
            elif change_type == "prerequisite_review":
                self.curriculum_agent.review_prerequisites(adaptation.student_id)
            
            self.logger.info(f"Changed learning path for {adaptation.student_id}: {change_type}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error implementing learning path change: {str(e)}")
            return False
    
    def evaluate_adaptation_effectiveness(self, adaptation_id: str) -> float:
        """
        Evaluate the effectiveness of an implemented adaptation.
        """
        if adaptation_id not in self.active_adaptations:
            return 0.0
        
        adaptation = self.active_adaptations[adaptation_id]
        student_id = adaptation.student_id
        
        # Find the adaptation result
        results = [r for r in self.adaptation_history[student_id] 
                  if r.adaptation_id == adaptation_id]
        
        if not results:
            return 0.0
        
        result = results[0]
        
        # Update current metrics
        result.current_metrics = self._capture_current_metrics(student_id)
        
        # Calculate effectiveness based on success metrics
        effectiveness_score = 0.0
        success_count = 0
        total_metrics = 0
        
        for metric, target in adaptation.success_metrics.items():
            total_metrics += 1
            
            if metric == "accuracy_improvement":
                initial_accuracy = result.initial_metrics.get("accuracy", 0)
                current_accuracy = result.current_metrics.get("accuracy", 0)
                improvement = current_accuracy - initial_accuracy
                
                if improvement >= target:
                    success_count += 1
                    effectiveness_score += min(1.0, improvement / target)
                
                result.success_indicators[metric] = improvement >= target
            
            elif metric == "emotional_state_improvement":
                initial_emotion = result.initial_metrics.get("emotional_state", "neutral")
                current_emotion = result.current_metrics.get("emotional_state", "neutral")
                
                positive_emotions = ["confident", "engaged", "excited", "happy"]
                improved = (initial_emotion not in positive_emotions and 
                           current_emotion in positive_emotions)
                
                if improved:
                    success_count += 1
                    effectiveness_score += 1.0
                
                result.success_indicators[metric] = improved
            
            elif metric == "engagement_maintenance":
                current_engagement = result.current_metrics.get("engagement_level", 0)
                maintained = current_engagement >= 0.6
                
                if maintained:
                    success_count += 1
                    effectiveness_score += current_engagement
                
                result.success_indicators[metric] = maintained
        
        # Calculate final effectiveness score
        if total_metrics > 0:
            result.effectiveness_score = effectiveness_score / total_metrics
        else:
            result.effectiveness_score = 0.0
        
        # Update adaptation effectiveness tracking
        self.adaptation_effectiveness[adaptation.adaptation_type.value] = (
            (self.adaptation_effectiveness[adaptation.adaptation_type.value] * 0.9) + 
            (result.effectiveness_score * 0.1)
        )
        
        # Update memory system with adaptation outcome
        self.memory_system.update_adaptation_effectiveness(
            adaptation_id, result.effectiveness_score > 0.6
        )
        
        self.logger.info(f"Adaptation {adaptation_id} effectiveness: {result.effectiveness_score:.2f}")
        
        return result.effectiveness_score
    
    def get_adaptation_status(self, student_id: str) -> Dict[str, Any]:
        """
        Get current adaptation status for a student.
        """
        active_adaptations = [
            adaptation for adaptation in self.active_adaptations.values()
            if adaptation.student_id == student_id
        ]
        
        recent_results = self.adaptation_history[student_id][-5:]  # Last 5 results
        
        return {
            "student_id": student_id,
            "active_adaptations": len(active_adaptations),
            "adaptation_details": [
                {
                    "id": a.adaptation_id,
                    "type": a.adaptation_type.value,
                    "description": a.description,
                    "urgency": a.urgency.value,
                    "implemented_at": a.timestamp.isoformat()
                }
                for a in active_adaptations
            ],
            "recent_effectiveness": [
                {
                    "adaptation_id": r.adaptation_id,
                    "effectiveness_score": r.effectiveness_score,
                    "implemented": r.implemented
                }
                for r in recent_results
            ],
            "overall_adaptation_success_rate": (
                sum(1 for r in recent_results if r.effectiveness_score > 0.6) / 
                max(1, len(recent_results))
            )
        }
    