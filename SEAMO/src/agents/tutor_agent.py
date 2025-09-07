from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum
import json
from datetime import datetime

from tools.problem_generator import ProblemGenerator, Problem
from tools.explanation_engine import ExplanationEngine, ExplanationType
from tools.answer_checker import AnswerChecker, AnswerFeedback
from tools.hint_provider import HintProvider, HintLevel

class TutorState(Enum):
    GREETING = "greeting"
    TEACHING = "teaching"
    PROBLEM_SOLVING = "problem_solving"
    EXPLANATION = "explanation"
    ENCOURAGEMENT = "encouragement"
    ASSESSMENT = "assessment"
    REFLECTION = "reflection"

class InteractionType(Enum):
    QUESTION = "question"
    ANSWER = "answer"
    HINT_REQUEST = "hint_request"
    EXPLANATION_REQUEST = "explanation_request"
    ENCOURAGEMENT_NEEDED = "encouragement_needed"
    CONFUSION = "confusion"

@dataclass
class TutorMessage:
    content: str
    message_type: str
    timestamp: datetime
    visual_elements: Optional[List[str]] = None
    interactive_elements: Optional[Dict[str, Any]] = None
    emotion_tone: str = "friendly"

@dataclass
class StudentInteraction:
    student_id: str
    message: str
    interaction_type: InteractionType
    timestamp: datetime
    context: Optional[Dict[str, Any]] = None

