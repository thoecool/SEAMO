from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum
import json
import asyncio
from datetime import datetime, timedelta
import logging

# Import all agents
from agents.tutor_agent import TutorAgent, TutorMessage, StudentInteraction
from agents.curriculum_agent import CurriculumAgent, LearningObjective, AdaptiveRecommendation as CurriculumRecommendation
from agents.motivation_agent import MotivationAgent, EmotionalState, MotivationalMessage
from agents.assessment_agent import AssessmentAgent, StudentResponse, AdaptiveRecommendation as AssessmentRecommendation

class CoordinationPhase(Enum):
    INITIALIZATION = "initialization"
    ACTIVE_LEARNING = "active_learning"
    ASSESSMENT = "assessment"
    ADAPTATION = "adaptation"
    SESSION_END = "session_end"
    ERROR_HANDLING = "error_handling"

class AgentPriority(Enum):
    CRITICAL = 1  # Safety, error handling
    HIGH = 2      # Assessment, curriculum decisions
    MEDIUM = 3    # Tutor responses, motivation
    LOW = 4       # Analytics, logging

class SystemState(Enum):
    IDLE = "idle"
    ACTIVE = "active"
    PAUSED = "paused"
    ERROR = "error"
    MAINTENANCE = "maintenance"

@dataclass
class AgentMessage:
    sender: str
    recipient: str
    message_type: str
    content: Dict[str, Any]
    priority: AgentPriority
    timestamp: datetime
    correlation_id: Optional[str] = None
    requires_response: bool = False

@dataclass
class CoordinationDecision:
    action: str
    target_agent: str
    parameters: Dict[str, Any]
    reasoning: str
    confidence: float
    timestamp: datetime

@dataclass
class SystemMetrics:
    active_students: int
    total_interactions: int
    average_response_time: float
    system_load: float
    error_rate: float
    uptime: timedelta
    last_updated: datetime

