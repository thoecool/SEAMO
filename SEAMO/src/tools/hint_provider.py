"""Hint Provider Tool for SEAMO AI Math Tutor

This module provides progressive, age-appropriate hints that guide students
toward solutions without giving away the answer directly.
"""

import json
import random
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum

class HintLevel(Enum):
    GENTLE_NUDGE = "gentle_nudge"  # Very subtle guidance
    CONCEPTUAL = "conceptual"  # Explain the concept
    PROCEDURAL = "procedural"  # Show the method
    SPECIFIC = "specific"  # More direct guidance
    ALMOST_ANSWER = "almost_answer"  # Very close to solution

class HintType(Enum):
    VISUAL = "visual"  # Picture-based hints
    VERBAL = "verbal"  # Word-based hints
    INTERACTIVE = "interactive"  # Activity-based hints
    EXAMPLE = "example"  # Similar example
    STRATEGY = "strategy"  # Problem-solving approach

@dataclass
class Hint:
    """Represents a single hint"""
    content: str
    hint_level: HintLevel
    hint_type: HintType
    visual_elements: List[str]
    interactive_elements: List[str]
    follow_up_questions: List[str]
    estimated_help_level: float  # 0-1, how much this hint helps
    prerequisites: List[str]  # What student should know
    next_hint_suggestion: Optional[str]
    metadata: Dict[str, Any]

@dataclass
class HintSequence:
    """A sequence of progressive hints for a problem"""
    problem_id: str
    hints: List[Hint]
    current_hint_index: int
    student_progress: Dict[str, Any]
    adaptive_adjustments: List[str]

@dataclass
class StudentHintContext:
    """Context for personalizing hints"""
    current_topic: str
    difficulty_level: str
    learning_style: str  # "visual", "auditory", "kinesthetic"
    attention_span: int
    previous_hints_used: List[str]
    hint_effectiveness: Dict[str, float]  # hint_id -> effectiveness score
    struggle_areas: List[str]
    confidence_level: float
    preferred_characters: List[str]
    interests: List[str]

