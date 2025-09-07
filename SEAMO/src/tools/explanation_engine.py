"""Explanation Engine for SEAMO AI Math Tutor

This module provides clear, age-appropriate explanations for math concepts,
problem solutions, and learning guidance tailored for 6-year-old students.
"""

import json
import random
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum

class ExplanationType(Enum):
    CONCEPT = "concept"  # Explaining a math concept
    SOLUTION = "solution"  # Step-by-step problem solution
    MISTAKE = "mistake"  # Explaining common mistakes
    ENCOURAGEMENT = "encouragement"  # Motivational explanations
    CONNECTION = "connection"  # Connecting to real-world

class ExplanationStyle(Enum):
    VISUAL = "visual"  # Picture-based explanations
    STORY = "story"  # Narrative explanations
    HANDS_ON = "hands_on"  # Activity-based explanations
    SIMPLE = "simple"  # Direct, simple explanations
    INTERACTIVE = "interactive"  # Question-based explanations

@dataclass
class Explanation:
    """Represents a generated explanation"""
    content: str
    explanation_type: ExplanationType
    style: ExplanationStyle
    visual_aids: List[str]
    interactive_elements: List[str]
    follow_up_questions: List[str]
    difficulty_level: str
    estimated_time_seconds: int
    learning_objectives: List[str]
    metadata: Dict[str, Any]

@dataclass
class StudentContext:
    """Context about the student for personalized explanations"""
    age: int
    current_topic: str
    learning_style: str  # "visual", "auditory", "kinesthetic"
    attention_span: int  # seconds
    interests: List[str]
    recent_struggles: List[str]
    preferred_characters: List[str]
    language_level: str  # "simple", "intermediate"
    confidence_level: float  # 0-1

