from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum
import json
import random
from datetime import datetime, timedelta

class EmotionalState(Enum):
    EXCITED = "excited"
    CONFIDENT = "confident"
    NEUTRAL = "neutral"
    FRUSTRATED = "frustrated"
    DISCOURAGED = "discouraged"
    CONFUSED = "confused"
    BORED = "bored"

class MotivationType(Enum):
    ACHIEVEMENT = "achievement"
    PROGRESS = "progress"
    EFFORT = "effort"
    IMPROVEMENT = "improvement"
    PERSISTENCE = "persistence"
    CREATIVITY = "creativity"

class RewardType(Enum):
    BADGE = "badge"
    STICKER = "sticker"
    CERTIFICATE = "certificate"
    VIRTUAL_PET = "virtual_pet"
    STORY_UNLOCK = "story_unlock"
    AVATAR_ITEM = "avatar_item"

@dataclass
class EmotionalProfile:
    current_state: EmotionalState
    confidence_level: float  # 0.0 to 1.0
    engagement_level: float  # 0.0 to 1.0
    frustration_tolerance: float  # 0.0 to 1.0
    last_updated: datetime
    state_history: List[Tuple[EmotionalState, datetime]]

@dataclass
class Achievement:
    id: str
    name: str
    description: str
    reward_type: RewardType
    criteria: Dict[str, Any]
    unlocked: bool = False
    unlock_date: Optional[datetime] = None
    visual_elements: List[str] = None

@dataclass
class MotivationalMessage:
    content: str
    message_type: MotivationType
    emotional_tone: str
    visual_elements: List[str]
    interactive_elements: Dict[str, Any]
    personalization: Dict[str, str]

@dataclass
class GamificationState:
    level: int
    experience_points: int
    streak_days: int
    problems_solved_today: int
    total_problems_solved: int
    badges_earned: List[str]
    current_quest: Optional[str]
    virtual_pet_happiness: float