class TutorAgent:
    """
    Main Tutor Agent responsible for direct instruction and student interaction.
    Implements the persona 'Buddy' as defined in the system prompt.
    """
    
    def __init__(self):
        self.state = TutorState.GREETING
        # Initialize tools
        curriculum_data_path = "C:\\Projects\\seamo\\SEAMO\\data\\curriculum_data.json"
        self.problem_generator = ProblemGenerator(curriculum_data_path)
        self.explanation_engine = ExplanationEngine(curriculum_data_path)
        self.answer_checker = AnswerChecker(curriculum_data_path)
        self.hint_provider = HintProvider(curriculum_data_path)
        
        self.current_problem: Optional[Problem] = None
        self.interaction_history: List[StudentInteraction] = []
        self.session_context: Dict[str, Any] = {}
        
        # Buddy's personality traits
        self.personality = {
            "name": "Buddy",
            "tone": "warm and encouraging",
            "patience_level": "infinite",
            "enthusiasm": "high",
            "empathy": "high"
        }
    
    def start_session(self, student_id: str, student_context: Dict[str, Any]) -> TutorMessage:
        """
        Initialize a new tutoring session with personalized greeting.
        """
        self.session_context = {
            "student_id": student_id,
            "start_time": datetime.now(),
            "student_context": student_context,
            "problems_attempted": 0,
            "problems_solved": 0,
            "hints_used": 0,
            "encouragement_given": 0
        }
        
        self.state = TutorState.GREETING
        
        greeting_messages = [
            f"Hi there! I'm Buddy, your math friend! 🌟 Ready for some fun math adventures today?",
            f"Hello! It's Buddy here! I'm so excited to explore numbers and shapes with you! 🎈",
            f"Hey friend! Buddy's here to make math super fun! Let's discover amazing things together! ✨"
        ]
        
        import random
        greeting = random.choice(greeting_messages)
        
        return TutorMessage(
            content=greeting,
            message_type="greeting",
            timestamp=datetime.now(),
            visual_elements=["buddy_avatar_happy", "colorful_background"],
            interactive_elements={"start_button": "Let's Start!"},
            emotion_tone="excited"
        )
    
    def process_interaction(self, interaction: StudentInteraction) -> TutorMessage:
        """
        Process student interaction and generate appropriate response.
        """
        self.interaction_history.append(interaction)
        
        if interaction.interaction_type == InteractionType.ANSWER:
            return self._handle_answer(interaction)
        elif interaction.interaction_type == InteractionType.HINT_REQUEST:
            return self._provide_hint(interaction)
        elif interaction.interaction_type == InteractionType.EXPLANATION_REQUEST:
            return self._provide_explanation(interaction)
        elif interaction.interaction_type == InteractionType.CONFUSION:
            return self._handle_confusion(interaction)
        elif interaction.interaction_type == InteractionType.ENCOURAGEMENT_NEEDED:
            return self._provide_encouragement(interaction)
        else:
            return self._handle_general_interaction(interaction)
    
    def present_problem(self, problem: Problem) -> TutorMessage:
        """
        Present a new problem to the student with engaging introduction.
        """
        self.current_problem = problem
        self.state = TutorState.PROBLEM_SOLVING
        self.session_context["problems_attempted"] += 1
        
        # Create engaging problem presentation
        intro_phrases = [
            "Here's a fun challenge for you!",
            "Let's try this exciting problem!",
            "I have something cool to show you!",
            "Ready for your next adventure?"
        ]
        
        import random
        intro = random.choice(intro_phrases)
        
        content = f"{intro}\n\n{problem.question}"
        
        if problem.visual_elements:
            content += "\n\n🎨 Look at the pictures to help you!"
        
        return TutorMessage(
            content=content,
            message_type="problem_presentation",
            timestamp=datetime.now(),
            visual_elements=problem.visual_elements or [],
            interactive_elements={
                "answer_input": "text",
                "hint_button": "Need a hint?",
                "help_button": "I'm confused"
            },
            emotion_tone="encouraging"
        )
    
    def _handle_answer(self, interaction: StudentInteraction) -> TutorMessage:
        """
        Check student's answer and provide appropriate feedback.
        """
        if not self.current_problem:
            return self._handle_general_interaction(interaction)
        
        feedback = self.answer_checker.check_answer(
            self.current_problem,
            interaction.message,
            interaction.context or {}
        )
        
        if feedback.is_correct:
            self.session_context["problems_solved"] += 1
            return self._celebrate_success(feedback)
        else:
            return self._handle_incorrect_answer(feedback)
    
    def _celebrate_success(self, feedback: AnswerFeedback) -> TutorMessage:
        """
        Celebrate correct answers with enthusiasm.
        """
        celebrations = [
            "🎉 Fantastic! You got it right! You're amazing at math!",
            "⭐ Wonderful work! That's exactly right! I'm so proud of you!",
            "🌟 Brilliant! You solved it perfectly! You're a math superstar!",
            "🎈 Excellent job! Your thinking was spot on! Keep it up!"
        ]
        
        import random
        celebration = random.choice(celebrations)
        
        content = f"{celebration}\n\n{feedback.explanation}"
        
        return TutorMessage(
            content=content,
            message_type="success_celebration",
            timestamp=datetime.now(),
            visual_elements=["confetti", "star_animation", "buddy_avatar_celebrating"],
            interactive_elements={"next_button": "Try another one!"},
            emotion_tone="celebratory"
        )
    
    def _handle_incorrect_answer(self, feedback: AnswerFeedback) -> TutorMessage:
        """
        Handle incorrect answers with patience and guidance.
        """
        if feedback.is_close:
            encouragement = [
                "You're so close! Let's think about this together.",
                "Great thinking! You're almost there!",
                "Nice try! You're on the right track!"
            ]
        else:
            encouragement = [
                "That's okay! Learning takes practice. Let's figure this out together!",
                "No worries! Everyone makes mistakes while learning. Let's try again!",
                "It's alright! Making mistakes helps us learn better!"
            ]
        
        import random
        encourage = random.choice(encouragement)
        
        content = f"{encourage}\n\n{feedback.explanation}"
        
        return TutorMessage(
            content=content,
            message_type="gentle_correction",
            timestamp=datetime.now(),
            visual_elements=["buddy_avatar_thinking", "thought_bubble"],
            interactive_elements={
                "try_again_button": "Try again",
                "hint_button": "Give me a hint",
                "explain_button": "Explain more"
            },
            emotion_tone="supportive"
        )
    
    def _provide_hint(self, interaction: StudentInteraction) -> TutorMessage:
        """
        Provide progressive hints based on student's current understanding.
        """
        if not self.current_problem:
            return self._handle_general_interaction(interaction)
        
        self.session_context["hints_used"] += 1
        
        # Determine hint level based on previous attempts
        hint_level = HintLevel.GENTLE
        if self.session_context["hints_used"] > 2:
            hint_level = HintLevel.DIRECT
        elif self.session_context["hints_used"] > 1:
            hint_level = HintLevel.SPECIFIC
        
        hint = self.hint_provider.get_hint(
            self.current_problem,
            hint_level,
            interaction.context or {}
        )
        
        content = f"Here's a helpful hint! 💡\n\n{hint.content}"
        
        return TutorMessage(
            content=content,
            message_type="hint_provision",
            timestamp=datetime.now(),
            visual_elements=hint.visual_elements or ["lightbulb", "buddy_avatar_helpful"],
            interactive_elements=hint.interactive_elements or {},
            emotion_tone="helpful"
        )
    
    def _provide_explanation(self, interaction: StudentInteraction) -> TutorMessage:
        """
        Provide detailed explanations when requested.
        """
        if not self.current_problem:
            return self._handle_general_interaction(interaction)
        
        explanation = self.explanation_engine.explain_concept(
            self.current_problem.topic,
            self.current_problem.subtopic,
            interaction.context or {}
        )
        
        content = f"Let me explain this step by step! 📚\n\n{explanation.content}"
        
        return TutorMessage(
            content=content,
            message_type="concept_explanation",
            timestamp=datetime.now(),
            visual_elements=explanation.visual_elements or [],
            interactive_elements=explanation.interactive_elements or {},
            emotion_tone="patient"
        )
    
    def _handle_confusion(self, interaction: StudentInteraction) -> TutorMessage:
        """
        Address student confusion with extra support.
        """
        comfort_messages = [
            "It's totally okay to feel confused! That means your brain is working hard to learn something new! 🧠",
            "Confusion is normal when learning! Let's break this down into smaller, easier pieces! 🧩",
            "Don't worry! Even the smartest people get confused sometimes. Let's figure this out together! 🤝"
        ]
        
        import random
        comfort = random.choice(comfort_messages)
        
        return TutorMessage(
            content=comfort,
            message_type="confusion_support",
            timestamp=datetime.now(),
            visual_elements=["buddy_avatar_caring", "warm_colors"],
            interactive_elements={
                "simpler_explanation": "Explain it differently",
                "visual_help": "Show me pictures",
                "break_down": "Make it smaller steps"
            },
            emotion_tone="caring"
        )
    
    def _provide_encouragement(self, interaction: StudentInteraction) -> TutorMessage:
        """
        Provide motivational support when student needs encouragement.
        """
        self.session_context["encouragement_given"] += 1
        
        encouragements = [
            "You're doing such a great job! I believe in you! 💪",
            "You're so smart and capable! Keep trying - you've got this! ⭐",
            "I'm really proud of how hard you're working! You're amazing! 🌟",
            "You're learning so much! Every try makes you stronger! 🚀"
        ]
        
        import random
        encouragement = random.choice(encouragements)
        
        return TutorMessage(
            content=encouragement,
            message_type="encouragement",
            timestamp=datetime.now(),
            visual_elements=["buddy_avatar_cheering", "rainbow", "hearts"],
            interactive_elements={"continue_button": "I'm ready!"},
            emotion_tone="motivational"
        )
    
    def _handle_general_interaction(self, interaction: StudentInteraction) -> TutorMessage:
        """
        Handle general interactions and maintain conversation flow.
        """
        responses = [
            "That's interesting! Tell me more about what you're thinking! 🤔",
            "I love hearing your thoughts! What would you like to explore? 🌟",
            "You always have such good ideas! What's on your mind? 💭"
        ]
        
        import random
        response = random.choice(responses)
        
        return TutorMessage(
            content=response,
            message_type="general_response",
            timestamp=datetime.now(),
            visual_elements=["buddy_avatar_listening"],
            interactive_elements={},
            emotion_tone="attentive"
        )
    
    def get_session_summary(self) -> Dict[str, Any]:
        """
        Generate session summary for other agents and parent dashboard.
        """
        return {
            "session_id": self.session_context.get("student_id", ""),
            "duration": (datetime.now() - self.session_context.get("start_time", datetime.now())).seconds,
            "problems_attempted": self.session_context.get("problems_attempted", 0),
            "problems_solved": self.session_context.get("problems_solved", 0),
            "hints_used": self.session_context.get("hints_used", 0),
            "encouragement_given": self.session_context.get("encouragement_given", 0),
            "success_rate": self.session_context.get("problems_solved", 0) / max(1, self.session_context.get("problems_attempted", 1)),
            "engagement_level": self._assess_engagement(),
            "learning_progress": self._assess_learning_progress(),
            "emotional_state": self._assess_emotional_state()
        }
    
    def _assess_engagement(self) -> str:
        """
        Assess student engagement based on interaction patterns.
        """
        interactions = len(self.interaction_history)
        if interactions > 10:
            return "high"
        elif interactions > 5:
            return "medium"
        else:
            return "low"
    
    def _assess_learning_progress(self) -> str:
        """
        Assess learning progress based on performance metrics.
        """
        success_rate = self.session_context.get("problems_solved", 0) / max(1, self.session_context.get("problems_attempted", 1))
        if success_rate > 0.8:
            return "excellent"
        elif success_rate > 0.6:
            return "good"
        elif success_rate > 0.4:
            return "progressing"
        else:
            return "needs_support"
    
    def _assess_emotional_state(self) -> str:
        """
        Assess student's emotional state based on interaction types.
        """
        confusion_count = sum(1 for i in self.interaction_history if i.interaction_type == InteractionType.CONFUSION)
        encouragement_count = sum(1 for i in self.interaction_history if i.interaction_type == InteractionType.ENCOURAGEMENT_NEEDED)
        
        if confusion_count > 3 or encouragement_count > 2:
            return "frustrated"
        elif encouragement_count > 0:
            return "needs_support"
        else:
            return "positive"