class HintProvider:
    """Provides progressive, personalized hints for math problems"""
    
    def __init__(self, curriculum_data_path: str):
        """Initialize with curriculum data and hint templates"""
        with open(curriculum_data_path, 'r') as f:
            self.curriculum_data = json.load(f)
        
        self.hint_templates = self._load_hint_templates()
        self.visual_hint_library = self._load_visual_hints()
        self.interactive_activities = self._load_interactive_activities()
        self.encouragement_phrases = self._load_encouragement_phrases()
        
    def get_hint(self, 
                problem: Dict[str, Any], 
                student_context: StudentHintContext,
                hint_level: Optional[HintLevel] = None,
                previous_attempts: Optional[List[Any]] = None) -> Hint:
        """Get a single hint for a problem"""
        
        # Determine appropriate hint level
        if hint_level is None:
            hint_level = self._determine_hint_level(student_context, previous_attempts)
        
        # Generate hint based on problem type and student context
        problem_type = problem.get('problem_type', 'general')
        
        if problem_type == 'counting':
            hint = self._generate_counting_hint(problem, student_context, hint_level)
        elif problem_type == 'addition':
            hint = self._generate_addition_hint(problem, student_context, hint_level)
        elif problem_type == 'subtraction':
            hint = self._generate_subtraction_hint(problem, student_context, hint_level)
        elif problem_type == 'comparison':
            hint = self._generate_comparison_hint(problem, student_context, hint_level)
        elif problem_type == 'patterns':
            hint = self._generate_pattern_hint(problem, student_context, hint_level)
        elif problem_type == 'shapes':
            hint = self._generate_shape_hint(problem, student_context, hint_level)
        else:
            hint = self._generate_general_hint(problem, student_context, hint_level)
        
        return hint
    
    def get_hint_sequence(self, 
                         problem: Dict[str, Any], 
                         student_context: StudentHintContext,
                         max_hints: int = 5) -> HintSequence:
        """Generate a complete sequence of progressive hints"""
        
        hints = []
        hint_levels = [HintLevel.GENTLE_NUDGE, HintLevel.CONCEPTUAL, 
                      HintLevel.PROCEDURAL, HintLevel.SPECIFIC, HintLevel.ALMOST_ANSWER]
        
        for i, level in enumerate(hint_levels[:max_hints]):
            hint = self.get_hint(problem, student_context, level)
            hints.append(hint)
        
        return HintSequence(
            problem_id=problem.get('id', 'unknown'),
            hints=hints,
            current_hint_index=0,
            student_progress={},
            adaptive_adjustments=[]
        )
    
    def get_adaptive_hint(self, 
                         problem: Dict[str, Any], 
                         student_context: StudentHintContext,
                         student_answer: Any,
                         mistake_type: Optional[str] = None) -> Hint:
        """Get a hint adapted to student's specific mistake or confusion"""
        
        if mistake_type:
            return self._generate_mistake_specific_hint(problem, student_context, student_answer, mistake_type)
        
        # Analyze the student's answer to infer the type of help needed
        inferred_issue = self._analyze_student_answer(student_answer, problem)
        
        return self._generate_targeted_hint(problem, student_context, inferred_issue)
    
    def _determine_hint_level(self, student_context: StudentHintContext, previous_attempts: Optional[List[Any]]) -> HintLevel:
        """Determine appropriate hint level based on context"""
        
        # Start gentle for confident students
        if student_context.confidence_level > 0.7:
            return HintLevel.GENTLE_NUDGE
        
        # More direct hints for struggling students
        if student_context.confidence_level < 0.4:
            return HintLevel.CONCEPTUAL
        
        # Consider number of previous attempts
        if previous_attempts and len(previous_attempts) > 2:
            return HintLevel.SPECIFIC
        
        # Default to conceptual
        return HintLevel.CONCEPTUAL
    
    def _generate_counting_hint(self, problem: Dict, student_context: StudentHintContext, hint_level: HintLevel) -> Hint:
        """Generate counting-specific hints"""
        
        if hint_level == HintLevel.GENTLE_NUDGE:
            content = "Take your time and look carefully at each object. What strategy could help you keep track?"
            visual_elements = ["gentle_highlight", "thinking_bubble"]
            help_level = 0.2
            
        elif hint_level == HintLevel.CONCEPTUAL:
            content = "Counting means saying one number for each object. Let's count together - point to each object as we say the numbers!"
            visual_elements = ["pointing_animation", "counting_sequence"]
            help_level = 0.4
            
        elif hint_level == HintLevel.PROCEDURAL:
            content = "Here's how to count: Start with 1, point to the first object and say '1'. Then point to the next object and say '2'. Keep going until you've counted every object!"
            visual_elements = ["step_by_step_counting", "number_sequence"]
            help_level = 0.6
            
        elif hint_level == HintLevel.SPECIFIC:
            objects = problem.get('metadata', {}).get('context', {}).get('objects', ['items'])[0]
            content = f"I can see there are some {objects} to count. Start from the left side and count each {objects[:-1]} one by one. Use your finger to point!"
            visual_elements = ["specific_guidance", "finger_pointing"]
            help_level = 0.8
            
        else:  # ALMOST_ANSWER
            answer = problem.get('answer', 0)
            content = f"You're looking for a number between {max(1, answer-2)} and {answer+2}. Count very carefully - the answer is close to {answer}!"
            visual_elements = ["number_range_hint", "almost_there"]
            help_level = 0.9
        
        # Add character-based encouragement
        character = random.choice(student_context.preferred_characters or ["Buddy"])
        content = f"{character} says: {content}"
        
        return Hint(
            content=content,
            hint_level=hint_level,
            hint_type=HintType.VISUAL,
            visual_elements=visual_elements,
            interactive_elements=["counting_tool", "pointer_cursor"],
            follow_up_questions=["Can you try counting now?", "What number did you get?"],
            estimated_help_level=help_level,
            prerequisites=["number_recognition", "one_to_one_correspondence"],
            next_hint_suggestion="Try counting with a different strategy" if hint_level != HintLevel.ALMOST_ANSWER else None,
            metadata={"problem_type": "counting", "hint_level": hint_level.value}
        )
    
    def _generate_addition_hint(self, problem: Dict, student_context: StudentHintContext, hint_level: HintLevel) -> Hint:
        """Generate addition-specific hints"""
        
        metadata = problem.get('metadata', {})
        addend1 = metadata.get('addend1', 0)
        addend2 = metadata.get('addend2', 0)
        context = metadata.get('context', {})
        objects = context.get('objects', ['items'])[0]
        
        if hint_level == HintLevel.GENTLE_NUDGE:
            content = "Addition means putting groups together. What happens when you combine two groups?"
            visual_elements = ["grouping_hint", "plus_sign"]
            help_level = 0.2
            
        elif hint_level == HintLevel.CONCEPTUAL:
            content = f"When we add, we put all the {objects} together in one big group. Then we count all of them!"
            visual_elements = ["combining_animation", "addition_concept"]
            help_level = 0.4
            
        elif hint_level == HintLevel.PROCEDURAL:
            content = f"Here's how to add: First, count the {addend1} {objects} in the first group. Then count the {addend2} {objects} in the second group. Finally, count ALL the {objects} together!"
            visual_elements = ["step_by_step_addition", "counting_all"]
            help_level = 0.6
            
        elif hint_level == HintLevel.SPECIFIC:
            content = f"Start by counting from 1 to {addend1} for the first group. Then keep counting: {addend1 + 1}, {addend1 + 2}... until you've counted all {addend2} more {objects}!"
            visual_elements = ["counting_on_strategy", "number_line"]
            help_level = 0.8
            
        else:  # ALMOST_ANSWER
            total = addend1 + addend2
            content = f"You have {addend1} {objects} and {addend2} more {objects}. When you count them all together, you should get {total}!"
            visual_elements = ["final_count_hint", "answer_reveal"]
            help_level = 0.9
        
        # Personalize with student interests
        if "animals" in student_context.interests:
            content = content.replace(objects, "cute animals")
            visual_elements.append("animal_theme")
        
        return Hint(
            content=content,
            hint_level=hint_level,
            hint_type=HintType.INTERACTIVE,
            visual_elements=visual_elements,
            interactive_elements=["drag_and_combine", "counting_blocks", "addition_game"],
            follow_up_questions=["Can you put the groups together?", "What's the total count?"],
            estimated_help_level=help_level,
            prerequisites=["counting", "grouping_concept"],
            next_hint_suggestion="Try using your fingers to help count" if hint_level != HintLevel.ALMOST_ANSWER else None,
            metadata={"problem_type": "addition", "addends": [addend1, addend2]}
        )
    
    def _generate_subtraction_hint(self, problem: Dict, student_context: StudentHintContext, hint_level: HintLevel) -> Hint:
        """Generate subtraction-specific hints"""
        
        metadata = problem.get('metadata', {})
        minuend = metadata.get('minuend', 0)
        subtrahend = metadata.get('subtrahend', 0)
        context = metadata.get('context', {})
        objects = context.get('objects', ['items'])[0]
        
        if hint_level == HintLevel.GENTLE_NUDGE:
            content = "Subtraction means taking some away. What's left after some are removed?"
            visual_elements = ["taking_away_hint", "minus_sign"]
            help_level = 0.2
            
        elif hint_level == HintLevel.CONCEPTUAL:
            content = f"When we subtract, we start with some {objects} and take some away. Then we count what's still there!"
            visual_elements = ["subtraction_concept", "removal_animation"]
            help_level = 0.4
            
        elif hint_level == HintLevel.PROCEDURAL:
            content = f"Start with {minuend} {objects}. Then take away {subtrahend} {objects}. Count how many {objects} are left!"
            visual_elements = ["step_by_step_subtraction", "crossing_out"]
            help_level = 0.6
            
        elif hint_level == HintLevel.SPECIFIC:
            content = f"Count out {minuend} {objects}. Now remove {subtrahend} of them (you can cross them out or move them away). Count the remaining {objects}!"
            visual_elements = ["specific_removal", "counting_remainder"]
            help_level = 0.8
            
        else:  # ALMOST_ANSWER
            difference = minuend - subtrahend
            content = f"You start with {minuend} {objects} and take away {subtrahend} {objects}. That leaves you with {difference} {objects}!"
            visual_elements = ["answer_demonstration", "final_count"]
            help_level = 0.9
        
        return Hint(
            content=content,
            hint_level=hint_level,
            hint_type=HintType.INTERACTIVE,
            visual_elements=visual_elements,
            interactive_elements=["drag_to_remove", "crossing_out_tool", "subtraction_game"],
            follow_up_questions=["How many are left?", "Can you count the remaining ones?"],
            estimated_help_level=help_level,
            prerequisites=["counting", "concept_of_removal"],
            next_hint_suggestion="Try using objects you can physically move" if hint_level != HintLevel.ALMOST_ANSWER else None,
            metadata={"problem_type": "subtraction", "minuend": minuend, "subtrahend": subtrahend}
        )
    
    def _generate_comparison_hint(self, problem: Dict, student_context: StudentHintContext, hint_level: HintLevel) -> Hint:
        """Generate comparison-specific hints"""
        
        if hint_level == HintLevel.GENTLE_NUDGE:
            content = "Look at both groups carefully. Which one has more? Which one has fewer?"
            visual_elements = ["comparison_highlight", "thinking_prompt"]
            help_level = 0.2
            
        elif hint_level == HintLevel.CONCEPTUAL:
            content = "To compare, we can count each group and see which number is bigger. The bigger number means more objects!"
            visual_elements = ["side_by_side_comparison", "counting_both"]
            help_level = 0.4
            
        elif hint_level == HintLevel.PROCEDURAL:
            content = "Count the first group and remember that number. Then count the second group. Compare the two numbers - which is bigger?"
            visual_elements = ["sequential_counting", "number_comparison"]
            help_level = 0.6
            
        elif hint_level == HintLevel.SPECIFIC:
            content = "You can also line up the objects from both groups. The group with objects left over has more!"
            visual_elements = ["one_to_one_matching", "alignment_strategy"]
            help_level = 0.8
            
        else:  # ALMOST_ANSWER
            # This would need specific problem data
            content = "Count each group carefully and compare the numbers. The answer is the group with the higher count!"
            visual_elements = ["final_comparison", "answer_highlight"]
            help_level = 0.9
        
        return Hint(
            content=content,
            hint_level=hint_level,
            hint_type=HintType.VISUAL,
            visual_elements=visual_elements,
            interactive_elements=["drag_to_align", "counting_tool", "comparison_slider"],
            follow_up_questions=["Which group has more?", "How can you tell?"],
            estimated_help_level=help_level,
            prerequisites=["counting", "number_comparison"],
            next_hint_suggestion="Try counting both groups" if hint_level != HintLevel.ALMOST_ANSWER else None,
            metadata={"problem_type": "comparison"}
        )
    
    def _generate_pattern_hint(self, problem: Dict, student_context: StudentHintContext, hint_level: HintLevel) -> Hint:
        """Generate pattern-specific hints"""
        
        if hint_level == HintLevel.GENTLE_NUDGE:
            content = "Look for what repeats! Patterns are like songs - they have a rhythm that repeats over and over."
            visual_elements = ["pattern_highlight", "rhythm_visual"]
            help_level = 0.2
            
        elif hint_level == HintLevel.CONCEPTUAL:
            content = "A pattern is something that repeats in the same order. Look at the beginning - what comes first, then second, then third?"
            visual_elements = ["pattern_breakdown", "sequence_highlight"]
            help_level = 0.4
            
        elif hint_level == HintLevel.PROCEDURAL:
            content = "Find the part that repeats. Once you know the pattern, you can predict what comes next!"
            visual_elements = ["repeating_unit", "prediction_arrow"]
            help_level = 0.6
            
        elif hint_level == HintLevel.SPECIFIC:
            # This would analyze the specific pattern in the problem
            content = "Look at the first few items. Do you see how they repeat? What should come after the last item shown?"
            visual_elements = ["pattern_analysis", "next_item_hint"]
            help_level = 0.8
            
        else:  # ALMOST_ANSWER
            content = "The pattern repeats every few items. Look at what comes right after the pattern starts over!"
            visual_elements = ["pattern_cycle", "answer_position"]
            help_level = 0.9
        
        return Hint(
            content=content,
            hint_level=hint_level,
            hint_type=HintType.VISUAL,
            visual_elements=visual_elements,
            interactive_elements=["pattern_builder", "drag_to_continue", "pattern_game"],
            follow_up_questions=["What do you see repeating?", "What comes next?"],
            estimated_help_level=help_level,
            prerequisites=["sequence_recognition", "visual_patterns"],
            next_hint_suggestion="Try saying the pattern out loud" if hint_level != HintLevel.ALMOST_ANSWER else None,
            metadata={"problem_type": "patterns"}
        )
    
    def _generate_mistake_specific_hint(self, problem: Dict, student_context: StudentHintContext, student_answer: Any, mistake_type: str) -> Hint:
        """Generate hints specific to the type of mistake made"""
        
        mistake_hints = {
            "counting_skip": {
                "content": "I notice you might have skipped a number or counted one twice. Let's count together very slowly, pointing to each object!",
                "visual_elements": ["slow_counting_demo", "pointing_guide"],
                "interactive_elements": ["guided_counting", "pace_control"]
            },
            "addition_error": {
                "content": "Addition means putting groups together to make them bigger. Let's try using blocks or your fingers to add!",
                "visual_elements": ["addition_blocks", "combining_visual"],
                "interactive_elements": ["virtual_blocks", "finger_counting"]
            },
            "subtraction_error": {
                "content": "Subtraction means taking some away. Start with the bigger number and take away the smaller number!",
                "visual_elements": ["subtraction_demo", "taking_away_animation"],
                "interactive_elements": ["removal_tool", "crossing_out"]
            },
            "comparison_error": {
                "content": "To compare, count both groups and see which number is bigger. The bigger number means more objects!",
                "visual_elements": ["side_by_side_count", "number_comparison"],
                "interactive_elements": ["counting_tool", "comparison_scale"]
            }
        }
        
        hint_data = mistake_hints.get(mistake_type, {
            "content": "Let's think about this problem step by step. What's the first thing we need to do?",
            "visual_elements": ["step_by_step_guide"],
            "interactive_elements": ["guided_practice"]
        })
        
        return Hint(
            content=hint_data["content"],
            hint_level=HintLevel.SPECIFIC,
            hint_type=HintType.INTERACTIVE,
            visual_elements=hint_data["visual_elements"],
            interactive_elements=hint_data["interactive_elements"],
            follow_up_questions=["Can you try again?", "What do you think now?"],
            estimated_help_level=0.7,
            prerequisites=[],
            next_hint_suggestion="Let's practice this concept more",
            metadata={"mistake_type": mistake_type, "targeted_help": True}
        )
    
    def _analyze_student_answer(self, student_answer: Any, problem: Dict) -> str:
        """Analyze student answer to infer what kind of help they need"""
        
        correct_answer = problem.get('answer', 0)
        problem_type = problem.get('problem_type', 'general')
        
        if problem_type == 'counting':
            if isinstance(student_answer, (int, float)) and isinstance(correct_answer, (int, float)):
                diff = abs(student_answer - correct_answer)
                if diff == 1:
                    return "off_by_one_counting"
                elif diff <= 3:
                    return "close_counting_error"
                else:
                    return "significant_counting_error"
        
        elif problem_type == 'addition':
            metadata = problem.get('metadata', {})
            addend1 = metadata.get('addend1', 0)
            addend2 = metadata.get('addend2', 0)
            
            if student_answer == addend1 or student_answer == addend2:
                return "gave_addend_instead_of_sum"
            elif student_answer == abs(addend1 - addend2):
                return "subtracted_instead_of_added"
            else:
                return "addition_calculation_error"
        
        return "general_confusion"
    
    def _generate_targeted_hint(self, problem: Dict, student_context: StudentHintContext, issue_type: str) -> Hint:
        """Generate a hint targeted to the specific issue identified"""
        
        targeted_hints = {
            "off_by_one_counting": "You're very close! Sometimes when we count fast, we might skip one or count one twice. Let's count together slowly.",
            "gave_addend_instead_of_sum": "I see you found one of the numbers in the problem! But addition means putting both numbers together. Can you add them?",
            "subtracted_instead_of_added": "It looks like you subtracted! But this problem asks us to add (put together). Addition makes numbers bigger!",
            "general_confusion": "Let's break this problem down into smaller steps. What's the first thing we need to figure out?"
        }
        
        content = targeted_hints.get(issue_type, "Let's work through this together step by step.")
        
        return Hint(
            content=content,
            hint_level=HintLevel.SPECIFIC,
            hint_type=HintType.VERBAL,
            visual_elements=["targeted_guidance", "step_highlight"],
            interactive_elements=["guided_practice", "mistake_correction"],
            follow_up_questions=["Does that make sense?", "Want to try again?"],
            estimated_help_level=0.6,
            prerequisites=[],
            next_hint_suggestion="Let's practice this concept",
            metadata={"issue_type": issue_type, "targeted": True}
        )
    
    def _load_hint_templates(self) -> Dict[str, Dict[str, List[str]]]:
        """Load hint templates for different problem types"""
        return {
            "counting": {
                "gentle": [
                    "Take your time and look at each object carefully.",
                    "What strategy could help you keep track while counting?",
                    "Remember to count each object exactly once."
                ],
                "specific": [
                    "Point to each object as you count it.",
                    "Start from one side and work your way across.",
                    "Use your finger to help you keep track."
                ]
            },
            "addition": {
                "gentle": [
                    "Addition means putting groups together.",
                    "What happens when you combine two groups?",
                    "Think about making the groups into one big group."
                ],
                "specific": [
                    "Count the first group, then keep counting with the second group.",
                    "You can use your fingers to help add.",
                    "Put all the objects together and count them all."
                ]
            }
        }
    
    def _load_visual_hints(self) -> Dict[str, List[str]]:
        """Load visual hint elements"""
        return {
            "counting": ["pointing_animation", "counting_dots", "number_sequence"],
            "addition": ["grouping_visual", "combining_animation", "counting_blocks"],
            "subtraction": ["crossing_out", "removal_animation", "taking_away"],
            "comparison": ["side_by_side", "alignment_visual", "size_comparison"]
        }
    
    def _load_interactive_activities(self) -> Dict[str, List[str]]:
        """Load interactive activity suggestions"""
        return {
            "counting": ["drag_and_count", "click_to_count", "counting_game"],
            "addition": ["drag_to_combine", "virtual_blocks", "addition_game"],
            "subtraction": ["drag_to_remove", "crossing_out_tool", "subtraction_game"],
            "patterns": ["pattern_builder", "drag_to_continue", "pattern_game"]
        }
    
    def _load_encouragement_phrases(self) -> List[str]:
        """Load encouraging phrases for hints"""
        return [
            "You're doing great! Let's try this approach:",
            "I can see you're thinking hard! Here's a helpful idea:",
            "You're on the right track! Let me give you a hint:",
            "Great effort! This might help:",
            "I believe in you! Try this strategy:"
        ]

# Example usage
if __name__ == "__main__":
    # Example student context
    student_context = StudentHintContext(
        current_topic="counting_and_numbers",
        difficulty_level="beginner",
        learning_style="visual",
        attention_span=90,
        previous_hints_used=[],
        hint_effectiveness={},
        struggle_areas=["counting_accuracy"],
        confidence_level=0.6,
        preferred_characters=["Buddy the Bear"],
        interests=["animals"]
    )
    
    # Example problem
    problem = {
        'id': 'count_001',
        'problem_type': 'counting',
        'answer': 8,
        'metadata': {
            'context': {
                'objects': ['cats'],
                'category': 'animals'
            }
        }
    }
    
    # Initialize hint provider
    hint_provider = HintProvider("../../data/curriculum_data.json")
    
    # Get a hint
    hint = hint_provider.get_hint(problem, student_context, HintLevel.CONCEPTUAL)
    print(f"Hint: {hint.content}")
    print(f"Visual elements: {hint.visual_elements}")
    print(f"Interactive elements: {hint.interactive_elements}")