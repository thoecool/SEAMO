"""Problem Generator Tool for SEAMO AI Math Tutor

This module generates age-appropriate math problems dynamically based on:
- Current curriculum topic and subtopic
- Student's learning progress and difficulty level
- Engagement patterns and preferences
- SEAMO competition problem styles
"""

import json
import random
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from enum import Enum
import math

class DifficultyLevel(Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"

class ProblemType(Enum):
    COUNTING = "counting"
    ADDITION = "addition"
    SUBTRACTION = "subtraction"
    COMPARISON = "comparison"
    PATTERNS = "patterns"
    SHAPES = "shapes"
    LOGIC = "logic"
    WORD_PROBLEM = "word_problem"

@dataclass
class Problem:
    """Represents a generated math problem"""
    id: str
    question: str
    answer: Any
    explanation: str
    hints: List[str]
    difficulty: DifficultyLevel
    problem_type: ProblemType
    topic: str
    subtopic: str
    visual_elements: List[str]
    estimated_time_seconds: int
    learning_objectives: List[str]
    metadata: Dict[str, Any]

@dataclass
class StudentProfile:
    """Student learning profile for personalized problem generation"""
    current_topic: str
    current_subtopic: str
    mastery_level: Dict[str, float]  # topic -> mastery score (0-1)
    difficulty_preference: DifficultyLevel
    engagement_patterns: Dict[str, Any]
    learning_speed: str  # "slow", "average", "fast"
    interests: List[str]  # for contextualizing problems
    recent_errors: List[str]  # common mistake patterns

class ProblemGenerator:
    """Generates personalized math problems for SEAMO preparation"""
    
    def __init__(self, curriculum_data_path: str):
        """Initialize with curriculum data"""
        with open(curriculum_data_path, 'r') as f:
            self.curriculum_data = json.load(f)
        
        self.problem_templates = self._load_problem_templates()
        self.visual_contexts = self._load_visual_contexts()
        self.story_contexts = self._load_story_contexts()
        
    def generate_problem(self, 
                        student_profile: StudentProfile,
                        target_topic: Optional[str] = None,
                        target_difficulty: Optional[DifficultyLevel] = None) -> Problem:
        """Generate a personalized problem for the student"""
        
        # Determine topic and difficulty
        topic = target_topic or student_profile.current_topic
        difficulty = target_difficulty or self._determine_optimal_difficulty(student_profile)
        
        # Get topic data from curriculum
        topic_data = self.curriculum_data["topics"][topic]
        subtopic = student_profile.current_subtopic
        subtopic_data = topic_data["subtopics"][subtopic]
        
        # Select problem type based on subtopic
        problem_type = self._map_subtopic_to_problem_type(subtopic)
        
        # Generate problem based on type
        if problem_type == ProblemType.COUNTING:
            problem = self._generate_counting_problem(topic_data, subtopic_data, difficulty, student_profile)
        elif problem_type == ProblemType.ADDITION:
            problem = self._generate_addition_problem(topic_data, subtopic_data, difficulty, student_profile)
        elif problem_type == ProblemType.SUBTRACTION:
            problem = self._generate_subtraction_problem(topic_data, subtopic_data, difficulty, student_profile)
        elif problem_type == ProblemType.COMPARISON:
            problem = self._generate_comparison_problem(topic_data, subtopic_data, difficulty, student_profile)
        elif problem_type == ProblemType.PATTERNS:
            problem = self._generate_pattern_problem(topic_data, subtopic_data, difficulty, student_profile)
        elif problem_type == ProblemType.SHAPES:
            problem = self._generate_shape_problem(topic_data, subtopic_data, difficulty, student_profile)
        elif problem_type == ProblemType.LOGIC:
            problem = self._generate_logic_problem(topic_data, subtopic_data, difficulty, student_profile)
        else:
            problem = self._generate_word_problem(topic_data, subtopic_data, difficulty, student_profile)
        
        return problem
    
    def generate_problem_set(self, 
                           student_profile: StudentProfile,
                           count: int = 5,
                           mixed_difficulty: bool = False) -> List[Problem]:
        """Generate a set of problems for practice session"""
        problems = []
        
        for i in range(count):
            if mixed_difficulty and i > 0:
                # Vary difficulty for engagement
                if i % 3 == 0:
                    difficulty = DifficultyLevel.BEGINNER
                elif i % 3 == 1:
                    difficulty = DifficultyLevel.INTERMEDIATE
                else:
                    difficulty = DifficultyLevel.ADVANCED
            else:
                difficulty = None
            
            problem = self.generate_problem(student_profile, target_difficulty=difficulty)
            problems.append(problem)
        
        return problems
    
    def _determine_optimal_difficulty(self, student_profile: StudentProfile) -> DifficultyLevel:
        """Determine optimal difficulty based on student performance"""
        current_mastery = student_profile.mastery_level.get(student_profile.current_topic, 0.5)
        
        if current_mastery < 0.6:
            return DifficultyLevel.BEGINNER
        elif current_mastery < 0.85:
            return DifficultyLevel.INTERMEDIATE
        else:
            return DifficultyLevel.ADVANCED
    
    def _map_subtopic_to_problem_type(self, subtopic: str) -> ProblemType:
        """Map curriculum subtopic to problem type"""
        mapping = {
            "basic_counting": ProblemType.COUNTING,
            "number_comparison": ProblemType.COMPARISON,
            "addition_within_10": ProblemType.ADDITION,
            "addition_within_20": ProblemType.ADDITION,
            "subtraction_within_10": ProblemType.SUBTRACTION,
            "basic_shapes": ProblemType.SHAPES,
            "simple_patterns": ProblemType.PATTERNS,
            "size_comparison": ProblemType.COMPARISON,
            "daily_sequence": ProblemType.LOGIC,
            "simple_logic": ProblemType.LOGIC,
            "word_problems": ProblemType.WORD_PROBLEM
        }
        return mapping.get(subtopic, ProblemType.WORD_PROBLEM)
    
    def _generate_counting_problem(self, topic_data: Dict, subtopic_data: Dict, 
                                 difficulty: DifficultyLevel, student_profile: StudentProfile) -> Problem:
        """Generate counting problems"""
        
        # Adjust range based on difficulty
        if difficulty == DifficultyLevel.BEGINNER:
            max_count = 10
            object_types = 1
        elif difficulty == DifficultyLevel.INTERMEDIATE:
            max_count = 20
            object_types = 2
        else:
            max_count = 30
            object_types = 3
        
        # Choose context based on student interests
        context = self._choose_context(student_profile.interests)
        
        if object_types == 1:
            # Simple counting
            count = random.randint(5, max_count)
            question = f"Count the number of {context['objects'][0]} in the picture. There are {count} {context['objects'][0]}."
            answer = count
            explanation = f"We count each {context['objects'][0]} one by one: {', '.join([str(i) for i in range(1, count+1)])}. Total: {count}."
        else:
            # Counting with addition
            count1 = random.randint(3, max_count//2)
            count2 = random.randint(3, max_count//2)
            total = count1 + count2
            
            question = f"Count all the {context['category']} in the picture. There are {count1} {context['objects'][0]} and {count2} {context['objects'][1]}."
            answer = total
            explanation = f"We count all the {context['category']} together: {count1} {context['objects'][0]} + {count2} {context['objects'][1]} = {total} {context['category']} total."
        
        hints = [
            f"Count the {context['objects'][0]} first",
            "Use your fingers to help count" if total <= 10 else "Count carefully, one by one",
            "Add them together" if object_types > 1 else "Count each one"
        ]
        
        return Problem(
            id=f"count_{random.randint(1000, 9999)}",
            question=question,
            answer=answer,
            explanation=explanation,
            hints=hints,
            difficulty=difficulty,
            problem_type=ProblemType.COUNTING,
            topic=student_profile.current_topic,
            subtopic=student_profile.current_subtopic,
            visual_elements=[f"{context['category']}_images", "counting_dots"],
            estimated_time_seconds=30 + (total * 2),
            learning_objectives=subtopic_data["learning_objectives"],
            metadata={"max_count": max_count, "object_types": object_types, "context": context}
        )
    
    def _generate_addition_problem(self, topic_data: Dict, subtopic_data: Dict,
                                 difficulty: DifficultyLevel, student_profile: StudentProfile) -> Problem:
        """Generate addition problems"""
        
        # Determine number range based on subtopic and difficulty
        if "within_10" in student_profile.current_subtopic:
            max_sum = 10
        else:
            max_sum = 20
        
        if difficulty == DifficultyLevel.BEGINNER:
            max_addend = min(5, max_sum // 2)
        elif difficulty == DifficultyLevel.INTERMEDIATE:
            max_addend = min(8, max_sum // 2)
        else:
            max_addend = max_sum // 2
        
        # Generate addends
        addend1 = random.randint(1, max_addend)
        addend2 = random.randint(1, min(max_addend, max_sum - addend1))
        sum_result = addend1 + addend2
        
        # Choose story context
        context = self._choose_context(student_profile.interests)
        story_template = random.choice([
            f"{context['character']} has {addend1} {context['objects'][0]}. {context['character2']} gives {context['character']} {addend2} more {context['objects'][0]}. How many {context['objects'][0]} does {context['character']} have now?",
            f"There are {addend1} {context['objects'][0]} in the {context['location']}. {addend2} more {context['objects'][0]} come to join them. How many {context['objects'][0]} are there now?",
            f"{context['character']} collected {addend1} {context['objects'][0]} in the morning and {addend2} {context['objects'][0]} in the afternoon. How many {context['objects'][0]} did {context['character']} collect in total?"
        ])
        
        question = story_template
        answer = sum_result
        explanation = f"{context['character']} starts with {addend1} {context['objects'][0]}. When {addend2} more are added, we add them together: {addend1} + {addend2} = {sum_result} {context['objects'][0]}."
        
        hints = [
            f"Start with {addend1} {context['objects'][0]}",
            f"Add {addend2} more {context['objects'][0]}",
            "Count them all together" if sum_result <= 10 else f"Use counting: {addend1} + {addend2} = ?"
        ]
        
        return Problem(
            id=f"add_{random.randint(1000, 9999)}",
            question=question,
            answer=answer,
            explanation=explanation,
            hints=hints,
            difficulty=difficulty,
            problem_type=ProblemType.ADDITION,
            topic=student_profile.current_topic,
            subtopic=student_profile.current_subtopic,
            visual_elements=[f"{context['objects'][0]}_images", "addition_animation", "counting_blocks"],
            estimated_time_seconds=45 + (sum_result * 3),
            learning_objectives=subtopic_data["learning_objectives"],
            metadata={"addend1": addend1, "addend2": addend2, "sum": sum_result, "context": context}
        )
    
    def _generate_subtraction_problem(self, topic_data: Dict, subtopic_data: Dict,
                                    difficulty: DifficultyLevel, student_profile: StudentProfile) -> Problem:
        """Generate subtraction problems"""
        
        # Determine number range
        max_minuend = 10 if difficulty == DifficultyLevel.BEGINNER else 15
        
        # Generate numbers
        minuend = random.randint(5, max_minuend)
        subtrahend = random.randint(1, minuend - 1)  # Ensure positive result
        difference = minuend - subtrahend
        
        # Choose story context
        context = self._choose_context(student_profile.interests)
        story_template = random.choice([
            f"{context['character']} has {minuend} {context['objects'][0]}. {context['character']} gives away {subtrahend} {context['objects'][0]}. How many {context['objects'][0]} does {context['character']} have left?",
            f"There were {minuend} {context['objects'][0]} in the {context['location']}. {subtrahend} {context['objects'][0]} flew away. How many {context['objects'][0]} are left?",
            f"{context['character']} ate {subtrahend} of the {minuend} {context['objects'][0]}. How many {context['objects'][0]} are left?"
        ])
        
        question = story_template
        answer = difference
        explanation = f"{context['character']} starts with {minuend} {context['objects'][0]}. When {subtrahend} are taken away, we subtract: {minuend} - {subtrahend} = {difference} {context['objects'][0]} left."
        
        hints = [
            f"Start with {minuend} {context['objects'][0]}",
            f"Take away {subtrahend} {context['objects'][0]}",
            "Count how many are left"
        ]
        
        return Problem(
            id=f"sub_{random.randint(1000, 9999)}",
            question=question,
            answer=answer,
            explanation=explanation,
            hints=hints,
            difficulty=difficulty,
            problem_type=ProblemType.SUBTRACTION,
            topic=student_profile.current_topic,
            subtopic=student_profile.current_subtopic,
            visual_elements=[f"{context['objects'][0]}_images", "subtraction_animation", "crossing_out"],
            estimated_time_seconds=50 + (minuend * 2),
            learning_objectives=subtopic_data["learning_objectives"],
            metadata={"minuend": minuend, "subtrahend": subtrahend, "difference": difference, "context": context}
        )
    
    def _generate_comparison_problem(self, topic_data: Dict, subtopic_data: Dict,
                                   difficulty: DifficultyLevel, student_profile: StudentProfile) -> Problem:
        """Generate number or size comparison problems"""
        
        if "number" in student_profile.current_subtopic:
            return self._generate_number_comparison(topic_data, subtopic_data, difficulty, student_profile)
        else:
            return self._generate_size_comparison(topic_data, subtopic_data, difficulty, student_profile)
    
    def _generate_number_comparison(self, topic_data: Dict, subtopic_data: Dict,
                                  difficulty: DifficultyLevel, student_profile: StudentProfile) -> Problem:
        """Generate number comparison problems"""
        
        max_num = 10 if difficulty == DifficultyLevel.BEGINNER else 20
        
        num1 = random.randint(1, max_num)
        num2 = random.randint(1, max_num)
        
        # Ensure numbers are different
        while num1 == num2:
            num2 = random.randint(1, max_num)
        
        question_type = random.choice(["which_bigger", "which_smaller", "order_numbers"])
        
        if question_type == "which_bigger":
            question = f"Which number is bigger: {num1} or {num2}?"
            answer = max(num1, num2)
            explanation = f"{answer} is bigger than {min(num1, num2)}. When we count, we reach {answer} after we pass {min(num1, num2)}."
        elif question_type == "which_smaller":
            question = f"Which number is smaller: {num1} or {num2}?"
            answer = min(num1, num2)
            explanation = f"{answer} is smaller than {max(num1, num2)}. When we count, we reach {answer} before we get to {max(num1, num2)}."
        else:
            # Order numbers
            nums = [num1, num2, random.randint(1, max_num)]
            nums = list(set(nums))  # Remove duplicates
            if len(nums) < 3:
                nums.append(random.randint(1, max_num))
            random.shuffle(nums)
            question = f"Put these numbers in order from smallest to largest: {', '.join(map(str, nums))}"
            answer = sorted(nums)
            explanation = f"When we count from 1, the order is: {', '.join(map(str, sorted(nums)))}."
        
        hints = [
            "Think about which number comes later when counting",
            "You can use your fingers to help count",
            "Remember: bigger numbers come after smaller numbers when counting"
        ]
        
        return Problem(
            id=f"comp_{random.randint(1000, 9999)}",
            question=question,
            answer=answer,
            explanation=explanation,
            hints=hints,
            difficulty=difficulty,
            problem_type=ProblemType.COMPARISON,
            topic=student_profile.current_topic,
            subtopic=student_profile.current_subtopic,
            visual_elements=["number_line", "comparison_visual", "counting_blocks"],
            estimated_time_seconds=40,
            learning_objectives=subtopic_data["learning_objectives"],
            metadata={"numbers": [num1, num2], "comparison_type": question_type}
        )
    
    def _generate_size_comparison(self, topic_data: Dict, subtopic_data: Dict,
                                difficulty: DifficultyLevel, student_profile: StudentProfile) -> Problem:
        """Generate size comparison problems"""
        
        size_pairs = [
            ("elephant", "mouse"), ("tree", "flower"), ("house", "car"),
            ("mountain", "hill"), ("ocean", "pond"), ("giant", "child")
        ]
        
        big_thing, small_thing = random.choice(size_pairs)
        
        question_type = random.choice(["which_bigger", "which_smaller"])
        
        if question_type == "which_bigger":
            question = f"Which is bigger: a {big_thing} or a {small_thing}?"
            answer = big_thing
            explanation = f"A {big_thing} is much bigger than a {small_thing}. {big_thing.capitalize()}s are very large, while {small_thing}s are much smaller."
        else:
            question = f"Which is smaller: a {big_thing} or a {small_thing}?"
            answer = small_thing
            explanation = f"A {small_thing} is much smaller than a {big_thing}. {small_thing.capitalize()}s are tiny compared to {big_thing}s."
        
        hints = [
            f"Think about the real size of a {big_thing} and a {small_thing}",
            "Which one would be taller and take up more space?",
            "Imagine them side by side"
        ]
        
        return Problem(
            id=f"size_{random.randint(1000, 9999)}",
            question=question,
            answer=answer,
            explanation=explanation,
            hints=hints,
            difficulty=difficulty,
            problem_type=ProblemType.COMPARISON,
            topic=student_profile.current_topic,
            subtopic=student_profile.current_subtopic,
            visual_elements=[f"{big_thing}_image", f"{small_thing}_image", "size_comparison"],
            estimated_time_seconds=35,
            learning_objectives=subtopic_data["learning_objectives"],
            metadata={"big_object": big_thing, "small_object": small_thing, "comparison_type": question_type}
        )
    
    def _choose_context(self, interests: List[str]) -> Dict[str, Any]:
        """Choose appropriate context based on student interests"""
        
        contexts = {
            "animals": {
                "category": "animals",
                "objects": ["cats", "dogs", "birds", "fish"],
                "character": "Emma",
                "character2": "Alex",
                "location": "zoo"
            },
            "toys": {
                "category": "toys",
                "objects": ["blocks", "cars", "dolls", "balls"],
                "character": "Sam",
                "character2": "Maya",
                "location": "playroom"
            },
            "food": {
                "category": "snacks",
                "objects": ["cookies", "apples", "crackers", "grapes"],
                "character": "Lisa",
                "character2": "Tom",
                "location": "kitchen"
            },
            "nature": {
                "category": "flowers",
                "objects": ["roses", "daisies", "tulips", "sunflowers"],
                "character": "Mia",
                "character2": "Jake",
                "location": "garden"
            }
        }
        
        # Choose context based on interests, default to animals
        for interest in interests:
            if interest.lower() in contexts:
                return contexts[interest.lower()]
        
        return contexts["animals"]
    
    def _load_problem_templates(self) -> Dict[str, List[str]]:
        """Load problem templates for different types"""
        # This would typically load from a file
        return {
            "counting": [
                "Count the {objects} in the picture.",
                "How many {objects} do you see?",
                "Find the total number of {objects}."
            ],
            "addition": [
                "{character} has {num1} {objects}. {character2} gives {num2} more. How many total?",
                "There are {num1} {objects} and {num2} more join. How many now?"
            ]
        }
    
    def _load_visual_contexts(self) -> Dict[str, List[str]]:
        """Load visual context options"""
        return {
            "objects": ["circles", "squares", "stars", "hearts"],
            "arrangements": ["in_a_row", "in_groups", "scattered", "in_a_circle"]
        }
    
    def _load_story_contexts(self) -> Dict[str, Any]:
        """Load story context templates"""
        return {
            "characters": ["Emma", "Alex", "Sam", "Maya", "Lisa", "Tom"],
            "locations": ["park", "school", "home", "store", "playground"],
            "activities": ["playing", "collecting", "sharing", "finding"]
        }

# Additional helper functions for specific problem types

def _generate_pattern_problem(self, topic_data: Dict, subtopic_data: Dict,
                            difficulty: DifficultyLevel, student_profile: StudentProfile) -> Problem:
    """Generate pattern recognition problems"""
    
    pattern_types = ["color", "shape", "number", "size"]
    pattern_type = random.choice(pattern_types)
    
    if pattern_type == "color":
        colors = ["red", "blue", "green", "yellow"]
        pattern_length = 2 if difficulty == DifficultyLevel.BEGINNER else 3
        pattern = random.sample(colors, pattern_length)
        
        # Create pattern sequence
        sequence = pattern * 3  # Repeat pattern 3 times
        question = f"What comes next in this pattern: {', '.join(sequence)}, ?"
        answer = pattern[0]  # Next in sequence
        explanation = f"This pattern repeats '{', '.join(pattern)}' over and over. After {sequence[-1]} comes {answer}."
    
    elif pattern_type == "shape":
        shapes = ["circle", "square", "triangle"]
        pattern_length = 2
        pattern = random.sample(shapes, pattern_length)
        
        sequence = pattern * 2 + [pattern[0]]  # Show partial repeat
        question = f"What shape comes next: {', '.join(sequence)}, ?"
        answer = pattern[1]
        explanation = f"The pattern is {', '.join(pattern)} repeating. After {pattern[0]} comes {pattern[1]}."
    
    hints = [
        "Look for what repeats",
        f"The pattern is {', '.join(pattern[:2])}, {', '.join(pattern[:2])}...",
        f"What should come after {sequence[-1]}?"
    ]
    
    return Problem(
        id=f"pattern_{random.randint(1000, 9999)}",
        question=question,
        answer=answer,
        explanation=explanation,
        hints=hints,
        difficulty=difficulty,
        problem_type=ProblemType.PATTERNS,
        topic=student_profile.current_topic,
        subtopic=student_profile.current_subtopic,
        visual_elements=["pattern_visual", "colored_shapes"],
        estimated_time_seconds=60,
        learning_objectives=subtopic_data["learning_objectives"],
        metadata={"pattern_type": pattern_type, "pattern": pattern, "sequence": sequence}
    )

# Example usage and testing
if __name__ == "__main__":
    # Example student profile
    student = StudentProfile(
        current_topic="counting_and_numbers",
        current_subtopic="basic_counting",
        mastery_level={"counting_and_numbers": 0.7},
        difficulty_preference=DifficultyLevel.INTERMEDIATE,
        engagement_patterns={"prefers_stories": True, "likes_animals": True},
        learning_speed="average",
        interests=["animals", "toys"],
        recent_errors=["counting_skip", "number_recognition"]
    )
    
    # Initialize generator
    generator = ProblemGenerator("../../data/curriculum_data.json")
    
    # Generate a problem
    problem = generator.generate_problem(student)
    print(f"Question: {problem.question}")
    print(f"Answer: {problem.answer}")
    print(f"Explanation: {problem.explanation}")
    print(f"Hints: {problem.hints}")