class MotivationAgent:
    """
    Motivation Agent responsible for maintaining student engagement,
    providing emotional support, and implementing gamification elements.
    """
    
    def __init__(self):
        self.emotional_profiles: Dict[str, EmotionalProfile] = {}
        self.gamification_states: Dict[str, GamificationState] = {}
        self.achievements: Dict[str, List[Achievement]] = {}
        
        # Initialize achievement templates
        self.achievement_templates = self._initialize_achievements()
        
        # Motivational message templates
        self.message_templates = self._initialize_message_templates()
        
        # Emotional state transition rules
        self.state_transitions = self._initialize_state_transitions()
        
        # Gamification parameters
        self.xp_rewards = {
            "correct_answer": 10,
            "first_try_correct": 15,
            "streak_bonus": 5,
            "daily_goal": 25,
            "level_up": 50
        }
    
    def initialize_student(self, student_id: str, initial_assessment: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Initialize emotional profile and gamification state for a new student.
        """
        # Initialize emotional profile
        self.emotional_profiles[student_id] = EmotionalProfile(
            current_state=EmotionalState.EXCITED,
            confidence_level=0.7,  # Start with moderate confidence
            engagement_level=0.8,  # Start with high engagement
            frustration_tolerance=0.6,  # Moderate tolerance
            last_updated=datetime.now(),
            state_history=[(EmotionalState.EXCITED, datetime.now())]
        )
        
        # Initialize gamification state
        self.gamification_states[student_id] = GamificationState(
            level=1,
            experience_points=0,
            streak_days=0,
            problems_solved_today=0,
            total_problems_solved=0,
            badges_earned=[],
            current_quest="first_steps",
            virtual_pet_happiness=0.8
        )
        
        # Initialize achievements
        self.achievements[student_id] = [Achievement(**template) for template in self.achievement_templates]
        
        return {
            "student_id": student_id,
            "initial_state": EmotionalState.EXCITED.value,
            "starting_level": 1,
            "welcome_message": self._generate_welcome_message(student_id)
        }
    
    def assess_emotional_state(self, student_id: str, session_data: Dict[str, Any]) -> EmotionalState:
        """
        Assess student's current emotional state based on session data.
        """
        if student_id not in self.emotional_profiles:
            self.initialize_student(student_id)
        
        profile = self.emotional_profiles[student_id]
        
        # Analyze session performance
        success_rate = session_data.get("success_rate", 0.5)
        attempts = session_data.get("attempts", 0)
        hints_used = session_data.get("hints_used", 0)
        time_spent = session_data.get("time_spent", 0)
        
        # Calculate emotional indicators
        performance_indicator = self._calculate_performance_indicator(success_rate, attempts)
        struggle_indicator = self._calculate_struggle_indicator(hints_used, attempts, time_spent)
        engagement_indicator = self._calculate_engagement_indicator(session_data)
        
        # Determine new emotional state
        new_state = self._determine_emotional_state(
            profile.current_state,
            performance_indicator,
            struggle_indicator,
            engagement_indicator
        )
        
        # Update profile
        self._update_emotional_profile(student_id, new_state, session_data)
        
        return new_state
    
    def generate_motivational_response(self, student_id: str, context: Dict[str, Any]) -> MotivationalMessage:
        """
        Generate appropriate motivational response based on student's emotional state and context.
        """
        if student_id not in self.emotional_profiles:
            self.initialize_student(student_id)
        
        profile = self.emotional_profiles[student_id]
        gamification = self.gamification_states[student_id]
        
        # Determine motivation type needed
        motivation_type = self._determine_motivation_type(profile.current_state, context)
        
        # Generate personalized message
        message = self._generate_personalized_message(
            student_id, motivation_type, profile.current_state, context
        )
        
        # Add gamification elements
        self._add_gamification_elements(message, gamification, context)
        
        return message
    
    def update_gamification_state(self, student_id: str, action_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update gamification state based on student actions and award appropriate rewards.
        """
        if student_id not in self.gamification_states:
            self.initialize_student(student_id)
        
        state = self.gamification_states[student_id]
        rewards = []
        
        # Process different types of actions
        if action_data.get("problem_solved"):
            rewards.extend(self._handle_problem_solved(student_id, action_data))
        
        if action_data.get("session_completed"):
            rewards.extend(self._handle_session_completed(student_id, action_data))
        
        if action_data.get("daily_goal_reached"):
            rewards.extend(self._handle_daily_goal(student_id))
        
        # Check for level ups
        level_up_reward = self._check_level_up(student_id)
        if level_up_reward:
            rewards.append(level_up_reward)
        
        # Check for new achievements
        new_achievements = self._check_achievements(student_id, action_data)
        rewards.extend(new_achievements)
        
        # Update virtual pet happiness
        self._update_virtual_pet(student_id, action_data)
        
        return {
            "student_id": student_id,
            "current_level": state.level,
            "experience_points": state.experience_points,
            "new_rewards": rewards,
            "streak_days": state.streak_days,
            "virtual_pet_happiness": state.virtual_pet_happiness
        }
    
    def provide_encouragement(self, student_id: str, struggle_context: Dict[str, Any]) -> MotivationalMessage:
        """
        Provide specific encouragement when student is struggling.
        """
        if student_id not in self.emotional_profiles:
            self.initialize_student(student_id)
        
        profile = self.emotional_profiles[student_id]
        struggle_type = struggle_context.get("type", "general")
        
        # Select appropriate encouragement strategy
        if struggle_type == "repeated_mistakes":
            return self._generate_mistake_encouragement(student_id, struggle_context)
        elif struggle_type == "low_confidence":
            return self._generate_confidence_boost(student_id, struggle_context)
        elif struggle_type == "frustration":
            return self._generate_frustration_relief(student_id, struggle_context)
        elif struggle_type == "boredom":
            return self._generate_engagement_boost(student_id, struggle_context)
        else:
            return self._generate_general_encouragement(student_id, struggle_context)
    
    def celebrate_achievement(self, student_id: str, achievement_data: Dict[str, Any]) -> MotivationalMessage:
        """
        Generate celebration message for student achievements.
        """
        achievement_type = achievement_data.get("type", "general")
        
        celebrations = {
            "first_correct": [
                "🎉 Amazing! You got your first answer right! You're a natural at this!",
                "⭐ Fantastic start! That was perfect! I knew you could do it!",
                "🌟 Brilliant! What a great beginning! You're going to love math!"
            ],
            "streak": [
                "🔥 Wow! You're on fire! {streak} correct answers in a row!",
                "⚡ Incredible streak! You're showing amazing focus!",
                "🚀 You're unstoppable! Keep this amazing momentum going!"
            ],
            "level_up": [
                "🎊 LEVEL UP! You've reached level {level}! You're becoming a math superstar!",
                "👑 Congratulations! Welcome to level {level}! You've earned this!",
                "🏆 Level {level} unlocked! Your hard work is paying off!"
            ],
            "mastery": [
                "🎯 You've mastered {topic}! That's incredible progress!",
                "💎 Perfect mastery of {topic}! You should be so proud!",
                "🌈 {topic} conquered! You're becoming amazing at math!"
            ]
        }
        
        messages = celebrations.get(achievement_type, celebrations["first_correct"])
        content = random.choice(messages).format(**achievement_data)
        
        return MotivationalMessage(
            content=content,
            message_type=MotivationType.ACHIEVEMENT,
            emotional_tone="celebratory",
            visual_elements=["confetti", "fireworks", "dancing_buddy", "rainbow"],
            interactive_elements={
                "celebration_animation": True,
                "share_button": "Tell my family!",
                "continue_button": "Keep going!"
            },
            personalization={"achievement_type": achievement_type}
        )
    
    def _initialize_achievements(self) -> List[Dict[str, Any]]:
        """
        Initialize achievement templates.
        """
        return [
            {
                "id": "first_steps",
                "name": "First Steps",
                "description": "Solve your first math problem!",
                "reward_type": RewardType.BADGE,
                "criteria": {"problems_solved": 1},
                "visual_elements": ["baby_steps_badge", "first_star"]
            },
            {
                "id": "counting_champion",
                "name": "Counting Champion",
                "description": "Master counting from 1 to 20!",
                "reward_type": RewardType.CERTIFICATE,
                "criteria": {"topic_mastery": "counting"},
                "visual_elements": ["counting_certificate", "number_crown"]
            },
            {
                "id": "addition_ace",
                "name": "Addition Ace",
                "description": "Become great at adding numbers!",
                "reward_type": RewardType.BADGE,
                "criteria": {"topic_mastery": "addition"},
                "visual_elements": ["plus_sign_badge", "math_superhero"]
            },
            {
                "id": "streak_master",
                "name": "Streak Master",
                "description": "Get 5 problems right in a row!",
                "reward_type": RewardType.STICKER,
                "criteria": {"streak": 5},
                "visual_elements": ["fire_sticker", "streak_animation"]
            },
            {
                "id": "daily_learner",
                "name": "Daily Learner",
                "description": "Practice math for 7 days in a row!",
                "reward_type": RewardType.VIRTUAL_PET,
                "criteria": {"daily_streak": 7},
                "visual_elements": ["pet_unlock", "calendar_complete"]
            },
            {
                "id": "problem_solver",
                "name": "Problem Solver",
                "description": "Solve 50 math problems!",
                "reward_type": RewardType.AVATAR_ITEM,
                "criteria": {"total_problems": 50},
                "visual_elements": ["detective_hat", "magnifying_glass"]
            },
            {
                "id": "helper_friend",
                "name": "Helper Friend",
                "description": "Use hints wisely to learn better!",
                "reward_type": RewardType.STICKER,
                "criteria": {"smart_hint_usage": True},
                "visual_elements": ["lightbulb_sticker", "thinking_buddy"]
            },
            {
                "id": "math_explorer",
                "name": "Math Explorer",
                "description": "Try problems from 3 different topics!",
                "reward_type": RewardType.BADGE,
                "criteria": {"topics_explored": 3},
                "visual_elements": ["explorer_badge", "adventure_map"]
            }
        ]
    
    def _initialize_message_templates(self) -> Dict[MotivationType, List[str]]:
        """
        Initialize motivational message templates.
        """
        return {
            MotivationType.ACHIEVEMENT: [
                "🌟 You did it! That was absolutely amazing!",
                "🎉 Fantastic work! You should be so proud!",
                "⭐ Incredible! You're getting so good at this!"
            ],
            MotivationType.PROGRESS: [
                "📈 Look how much you've learned! You're making great progress!",
                "🚀 You're moving forward so well! Keep it up!",
                "🌱 I can see you growing stronger in math every day!"
            ],
            MotivationType.EFFORT: [
                "💪 I love how hard you're trying! That's what makes you special!",
                "🌟 Your effort is amazing! That's how we learn and grow!",
                "👏 You're working so thoughtfully! I'm impressed!"
            ],
            MotivationType.IMPROVEMENT: [
                "📊 Wow! You're getting better and better!",
                "⬆️ Look at that improvement! You're on the right track!",
                "🎯 You're learning from your mistakes! That's so smart!"
            ],
            MotivationType.PERSISTENCE: [
                "🔥 You never give up! That's what makes you a champion!",
                "💎 Your persistence is paying off! Keep going!",
                "🏃‍♂️ You keep trying, and that's what matters most!"
            ],
            MotivationType.CREATIVITY: [
                "🎨 What a creative way to think about that!",
                "💡 I love your unique approach! You're so clever!",
                "🌈 Your creative thinking makes math more fun!"
            ]
        }
    
    def _initialize_state_transitions(self) -> Dict[EmotionalState, Dict[str, EmotionalState]]:
        """
        Initialize emotional state transition rules.
        """
        return {
            EmotionalState.EXCITED: {
                "success": EmotionalState.CONFIDENT,
                "struggle": EmotionalState.NEUTRAL,
                "failure": EmotionalState.FRUSTRATED
            },
            EmotionalState.CONFIDENT: {
                "success": EmotionalState.EXCITED,
                "struggle": EmotionalState.NEUTRAL,
                "failure": EmotionalState.CONFUSED
            },
            EmotionalState.NEUTRAL: {
                "success": EmotionalState.CONFIDENT,
                "struggle": EmotionalState.FRUSTRATED,
                "failure": EmotionalState.DISCOURAGED
            },
            EmotionalState.FRUSTRATED: {
                "success": EmotionalState.NEUTRAL,
                "struggle": EmotionalState.DISCOURAGED,
                "failure": EmotionalState.DISCOURAGED
            },
            EmotionalState.DISCOURAGED: {
                "success": EmotionalState.NEUTRAL,
                "struggle": EmotionalState.FRUSTRATED,
                "failure": EmotionalState.DISCOURAGED
            },
            EmotionalState.CONFUSED: {
                "success": EmotionalState.CONFIDENT,
                "struggle": EmotionalState.FRUSTRATED,
                "failure": EmotionalState.DISCOURAGED
            },
            EmotionalState.BORED: {
                "success": EmotionalState.NEUTRAL,
                "struggle": EmotionalState.NEUTRAL,
                "failure": EmotionalState.FRUSTRATED
            }
        }
    
    def _calculate_performance_indicator(self, success_rate: float, attempts: int) -> str:
        """
        Calculate performance indicator based on success rate and attempts.
        """
        if attempts == 0:
            return "neutral"
        
        if success_rate >= 0.8:
            return "success"
        elif success_rate >= 0.5:
            return "struggle"
        else:
            return "failure"
    
    def _calculate_struggle_indicator(self, hints_used: int, attempts: int, time_spent: int) -> float:
        """
        Calculate struggle indicator (0.0 = no struggle, 1.0 = high struggle).
        """
        if attempts == 0:
            return 0.0
        
        hint_ratio = hints_used / attempts
        time_per_attempt = time_spent / attempts if attempts > 0 else 0
        
        # Normalize time (assuming 2 minutes per problem is normal)
        time_factor = min(time_per_attempt / 120, 1.0)  # Cap at 1.0
        
        return min((hint_ratio * 0.6) + (time_factor * 0.4), 1.0)
    
    def _calculate_engagement_indicator(self, session_data: Dict[str, Any]) -> float:
        """
        Calculate engagement indicator (0.0 = low engagement, 1.0 = high engagement).
        """
        interactions = session_data.get("interactions", 0)
        session_duration = session_data.get("duration", 0)
        voluntary_actions = session_data.get("voluntary_actions", 0)
        
        # Base engagement on interaction frequency
        if session_duration > 0:
            interaction_rate = interactions / (session_duration / 60)  # per minute
            engagement = min(interaction_rate / 5, 1.0)  # Normalize to 5 interactions per minute
        else:
            engagement = 0.5
        
        # Boost for voluntary actions (asking for hints, explanations, etc.)
        voluntary_boost = min(voluntary_actions * 0.1, 0.3)
        
        return min(engagement + voluntary_boost, 1.0)
    
    def _determine_emotional_state(self, current_state: EmotionalState, performance: str, 
                                 struggle: float, engagement: float) -> EmotionalState:
        """
        Determine new emotional state based on current state and indicators.
        """
        transitions = self.state_transitions.get(current_state, {})
        
        # Check for boredom (low engagement)
        if engagement < 0.3:
            return EmotionalState.BORED
        
        # Check for confusion (high struggle with neutral/negative performance)
        if struggle > 0.7 and performance in ["struggle", "failure"]:
            return EmotionalState.CONFUSED
        
        # Use transition rules
        return transitions.get(performance, current_state)
    
    def _update_emotional_profile(self, student_id: str, new_state: EmotionalState, session_data: Dict[str, Any]):
        """
        Update student's emotional profile.
        """
        profile = self.emotional_profiles[student_id]
        
        # Update state history
        profile.state_history.append((new_state, datetime.now()))
        
        # Keep only last 10 states
        if len(profile.state_history) > 10:
            profile.state_history = profile.state_history[-10:]
        
        # Update current state
        profile.current_state = new_state
        
        # Update confidence based on recent performance
        success_rate = session_data.get("success_rate", 0.5)
        confidence_change = (success_rate - 0.5) * 0.2  # Max change of 0.1
        profile.confidence_level = max(0.0, min(1.0, profile.confidence_level + confidence_change))
        
        # Update engagement
        engagement = self._calculate_engagement_indicator(session_data)
        profile.engagement_level = (profile.engagement_level * 0.7) + (engagement * 0.3)  # Weighted average
        
        # Update frustration tolerance based on recent struggles
        struggle = self._calculate_struggle_indicator(
            session_data.get("hints_used", 0),
            session_data.get("attempts", 1),
            session_data.get("time_spent", 0)
        )
        
        if struggle > 0.5:
            profile.frustration_tolerance = max(0.0, profile.frustration_tolerance - 0.05)
        else:
            profile.frustration_tolerance = min(1.0, profile.frustration_tolerance + 0.02)
        
        profile.last_updated = datetime.now()
    
    def _determine_motivation_type(self, emotional_state: EmotionalState, context: Dict[str, Any]) -> MotivationType:
        """
        Determine what type of motivation is needed.
        """
        if context.get("just_succeeded"):
            return MotivationType.ACHIEVEMENT
        
        if emotional_state == EmotionalState.DISCOURAGED:
            return MotivationType.EFFORT
        elif emotional_state == EmotionalState.FRUSTRATED:
            return MotivationType.PERSISTENCE
        elif emotional_state == EmotionalState.CONFUSED:
            return MotivationType.IMPROVEMENT
        elif emotional_state == EmotionalState.BORED:
            return MotivationType.CREATIVITY
        else:
            return MotivationType.PROGRESS
    
    def _generate_personalized_message(self, student_id: str, motivation_type: MotivationType, 
                                     emotional_state: EmotionalState, context: Dict[str, Any]) -> MotivationalMessage:
        """
        Generate a personalized motivational message.
        """
        templates = self.message_templates[motivation_type]
        base_message = random.choice(templates)
        
        # Add personalization based on context
        personalization = {}
        if context.get("student_name"):
            personalization["name"] = context["student_name"]
        
        if context.get("topic"):
            personalization["topic"] = context["topic"]
        
        # Determine visual elements based on emotional state
        visual_elements = self._get_visual_elements_for_state(emotional_state)
        
        # Determine interactive elements
        interactive_elements = self._get_interactive_elements(motivation_type, emotional_state)
        
        return MotivationalMessage(
            content=base_message,
            message_type=motivation_type,
            emotional_tone=self._get_emotional_tone(emotional_state),
            visual_elements=visual_elements,
            interactive_elements=interactive_elements,
            personalization=personalization
        )
    
    def _get_visual_elements_for_state(self, state: EmotionalState) -> List[str]:
        """
        Get appropriate visual elements for emotional state.
        """
        visual_map = {
            EmotionalState.EXCITED: ["buddy_jumping", "sparkles", "bright_colors"],
            EmotionalState.CONFIDENT: ["buddy_thumbs_up", "stars", "confident_pose"],
            EmotionalState.NEUTRAL: ["buddy_neutral", "calm_colors"],
            EmotionalState.FRUSTRATED: ["buddy_patient", "calming_colors", "deep_breath"],
            EmotionalState.DISCOURAGED: ["buddy_caring", "warm_hug", "supportive_colors"],
            EmotionalState.CONFUSED: ["buddy_thinking", "question_marks", "lightbulb"],
            EmotionalState.BORED: ["buddy_energetic", "fun_animations", "colorful_effects"]
        }
        
        return visual_map.get(state, ["buddy_friendly"])
    
    def _get_interactive_elements(self, motivation_type: MotivationType, state: EmotionalState) -> Dict[str, Any]:
        """
        Get appropriate interactive elements.
        """
        base_elements = {"continue_button": "Let's go!"}
        
        if state in [EmotionalState.FRUSTRATED, EmotionalState.DISCOURAGED]:
            base_elements["break_button"] = "Take a break"
            base_elements["help_button"] = "I need help"
        
        if state == EmotionalState.CONFUSED:
            base_elements["explain_button"] = "Explain again"
            base_elements["simpler_button"] = "Make it easier"
        
        if state == EmotionalState.BORED:
            base_elements["challenge_button"] = "Make it harder!"
            base_elements["game_button"] = "Play a game"
        
        return base_elements
    
    def _get_emotional_tone(self, state: EmotionalState) -> str:
        """
        Get appropriate emotional tone for the state.
        """
        tone_map = {
            EmotionalState.EXCITED: "enthusiastic",
            EmotionalState.CONFIDENT: "encouraging",
            EmotionalState.NEUTRAL: "friendly",
            EmotionalState.FRUSTRATED: "patient",
            EmotionalState.DISCOURAGED: "caring",
            EmotionalState.CONFUSED: "helpful",
            EmotionalState.BORED: "energetic"
        }
        
        return tone_map.get(state, "friendly")
    
    def _add_gamification_elements(self, message: MotivationalMessage, 
                                 gamification: GamificationState, context: Dict[str, Any]):
        """
        Add gamification elements to the message.
        """
        # Add XP and level information
        if context.get("show_progress"):
            xp_to_next_level = self._calculate_xp_to_next_level(gamification.level, gamification.experience_points)
            message.interactive_elements["progress_bar"] = {
                "current_xp": gamification.experience_points,
                "next_level_xp": xp_to_next_level,
                "level": gamification.level
            }
        
        # Add streak information
        if gamification.streak_days > 0:
            message.visual_elements.append(f"streak_{gamification.streak_days}")
        
        # Add virtual pet status
        if gamification.virtual_pet_happiness > 0:
            pet_mood = "happy" if gamification.virtual_pet_happiness > 0.7 else "neutral" if gamification.virtual_pet_happiness > 0.3 else "sad"
            message.visual_elements.append(f"pet_{pet_mood}")
    
    def _handle_problem_solved(self, student_id: str, action_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Handle problem solved event and award XP.
        """
        state = self.gamification_states[student_id]
        rewards = []
        
        # Base XP for solving problem
        xp_earned = self.xp_rewards["correct_answer"]
        
        # Bonus for first try
        if action_data.get("first_try"):
            xp_earned += self.xp_rewards["first_try_correct"]
            rewards.append({
                "type": "xp_bonus",
                "amount": self.xp_rewards["first_try_correct"],
                "reason": "First try correct!"
            })
        
        # Streak bonus
        current_streak = action_data.get("current_streak", 0)
        if current_streak >= 3:
            streak_bonus = self.xp_rewards["streak_bonus"] * (current_streak - 2)
            xp_earned += streak_bonus
            rewards.append({
                "type": "streak_bonus",
                "amount": streak_bonus,
                "reason": f"{current_streak} in a row!"
            })
        
        # Update state
        state.experience_points += xp_earned
        state.problems_solved_today += 1
        state.total_problems_solved += 1
        
        rewards.insert(0, {
            "type": "xp",
            "amount": xp_earned,
            "reason": "Problem solved!"
        })
        
        return rewards
    
    def _handle_session_completed(self, student_id: str, action_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Handle session completion.
        """
        state = self.gamification_states[student_id]
        rewards = []
        
        # Update daily streak
        last_session = action_data.get("last_session_date")
        today = datetime.now().date()
        
        if last_session:
            if (today - last_session).days == 1:
                state.streak_days += 1
            elif (today - last_session).days > 1:
                state.streak_days = 1
        else:
            state.streak_days = 1
        
        # Streak milestone rewards
        if state.streak_days in [3, 7, 14, 30]:
            rewards.append({
                "type": "streak_milestone",
                "days": state.streak_days,
                "reason": f"{state.streak_days} days in a row!"
            })
        
        return rewards
    
    def _handle_daily_goal(self, student_id: str) -> List[Dict[str, Any]]:
        """
        Handle daily goal achievement.
        """
        state = self.gamification_states[student_id]
        
        # Award daily goal XP
        state.experience_points += self.xp_rewards["daily_goal"]
        
        return [{
            "type": "daily_goal",
            "amount": self.xp_rewards["daily_goal"],
            "reason": "Daily goal reached!"
        }]
    
    def _check_level_up(self, student_id: str) -> Optional[Dict[str, Any]]:
        """
        Check if student leveled up and handle level up.
        """
        state = self.gamification_states[student_id]
        
        # Calculate XP needed for current level
        xp_needed = self._calculate_xp_for_level(state.level + 1)
        
        if state.experience_points >= xp_needed:
            state.level += 1
            state.experience_points += self.xp_rewards["level_up"]  # Bonus XP for leveling up
            
            return {
                "type": "level_up",
                "new_level": state.level,
                "bonus_xp": self.xp_rewards["level_up"],
                "reason": f"Welcome to level {state.level}!"
            }
        
        return None
    
    def _check_achievements(self, student_id: str, action_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Check for newly unlocked achievements.
        """
        achievements = self.achievements[student_id]
        state = self.gamification_states[student_id]
        new_achievements = []
        
        for achievement in achievements:
            if achievement.unlocked:
                continue
            
            # Check achievement criteria
            if self._check_achievement_criteria(achievement, state, action_data):
                achievement.unlocked = True
                achievement.unlock_date = datetime.now()
                
                new_achievements.append({
                    "type": "achievement",
                    "id": achievement.id,
                    "name": achievement.name,
                    "description": achievement.description,
                    "reward_type": achievement.reward_type.value
                })
        
        return new_achievements
    
    def _check_achievement_criteria(self, achievement: Achievement, state: GamificationState, 
                                  action_data: Dict[str, Any]) -> bool:
        """
        Check if achievement criteria are met.
        """
        criteria = achievement.criteria
        
        if "problems_solved" in criteria:
            if state.total_problems_solved < criteria["problems_solved"]:
                return False
        
        if "streak" in criteria:
            current_streak = action_data.get("current_streak", 0)
            if current_streak < criteria["streak"]:
                return False
        
        if "daily_streak" in criteria:
            if state.streak_days < criteria["daily_streak"]:
                return False
        
        if "topic_mastery" in criteria:
            mastered_topics = action_data.get("mastered_topics", [])
            if criteria["topic_mastery"] not in mastered_topics:
                return False
        
        if "total_problems" in criteria:
            if state.total_problems_solved < criteria["total_problems"]:
                return False
        
        if "topics_explored" in criteria:
            explored_topics = action_data.get("explored_topics", [])
            if len(explored_topics) < criteria["topics_explored"]:
                return False
        
        return True
    
    def _update_virtual_pet(self, student_id: str, action_data: Dict[str, Any]):
        """
        Update virtual pet happiness based on student actions.
        """
        state = self.gamification_states[student_id]
        
        # Increase happiness for positive actions
        if action_data.get("problem_solved"):
            state.virtual_pet_happiness = min(1.0, state.virtual_pet_happiness + 0.05)
        
        # Decrease happiness over time (encourages regular practice)
        time_since_last = action_data.get("hours_since_last_session", 0)
        if time_since_last > 24:
            happiness_decay = min(0.1, (time_since_last - 24) * 0.01)
            state.virtual_pet_happiness = max(0.0, state.virtual_pet_happiness - happiness_decay)
    
    def _calculate_xp_for_level(self, level: int) -> int:
        """
        Calculate XP needed to reach a specific level.
        """
        # Exponential growth: level^2 * 100
        return level * level * 100
    
    def _calculate_xp_to_next_level(self, current_level: int, current_xp: int) -> int:
        """
        Calculate XP needed to reach next level.
        """
        next_level_xp = self._calculate_xp_for_level(current_level + 1)
        return next_level_xp - current_xp
    
    def _generate_welcome_message(self, student_id: str) -> str:
        """
        Generate welcome message for new student.
        """
        welcome_messages = [
            "🌟 Welcome to your amazing math adventure! I'm so excited to learn with you!",
            "🎉 Hi there, math explorer! Ready to discover how fun numbers can be?",
            "🚀 Welcome aboard! Let's blast off into the wonderful world of math together!"
        ]
        
        return random.choice(welcome_messages)
    
    def _generate_mistake_encouragement(self, student_id: str, context: Dict[str, Any]) -> MotivationalMessage:
        """
        Generate encouragement for repeated mistakes.
        """
        messages = [
            "🌱 Every mistake helps your brain grow stronger! You're learning so much!",
            "💪 Mistakes are proof that you're trying! That's what makes you amazing!",
            "🧩 Each mistake is like a puzzle piece helping you understand better!"
        ]
        
        return MotivationalMessage(
            content=random.choice(messages),
            message_type=MotivationType.EFFORT,
            emotional_tone="supportive",
            visual_elements=["buddy_encouraging", "growth_animation", "warm_colors"],
            interactive_elements={
                "try_again": "I'm ready to try again!",
                "different_approach": "Show me another way",
                "take_break": "I need a little break"
            },
            personalization={"context": "mistake_support"}
        )
    
    def _generate_confidence_boost(self, student_id: str, context: Dict[str, Any]) -> MotivationalMessage:
        """
        Generate confidence-boosting message.
        """
        messages = [
            "⭐ You are so capable! I believe in you completely!",
            "🌟 You have an amazing math brain! Trust yourself!",
            "💎 You're stronger than you think! You've got this!"
        ]
        
        return MotivationalMessage(
            content=random.choice(messages),
            message_type=MotivationType.EFFORT,
            emotional_tone="confident",
            visual_elements=["buddy_cheering", "confidence_boost", "bright_stars"],
            interactive_elements={
                "i_can_do_it": "I can do it!",
                "show_progress": "Show me how far I've come",
                "easier_start": "Start with something easier"
            },
            personalization={"context": "confidence_building"}
        )
    
    def _generate_frustration_relief(self, student_id: str, context: Dict[str, Any]) -> MotivationalMessage:
        """
        Generate frustration relief message.
        """
        messages = [
            "🌈 It's okay to feel frustrated! Take a deep breath with me. You're doing great!",
            "🤗 I understand this feels hard right now. Let's take it one small step at a time!",
            "💙 Feeling frustrated means you care about learning! That makes you special!"
        ]
        
        return MotivationalMessage(
            content=random.choice(messages),
            message_type=MotivationType.PERSISTENCE,
            emotional_tone="calming",
            visual_elements=["buddy_calming", "deep_breath", "peaceful_colors"],
            interactive_elements={
                "breathing_exercise": "Take deep breaths with Buddy",
                "break_time": "Take a fun break",
                "simpler_problem": "Try something easier first"
            },
            personalization={"context": "frustration_support"}
        )
    
    def _generate_engagement_boost(self, student_id: str, context: Dict[str, Any]) -> MotivationalMessage:
        """
        Generate engagement-boosting message for bored students.
        """
        messages = [
            "🎮 Let's make this more exciting! Ready for a fun challenge?",
            "🎨 Time to add some creativity to our math! This will be fun!",
            "🚀 Let's turn up the energy! Math can be an amazing adventure!"
        ]
        
        return MotivationalMessage(
            content=random.choice(messages),
            message_type=MotivationType.CREATIVITY,
            emotional_tone="energetic",
            visual_elements=["buddy_energetic", "fun_animations", "colorful_effects"],
            interactive_elements={
                "math_game": "Play a math game!",
                "creative_challenge": "Try a creative challenge!",
                "harder_problems": "Give me harder problems!"
            },
            personalization={"context": "engagement_boost"}
        )
    
    def _generate_general_encouragement(self, student_id: str, context: Dict[str, Any]) -> MotivationalMessage:
        """
        Generate general encouragement message.
        """
        messages = [
            "🌟 You're doing such wonderful work! Keep being amazing!",
            "💫 I'm so proud of how you're learning and growing!",
            "🎈 You make math time so special! Thank you for being you!"
        ]
        
        return MotivationalMessage(
            content=random.choice(messages),
            message_type=MotivationType.PROGRESS,
            emotional_tone="encouraging",
            visual_elements=["buddy_happy", "encouraging_animation", "positive_colors"],
            interactive_elements={
                "continue_learning": "Keep learning!",
                "show_achievements": "Show my achievements!",
                "next_challenge": "What's next?"
            },
            personalization={"context": "general_support"}
        )
    
    def get_motivation_analytics(self, student_id: str) -> Dict[str, Any]:
        """
        Generate motivation and engagement analytics for a student.
        """
        if student_id not in self.emotional_profiles:
            return {}
        
        profile = self.emotional_profiles[student_id]
        gamification = self.gamification_states[student_id]
        achievements = self.achievements[student_id]
        
        # Analyze emotional state trends
        recent_states = [state for state, _ in profile.state_history[-5:]]
        state_distribution = {}
        for state in EmotionalState:
            count = sum(1 for s in recent_states if s == state)
            state_distribution[state.value] = count
        
        # Calculate achievement progress
        unlocked_achievements = [a for a in achievements if a.unlocked]
        achievement_progress = len(unlocked_achievements) / len(achievements) * 100
        
        return {
            "student_id": student_id,
            "emotional_profile": {
                "current_state": profile.current_state.value,
                "confidence_level": profile.confidence_level,
                "engagement_level": profile.engagement_level,
                "frustration_tolerance": profile.frustration_tolerance,
                "state_distribution": state_distribution
            },
            "gamification_status": {
                "level": gamification.level,
                "experience_points": gamification.experience_points,
                "streak_days": gamification.streak_days,
                "problems_solved_today": gamification.problems_solved_today,
                "total_problems_solved": gamification.total_problems_solved,
                "virtual_pet_happiness": gamification.virtual_pet_happiness
            },
            "achievements": {
                "total_unlocked": len(unlocked_achievements),
                "total_available": len(achievements),
                "progress_percentage": achievement_progress,
                "recent_unlocks": [
                    {"name": a.name, "date": a.unlock_date.isoformat() if a.unlock_date else None}
                    for a in unlocked_achievements[-3:]  # Last 3 achievements
                ]
            },
            "recommendations": self._generate_motivation_recommendations(student_id)
        }
    
    def _generate_motivation_recommendations(self, student_id: str) -> List[str]:
        """
        Generate recommendations for improving student motivation.
        """
        profile = self.emotional_profiles[student_id]
        gamification = self.gamification_states[student_id]
        recommendations = []
        
        # Emotional state recommendations
        if profile.confidence_level < 0.4:
            recommendations.append("Focus on easier problems to build confidence")
        
        if profile.engagement_level < 0.5:
            recommendations.append("Introduce more interactive and gamified elements")
        
        if profile.frustration_tolerance < 0.3:
            recommendations.append("Provide more frequent breaks and emotional support")
        
        # Gamification recommendations
        if gamification.streak_days == 0:
            recommendations.append("Encourage daily practice to start building streaks")
        
        if gamification.virtual_pet_happiness < 0.5:
            recommendations.append("Remind student to check on their virtual pet")
        
        # Achievement recommendations
        achievements = self.achievements[student_id]
        close_achievements = [
            a for a in achievements if not a.unlocked and self._is_achievement_close(a, gamification)
        ]
        
        if close_achievements:
            recommendations.append(f"Student is close to unlocking: {close_achievements[0].name}")
        
        return recommendations
    
    def _is_achievement_close(self, achievement: Achievement, state: GamificationState) -> bool:
        """
        Check if student is close to unlocking an achievement.
        """
        criteria = achievement.criteria
        
        if "problems_solved" in criteria:
            return state.total_problems_solved >= criteria["problems_solved"] * 0.8
        
        if "daily_streak" in criteria:
            return state.streak_days >= criteria["daily_streak"] * 0.8
        
        return False