class ExplanationEngine:
    """Generates age-appropriate explanations for math concepts and solutions"""
    
    def __init__(self, curriculum_data_path: str):
        """Initialize with curriculum data and explanation templates"""
        with open(curriculum_data_path, 'r') as f:
            self.curriculum_data = json.load(f)
        
        self.explanation_templates = self._load_explanation_templates()
        self.visual_metaphors = self._load_visual_metaphors()
        self.story_characters = self._load_story_characters()
        self.encouragement_phrases = self._load_encouragement_phrases()
        
    def explain_concept(self, 
                       concept: str, 
                       student_context: StudentContext,
                       explanation_style: Optional[ExplanationStyle] = None) -> Explanation:
        """Generate explanation for a math concept"""
        
        # Determine best explanation style
        style = explanation_style or self._determine_best_style(student_context)
        
        # Get concept data from curriculum
        concept_data = self._get_concept_data(concept, student_context.current_topic)
        
        if style == ExplanationStyle.VISUAL:
            explanation = self._create_visual_explanation(concept, concept_data, student_context)
        elif style == ExplanationStyle.STORY:
            explanation = self._create_story_explanation(concept, concept_data, student_context)
        elif style == ExplanationStyle.HANDS_ON:
            explanation = self._create_hands_on_explanation(concept, concept_data, student_context)
        elif style == ExplanationStyle.INTERACTIVE:
            explanation = self._create_interactive_explanation(concept, concept_data, student_context)
        else:
            explanation = self._create_simple_explanation(concept, concept_data, student_context)
        
        return explanation
    
    def explain_solution(self, 
                        problem: Dict[str, Any], 
                        solution_steps: List[str],
                        student_context: StudentContext) -> Explanation:
        """Generate step-by-step solution explanation"""
        
        problem_type = problem.get('problem_type', 'general')
        
        if problem_type == 'counting':
            return self._explain_counting_solution(problem, solution_steps, student_context)
        elif problem_type == 'addition':
            return self._explain_addition_solution(problem, solution_steps, student_context)
        elif problem_type == 'subtraction':
            return self._explain_subtraction_solution(problem, solution_steps, student_context)
        elif problem_type == 'comparison':
            return self._explain_comparison_solution(problem, solution_steps, student_context)
        else:
            return self._explain_general_solution(problem, solution_steps, student_context)
    
    def explain_mistake(self, 
                       mistake_type: str, 
                       student_answer: Any, 
                       correct_answer: Any,
                       student_context: StudentContext) -> Explanation:
        """Generate explanation for common mistakes"""
        
        mistake_explanations = {
            "counting_skip": self._explain_counting_skip_mistake,
            "addition_error": self._explain_addition_mistake,
            "subtraction_error": self._explain_subtraction_mistake,
            "number_recognition": self._explain_number_recognition_mistake,
            "comparison_error": self._explain_comparison_mistake
        }
        
        explanation_func = mistake_explanations.get(mistake_type, self._explain_general_mistake)
        return explanation_func(student_answer, correct_answer, student_context)
    
    def provide_encouragement(self, 
                            situation: str, 
                            student_context: StudentContext) -> Explanation:
        """Generate encouraging explanations to boost confidence"""
        
        character = random.choice(student_context.preferred_characters or ["Buddy the Bear"])
        
        encouragement_templates = {
            "correct_answer": [
                f"Fantastic! {character} is so proud of you! You got it exactly right!",
                f"Wow! You're becoming a math superstar! {character} gives you a big high-five!",
                f"Perfect! {character} knew you could do it! Your brain is working so well!"
            ],
            "good_try": [
                f"Great try! {character} loves how hard you're thinking! Let's figure this out together.",
                f"You're on the right track! {character} can see you're really trying your best!",
                f"Good thinking! {character} wants to help you get even closer to the answer."
            ],
            "struggling": [
                f"It's okay to find this tricky! {character} knows you're learning something new.",
                f"Every math expert started just like you! {character} believes in you!",
                f"Learning takes time, and that's perfectly fine! {character} is here to help."
            ],
            "breakthrough": [
                f"Look at that! You figured it out! {character} saw that 'aha!' moment!",
                f"Your brain just made a great connection! {character} is so excited for you!",
                f"That's the power of not giving up! {character} is cheering for you!"
            ]
        }
        
        messages = encouragement_templates.get(situation, encouragement_templates["good_try"])
        content = random.choice(messages)
        
        return Explanation(
            content=content,
            explanation_type=ExplanationType.ENCOURAGEMENT,
            style=ExplanationStyle.SIMPLE,
            visual_aids=[f"{character.lower().replace(' ', '_')}_happy", "celebration_animation"],
            interactive_elements=["high_five_button", "cheer_sound"],
            follow_up_questions=[],
            difficulty_level="easy",
            estimated_time_seconds=15,
            learning_objectives=["build_confidence", "maintain_engagement"],
            metadata={"situation": situation, "character": character}
        )
    
    def _determine_best_style(self, student_context: StudentContext) -> ExplanationStyle:
        """Determine the best explanation style for the student"""
        
        # Consider learning style preference
        if student_context.learning_style == "visual":
            return ExplanationStyle.VISUAL
        elif student_context.learning_style == "kinesthetic":
            return ExplanationStyle.HANDS_ON
        
        # Consider attention span
        if student_context.attention_span < 60:
            return ExplanationStyle.SIMPLE
        elif student_context.attention_span > 120:
            return ExplanationStyle.INTERACTIVE
        
        # Consider confidence level
        if student_context.confidence_level < 0.5:
            return ExplanationStyle.STORY  # More engaging and less intimidating
        
        # Default to visual for young learners
        return ExplanationStyle.VISUAL
    
    def _create_visual_explanation(self, concept: str, concept_data: Dict, student_context: StudentContext) -> Explanation:
        """Create visual-based explanation"""
        
        visual_metaphors = {
            "counting": "Think of counting like climbing stairs. Each step is one number higher!",
            "addition": "Addition is like putting toys in a box. When you add more toys, the box gets fuller!",
            "subtraction": "Subtraction is like eating cookies from a plate. Each cookie you eat makes fewer cookies on the plate!",
            "comparison": "Comparing numbers is like looking at two towers of blocks. The taller tower has more blocks!"
        }
        
        base_explanation = visual_metaphors.get(concept, f"Let's learn about {concept} using pictures!")
        
        # Add visual elements based on student interests
        if "animals" in student_context.interests:
            base_explanation += " We can use cute animals to help us see how this works!"
            visual_aids = ["animal_counting", "cute_animations"]
        elif "toys" in student_context.interests:
            base_explanation += " Let's use colorful toys to make this easy to understand!"
            visual_aids = ["toy_illustrations", "colorful_blocks"]
        else:
            visual_aids = ["simple_shapes", "bright_colors"]
        
        return Explanation(
            content=base_explanation,
            explanation_type=ExplanationType.CONCEPT,
            style=ExplanationStyle.VISUAL,
            visual_aids=visual_aids + ["step_by_step_animation"],
            interactive_elements=["click_to_continue", "visual_feedback"],
            follow_up_questions=[
                "Can you point to the picture that shows this?",
                "What do you see happening in the picture?"
            ],
            difficulty_level="beginner",
            estimated_time_seconds=45,
            learning_objectives=concept_data.get("learning_objectives", []),
            metadata={"concept": concept, "visual_metaphor": True}
        )
    
    def _create_story_explanation(self, concept: str, concept_data: Dict, student_context: StudentContext) -> Explanation:
        """Create story-based explanation"""
        
        character = random.choice(student_context.preferred_characters or ["Emma the Explorer"])
        
        story_templates = {
            "counting": f"{character} loves to count everything! When {character} sees birds in the park, {character} counts them one by one: 'One bird, two birds, three birds!' Counting helps {character} know exactly how many there are.",
            "addition": f"{character} is collecting stickers! {character} has some stickers in one hand and gets more stickers from a friend. When {character} puts them all together, that's addition! More stickers means more fun!",
            "subtraction": f"{character} has a bag of marbles and gives some to friends to share. When {character} gives marbles away, there are fewer left in the bag. That's subtraction - taking some away!",
            "comparison": f"{character} has two groups of flowers and wants to know which group has more. {character} looks carefully at both groups to compare them and see which is bigger!"
        }
        
        story = story_templates.get(concept, f"{character} is learning about {concept} and having lots of fun!")
        
        return Explanation(
            content=story,
            explanation_type=ExplanationType.CONCEPT,
            style=ExplanationStyle.STORY,
            visual_aids=[f"{character.lower().replace(' ', '_')}_character", "story_scenes"],
            interactive_elements=["story_narration", "character_animations"],
            follow_up_questions=[
                f"What did {character} do in the story?",
                f"Can you help {character} with more examples?"
            ],
            difficulty_level="beginner",
            estimated_time_seconds=60,
            learning_objectives=concept_data.get("learning_objectives", []),
            metadata={"concept": concept, "character": character, "story_based": True}
        )
    
    def _create_hands_on_explanation(self, concept: str, concept_data: Dict, student_context: StudentContext) -> Explanation:
        """Create hands-on activity explanation"""
        
        activity_templates = {
            "counting": "Let's count together using our fingers! Hold up your hands and count each finger: 1, 2, 3, 4, 5 on one hand, then 6, 7, 8, 9, 10 on the other hand!",
            "addition": "Let's use blocks to add! Take 3 blocks in one hand and 2 blocks in the other hand. Now put them all together in one pile. Count them all: 1, 2, 3, 4, 5! That's 3 + 2 = 5!",
            "subtraction": "Start with 5 crackers on your plate. Now eat 2 crackers (pretend to eat them!). Count how many are left: 1, 2, 3! That's 5 - 2 = 3!",
            "comparison": "Make two groups of objects. Put 4 toys in one group and 6 toys in another group. Now count each group. Which group has more toys?"
        }
        
        activity = activity_templates.get(concept, f"Let's do a fun activity to learn about {concept}!")
        
        return Explanation(
            content=activity,
            explanation_type=ExplanationType.CONCEPT,
            style=ExplanationStyle.HANDS_ON,
            visual_aids=["activity_demonstration", "step_by_step_guide"],
            interactive_elements=["drag_and_drop", "virtual_manipulatives", "counting_sounds"],
            follow_up_questions=[
                "Can you try this activity with different numbers?",
                "What happened when you did the activity?"
            ],
            difficulty_level="beginner",
            estimated_time_seconds=90,
            learning_objectives=concept_data.get("learning_objectives", []),
            metadata={"concept": concept, "activity_based": True}
        )
    
    def _explain_counting_solution(self, problem: Dict, solution_steps: List[str], student_context: StudentContext) -> Explanation:
        """Explain counting problem solution"""
        
        answer = problem.get('answer', 0)
        objects = problem.get('metadata', {}).get('context', {}).get('objects', ['items'])[0]
        
        explanation = f"Let's count the {objects} together! "
        explanation += "We'll point to each one and say the numbers: "
        
        # Create counting sequence
        counting_sequence = ", ".join([str(i) for i in range(1, answer + 1)])
        explanation += f"{counting_sequence}. "
        explanation += f"When we count them all, we get {answer} {objects}!"
        
        return Explanation(
            content=explanation,
            explanation_type=ExplanationType.SOLUTION,
            style=ExplanationStyle.VISUAL,
            visual_aids=["counting_animation", "number_highlights", f"{objects}_images"],
            interactive_elements=["click_to_count", "counting_sounds"],
            follow_up_questions=[
                "Can you count along with me?",
                f"How many {objects} did we find?"
            ],
            difficulty_level="beginner",
            estimated_time_seconds=30 + (answer * 3),
            learning_objectives=["counting_skills", "number_recognition"],
            metadata={"problem_type": "counting", "answer": answer}
        )
    
    def _explain_addition_solution(self, problem: Dict, solution_steps: List[str], student_context: StudentContext) -> Explanation:
        """Explain addition problem solution"""
        
        metadata = problem.get('metadata', {})
        addend1 = metadata.get('addend1', 0)
        addend2 = metadata.get('addend2', 0)
        sum_result = metadata.get('sum', addend1 + addend2)
        context = metadata.get('context', {})
        objects = context.get('objects', ['items'])[0]
        
        explanation = f"Let's solve this step by step! "
        explanation += f"First, we start with {addend1} {objects}. "
        explanation += f"Then, we add {addend2} more {objects}. "
        explanation += f"When we put them all together, we count: "
        
        # Show counting from addend1 to sum
        counting_from = list(range(1, addend1 + 1))
        counting_to = list(range(addend1 + 1, sum_result + 1))
        
        explanation += f"{', '.join(map(str, counting_from))} (that's our first group), "
        explanation += f"then {', '.join(map(str, counting_to))} (adding the second group). "
        explanation += f"So {addend1} + {addend2} = {sum_result} {objects}!"
        
        return Explanation(
            content=explanation,
            explanation_type=ExplanationType.SOLUTION,
            style=ExplanationStyle.VISUAL,
            visual_aids=["addition_animation", "grouping_visual", "counting_blocks"],
            interactive_elements=["step_by_step_reveal", "addition_sounds"],
            follow_up_questions=[
                f"Can you show me {addend1} + {addend2} with your fingers?",
                "What do we get when we add them together?"
            ],
            difficulty_level="beginner",
            estimated_time_seconds=45,
            learning_objectives=["addition_skills", "counting_on"],
            metadata={"problem_type": "addition", "addends": [addend1, addend2], "sum": sum_result}
        )
    
    def _explain_counting_skip_mistake(self, student_answer: Any, correct_answer: Any, student_context: StudentContext) -> Explanation:
        """Explain counting skip mistakes"""
        
        explanation = "I can see you're working hard on counting! Sometimes when we count quickly, we might skip a number or count one twice. "
        explanation += "Let's count together very slowly, pointing to each item as we say the number. "
        explanation += "Remember: each item gets exactly one number, and we say the numbers in order: 1, 2, 3, 4, 5..."
        
        return Explanation(
            content=explanation,
            explanation_type=ExplanationType.MISTAKE,
            style=ExplanationStyle.HANDS_ON,
            visual_aids=["slow_counting_demo", "pointing_animation"],
            interactive_elements=["guided_counting", "mistake_correction"],
            follow_up_questions=[
                "Can we try counting together again?",
                "What number comes after 3?"
            ],
            difficulty_level="beginner",
            estimated_time_seconds=60,
            learning_objectives=["accurate_counting", "number_sequence"],
            metadata={"mistake_type": "counting_skip", "student_answer": student_answer, "correct_answer": correct_answer}
        )
    
    def _get_concept_data(self, concept: str, current_topic: str) -> Dict:
        """Get concept data from curriculum"""
        topics = self.curriculum_data.get("topics", {})
        topic_data = topics.get(current_topic, {})
        
        # Look for concept in subtopics
        for subtopic_name, subtopic_data in topic_data.get("subtopics", {}).items():
            if concept.lower() in subtopic_name.lower():
                return subtopic_data
        
        # Return default if not found
        return {
            "learning_objectives": [f"understand_{concept}"],
            "difficulty_level": "beginner"
        }
    
    def _load_explanation_templates(self) -> Dict[str, List[str]]:
        """Load explanation templates"""
        return {
            "concept_intro": [
                "Let's learn about {concept}! It's going to be fun!",
                "Today we're going to explore {concept} together!",
                "Are you ready to discover something cool about {concept}?"
            ],
            "step_transition": [
                "Now let's move to the next step!",
                "Great! What comes next?",
                "You're doing awesome! Let's continue!"
            ],
            "conclusion": [
                "You did it! You understand {concept} now!",
                "Fantastic work learning about {concept}!",
                "You're becoming a {concept} expert!"
            ]
        }
    
    def _load_visual_metaphors(self) -> Dict[str, str]:
        """Load visual metaphors for concepts"""
        return {
            "counting": "stairs",
            "addition": "collecting",
            "subtraction": "giving_away",
            "comparison": "towers",
            "patterns": "trains",
            "shapes": "puzzle_pieces"
        }
    
    def _load_story_characters(self) -> List[str]:
        """Load available story characters"""
        return [
            "Emma the Explorer", "Buddy the Bear", "Luna the Cat",
            "Max the Monkey", "Stella the Star", "Oliver the Owl"
        ]
    
    def _load_encouragement_phrases(self) -> Dict[str, List[str]]:
        """Load encouragement phrases"""
        return {
            "effort": [
                "I love how hard you're thinking!",
                "Your brain is working so well!",
                "You're really trying your best!"
            ],
            "progress": [
                "Look how much you've learned!",
                "You're getting better and better!",
                "I can see you growing smarter!"
            ],
            "success": [
                "You got it! Amazing work!",
                "Perfect! You're a math star!",
                "Fantastic! I'm so proud of you!"
            ]
        }

# Example usage
if __name__ == "__main__":
    # Example student context
    student = StudentContext(
        age=6,
        current_topic="counting_and_numbers",
        learning_style="visual",
        attention_span=90,
        interests=["animals", "stories"],
        recent_struggles=["counting_skip"],
        preferred_characters=["Buddy the Bear"],
        language_level="simple",
        confidence_level=0.7
    )
    
    # Initialize explanation engine
    engine = ExplanationEngine("../../data/curriculum_data.json")
    
    # Generate concept explanation
    explanation = engine.explain_concept("counting", student)
    print(f"Explanation: {explanation.content}")
    print(f"Visual aids: {explanation.visual_aids}")
    print(f"Follow-up questions: {explanation.follow_up_questions}")