class AgentCoordinator:
    """
    Central coordinator that orchestrates communication between all agents
    and manages the overall system workflow for the SEAMO AI Math Tutor.
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        # Initialize all agents
        self.tutor_agent = TutorAgent()
        self.curriculum_agent = CurriculumAgent()
        self.motivation_agent = MotivationAgent()
        self.assessment_agent = AssessmentAgent()
        
        # System state
        self.system_state = SystemState.IDLE
        self.current_phase = CoordinationPhase.INITIALIZATION
        
        # Active sessions
        self.active_sessions: Dict[str, Dict[str, Any]] = {}
        self.session_contexts: Dict[str, Dict[str, Any]] = {}
        
        # Message queue and coordination
        self.message_queue: List[AgentMessage] = []
        self.coordination_history: List[CoordinationDecision] = []
        
        # System metrics
        self.system_metrics = SystemMetrics(
            active_students=0,
            total_interactions=0,
            average_response_time=0.0,
            system_load=0.0,
            error_rate=0.0,
            uptime=timedelta(0),
            last_updated=datetime.now()
        )
        
        # Configuration
        self.config = config or self._get_default_config()
        
        # Logging
        self.logger = logging.getLogger(__name__)
        
        # Agent communication protocols
        self.agent_protocols = {
            "tutor": self._handle_tutor_messages,
            "curriculum": self._handle_curriculum_messages,
            "motivation": self._handle_motivation_messages,
            "assessment": self._handle_assessment_messages
        }
        
        # Decision making rules
        self.coordination_rules = self._initialize_coordination_rules()
        
        self.logger.info("Agent Coordinator initialized successfully")
    
    def _get_default_config(self) -> Dict[str, Any]:
        """
        Get default configuration for the coordinator.
        """
        return {
            "max_concurrent_sessions": 50,
            "message_queue_size": 1000,
            "response_timeout": 30,  # seconds
            "assessment_frequency": 5,  # problems
            "adaptation_threshold": 0.7,
            "safety_checks_enabled": True,
            "logging_level": "INFO",
            "metrics_update_interval": 60  # seconds
        }
    
    def _initialize_coordination_rules(self) -> Dict[str, Any]:
        """
        Initialize coordination rules for agent interactions.
        """
        return {
            "assessment_triggers": {
                "problem_count": 5,
                "accuracy_drop": 0.3,
                "time_threshold": 300  # 5 minutes
            },
            "adaptation_triggers": {
                "mastery_achieved": 0.85,
                "struggle_detected": 0.4,
                "engagement_drop": 0.3
            },
            "motivation_triggers": {
                "consecutive_errors": 3,
                "low_confidence": 0.3,
                "session_length": 1800  # 30 minutes
            },
            "safety_triggers": {
                "frustration_level": 0.8,
                "inappropriate_content": True,
                "parent_intervention": True
            }
        }
    
    async def start_student_session(self, student_id: str, session_config: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Start a new learning session for a student.
        """
        try:
            self.logger.info(f"Starting session for student {student_id}")
            
            # Check system capacity
            if len(self.active_sessions) >= self.config["max_concurrent_sessions"]:
                return {
                    "success": False,
                    "error": "System at capacity",
                    "retry_after": 300
                }
            
            # Initialize session context
            session_context = {
                "student_id": student_id,
                "start_time": datetime.now(),
                "phase": CoordinationPhase.INITIALIZATION,
                "problem_count": 0,
                "interaction_count": 0,
                "last_activity": datetime.now(),
                "config": session_config or {}
            }
            
            # Initialize all agents for this student
            initialization_results = await self._initialize_agents_for_student(student_id, session_config)
            
            if not initialization_results["success"]:
                return initialization_results
            
            # Store session
            self.active_sessions[student_id] = session_context
            self.session_contexts[student_id] = initialization_results["context"]
            
            # Update system metrics
            self.system_metrics.active_students = len(self.active_sessions)
            
            # Start the session with tutor agent
            tutor_response = await self._coordinate_session_start(student_id)
            
            self.logger.info(f"Session started successfully for student {student_id}")
            
            return {
                "success": True,
                "session_id": student_id,
                "initial_response": tutor_response,
                "system_status": self.system_state.value
            }
            
        except Exception as e:
            self.logger.error(f"Error starting session for {student_id}: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "system_status": "error"
            }
    
    async def process_student_input(self, student_id: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process student input and coordinate agent responses.
        """
        try:
            if student_id not in self.active_sessions:
                return {
                    "success": False,
                    "error": "No active session found",
                    "action": "start_session"
                }
            
            # Update session activity
            self.active_sessions[student_id]["last_activity"] = datetime.now()
            self.active_sessions[student_id]["interaction_count"] += 1
            
            # Determine input type and route to appropriate coordination flow
            input_type = input_data.get("type", "answer")
            
            if input_type == "answer":
                return await self._coordinate_answer_processing(student_id, input_data)
            elif input_type == "hint_request":
                return await self._coordinate_hint_provision(student_id, input_data)
            elif input_type == "explanation_request":
                return await self._coordinate_explanation_provision(student_id, input_data)
            elif input_type == "confusion":
                return await self._coordinate_confusion_handling(student_id, input_data)
            elif input_type == "encouragement_request":
                return await self._coordinate_encouragement_provision(student_id, input_data)
            else:
                return await self._coordinate_general_interaction(student_id, input_data)
                
        except Exception as e:
            self.logger.error(f"Error processing input for {student_id}: {str(e)}")
            return await self._handle_coordination_error(student_id, str(e))
    
    async def _coordinate_answer_processing(self, student_id: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Coordinate the processing of a student's answer across all agents.
        """
        coordination_start = datetime.now()
        
        # Step 1: Assessment Agent - Check the answer
        student_response = StudentResponse(
            item_id=input_data.get("problem_id", ""),
            student_answer=input_data.get("answer"),
            correct_answer=input_data.get("expected_answer"),
            is_correct=input_data.get("answer") == input_data.get("expected_answer"),
            response_time=input_data.get("response_time", 0),
            attempts=input_data.get("attempts", 1),
            hints_used=input_data.get("hints_used", 0),
            confidence_level=input_data.get("confidence"),
            timestamp=datetime.now(),
            work_shown=input_data.get("work_shown"),
            mistake_type=input_data.get("mistake_type")
        )
        
        assessment_result = self.assessment_agent.record_student_response(student_id, student_response)
        
        # Step 2: Curriculum Agent - Update progress and get next recommendation
        curriculum_update = self.curriculum_agent.update_student_progress(
            student_id,
            input_data.get("topic", ""),
            student_response.is_correct,
            {
                "response_time": student_response.response_time,
                "attempts": student_response.attempts,
                "hints_used": student_response.hints_used
            }
        )
        
        # Step 3: Motivation Agent - Assess emotional state and provide motivation
        emotional_context = {
            "is_correct": student_response.is_correct,
            "consecutive_errors": self._get_consecutive_errors(student_id),
            "session_duration": self._get_session_duration(student_id),
            "confidence_level": student_response.confidence_level
        }
        
        motivation_response = self.motivation_agent.process_student_response(
            student_id, emotional_context
        )
        
        # Step 4: Tutor Agent - Generate appropriate response
        tutor_context = {
            "assessment": assessment_result,
            "curriculum": curriculum_update,
            "motivation": motivation_response,
            "student_response": student_response.__dict__
        }
        
        if student_response.is_correct:
            tutor_response = self.tutor_agent.handle_correct_answer(student_id, tutor_context)
        else:
            tutor_response = self.tutor_agent.handle_incorrect_answer(student_id, tutor_context)
        
        # Step 5: Coordination Decision Making
        coordination_decision = await self._make_coordination_decision(
            student_id, assessment_result, curriculum_update, motivation_response
        )
        
        # Step 6: Update session state
        self.active_sessions[student_id]["problem_count"] += 1
        
        # Step 7: Check for triggers and adaptations
        adaptations = await self._check_adaptation_triggers(student_id, assessment_result)
        
        # Calculate response time
        response_time = (datetime.now() - coordination_start).total_seconds()
        self._update_response_time_metrics(response_time)
        
        return {
            "success": True,
            "tutor_response": tutor_response,
            "motivation_message": motivation_response.get("message"),
            "next_action": coordination_decision.action,
            "adaptations": adaptations,
            "session_state": self._get_session_state(student_id),
            "response_time": response_time
        }
    
    async def _coordinate_hint_provision(self, student_id: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Coordinate hint provision across agents.
        """
        # Get hint from tutor agent
        tutor_response = self.tutor_agent.provide_hint(student_id, input_data)
        
        # Update motivation (hint usage affects engagement)
        motivation_update = self.motivation_agent.process_hint_request(student_id)
        
        # Check if excessive hint usage indicates learning gaps
        hint_count = input_data.get("total_hints_used", 0)
        if hint_count > 3:
            # Notify curriculum agent of potential learning gap
            gap_notification = self.curriculum_agent.report_learning_difficulty(
                student_id, input_data.get("topic"), "excessive_hint_usage"
            )
        
        return {
            "success": True,
            "tutor_response": tutor_response,
            "motivation_update": motivation_update,
            "learning_analytics": self._get_learning_analytics(student_id)
        }
    
    async def _coordinate_explanation_provision(self, student_id: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Coordinate explanation provision.
        """
        # Get explanation from tutor agent
        tutor_response = self.tutor_agent.provide_explanation(student_id, input_data)
        
        # Update curriculum agent about explanation request
        curriculum_update = self.curriculum_agent.record_explanation_request(
            student_id, input_data.get("topic"), input_data.get("concept")
        )
        
        return {
            "success": True,
            "tutor_response": tutor_response,
            "curriculum_insight": curriculum_update
        }
    
    async def _coordinate_confusion_handling(self, student_id: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Coordinate handling of student confusion.
        """
        # High priority - student needs immediate support
        
        # Tutor agent provides supportive response
        tutor_response = self.tutor_agent.handle_confusion(student_id, input_data)
        
        # Motivation agent provides emotional support
        motivation_response = self.motivation_agent.provide_emotional_support(
            student_id, EmotionalState.CONFUSED
        )
        
        # Assessment agent records learning difficulty
        difficulty_record = self.assessment_agent.record_learning_difficulty(
            student_id, input_data.get("topic"), "confusion"
        )
        
        # Curriculum agent may recommend easier content
        curriculum_adjustment = self.curriculum_agent.handle_learning_difficulty(
            student_id, input_data.get("topic"), "confusion"
        )
        
        return {
            "success": True,
            "tutor_response": tutor_response,
            "motivation_message": motivation_response,
            "curriculum_adjustment": curriculum_adjustment,
            "support_level": "high"
        }
    
    async def _coordinate_encouragement_provision(self, student_id: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Coordinate encouragement provision.
        """
        # Motivation agent provides encouragement
        motivation_response = self.motivation_agent.provide_encouragement(student_id)
        
        # Tutor agent reinforces with positive message
        tutor_response = self.tutor_agent.provide_encouragement(student_id, input_data)
        
        return {
            "success": True,
            "tutor_response": tutor_response,
            "motivation_message": motivation_response
        }
    
    async def _coordinate_general_interaction(self, student_id: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Coordinate general student interactions.
        """
        # Route to tutor agent for general handling
        tutor_response = self.tutor_agent.handle_general_interaction(student_id, input_data)
        
        return {
            "success": True,
            "tutor_response": tutor_response
        }
    
    async def _initialize_agents_for_student(self, student_id: str, config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Initialize all agents for a new student session.
        """
        try:
            # Initialize tutor agent
            tutor_init = self.tutor_agent.start_session(student_id, config)
            
            # Initialize curriculum agent
            curriculum_init = self.curriculum_agent.initialize_student_profile(student_id, config)
            
            # Initialize motivation agent
            motivation_init = self.motivation_agent.initialize_student_profile(student_id, config)
            
            # Initialize assessment agent
            assessment_init = self.assessment_agent.initialize_student_assessment(student_id, config)
            
            return {
                "success": True,
                "context": {
                    "tutor": tutor_init,
                    "curriculum": curriculum_init,
                    "motivation": motivation_init,
                    "assessment": assessment_init
                }
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Agent initialization failed: {str(e)}"
            }
    
    async def _coordinate_session_start(self, student_id: str) -> Dict[str, Any]:
        """
        Coordinate the start of a learning session.
        """
        # Get initial learning objective from curriculum agent
        learning_objective = self.curriculum_agent.get_next_learning_objective(student_id)
        
        # Get initial motivation message
        motivation_message = self.motivation_agent.generate_session_start_message(student_id)
        
        # Start tutor interaction
        tutor_response = self.tutor_agent.start_learning_session(student_id, {
            "learning_objective": learning_objective,
            "motivation_message": motivation_message
        })
        
        return tutor_response
    
    async def _make_coordination_decision(self, student_id: str, assessment_result: Dict[str, Any], 
                                        curriculum_update: Dict[str, Any], 
                                        motivation_response: Dict[str, Any]) -> CoordinationDecision:
        """
        Make coordination decisions based on agent outputs.
        """
        # Analyze all agent outputs to make coordination decision
        
        # Check assessment recommendations
        assessment_recs = assessment_result.get("adaptive_recommendations", [])
        
        # Check curriculum recommendations
        curriculum_recs = curriculum_update.get("recommendations", [])
        
        # Check motivation state
        emotional_state = motivation_response.get("emotional_state", "neutral")
        
        # Decision logic
        if any(rec.get("action") == "provide_support" for rec in assessment_recs):
            return CoordinationDecision(
                action="provide_additional_support",
                target_agent="tutor",
                parameters={"support_level": "high", "focus": "foundational_concepts"},
                reasoning="Assessment indicates need for additional support",
                confidence=0.8,
                timestamp=datetime.now()
            )
        
        elif any(rec.get("action") == "increase_difficulty" for rec in assessment_recs):
            return CoordinationDecision(
                action="advance_difficulty",
                target_agent="curriculum",
                parameters={"difficulty_increase": "moderate"},
                reasoning="Student ready for more challenging content",
                confidence=0.7,
                timestamp=datetime.now()
            )
        
        elif emotional_state in ["frustrated", "discouraged"]:
            return CoordinationDecision(
                action="provide_motivation",
                target_agent="motivation",
                parameters={"intervention_type": "emotional_support"},
                reasoning="Student needs emotional support",
                confidence=0.9,
                timestamp=datetime.now()
            )
        
        else:
            return CoordinationDecision(
                action="continue_current_path",
                target_agent="tutor",
                parameters={},
                reasoning="No immediate intervention needed",
                confidence=0.6,
                timestamp=datetime.now()
            )
    
    async def _check_adaptation_triggers(self, student_id: str, assessment_result: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Check if any adaptation triggers are met.
        """
        adaptations = []
        
        # Check assessment triggers
        current_mastery = assessment_result.get("current_mastery", {})
        
        for topic, mastery_data in current_mastery.items():
            mastery_level = mastery_data.get("accuracy_rate", 0)
            
            if mastery_level >= self.coordination_rules["adaptation_triggers"]["mastery_achieved"]:
                adaptations.append({
                    "type": "mastery_achieved",
                    "topic": topic,
                    "action": "advance_to_next_topic",
                    "confidence": 0.8
                })
            
            elif mastery_level <= self.coordination_rules["adaptation_triggers"]["struggle_detected"]:
                adaptations.append({
                    "type": "struggle_detected",
                    "topic": topic,
                    "action": "provide_remediation",
                    "confidence": 0.7
                })
        
        return adaptations
    
    def _get_consecutive_errors(self, student_id: str) -> int:
        """
        Get count of consecutive errors for a student.
        """
        # This would integrate with assessment agent data
        return 0  # Placeholder
    
    def _get_session_duration(self, student_id: str) -> int:
        """
        Get current session duration in seconds.
        """
        if student_id in self.active_sessions:
            start_time = self.active_sessions[student_id]["start_time"]
            return int((datetime.now() - start_time).total_seconds())
        return 0
    
    def _get_session_state(self, student_id: str) -> Dict[str, Any]:
        """
        Get current session state for a student.
        """
        if student_id not in self.active_sessions:
            return {}
        
        session = self.active_sessions[student_id]
        return {
            "duration": self._get_session_duration(student_id),
            "problem_count": session["problem_count"],
            "interaction_count": session["interaction_count"],
            "phase": session["phase"].value,
            "last_activity": session["last_activity"].isoformat()
        }
    
    def _get_learning_analytics(self, student_id: str) -> Dict[str, Any]:
        """
        Get learning analytics for a student.
        """
        # This would aggregate data from all agents
        return {
            "session_progress": self._get_session_state(student_id),
            "performance_summary": "placeholder",
            "engagement_metrics": "placeholder"
        }
    
    def _update_response_time_metrics(self, response_time: float):
        """
        Update system response time metrics.
        """
        # Simple moving average for now
        current_avg = self.system_metrics.average_response_time
        total_interactions = self.system_metrics.total_interactions
        
        new_avg = ((current_avg * total_interactions) + response_time) / (total_interactions + 1)
        
        self.system_metrics.average_response_time = new_avg
        self.system_metrics.total_interactions += 1
        self.system_metrics.last_updated = datetime.now()
    
    async def _handle_coordination_error(self, student_id: str, error_message: str) -> Dict[str, Any]:
        """
        Handle coordination errors gracefully.
        """
        self.logger.error(f"Coordination error for {student_id}: {error_message}")
        
        # Update error metrics
        self.system_metrics.error_rate += 1
        
        # Provide fallback response
        fallback_response = self.tutor_agent.generate_fallback_response(student_id, {
            "error_type": "coordination_error",
            "message": "I'm having a small technical issue. Let's continue with your learning!"
        })
        
        return {
            "success": False,
            "error": "system_error",
            "fallback_response": fallback_response,
            "retry_suggested": True
        }
    
    # Message handling methods for different agents
    async def _handle_tutor_messages(self, message: AgentMessage) -> Dict[str, Any]:
        """
        Handle messages from tutor agent.
        """
        # Process tutor-specific messages
        return {"status": "processed", "agent": "tutor"}
    
    async def _handle_curriculum_messages(self, message: AgentMessage) -> Dict[str, Any]:
        """
        Handle messages from curriculum agent.
        """
        # Process curriculum-specific messages
        return {"status": "processed", "agent": "curriculum"}
    
    async def _handle_motivation_messages(self, message: AgentMessage) -> Dict[str, Any]:
        """
        Handle messages from motivation agent.
        """
        # Process motivation-specific messages
        return {"status": "processed", "agent": "motivation"}
    
    async def _handle_assessment_messages(self, message: AgentMessage) -> Dict[str, Any]:
        """
        Handle messages from assessment agent.
        """
        # Process assessment-specific messages
        return {"status": "processed", "agent": "assessment"}
    
    async def end_student_session(self, student_id: str) -> Dict[str, Any]:
        """
        End a student's learning session and generate summary.
        """
        try:
            if student_id not in self.active_sessions:
                return {"success": False, "error": "No active session found"}
            
            # Generate session summary from all agents
            tutor_summary = self.tutor_agent.end_session(student_id)
            curriculum_summary = self.curriculum_agent.generate_session_summary(student_id)
            motivation_summary = self.motivation_agent.generate_session_summary(student_id)
            assessment_summary = self.assessment_agent.generate_progress_report(student_id, "session")
            
            # Compile comprehensive session report
            session_report = {
                "student_id": student_id,
                "session_duration": self._get_session_duration(student_id),
                "problems_completed": self.active_sessions[student_id]["problem_count"],
                "interactions": self.active_sessions[student_id]["interaction_count"],
                "tutor_summary": tutor_summary,
                "learning_progress": curriculum_summary,
                "motivation_insights": motivation_summary,
                "assessment_results": assessment_summary,
                "end_time": datetime.now().isoformat()
            }
            
            # Clean up session data
            del self.active_sessions[student_id]
            if student_id in self.session_contexts:
                del self.session_contexts[student_id]
            
            # Update system metrics
            self.system_metrics.active_students = len(self.active_sessions)
            
            self.logger.info(f"Session ended successfully for student {student_id}")
            
            return {
                "success": True,
                "session_report": session_report
            }
            
        except Exception as e:
            self.logger.error(f"Error ending session for {student_id}: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_system_status(self) -> Dict[str, Any]:
        """
        Get current system status and metrics.
        """
        return {
            "system_state": self.system_state.value,
            "active_sessions": len(self.active_sessions),
            "system_metrics": {
                "active_students": self.system_metrics.active_students,
                "total_interactions": self.system_metrics.total_interactions,
                "average_response_time": self.system_metrics.average_response_time,
                "error_rate": self.system_metrics.error_rate,
                "uptime": str(self.system_metrics.uptime),
                "last_updated": self.system_metrics.last_updated.isoformat()
            },
            "agent_status": {
                "tutor": "active",
                "curriculum": "active",
                "motivation": "active",
                "assessment": "active"
            }
        }

# Example usage
if __name__ == "__main__":
    import asyncio
    
    async def test_coordinator():
        # Initialize coordinator
        coordinator = AgentCoordinator()
        
        # Test session start
        session_result = await coordinator.start_student_session("test_student_123")
        print(f"Session start: {session_result}")
        
        # Test student input processing
        input_data = {
            "type": "answer",
            "problem_id": "counting_001",
            "answer": "5",
            "expected_answer": "5",
            "response_time": 30,
            "attempts": 1,
            "hints_used": 0,
            "topic": "counting"
        }
        
        response = await coordinator.process_student_input("test_student_123", input_data)
        print(f"Input processing: {response}")
        
        # Test session end
        end_result = await coordinator.end_student_session("test_student_123")
        print(f"Session end: {end_result}")
        
        # Get system status
        status = coordinator.get_system_status()
        print(f"System status: {status}")
    
    # Run test
    asyncio.run(test_coordinator())