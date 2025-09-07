from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum
import json
import statistics
from datetime import datetime, timedelta
import math

class AssessmentType(Enum):
    FORMATIVE = "formative"  # Ongoing assessment during learning
    SUMMATIVE = "summative"  # Assessment at end of topic/unit
    DIAGNOSTIC = "diagnostic"  # Assessment to identify learning gaps
    ADAPTIVE = "adaptive"  # Real-time difficulty adjustment

class MasteryLevel(Enum):
    NOT_STARTED = "not_started"
    EMERGING = "emerging"  # 0-40% mastery
    DEVELOPING = "developing"  # 40-70% mastery
    PROFICIENT = "proficient"  # 70-85% mastery
    MASTERED = "mastered"  # 85%+ mastery

class DifficultyLevel(Enum):
    VERY_EASY = 1
    EASY = 2
    MEDIUM = 3
    HARD = 4
    VERY_HARD = 5

@dataclass
class AssessmentItem:
    id: str
    topic: str
    subtopic: str
    difficulty: DifficultyLevel
    learning_objective: str
    problem_type: str
    expected_time: int  # seconds
    rubric_criteria: Dict[str, Any]

@dataclass
class StudentResponse:
    item_id: str
    student_answer: Any
    correct_answer: Any
    is_correct: bool
    response_time: int  # seconds
    attempts: int
    hints_used: int
    confidence_level: Optional[float]  # Student's self-reported confidence
    timestamp: datetime
    work_shown: Optional[str] = None
    mistake_type: Optional[str] = None

@dataclass
class TopicAssessment:
    topic: str
    subtopic: str
    mastery_level: MasteryLevel
    accuracy_rate: float
    average_time: float
    attempts_average: float
    hints_usage_rate: float
    confidence_average: float
    last_assessed: datetime
    total_problems: int
    strengths: List[str]
    weaknesses: List[str]
    recommendations: List[str]

@dataclass
class LearningGap:
    topic: str
    subtopic: str
    gap_type: str  # "prerequisite", "conceptual", "procedural"
    severity: float  # 0.0 to 1.0
    description: str
    suggested_interventions: List[str]
    identified_date: datetime

@dataclass
class AdaptiveRecommendation:
    action: str  # "increase_difficulty", "decrease_difficulty", "provide_support", "review_prerequisite"
    reason: str
    confidence: float  # 0.0 to 1.0
    suggested_difficulty: Optional[DifficultyLevel]
    suggested_topic: Optional[str]
    immediate: bool  # Whether to apply immediately or after current session

