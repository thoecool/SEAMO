from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum
import json
from datetime import datetime, timedelta

from tools.problem_generator import Problem, DifficultyLevel, ProblemType

class LearningPhase(Enum):
    FOUNDATION = "foundation"
    SKILL_DEVELOPMENT = "skill_development"
    ADVANCED_PROBLEM_SOLVING = "advanced_problem_solving"

class MasteryLevel(Enum):
    NOT_STARTED = "not_started"
    INTRODUCED = "introduced"
    PRACTICING = "practicing"
    PROFICIENT = "proficient"
    MASTERED = "mastered"

class PathwayType(Enum):
    STANDARD = "standard"
    ACCELERATED = "accelerated"
    REMEDIAL = "remedial"

@dataclass
class TopicProgress:
    topic: str
    subtopic: str
    mastery_level: MasteryLevel
    attempts: int
    successes: int
    last_attempt: datetime
    time_spent: int  # in minutes
    difficulty_progression: List[DifficultyLevel]
    
@dataclass
class LearningObjective:
    id: str
    topic: str
    subtopic: str
    description: str
    prerequisites: List[str]
    difficulty_levels: List[DifficultyLevel]
    estimated_time: int  # in minutes
    mastery_criteria: Dict[str, Any]

@dataclass
class AdaptiveRecommendation:
    next_topic: str
    next_subtopic: str
    recommended_difficulty: DifficultyLevel
    problem_count: int
    reasoning: str
    pathway_adjustment: Optional[str] = None

class CurriculumAgent:
    """
    Curriculum Agent responsible for managing learning paths, tracking progress,
    and making adaptive decisions about content sequencing.
    """
    
    def __init__(self, curriculum_data_path: str = None, learning_plan_path: str = None):
        self.curriculum_data = self._load_curriculum_data(curriculum_data_path)
        self.learning_plan = self._load_learning_plan(learning_plan_path)
        
        self.student_progress: Dict[str, Dict[str, TopicProgress]] = {}
        self.student_pathways: Dict[str, PathwayType] = {}
        self.learning_objectives: List[LearningObjective] = self._initialize_objectives()
        
        # Adaptive learning parameters
        self.mastery_thresholds = {
            MasteryLevel.INTRODUCED: {"attempts": 1, "success_rate": 0.0},
            MasteryLevel.PRACTICING: {"attempts": 3, "success_rate": 0.4},
            MasteryLevel.PROFICIENT: {"attempts": 5, "success_rate": 0.7},
            MasteryLevel.MASTERED: {"attempts": 8, "success_rate": 0.85}
        }
        
        self.pathway_triggers = {
            PathwayType.ACCELERATED: {"success_rate": 0.9, "speed_factor": 1.5},
            PathwayType.REMEDIAL: {"success_rate": 0.3, "speed_factor": 0.5}
        }
    
    def _load_curriculum_data(self, path: str) -> Dict[str, Any]:
        """
        Load curriculum data from JSON file.
        """
        if not path:
            path = "C:\\Projects\\seamo\\SEAMO\\data\\curriculum_data.json"
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            # Return default curriculum structure
            return {
                "topics": {
                    "counting": {
                        "subtopics": ["numbers_1_to_10", "numbers_11_to_20", "skip_counting"]
                    },
                    "addition": {
                        "subtopics": ["single_digit", "double_digit", "word_problems"]
                    },
                    "subtraction": {
                        "subtopics": ["single_digit", "double_digit", "word_problems"]
                    }
                }
            }
    
    def _load_learning_plan(self, path: str) -> Dict[str, Any]:
        """
        Load learning plan from JSON file.
        """
        if not path:
            path = "C:\\Projects\\seamo\\SEAMO\\data\\learning_plan.json"
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            # Return default learning plan structure
            return {
                "phases": {
                    "foundation": ["counting"],
                    "skill_development": ["addition", "subtraction"],
                    "advanced_problem_solving": ["word_problems"]
                },
                "dependencies": {
                    "addition": ["counting"],
                    "subtraction": ["counting", "addition"]
                }
            }
    
    def _initialize_objectives(self) -> List[LearningObjective]:
        """
        Initialize learning objectives from curriculum data.
        """
        objectives = []
        
        # Counting objectives
        objectives.extend([
            LearningObjective(
                id="count_1_10",
                topic="counting",
                subtopic="numbers_1_to_10",
                description="Count objects from 1 to 10",
                prerequisites=[],
                difficulty_levels=[DifficultyLevel.BEGINNER, DifficultyLevel.INTERMEDIATE],
                estimated_time=15,
                mastery_criteria={"success_rate": 0.8, "consecutive_successes": 3}
            ),
            LearningObjective(
                id="count_11_20",
                topic="counting",
                subtopic="numbers_11_to_20",
                description="Count objects from 11 to 20",
                prerequisites=["count_1_10"],
                difficulty_levels=[DifficultyLevel.INTERMEDIATE, DifficultyLevel.ADVANCED],
                estimated_time=20,
                mastery_criteria={"success_rate": 0.8, "consecutive_successes": 3}
            )
        ])
        
        # Addition objectives
        objectives.extend([
            LearningObjective(
                id="add_single_digit",
                topic="addition",
                subtopic="single_digit",
                description="Add single-digit numbers",
                prerequisites=["count_1_10"],
                difficulty_levels=[DifficultyLevel.BEGINNER, DifficultyLevel.INTERMEDIATE, DifficultyLevel.ADVANCED],
                estimated_time=25,
                mastery_criteria={"success_rate": 0.75, "consecutive_successes": 4}
            ),
            LearningObjective(
                id="add_double_digit",
                topic="addition",
                subtopic="double_digit",
                description="Add double-digit numbers",
                prerequisites=["add_single_digit", "count_11_20"],
                difficulty_levels=[DifficultyLevel.INTERMEDIATE, DifficultyLevel.ADVANCED],
                estimated_time=30,
                mastery_criteria={"success_rate": 0.7, "consecutive_successes": 4}
            )
        ])
        
        # Subtraction objectives
        objectives.extend([
            LearningObjective(
                id="sub_single_digit",
                topic="subtraction",
                subtopic="single_digit",
                description="Subtract single-digit numbers",
                prerequisites=["add_single_digit"],
                difficulty_levels=[DifficultyLevel.BEGINNER, DifficultyLevel.INTERMEDIATE, DifficultyLevel.ADVANCED],
                estimated_time=25,
                mastery_criteria={"success_rate": 0.75, "consecutive_successes": 4}
            )
        ])
        
        return objectives
    
    def initialize_student(self, student_id: str, initial_assessment: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Initialize a new student's learning profile and pathway.
        """
        # Initialize progress tracking for all topics
        self.student_progress[student_id] = {}
        
        for objective in self.learning_objectives:
            topic_key = f"{objective.topic}_{objective.subtopic}"
            self.student_progress[student_id][topic_key] = TopicProgress(
                topic=objective.topic,
                subtopic=objective.subtopic,
                mastery_level=MasteryLevel.NOT_STARTED,
                attempts=0,
                successes=0,
                last_attempt=datetime.now(),
                time_spent=0,
                difficulty_progression=[]
            )
        
        # Determine initial pathway
        if initial_assessment:
            pathway = self._determine_initial_pathway(initial_assessment)
        else:
            pathway = PathwayType.STANDARD
        
        self.student_pathways[student_id] = pathway
        
        return {
            "student_id": student_id,
            "pathway": pathway.value,
            "starting_phase": LearningPhase.FOUNDATION.value,
            "objectives_count": len(self.learning_objectives),
            "estimated_completion_time": self._estimate_completion_time(pathway)
        }
    
    def get_next_learning_objective(self, student_id: str, session_context: Dict[str, Any] = None) -> AdaptiveRecommendation:
        """
        Determine the next learning objective for the student based on their progress.
        """
        if student_id not in self.student_progress:
            self.initialize_student(student_id)
        
        student_progress = self.student_progress[student_id]
        pathway = self.student_pathways[student_id]
        
        # Find current learning phase
        current_phase = self._determine_current_phase(student_id)
        
        # Get available objectives for current phase
        available_objectives = self._get_available_objectives(student_id, current_phase)
        
        if not available_objectives:
            # Move to next phase or complete curriculum
            return self._handle_phase_completion(student_id, current_phase)
        
        # Select best objective based on adaptive algorithm
        selected_objective = self._select_optimal_objective(student_id, available_objectives, session_context)
        
        # Determine appropriate difficulty and problem count
        difficulty, problem_count = self._determine_difficulty_and_count(student_id, selected_objective, pathway)
        
        # Generate reasoning for the recommendation
        reasoning = self._generate_recommendation_reasoning(student_id, selected_objective, difficulty)
        
        return AdaptiveRecommendation(
            next_topic=selected_objective.topic,
            next_subtopic=selected_objective.subtopic,
            recommended_difficulty=difficulty,
            problem_count=problem_count,
            reasoning=reasoning,
            pathway_adjustment=self._check_pathway_adjustment(student_id)
        )
    
    def update_progress(self, student_id: str, topic: str, subtopic: str, 
                      success: bool, difficulty: DifficultyLevel, time_spent: int) -> Dict[str, Any]:
        """
        Update student progress after completing a problem or set of problems.
        """
        if student_id not in self.student_progress:
            self.initialize_student(student_id)
        
        topic_key = f"{topic}_{subtopic}"
        progress = self.student_progress[student_id][topic_key]
        
        # Update basic metrics
        progress.attempts += 1
        if success:
            progress.successes += 1
        progress.last_attempt = datetime.now()
        progress.time_spent += time_spent
        progress.difficulty_progression.append(difficulty)
        
        # Update mastery level
        old_mastery = progress.mastery_level
        new_mastery = self._calculate_mastery_level(progress)
        progress.mastery_level = new_mastery
        
        # Check for pathway adjustments
        pathway_change = self._evaluate_pathway_adjustment(student_id)
        
        # Generate progress report
        return {
            "topic": topic,
            "subtopic": subtopic,
            "mastery_progression": {
                "from": old_mastery.value,
                "to": new_mastery.value,
                "improved": new_mastery.value != old_mastery.value
            },
            "success_rate": progress.successes / progress.attempts,
            "total_attempts": progress.attempts,
            "pathway_change": pathway_change,
            "next_recommendation": self._get_immediate_next_step(student_id, topic, subtopic)
        }
    
    def _determine_current_phase(self, student_id: str) -> LearningPhase:
        """
        Determine student's current learning phase based on progress.
        """
        progress = self.student_progress[student_id]
        
        # Check foundation phase completion
        foundation_topics = ["counting"]
        foundation_complete = all(
            any(p.mastery_level in [MasteryLevel.PROFICIENT, MasteryLevel.MASTERED] 
                for p in progress.values() if p.topic == topic)
            for topic in foundation_topics
        )
        
        if not foundation_complete:
            return LearningPhase.FOUNDATION
        
        # Check skill development phase
        skill_topics = ["addition", "subtraction"]
        skill_complete = all(
            any(p.mastery_level in [MasteryLevel.PROFICIENT, MasteryLevel.MASTERED] 
                for p in progress.values() if p.topic == topic)
            for topic in skill_topics
        )
        
        if not skill_complete:
            return LearningPhase.SKILL_DEVELOPMENT
        
        return LearningPhase.ADVANCED_PROBLEM_SOLVING
    
    def _get_available_objectives(self, student_id: str, phase: LearningPhase) -> List[LearningObjective]:
        """
        Get learning objectives available for the current phase.
        """
        progress = self.student_progress[student_id]
        available = []
        
        for objective in self.learning_objectives:
            # Check if objective belongs to current phase
            if not self._objective_in_phase(objective, phase):
                continue
            
            # Check if prerequisites are met
            if not self._prerequisites_met(student_id, objective):
                continue
            
            # Check if not already mastered
            topic_key = f"{objective.topic}_{objective.subtopic}"
            if topic_key in progress and progress[topic_key].mastery_level == MasteryLevel.MASTERED:
                continue
            
            available.append(objective)
        
        return available
    
    def _select_optimal_objective(self, student_id: str, objectives: List[LearningObjective], 
                                session_context: Dict[str, Any] = None) -> LearningObjective:
        """
        Select the optimal learning objective using adaptive algorithm.
        """
        if len(objectives) == 1:
            return objectives[0]
        
        progress = self.student_progress[student_id]
        pathway = self.student_pathways[student_id]
        
        # Score each objective
        scored_objectives = []
        for obj in objectives:
            score = self._calculate_objective_score(student_id, obj, progress, pathway, session_context)
            scored_objectives.append((obj, score))
        
        # Sort by score (highest first)
        scored_objectives.sort(key=lambda x: x[1], reverse=True)
        
        return scored_objectives[0][0]
    
    def _calculate_objective_score(self, student_id: str, objective: LearningObjective, 
                                 progress: Dict[str, TopicProgress], pathway: PathwayType,
                                 session_context: Dict[str, Any] = None) -> float:
        """
        Calculate a score for an objective based on various factors.
        """
        topic_key = f"{objective.topic}_{objective.subtopic}"
        topic_progress = progress.get(topic_key)
        
        score = 0.0
        
        # Base score for readiness
        if topic_progress:
            if topic_progress.mastery_level == MasteryLevel.NOT_STARTED:
                score += 10.0  # High priority for new topics
            elif topic_progress.mastery_level == MasteryLevel.PRACTICING:
                score += 15.0  # Highest priority for topics being practiced
            elif topic_progress.mastery_level == MasteryLevel.INTRODUCED:
                score += 12.0  # High priority for recently introduced topics
        
        # Pathway adjustments
        if pathway == PathwayType.ACCELERATED:
            score += 5.0  # Bonus for accelerated learners
        elif pathway == PathwayType.REMEDIAL:
            # Prefer easier, foundational topics
            if objective.topic in ["counting"]:
                score += 8.0
        
        # Time since last attempt (spaced repetition)
        if topic_progress and topic_progress.last_attempt:
            days_since = (datetime.now() - topic_progress.last_attempt).days
            if days_since > 1:
                score += min(days_since * 2, 10)  # Cap at 10 points
        
        # Session context considerations
        if session_context:
            # If student struggled in session, prefer easier topics
            if session_context.get("success_rate", 1.0) < 0.5:
                if objective.topic in ["counting"]:
                    score += 5.0
            
            # If student excelled, prefer challenging topics
            elif session_context.get("success_rate", 0.0) > 0.8:
                if DifficultyLevel.HARD in objective.difficulty_levels:
                    score += 5.0
        
        return score
    
    def _determine_difficulty_and_count(self, student_id: str, objective: LearningObjective, 
                                      pathway: PathwayType) -> Tuple[DifficultyLevel, int]:
        """
        Determine appropriate difficulty level and problem count.
        """
        topic_key = f"{objective.topic}_{objective.subtopic}"
        progress = self.student_progress[student_id].get(topic_key)
        
        # Default values
        difficulty = DifficultyLevel.BEGINNER
        problem_count = 3
        
        if progress:
            success_rate = progress.successes / max(1, progress.attempts)
            
            # Adjust difficulty based on success rate
            if success_rate > 0.8 and progress.attempts >= 3:
                if DifficultyLevel.ADVANCED in objective.difficulty_levels:
                    difficulty = DifficultyLevel.ADVANCED
                elif DifficultyLevel.INTERMEDIATE in objective.difficulty_levels:
                    difficulty = DifficultyLevel.INTERMEDIATE
            elif success_rate > 0.6 and progress.attempts >= 2:
                if DifficultyLevel.INTERMEDIATE in objective.difficulty_levels:
                    difficulty = DifficultyLevel.INTERMEDIATE
        
        # Pathway adjustments
        if pathway == PathwayType.ACCELERATED:
            problem_count = min(problem_count + 2, 7)
            if difficulty == DifficultyLevel.BEGINNER and DifficultyLevel.INTERMEDIATE in objective.difficulty_levels:
                difficulty = DifficultyLevel.INTERMEDIATE
        elif pathway == PathwayType.REMEDIAL:
            problem_count = max(problem_count - 1, 2)
            difficulty = DifficultyLevel.BEGINNER
        
        return difficulty, problem_count
    
    def _calculate_mastery_level(self, progress: TopicProgress) -> MasteryLevel:
        """
        Calculate mastery level based on progress metrics.
        """
        if progress.attempts == 0:
            return MasteryLevel.NOT_STARTED
        
        success_rate = progress.successes / progress.attempts
        
        # Check mastery thresholds in reverse order
        for level in [MasteryLevel.MASTERED, MasteryLevel.PROFICIENT, MasteryLevel.PRACTICING, MasteryLevel.INTRODUCED]:
            threshold = self.mastery_thresholds[level]
            if (progress.attempts >= threshold["attempts"] and 
                success_rate >= threshold["success_rate"]):
                return level
        
        return MasteryLevel.INTRODUCED
    
    def _prerequisites_met(self, student_id: str, objective: LearningObjective) -> bool:
        """
        Check if all prerequisites for an objective are met.
        """
        if not objective.prerequisites:
            return True
        
        progress = self.student_progress[student_id]
        
        for prereq_id in objective.prerequisites:
            # Find the prerequisite objective
            prereq_obj = next((obj for obj in self.learning_objectives if obj.id == prereq_id), None)
            if not prereq_obj:
                continue
            
            topic_key = f"{prereq_obj.topic}_{prereq_obj.subtopic}"
            if topic_key not in progress:
                return False
            
            # Check if prerequisite is at least proficient
            if progress[topic_key].mastery_level not in [MasteryLevel.PROFICIENT, MasteryLevel.MASTERED]:
                return False
        
        return True
    
    def _objective_in_phase(self, objective: LearningObjective, phase: LearningPhase) -> bool:
        """
        Check if an objective belongs to a specific learning phase.
        """
        phase_topics = {
            LearningPhase.FOUNDATION: ["counting"],
            LearningPhase.SKILL_DEVELOPMENT: ["addition", "subtraction"],
            LearningPhase.ADVANCED_PROBLEM_SOLVING: ["word_problems", "logical_reasoning"]
        }
        
        return objective.topic in phase_topics.get(phase, [])
    
    def _generate_recommendation_reasoning(self, student_id: str, objective: LearningObjective, 
                                         difficulty: DifficultyLevel) -> str:
        """
        Generate human-readable reasoning for the recommendation.
        """
        topic_key = f"{objective.topic}_{objective.subtopic}"
        progress = self.student_progress[student_id].get(topic_key)
        pathway = self.student_pathways[student_id]
        
        reasoning_parts = []
        
        # Progress-based reasoning
        if progress:
            if progress.mastery_level == MasteryLevel.NOT_STARTED:
                reasoning_parts.append(f"Starting new topic: {objective.description}")
            elif progress.mastery_level == MasteryLevel.PRACTICING:
                reasoning_parts.append(f"Continuing practice with {objective.description}")
            else:
                reasoning_parts.append(f"Building on {objective.description} skills")
        
        # Difficulty reasoning
        if difficulty == DifficultyLevel.BEGINNER:
            reasoning_parts.append("using gentle introduction problems")
        elif difficulty == DifficultyLevel.INTERMEDIATE:
            reasoning_parts.append("with moderate challenge level")
        else:
            reasoning_parts.append("with advanced problem complexity")
        
        # Pathway reasoning
        if pathway == PathwayType.ACCELERATED:
            reasoning_parts.append("(accelerated pace for advanced learner)")
        elif pathway == PathwayType.REMEDIAL:
            reasoning_parts.append("(extra support and practice)")
        
        return " ".join(reasoning_parts)
    
    def _check_pathway_adjustment(self, student_id: str) -> Optional[str]:
        """
        Check if student's pathway should be adjusted.
        """
        return self._evaluate_pathway_adjustment(student_id)
    
    def _evaluate_pathway_adjustment(self, student_id: str) -> Optional[str]:
        """
        Evaluate if student's learning pathway should be adjusted.
        """
        progress = self.student_progress[student_id]
        current_pathway = self.student_pathways[student_id]
        
        # Calculate overall success rate
        total_attempts = sum(p.attempts for p in progress.values())
        total_successes = sum(p.successes for p in progress.values())
        
        if total_attempts < 5:  # Not enough data
            return None
        
        overall_success_rate = total_successes / total_attempts
        
        # Check for acceleration
        if (current_pathway != PathwayType.ACCELERATED and 
            overall_success_rate >= self.pathway_triggers[PathwayType.ACCELERATED]["success_rate"]):
            self.student_pathways[student_id] = PathwayType.ACCELERATED
            return "upgraded_to_accelerated"
        
        # Check for remedial support
        if (current_pathway != PathwayType.REMEDIAL and 
            overall_success_rate <= self.pathway_triggers[PathwayType.REMEDIAL]["success_rate"]):
            self.student_pathways[student_id] = PathwayType.REMEDIAL
            return "moved_to_remedial"
        
        return None
    
    def _get_immediate_next_step(self, student_id: str, current_topic: str, current_subtopic: str) -> str:
        """
        Get immediate next step recommendation.
        """
        topic_key = f"{current_topic}_{current_subtopic}"
        progress = self.student_progress[student_id][topic_key]
        
        if progress.mastery_level in [MasteryLevel.PROFICIENT, MasteryLevel.MASTERED]:
            return "ready_for_next_topic"
        elif progress.mastery_level == MasteryLevel.PRACTICING:
            return "continue_practice"
        else:
            return "needs_more_introduction"
    
    def _handle_phase_completion(self, student_id: str, current_phase: LearningPhase) -> AdaptiveRecommendation:
        """
        Handle completion of a learning phase.
        """
        next_phases = {
            LearningPhase.FOUNDATION: LearningPhase.SKILL_DEVELOPMENT,
            LearningPhase.SKILL_DEVELOPMENT: LearningPhase.ADVANCED_PROBLEM_SOLVING
        }
        
        if current_phase in next_phases:
            next_phase = next_phases[current_phase]
            available_objectives = self._get_available_objectives(student_id, next_phase)
            
            if available_objectives:
                selected_objective = available_objectives[0]  # Start with first available
                pathway = self.student_pathways[student_id]
                difficulty, problem_count = self._determine_difficulty_and_count(student_id, selected_objective, pathway)
                
                return AdaptiveRecommendation(
                    next_topic=selected_objective.topic,
                    next_subtopic=selected_objective.subtopic,
                    recommended_difficulty=difficulty,
                    problem_count=problem_count,
                    reasoning=f"Advancing to {next_phase.value} phase with {selected_objective.description}",
                    pathway_adjustment=f"phase_advancement_to_{next_phase.value}"
                )
        
        # Curriculum completed
        return AdaptiveRecommendation(
            next_topic="review",
            next_subtopic="comprehensive",
            recommended_difficulty=DifficultyLevel.INTERMEDIATE,
            problem_count=5,
            reasoning="Curriculum completed! Time for comprehensive review and celebration!",
            pathway_adjustment="curriculum_completed"
        )
    
    def _determine_initial_pathway(self, assessment: Dict[str, Any]) -> PathwayType:
        """
        Determine initial learning pathway based on assessment.
        """
        score = assessment.get("overall_score", 0.5)
        
        if score >= 0.8:
            return PathwayType.ACCELERATED
        elif score <= 0.3:
            return PathwayType.REMEDIAL
        else:
            return PathwayType.STANDARD
    
    def _estimate_completion_time(self, pathway: PathwayType) -> int:
        """
        Estimate curriculum completion time in minutes.
        """
        base_time = sum(obj.estimated_time for obj in self.learning_objectives)
        
        if pathway == PathwayType.ACCELERATED:
            return int(base_time * 0.7)  # 30% faster
        elif pathway == PathwayType.REMEDIAL:
            return int(base_time * 1.5)  # 50% more time
        else:
            return base_time
    
    def get_student_analytics(self, student_id: str) -> Dict[str, Any]:
        """
        Generate comprehensive analytics for a student.
        """
        if student_id not in self.student_progress:
            return {}
        
        progress = self.student_progress[student_id]
        pathway = self.student_pathways[student_id]
        
        # Calculate overall metrics
        total_attempts = sum(p.attempts for p in progress.values())
        total_successes = sum(p.successes for p in progress.values())
        total_time = sum(p.time_spent for p in progress.values())
        
        # Mastery distribution
        mastery_distribution = {}
        for level in MasteryLevel:
            count = sum(1 for p in progress.values() if p.mastery_level == level)
            mastery_distribution[level.value] = count
        
        # Topic-wise progress
        topic_progress = {}
        for topic_key, prog in progress.items():
            topic_progress[topic_key] = {
                "mastery_level": prog.mastery_level.value,
                "success_rate": prog.successes / max(1, prog.attempts),
                "attempts": prog.attempts,
                "time_spent": prog.time_spent
            }
        
        return {
            "student_id": student_id,
            "pathway": pathway.value,
            "current_phase": self._determine_current_phase(student_id).value,
            "overall_metrics": {
                "total_attempts": total_attempts,
                "total_successes": total_successes,
                "overall_success_rate": total_successes / max(1, total_attempts),
                "total_time_minutes": total_time
            },
            "mastery_distribution": mastery_distribution,
            "topic_progress": topic_progress,
            "completion_percentage": self._calculate_completion_percentage(student_id),
            "estimated_remaining_time": self._estimate_remaining_time(student_id)
        }
    
    def _calculate_completion_percentage(self, student_id: str) -> float:
        """
        Calculate curriculum completion percentage.
        """
        progress = self.student_progress[student_id]
        mastered_count = sum(1 for p in progress.values() 
                           if p.mastery_level in [MasteryLevel.PROFICIENT, MasteryLevel.MASTERED])
        return (mastered_count / len(self.learning_objectives)) * 100
    
    def _estimate_remaining_time(self, student_id: str) -> int:
        """
        Estimate remaining time to complete curriculum.
        """
        progress = self.student_progress[student_id]
        pathway = self.student_pathways[student_id]
        
        remaining_objectives = [
            obj for obj in self.learning_objectives
            if f"{obj.topic}_{obj.subtopic}" not in progress or
            progress[f"{obj.topic}_{obj.subtopic}"].mastery_level not in [MasteryLevel.PROFICIENT, MasteryLevel.MASTERED]
        ]
        
        base_time = sum(obj.estimated_time for obj in remaining_objectives)
        
        # Adjust for pathway
        if pathway == PathwayType.ACCELERATED:
            return int(base_time * 0.7)
        elif pathway == PathwayType.REMEDIAL:
            return int(base_time * 1.5)
        else:
            return base_time