class AssessmentAgent:
    """
    Assessment Agent responsible for evaluating student performance,
    tracking progress, and making adaptive recommendations.
    """
    
    def __init__(self):
        self.student_responses: Dict[str, List[StudentResponse]] = {}
        self.topic_assessments: Dict[str, Dict[str, TopicAssessment]] = {}
        self.learning_gaps: Dict[str, List[LearningGap]] = {}
        self.assessment_history: Dict[str, List[Dict[str, Any]]] = {}
        
        # Assessment parameters
        self.mastery_thresholds = {
            MasteryLevel.EMERGING: 0.4,
            MasteryLevel.DEVELOPING: 0.7,
            MasteryLevel.PROFICIENT: 0.85,
            MasteryLevel.MASTERED: 0.9
        }
        
        # Adaptive parameters
        self.difficulty_adjustment_thresholds = {
            "increase": 0.85,  # Increase difficulty if accuracy > 85%
            "decrease": 0.5,   # Decrease difficulty if accuracy < 50%
            "support": 0.3     # Provide additional support if accuracy < 30%
        }
        
        # Time-based performance indicators
        self.expected_time_multipliers = {
            DifficultyLevel.VERY_EASY: 0.5,
            DifficultyLevel.EASY: 0.7,
            DifficultyLevel.MEDIUM: 1.0,
            DifficultyLevel.HARD: 1.5,
            DifficultyLevel.VERY_HARD: 2.0
        }
    
    def initialize_student_assessment(self, student_id: str, initial_data: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Initialize assessment tracking for a new student.
        """
        self.student_responses[student_id] = []
        self.topic_assessments[student_id] = {}
        self.learning_gaps[student_id] = []
        self.assessment_history[student_id] = []
        
        # Conduct initial diagnostic assessment if data provided
        if initial_data:
            diagnostic_results = self.conduct_diagnostic_assessment(student_id, initial_data)
            return diagnostic_results
        
        return {
            "student_id": student_id,
            "status": "initialized",
            "recommended_starting_level": DifficultyLevel.EASY.value,
            "suggested_topics": ["counting", "number_recognition"]
        }
    
    def record_student_response(self, student_id: str, response: StudentResponse) -> Dict[str, Any]:
        """
        Record a student's response and update assessments.
        """
        if student_id not in self.student_responses:
            self.initialize_student_assessment(student_id)
        
        # Store the response
        self.student_responses[student_id].append(response)
        
        # Update topic assessment
        self._update_topic_assessment(student_id, response)
        
        # Check for learning gaps
        gaps = self._identify_learning_gaps(student_id, response)
        
        # Generate adaptive recommendations
        recommendations = self._generate_adaptive_recommendations(student_id, response)
        
        # Update assessment history
        self._update_assessment_history(student_id, response, recommendations)
        
        return {
            "student_id": student_id,
            "response_recorded": True,
            "new_gaps_identified": len(gaps),
            "adaptive_recommendations": recommendations,
            "current_mastery": self._get_current_mastery_summary(student_id)
        }
    
    def conduct_formative_assessment(self, student_id: str, topic: str, 
                                   session_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Conduct formative assessment during learning session.
        """
        if student_id not in self.student_responses:
            self.initialize_student_assessment(student_id)
        
        # Analyze recent responses for the topic
        recent_responses = self._get_recent_responses(student_id, topic, hours=24)
        
        if not recent_responses:
            return {
                "assessment_type": "formative",
                "topic": topic,
                "status": "insufficient_data",
                "recommendation": "Continue practicing to gather assessment data"
            }
        
        # Calculate formative metrics
        accuracy = sum(1 for r in recent_responses if r.is_correct) / len(recent_responses)
        avg_time = statistics.mean([r.response_time for r in recent_responses])
        avg_attempts = statistics.mean([r.attempts for r in recent_responses])
        hint_usage = statistics.mean([r.hints_used for r in recent_responses])
        
        # Determine learning progress
        progress_indicators = self._analyze_learning_progress(recent_responses)
        
        # Generate formative feedback
        feedback = self._generate_formative_feedback(accuracy, avg_time, avg_attempts, hint_usage, progress_indicators)
        
        return {
            "assessment_type": "formative",
            "topic": topic,
            "metrics": {
                "accuracy": accuracy,
                "average_time": avg_time,
                "average_attempts": avg_attempts,
                "hint_usage_rate": hint_usage
            },
            "progress_indicators": progress_indicators,
            "feedback": feedback,
            "recommendations": self._generate_formative_recommendations(student_id, topic, accuracy, progress_indicators)
        }
    
    def conduct_summative_assessment(self, student_id: str, topic: str) -> Dict[str, Any]:
        """
        Conduct summative assessment at the end of a topic or unit.
        """
        if student_id not in self.topic_assessments:
            return {"error": "No assessment data available for student"}
        
        topic_data = self.topic_assessments[student_id].get(topic)
        if not topic_data:
            return {"error": f"No assessment data available for topic: {topic}"}
        
        # Get all responses for the topic
        all_responses = [r for r in self.student_responses[student_id] 
                        if self._get_response_topic(r) == topic]
        
        if len(all_responses) < 5:  # Minimum responses for reliable assessment
            return {
                "assessment_type": "summative",
                "topic": topic,
                "status": "insufficient_data",
                "responses_needed": 5 - len(all_responses)
            }
        
        # Calculate comprehensive metrics
        final_metrics = self._calculate_comprehensive_metrics(all_responses)
        
        # Determine final mastery level
        mastery_level = self._determine_mastery_level(final_metrics)
        
        # Generate detailed report
        report = self._generate_summative_report(student_id, topic, final_metrics, mastery_level, all_responses)
        
        # Update topic assessment with final results
        self._update_final_topic_assessment(student_id, topic, mastery_level, final_metrics)
        
        return report
    
    def conduct_diagnostic_assessment(self, student_id: str, assessment_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Conduct diagnostic assessment to identify learning gaps and starting points.
        """
        diagnostic_results = {
            "assessment_type": "diagnostic",
            "student_id": student_id,
            "identified_gaps": [],
            "strengths": [],
            "recommended_starting_points": [],
            "prerequisite_needs": []
        }
        
        # Analyze prerequisite skills
        prerequisite_gaps = self._assess_prerequisites(assessment_data)
        diagnostic_results["prerequisite_needs"] = prerequisite_gaps
        
        # Identify current skill levels
        skill_levels = self._assess_current_skills(assessment_data)
        diagnostic_results["current_skill_levels"] = skill_levels
        
        # Determine learning gaps
        gaps = self._identify_diagnostic_gaps(skill_levels, prerequisite_gaps)
        diagnostic_results["identified_gaps"] = gaps
        
        # Identify strengths
        strengths = self._identify_strengths(skill_levels)
        diagnostic_results["strengths"] = strengths
        
        # Generate starting recommendations
        starting_points = self._generate_starting_recommendations(skill_levels, gaps)
        diagnostic_results["recommended_starting_points"] = starting_points
        
        # Store diagnostic results
        self.assessment_history[student_id].append({
            "type": "diagnostic",
            "timestamp": datetime.now(),
            "results": diagnostic_results
        })
        
        return diagnostic_results
    
    def get_adaptive_difficulty_recommendation(self, student_id: str, current_topic: str, 
                                            recent_performance: Dict[str, Any]) -> AdaptiveRecommendation:
        """
        Get real-time adaptive difficulty recommendation based on recent performance.
        """
        if student_id not in self.student_responses:
            return AdaptiveRecommendation(
                action="maintain_difficulty",
                reason="Insufficient data for adaptation",
                confidence=0.5,
                suggested_difficulty=DifficultyLevel.MEDIUM,
                suggested_topic=current_topic,
                immediate=False
            )
        
        # Analyze recent performance (last 5-10 problems)
        recent_responses = self._get_recent_responses(student_id, current_topic, count=10)
        
        if len(recent_responses) < 3:
            return AdaptiveRecommendation(
                action="maintain_difficulty",
                reason="Need more data points for reliable adaptation",
                confidence=0.3,
                suggested_difficulty=None,
                suggested_topic=current_topic,
                immediate=False
            )
        
        # Calculate performance indicators
        accuracy = sum(1 for r in recent_responses if r.is_correct) / len(recent_responses)
        avg_attempts = statistics.mean([r.attempts for r in recent_responses])
        avg_hints = statistics.mean([r.hints_used for r in recent_responses])
        avg_time = statistics.mean([r.response_time for r in recent_responses])
        
        # Determine current difficulty level
        current_difficulty = self._estimate_current_difficulty(recent_responses)
        
        # Generate recommendation
        return self._generate_difficulty_recommendation(
            accuracy, avg_attempts, avg_hints, avg_time, current_difficulty, current_topic
        )
    
    def generate_progress_report(self, student_id: str, time_period: str = "week") -> Dict[str, Any]:
        """
        Generate comprehensive progress report for a student.
        """
        if student_id not in self.student_responses:
            return {"error": "No data available for student"}
        
        # Define time period
        end_date = datetime.now()
        if time_period == "day":
            start_date = end_date - timedelta(days=1)
        elif time_period == "week":
            start_date = end_date - timedelta(weeks=1)
        elif time_period == "month":
            start_date = end_date - timedelta(days=30)
        else:
            start_date = end_date - timedelta(weeks=1)  # Default to week
        
        # Filter responses by time period
        period_responses = [
            r for r in self.student_responses[student_id]
            if start_date <= r.timestamp <= end_date
        ]
        
        if not period_responses:
            return {
                "student_id": student_id,
                "time_period": time_period,
                "status": "no_activity",
                "message": f"No learning activity in the past {time_period}"
            }
        
        # Generate comprehensive report
        report = {
            "student_id": student_id,
            "time_period": time_period,
            "report_date": end_date.isoformat(),
            "overall_metrics": self._calculate_overall_metrics(period_responses),
            "topic_breakdown": self._calculate_topic_breakdown(period_responses),
            "learning_trends": self._analyze_learning_trends(period_responses),
            "mastery_progress": self._calculate_mastery_progress(student_id),
            "identified_gaps": self.learning_gaps.get(student_id, []),
            "recommendations": self._generate_progress_recommendations(student_id, period_responses),
            "achievements": self._identify_achievements(period_responses),
            "areas_for_improvement": self._identify_improvement_areas(student_id, period_responses)
        }
        
        return report
    
    def _update_topic_assessment(self, student_id: str, response: StudentResponse):
        """
        Update topic assessment based on new response.
        """
        topic = self._get_response_topic(response)
        
        if student_id not in self.topic_assessments:
            self.topic_assessments[student_id] = {}
        
        if topic not in self.topic_assessments[student_id]:
            self.topic_assessments[student_id][topic] = TopicAssessment(
                topic=topic,
                subtopic=self._get_response_subtopic(response),
                mastery_level=MasteryLevel.NOT_STARTED,
                accuracy_rate=0.0,
                average_time=0.0,
                attempts_average=0.0,
                hints_usage_rate=0.0,
                confidence_average=0.0,
                last_assessed=datetime.now(),
                total_problems=0,
                strengths=[],
                weaknesses=[],
                recommendations=[]
            )
        
        # Update assessment with new response
        assessment = self.topic_assessments[student_id][topic]
        topic_responses = [r for r in self.student_responses[student_id] 
                          if self._get_response_topic(r) == topic]
        
        # Recalculate metrics
        assessment.accuracy_rate = sum(1 for r in topic_responses if r.is_correct) / len(topic_responses)
        assessment.average_time = statistics.mean([r.response_time for r in topic_responses])
        assessment.attempts_average = statistics.mean([r.attempts for r in topic_responses])
        assessment.hints_usage_rate = statistics.mean([r.hints_used for r in topic_responses])
        
        confidence_values = [r.confidence_level for r in topic_responses if r.confidence_level is not None]
        if confidence_values:
            assessment.confidence_average = statistics.mean(confidence_values)
        
        assessment.total_problems = len(topic_responses)
        assessment.last_assessed = datetime.now()
        
        # Update mastery level
        assessment.mastery_level = self._calculate_mastery_level(assessment.accuracy_rate)
        
        # Update strengths and weaknesses
        assessment.strengths, assessment.weaknesses = self._analyze_topic_performance(topic_responses)
    
    def _identify_learning_gaps(self, student_id: str, response: StudentResponse) -> List[LearningGap]:
        """
        Identify learning gaps based on student response patterns.
        """
        gaps = []
        topic = self._get_response_topic(response)
        
        # Get recent responses for pattern analysis
        recent_responses = self._get_recent_responses(student_id, topic, count=5)
        
        if len(recent_responses) < 3:
            return gaps
        
        # Check for consistent errors
        error_pattern = self._analyze_error_patterns(recent_responses)
        if error_pattern:
            gap = LearningGap(
                topic=topic,
                subtopic=self._get_response_subtopic(response),
                gap_type="conceptual",
                severity=error_pattern["severity"],
                description=error_pattern["description"],
                suggested_interventions=error_pattern["interventions"],
                identified_date=datetime.now()
            )
            gaps.append(gap)
        
        # Check for prerequisite gaps
        prerequisite_gap = self._check_prerequisite_gaps(student_id, response)
        if prerequisite_gap:
            gaps.append(prerequisite_gap)
        
        # Store identified gaps
        if student_id not in self.learning_gaps:
            self.learning_gaps[student_id] = []
        
        for gap in gaps:
            # Avoid duplicate gaps
            existing_gap = next(
                (g for g in self.learning_gaps[student_id] 
                 if g.topic == gap.topic and g.subtopic == gap.subtopic and g.gap_type == gap.gap_type),
                None
            )
            if not existing_gap:
                self.learning_gaps[student_id].append(gap)
        
        return gaps
    
    def _generate_adaptive_recommendations(self, student_id: str, response: StudentResponse) -> List[AdaptiveRecommendation]:
        """
        Generate adaptive recommendations based on student response.
        """
        recommendations = []
        topic = self._get_response_topic(response)
        
        # Get recent performance
        recent_responses = self._get_recent_responses(student_id, topic, count=5)
        
        if len(recent_responses) < 3:
            return recommendations
        
        # Calculate recent accuracy
        recent_accuracy = sum(1 for r in recent_responses if r.is_correct) / len(recent_responses)
        
        # Difficulty adjustment recommendations
        if recent_accuracy > self.difficulty_adjustment_thresholds["increase"]:
            recommendations.append(AdaptiveRecommendation(
                action="increase_difficulty",
                reason=f"High accuracy ({recent_accuracy:.1%}) indicates readiness for harder problems",
                confidence=0.8,
                suggested_difficulty=self._get_next_difficulty_level(recent_responses, "up"),
                suggested_topic=topic,
                immediate=True
            ))
        
        elif recent_accuracy < self.difficulty_adjustment_thresholds["decrease"]:
            recommendations.append(AdaptiveRecommendation(
                action="decrease_difficulty",
                reason=f"Low accuracy ({recent_accuracy:.1%}) suggests need for easier problems",
                confidence=0.7,
                suggested_difficulty=self._get_next_difficulty_level(recent_responses, "down"),
                suggested_topic=topic,
                immediate=True
            ))
        
        # Support recommendations
        if recent_accuracy < self.difficulty_adjustment_thresholds["support"]:
            recommendations.append(AdaptiveRecommendation(
                action="provide_support",
                reason=f"Very low accuracy ({recent_accuracy:.1%}) indicates need for additional support",
                confidence=0.9,
                suggested_difficulty=None,
                suggested_topic=topic,
                immediate=True
            ))
        
        # Hint usage recommendations
        avg_hints = statistics.mean([r.hints_used for r in recent_responses])
        if avg_hints > 2:
            recommendations.append(AdaptiveRecommendation(
                action="review_prerequisite",
                reason=f"High hint usage ({avg_hints:.1f} per problem) suggests gaps in foundational knowledge",
                confidence=0.6,
                suggested_difficulty=None,
                suggested_topic=self._identify_prerequisite_topic(topic),
                immediate=False
            ))
        
        return recommendations
    
    def _calculate_mastery_level(self, accuracy_rate: float) -> MasteryLevel:
        """
        Calculate mastery level based on accuracy rate.
        """
        if accuracy_rate >= self.mastery_thresholds[MasteryLevel.MASTERED]:
            return MasteryLevel.MASTERED
        elif accuracy_rate >= self.mastery_thresholds[MasteryLevel.PROFICIENT]:
            return MasteryLevel.PROFICIENT
        elif accuracy_rate >= self.mastery_thresholds[MasteryLevel.DEVELOPING]:
            return MasteryLevel.DEVELOPING
        elif accuracy_rate >= self.mastery_thresholds[MasteryLevel.EMERGING]:
            return MasteryLevel.EMERGING
        else:
            return MasteryLevel.NOT_STARTED
    
    def _get_recent_responses(self, student_id: str, topic: str = None, 
                           hours: int = None, count: int = None) -> List[StudentResponse]:
        """
        Get recent responses for a student, optionally filtered by topic, time, or count.
        """
        if student_id not in self.student_responses:
            return []
        
        responses = self.student_responses[student_id]
        
        # Filter by topic if specified
        if topic:
            responses = [r for r in responses if self._get_response_topic(r) == topic]
        
        # Filter by time if specified
        if hours:
            cutoff_time = datetime.now() - timedelta(hours=hours)
            responses = [r for r in responses if r.timestamp >= cutoff_time]
        
        # Sort by timestamp (most recent first)
        responses.sort(key=lambda r: r.timestamp, reverse=True)
        
        # Limit count if specified
        if count:
            responses = responses[:count]
        
        return responses
    
    def _get_response_topic(self, response: StudentResponse) -> str:
        """
        Extract topic from response (placeholder - would integrate with problem metadata).
        """
        # This would integrate with the problem generator to get actual topic
        # For now, return a placeholder based on item_id pattern
        if "counting" in response.item_id.lower():
            return "counting"
        elif "addition" in response.item_id.lower():
            return "addition"
        elif "subtraction" in response.item_id.lower():
            return "subtraction"
        elif "shapes" in response.item_id.lower():
            return "shapes"
        else:
            return "general_math"
    
    def _get_response_subtopic(self, response: StudentResponse) -> str:
        """
        Extract subtopic from response (placeholder).
        """
        # This would integrate with problem metadata
        return "basic"  # Placeholder
    
    def _analyze_error_patterns(self, responses: List[StudentResponse]) -> Optional[Dict[str, Any]]:
        """
        Analyze error patterns in student responses.
        """
        incorrect_responses = [r for r in responses if not r.is_correct]
        
        if len(incorrect_responses) < 2:
            return None
        
        # Analyze mistake types
        mistake_types = [r.mistake_type for r in incorrect_responses if r.mistake_type]
        
        if not mistake_types:
            return None
        
        # Find most common mistake type
        mistake_counts = {}
        for mistake in mistake_types:
            mistake_counts[mistake] = mistake_counts.get(mistake, 0) + 1
        
        most_common_mistake = max(mistake_counts, key=mistake_counts.get)
        mistake_frequency = mistake_counts[most_common_mistake] / len(incorrect_responses)
        
        if mistake_frequency < 0.5:  # Less than 50% of errors are the same type
            return None
        
        # Generate error pattern description
        severity = min(mistake_frequency * len(incorrect_responses) / len(responses), 1.0)
        
        interventions = self._get_interventions_for_mistake_type(most_common_mistake)
        
        return {
            "mistake_type": most_common_mistake,
            "frequency": mistake_frequency,
            "severity": severity,
            "description": f"Consistent {most_common_mistake} errors in {mistake_frequency:.1%} of incorrect responses",
            "interventions": interventions
        }
    
    def _get_interventions_for_mistake_type(self, mistake_type: str) -> List[str]:
        """
        Get suggested interventions for specific mistake types.
        """
        interventions_map = {
            "counting_error": [
                "Practice one-to-one correspondence",
                "Use manipulatives for counting",
                "Review number sequence"
            ],
            "addition_error": [
                "Review addition strategies",
                "Practice with visual aids",
                "Break down into smaller steps"
            ],
            "subtraction_error": [
                "Practice subtraction with manipulatives",
                "Review the relationship between addition and subtraction",
                "Use number line strategies"
            ],
            "place_value_error": [
                "Review place value concepts",
                "Practice with base-10 blocks",
                "Focus on tens and ones"
            ]
        }
        
        return interventions_map.get(mistake_type, ["Provide additional practice and support"])
    
    def _check_prerequisite_gaps(self, student_id: str, response: StudentResponse) -> Optional[LearningGap]:
        """
        Check if response indicates gaps in prerequisite knowledge.
        """
        topic = self._get_response_topic(response)
        
        # Define prerequisite relationships
        prerequisites = {
            "addition": "counting",
            "subtraction": "addition",
            "multiplication": "addition",
            "division": "multiplication"
        }
        
        prerequisite_topic = prerequisites.get(topic)
        if not prerequisite_topic:
            return None
        
        # Check performance in prerequisite topic
        prerequisite_responses = self._get_recent_responses(student_id, prerequisite_topic, count=10)
        
        if not prerequisite_responses:
            return None
        
        prerequisite_accuracy = sum(1 for r in prerequisite_responses if r.is_correct) / len(prerequisite_responses)
        
        # If prerequisite accuracy is low and current response is incorrect
        if prerequisite_accuracy < 0.7 and not response.is_correct:
            return LearningGap(
                topic=prerequisite_topic,
                subtopic="foundational",
                gap_type="prerequisite",
                severity=1.0 - prerequisite_accuracy,
                description=f"Weak foundation in {prerequisite_topic} affecting {topic} performance",
                suggested_interventions=[
                    f"Review and strengthen {prerequisite_topic} skills",
                    f"Practice {prerequisite_topic} before advancing to {topic}",
                    "Use scaffolded approach to build connections"
                ],
                identified_date=datetime.now()
            )
        
        return None
    
    def _update_assessment_history(self, student_id: str, response: StudentResponse, 
                                 recommendations: List[AdaptiveRecommendation]):
        """
        Update assessment history with new data.
        """
        if student_id not in self.assessment_history:
            self.assessment_history[student_id] = []
        
        history_entry = {
            "timestamp": datetime.now(),
            "type": "response_analysis",
            "response_id": response.item_id,
            "topic": self._get_response_topic(response),
            "is_correct": response.is_correct,
            "recommendations": [{
                "action": rec.action,
                "reason": rec.reason,
                "confidence": rec.confidence
            } for rec in recommendations]
        }
        
        self.assessment_history[student_id].append(history_entry)
        
        # Keep only last 100 entries
        if len(self.assessment_history[student_id]) > 100:
            self.assessment_history[student_id] = self.assessment_history[student_id][-100:]
    
    def _get_current_mastery_summary(self, student_id: str) -> Dict[str, Any]:
        """
        Get current mastery summary for student.
        """
        if student_id not in self.topic_assessments:
            return {}
        
        summary = {}
        for topic, assessment in self.topic_assessments[student_id].items():
            summary[topic] = {
                "mastery_level": assessment.mastery_level.value,
                "accuracy_rate": assessment.accuracy_rate,
                "total_problems": assessment.total_problems,
                "last_assessed": assessment.last_assessed.isoformat()
            }
        
        return summary
    
    def _analyze_learning_progress(self, responses: List[StudentResponse]) -> Dict[str, Any]:
        """
        Analyze learning progress indicators from responses.
        """
        if len(responses) < 3:
            return {"trend": "insufficient_data"}
        
        # Sort responses by timestamp
        sorted_responses = sorted(responses, key=lambda r: r.timestamp)
        
        # Calculate accuracy trend
        accuracy_trend = self._calculate_accuracy_trend(sorted_responses)
        
        # Calculate time trend
        time_trend = self._calculate_time_trend(sorted_responses)
        
        # Calculate attempts trend
        attempts_trend = self._calculate_attempts_trend(sorted_responses)
        
        # Overall progress assessment
        overall_trend = self._assess_overall_trend(accuracy_trend, time_trend, attempts_trend)
        
        return {
            "trend": overall_trend,
            "accuracy_trend": accuracy_trend,
            "time_trend": time_trend,
            "attempts_trend": attempts_trend,
            "improvement_indicators": self._identify_improvement_indicators(sorted_responses)
        }
    
    def _calculate_accuracy_trend(self, responses: List[StudentResponse]) -> str:
        """
        Calculate accuracy trend over time.
        """
        if len(responses) < 3:
            return "stable"
        
        # Split into first half and second half
        mid_point = len(responses) // 2
        first_half = responses[:mid_point]
        second_half = responses[mid_point:]
        
        first_accuracy = sum(1 for r in first_half if r.is_correct) / len(first_half)
        second_accuracy = sum(1 for r in second_half if r.is_correct) / len(second_half)
        
        difference = second_accuracy - first_accuracy
        
        if difference > 0.1:
            return "improving"
        elif difference < -0.1:
            return "declining"
        else:
            return "stable"
    
    def _calculate_time_trend(self, responses: List[StudentResponse]) -> str:
        """
        Calculate response time trend.
        """
        if len(responses) < 3:
            return "stable"
        
        mid_point = len(responses) // 2
        first_half = responses[:mid_point]
        second_half = responses[mid_point:]
        
        first_avg_time = statistics.mean([r.response_time for r in first_half])
        second_avg_time = statistics.mean([r.response_time for r in second_half])
        
        # Decreasing time is generally good (more fluent)
        time_change = (first_avg_time - second_avg_time) / first_avg_time
        
        if time_change > 0.2:
            return "faster"  # Getting faster (good)
        elif time_change < -0.2:
            return "slower"  # Getting slower (may indicate struggle)
        else:
            return "stable"
    
    def _calculate_attempts_trend(self, responses: List[StudentResponse]) -> str:
        """
        Calculate attempts per problem trend.
        """
        if len(responses) < 3:
            return "stable"
        
        mid_point = len(responses) // 2
        first_half = responses[:mid_point]
        second_half = responses[mid_point:]
        
        first_avg_attempts = statistics.mean([r.attempts for r in first_half])
        second_avg_attempts = statistics.mean([r.attempts for r in second_half])
        
        # Fewer attempts is generally better
        attempts_change = (first_avg_attempts - second_avg_attempts) / first_avg_attempts
        
        if attempts_change > 0.2:
            return "fewer_attempts"  # Fewer attempts (good)
        elif attempts_change < -0.2:
            return "more_attempts"  # More attempts (may indicate difficulty)
        else:
            return "stable"
    
    def _assess_overall_trend(self, accuracy_trend: str, time_trend: str, attempts_trend: str) -> str:
        """
        Assess overall learning trend based on individual indicators.
        """
        positive_indicators = 0
        negative_indicators = 0
        
        # Accuracy trend
        if accuracy_trend == "improving":
            positive_indicators += 2  # Weight accuracy heavily
        elif accuracy_trend == "declining":
            negative_indicators += 2
        
        # Time trend
        if time_trend == "faster":
            positive_indicators += 1
        elif time_trend == "slower":
            negative_indicators += 1
        
        # Attempts trend
        if attempts_trend == "fewer_attempts":
            positive_indicators += 1
        elif attempts_trend == "more_attempts":
            negative_indicators += 1
        
        if positive_indicators > negative_indicators:
            return "improving"
        elif negative_indicators > positive_indicators:
            return "struggling"
        else:
            return "stable"
    
    def _identify_improvement_indicators(self, responses: List[StudentResponse]) -> List[str]:
        """
        Identify specific indicators of improvement.
        """
        indicators = []
        
        if len(responses) < 3:
            return indicators
        
        # Check for consecutive correct answers
        consecutive_correct = 0
        max_consecutive = 0
        for response in reversed(responses):  # Most recent first
            if response.is_correct:
                consecutive_correct += 1
                max_consecutive = max(max_consecutive, consecutive_correct)
            else:
                consecutive_correct = 0
        
        if max_consecutive >= 3:
            indicators.append(f"Achieved {max_consecutive} consecutive correct answers")
        
        # Check for reduced hint usage
        recent_hints = statistics.mean([r.hints_used for r in responses[-3:]])
        earlier_hints = statistics.mean([r.hints_used for r in responses[:-3]]) if len(responses) > 3 else recent_hints
        
        if recent_hints < earlier_hints * 0.7:
            indicators.append("Reduced reliance on hints")
        
        # Check for improved confidence
        recent_confidence = [r.confidence_level for r in responses[-3:] if r.confidence_level is not None]
        earlier_confidence = [r.confidence_level for r in responses[:-3] if r.confidence_level is not None]
        
        if recent_confidence and earlier_confidence:
            if statistics.mean(recent_confidence) > statistics.mean(earlier_confidence) + 0.1:
                indicators.append("Increased confidence in responses")
        
        return indicators
    
    def _generate_formative_feedback(self, accuracy: float, avg_time: float, 
                                   avg_attempts: float, hint_usage: float, 
                                   progress_indicators: Dict[str, Any]) -> Dict[str, str]:
        """
        Generate formative feedback based on performance metrics.
        """
        feedback = {
            "overall": "",
            "accuracy": "",
            "efficiency": "",
            "progress": ""
        }
        
        # Overall feedback
        if accuracy >= 0.8:
            feedback["overall"] = "Excellent work! You're showing strong understanding."
        elif accuracy >= 0.6:
            feedback["overall"] = "Good progress! You're on the right track."
        else:
            feedback["overall"] = "Keep practicing! Every attempt helps you learn."
        
        # Accuracy feedback
        if accuracy >= 0.9:
            feedback["accuracy"] = "Outstanding accuracy! You've really mastered this."
        elif accuracy >= 0.7:
            feedback["accuracy"] = "Good accuracy! You understand the concepts well."
        elif accuracy >= 0.5:
            feedback["accuracy"] = "You're getting there! Focus on understanding each step."
        else:
            feedback["accuracy"] = "This is challenging, but don't give up! Let's work through it together."
        
        # Efficiency feedback
        if avg_attempts <= 1.2 and hint_usage <= 0.5:
            feedback["efficiency"] = "You're solving problems efficiently with minimal help!"
        elif avg_attempts <= 2.0:
            feedback["efficiency"] = "You're working through problems at a good pace."
        else:
            feedback["efficiency"] = "Take your time to think through each problem carefully."
        
        # Progress feedback
        trend = progress_indicators.get("trend", "stable")
        if trend == "improving":
            feedback["progress"] = "I can see you're improving with each problem!"
        elif trend == "stable":
            feedback["progress"] = "You're maintaining consistent performance."
        else:
            feedback["progress"] = "Let's focus on building your confidence step by step."
        
        return feedback
    
    def _generate_formative_recommendations(self, student_id: str, topic: str, 
                                          accuracy: float, progress_indicators: Dict[str, Any]) -> List[str]:
        """
        Generate formative recommendations for continued learning.
        """
        recommendations = []
        
        if accuracy >= 0.85:
            recommendations.append("Ready for more challenging problems in this topic")
            recommendations.append("Consider exploring related advanced concepts")
        elif accuracy >= 0.7:
            recommendations.append("Continue practicing to strengthen understanding")
            recommendations.append("Focus on speed and accuracy balance")
        elif accuracy >= 0.5:
            recommendations.append("Review key concepts before continuing")
            recommendations.append("Use visual aids and manipulatives for support")
        else:
            recommendations.append("Return to foundational concepts")
            recommendations.append("Work with teacher or parent for additional support")
            recommendations.append("Take breaks to avoid frustration")
        
        # Add trend-based recommendations
        trend = progress_indicators.get("trend", "stable")
        if trend == "struggling":
            recommendations.append("Consider reviewing prerequisite skills")
            recommendations.append("Reduce problem difficulty temporarily")
        
        return recommendations
    
    def get_assessment_analytics(self, student_id: str) -> Dict[str, Any]:
        """
        Generate comprehensive assessment analytics for a student.
        """
        if student_id not in self.student_responses:
            return {"error": "No assessment data available"}
        
        all_responses = self.student_responses[student_id]
        
        analytics = {
            "student_id": student_id,
            "total_responses": len(all_responses),
            "assessment_period": {
                "start_date": min(r.timestamp for r in all_responses).isoformat() if all_responses else None,
                "end_date": max(r.timestamp for r in all_responses).isoformat() if all_responses else None
            },
            "overall_performance": self._calculate_overall_performance(all_responses),
            "topic_mastery": self._calculate_topic_mastery_analytics(student_id),
            "learning_velocity": self._calculate_learning_velocity(all_responses),
            "engagement_metrics": self._calculate_engagement_metrics(all_responses),
            "difficulty_progression": self._analyze_difficulty_progression(all_responses),
            "error_analysis": self._comprehensive_error_analysis(all_responses),
            "recommendations": self._generate_comprehensive_recommendations(student_id)
        }
        
        return analytics
    
    def _calculate_overall_performance(self, responses: List[StudentResponse]) -> Dict[str, Any]:
        """
        Calculate overall performance metrics.
        """
        if not responses:
            return {}
        
        return {
            "accuracy_rate": sum(1 for r in responses if r.is_correct) / len(responses),
            "average_response_time": statistics.mean([r.response_time for r in responses]),
            "average_attempts": statistics.mean([r.attempts for r in responses]),
            "hint_usage_rate": statistics.mean([r.hints_used for r in responses]),
            "confidence_average": statistics.mean([
                r.confidence_level for r in responses if r.confidence_level is not None
            ]) if any(r.confidence_level is not None for r in responses) else None
        }
    
    def _calculate_topic_mastery_analytics(self, student_id: str) -> Dict[str, Any]:
        """
        Calculate detailed topic mastery analytics.
        """
        if student_id not in self.topic_assessments:
            return {}
        
        mastery_analytics = {}
        for topic, assessment in self.topic_assessments[student_id].items():
            mastery_analytics[topic] = {
                "mastery_level": assessment.mastery_level.value,
                "accuracy_rate": assessment.accuracy_rate,
                "problems_completed": assessment.total_problems,
                "time_efficiency": self._calculate_time_efficiency(student_id, topic),
                "consistency_score": self._calculate_consistency_score(student_id, topic),
                "improvement_rate": self._calculate_improvement_rate(student_id, topic)
            }
        
        return mastery_analytics
    
    def _calculate_time_efficiency(self, student_id: str, topic: str) -> float:
        """
        Calculate time efficiency for a topic (lower is better).
        """
        topic_responses = [r for r in self.student_responses[student_id] 
                          if self._get_response_topic(r) == topic]
        
        if not topic_responses:
            return 0.0
        
        avg_time = statistics.mean([r.response_time for r in topic_responses])
        # Normalize against expected time (placeholder calculation)
        expected_time = 60  # 60 seconds baseline
        
        return min(expected_time / avg_time, 2.0)  # Cap at 2.0 for very fast responses
    
    def _calculate_consistency_score(self, student_id: str, topic: str) -> float:
        """
        Calculate consistency score for a topic (0.0 to 1.0, higher is better).
        """
        topic_responses = [r for r in self.student_responses[student_id] 
                          if self._get_response_topic(r) == topic]
        
        if len(topic_responses) < 3:
            return 0.0
        
        # Calculate variance in accuracy over time
        accuracies = [1.0 if r.is_correct else 0.0 for r in topic_responses]
        
        if len(set(accuracies)) == 1:  # All same (either all correct or all incorrect)
            return 1.0
        
        variance = statistics.variance(accuracies)
        # Convert variance to consistency score (lower variance = higher consistency)
        consistency = 1.0 - min(variance * 4, 1.0)  # Scale and cap at 1.0
        
        return consistency
    
    def _calculate_improvement_rate(self, student_id: str, topic: str) -> float:
        """
        Calculate improvement rate for a topic.
        """
        topic_responses = [r for r in self.student_responses[student_id] 
                          if self._get_response_topic(r) == topic]
        
        if len(topic_responses) < 4:
            return 0.0
        
        # Sort by timestamp
        sorted_responses = sorted(topic_responses, key=lambda r: r.timestamp)
        
        # Compare first quarter to last quarter
        quarter_size = len(sorted_responses) // 4
        if quarter_size == 0:
            return 0.0
        
        first_quarter = sorted_responses[:quarter_size]
        last_quarter = sorted_responses[-quarter_size:]
        
        first_accuracy = sum(1 for r in first_quarter if r.is_correct) / len(first_quarter)
        last_accuracy = sum(1 for r in last_quarter if r.is_correct) / len(last_quarter)
        
        return last_accuracy - first_accuracy
    
    def _calculate_learning_velocity(self, responses: List[StudentResponse]) -> Dict[str, Any]:
        """
        Calculate learning velocity metrics.
        """
        if len(responses) < 10:
            return {"status": "insufficient_data"}
        
        # Sort by timestamp
        sorted_responses = sorted(responses, key=lambda r: r.timestamp)
        
        # Calculate accuracy improvement over time
        window_size = 5
        accuracy_windows = []
        
        for i in range(0, len(sorted_responses) - window_size + 1, window_size):
            window = sorted_responses[i:i + window_size]
            accuracy = sum(1 for r in window if r.is_correct) / len(window)
            accuracy_windows.append(accuracy)
        
        if len(accuracy_windows) < 2:
            return {"status": "insufficient_windows"}
        
        # Calculate velocity as rate of change
        velocity = (accuracy_windows[-1] - accuracy_windows[0]) / len(accuracy_windows)
        
        return {
            "accuracy_velocity": velocity,
            "learning_trend": "accelerating" if velocity > 0.05 else "stable" if velocity > -0.05 else "decelerating",
            "windows_analyzed": len(accuracy_windows),
            "current_accuracy": accuracy_windows[-1],
            "initial_accuracy": accuracy_windows[0]
        }
    
    def _calculate_engagement_metrics(self, responses: List[StudentResponse]) -> Dict[str, Any]:
        """
        Calculate engagement metrics from response patterns.
        """
        if not responses:
            return {}
        
        # Calculate session patterns
        sessions = self._group_responses_by_session(responses)
        
        return {
            "total_sessions": len(sessions),
            "average_session_length": statistics.mean([len(session) for session in sessions]),
            "average_response_time": statistics.mean([r.response_time for r in responses]),
            "voluntary_hint_usage": statistics.mean([r.hints_used for r in responses]),
            "confidence_reporting_rate": sum(1 for r in responses if r.confidence_level is not None) / len(responses),
            "session_completion_rate": self._calculate_session_completion_rate(sessions)
        }
    
    def _group_responses_by_session(self, responses: List[StudentResponse]) -> List[List[StudentResponse]]:
        """
        Group responses into sessions based on time gaps.
        """
        if not responses:
            return []
        
        sorted_responses = sorted(responses, key=lambda r: r.timestamp)
        sessions = []
        current_session = [sorted_responses[0]]
        
        for i in range(1, len(sorted_responses)):
            time_gap = (sorted_responses[i].timestamp - sorted_responses[i-1].timestamp).total_seconds()
            
            # If gap is more than 30 minutes, start new session
            if time_gap > 1800:  # 30 minutes
                sessions.append(current_session)
                current_session = [sorted_responses[i]]
            else:
                current_session.append(sorted_responses[i])
        
        sessions.append(current_session)
        return sessions
    
    def _calculate_session_completion_rate(self, sessions: List[List[StudentResponse]]) -> float:
        """
        Calculate session completion rate (placeholder - would need session goals).
        """
        if not sessions:
            return 0.0
        
        # Placeholder: assume sessions with 5+ problems are "complete"
        complete_sessions = sum(1 for session in sessions if len(session) >= 5)
        return complete_sessions / len(sessions)
    
    def _analyze_difficulty_progression(self, responses: List[StudentResponse]) -> Dict[str, Any]:
        """
        Analyze how student progresses through difficulty levels.
        """
        # This would integrate with actual difficulty metadata
        # For now, return placeholder analysis
        return {
            "status": "placeholder",
            "message": "Difficulty progression analysis requires integration with problem metadata"
        }
    
    def _comprehensive_error_analysis(self, responses: List[StudentResponse]) -> Dict[str, Any]:
        """
        Perform comprehensive error analysis.
        """
        incorrect_responses = [r for r in responses if not r.is_correct]
        
        if not incorrect_responses:
            return {"status": "no_errors", "message": "No incorrect responses to analyze"}
        
        # Analyze mistake types
        mistake_types = [r.mistake_type for r in incorrect_responses if r.mistake_type]
        mistake_distribution = {}
        
        for mistake in mistake_types:
            mistake_distribution[mistake] = mistake_distribution.get(mistake, 0) + 1
        
        # Calculate error patterns
        error_rate = len(incorrect_responses) / len(responses)
        
        return {
            "total_errors": len(incorrect_responses),
            "error_rate": error_rate,
            "mistake_distribution": mistake_distribution,
            "most_common_mistake": max(mistake_distribution, key=mistake_distribution.get) if mistake_distribution else None,
            "error_trend": self._calculate_error_trend(responses)
        }
    
    def _calculate_error_trend(self, responses: List[StudentResponse]) -> str:
        """
        Calculate trend in error rate over time.
        """
        if len(responses) < 6:
            return "insufficient_data"
        
        sorted_responses = sorted(responses, key=lambda r: r.timestamp)
        mid_point = len(sorted_responses) // 2
        
        first_half = sorted_responses[:mid_point]
        second_half = sorted_responses[mid_point:]
        
        first_error_rate = sum(1 for r in first_half if not r.is_correct) / len(first_half)
        second_error_rate = sum(1 for r in second_half if not r.is_correct) / len(second_half)
        
        change = first_error_rate - second_error_rate  # Positive means improvement (fewer errors)
        
        if change > 0.1:
            return "improving"
        elif change < -0.1:
            return "worsening"
        else:
            return "stable"
    
    def _generate_comprehensive_recommendations(self, student_id: str) -> List[str]:
        """
        Generate comprehensive recommendations based on all assessment data.
        """
        recommendations = []
        
        # Get overall performance
        all_responses = self.student_responses[student_id]
        overall_accuracy = sum(1 for r in all_responses if r.is_correct) / len(all_responses)
        
        # Performance-based recommendations
        if overall_accuracy >= 0.9:
            recommendations.append("Excellent performance! Ready for advanced challenges")
        elif overall_accuracy >= 0.7:
            recommendations.append("Strong performance! Continue current learning path")
        elif overall_accuracy >= 0.5:
            recommendations.append("Moderate performance. Focus on consistent practice")
        else:
            recommendations.append("Needs additional support and foundational review")
        
        # Gap-based recommendations
        if student_id in self.learning_gaps:
            active_gaps = [g for g in self.learning_gaps[student_id] 
                          if (datetime.now() - g.identified_date).days < 7]
            
            if active_gaps:
                recommendations.append(f"Address {len(active_gaps)} identified learning gaps")
                for gap in active_gaps[:2]:  # Top 2 gaps
                    recommendations.extend(gap.suggested_interventions[:1])  # One intervention per gap
        
        # Engagement recommendations
        recent_responses = self._get_recent_responses(student_id, hours=168)  # Last week
        if len(recent_responses) < 10:
            recommendations.append("Increase practice frequency for better progress")
        
        return recommendations
    
    # Additional helper methods for difficulty and topic management
    def _estimate_current_difficulty(self, responses: List[StudentResponse]) -> DifficultyLevel:
        """
        Estimate current difficulty level from responses.
        """
        # Placeholder - would integrate with actual problem difficulty metadata
        return DifficultyLevel.MEDIUM
    
    def _get_next_difficulty_level(self, responses: List[StudentResponse], direction: str) -> DifficultyLevel:
        """
        Get next difficulty level based on direction.
        """
        current = self._estimate_current_difficulty(responses)
        
        if direction == "up":
            if current.value < 5:
                return DifficultyLevel(current.value + 1)
        elif direction == "down":
            if current.value > 1:
                return DifficultyLevel(current.value - 1)
        
        return current
    
    def _identify_prerequisite_topic(self, topic: str) -> str:
        """
        Identify prerequisite topic for given topic.
        """
        prerequisites = {
            "addition": "counting",
            "subtraction": "addition",
            "multiplication": "addition",
            "division": "multiplication",
            "fractions": "division"
        }
        
        return prerequisites.get(topic, "counting")
    
    def _generate_difficulty_recommendation(self, accuracy: float, avg_attempts: float, 
                                         avg_hints: float, avg_time: float, 
                                         current_difficulty: DifficultyLevel, 
                                         topic: str) -> AdaptiveRecommendation:
        """
        Generate difficulty recommendation based on performance metrics.
        """
        # Calculate performance score
        performance_score = accuracy * 0.5 + (1 / max(avg_attempts, 1)) * 0.2 + (1 / max(avg_hints + 1, 1)) * 0.3
        
        if performance_score > 0.8 and accuracy > 0.85:
            return AdaptiveRecommendation(
                action="increase_difficulty",
                reason=f"High performance score ({performance_score:.2f}) indicates readiness for harder problems",
                confidence=0.8,
                suggested_difficulty=self._get_next_difficulty_level([], "up"),
                suggested_topic=topic,
                immediate=True
            )
        elif performance_score < 0.4 or accuracy < 0.4:
            return AdaptiveRecommendation(
                action="decrease_difficulty",
                reason=f"Low performance score ({performance_score:.2f}) suggests need for easier problems",
                confidence=0.7,
                suggested_difficulty=self._get_next_difficulty_level([], "down"),
                suggested_topic=topic,
                immediate=True
            )
        else:
            return AdaptiveRecommendation(
                action="maintain_difficulty",
                reason=f"Performance score ({performance_score:.2f}) indicates appropriate difficulty level",
                confidence=0.6,
                suggested_difficulty=current_difficulty,
                suggested_topic=topic,
                immediate=False
            )

# Example usage and testing
if __name__ == "__main__":
    # Initialize assessment agent
    assessment_agent = AssessmentAgent()
    
    # Example student initialization
    student_id = "student_123"
    init_result = assessment_agent.initialize_student_assessment(student_id)
    print(f"Student initialized: {init_result}")
    
    # Example response recording
    sample_response = StudentResponse(
        item_id="counting_001",
        student_answer="5",
        correct_answer="5",
        is_correct=True,
        response_time=45,
        attempts=1,
        hints_used=0,
        confidence_level=0.8,
        timestamp=datetime.now()
    )
    
    record_result = assessment_agent.record_student_response(student_id, sample_response)
    print(f"Response recorded: {record_result}")
    
    # Example formative assessment
    formative_result = assessment_agent.conduct_formative_assessment(
        student_id, "counting", {"session_length": 10}
    )
    print(f"Formative assessment: {formative_result}")
    
    # Example adaptive recommendation
    adaptive_rec = assessment_agent.get_adaptive_difficulty_recommendation(
        student_id, "counting", {"recent_accuracy": 0.8}
    )
    print(f"Adaptive recommendation: {adaptive_rec}")