# Chapter 6: Planning

**Pages:** 14  
**Complexity:** Advanced  
**Prerequisites:** Understanding of goal decomposition and task scheduling

## 🎯 Learning Objectives

By the end of this chapter, you will:
- Understand planning algorithms and strategies in agentic systems
- Implement goal decomposition and task hierarchies
- Design adaptive planning systems that can replan dynamically
- Build systems that can reason about resources, constraints, and priorities

## 📖 What is Planning?

Planning is an agentic design pattern that enables systems to break down complex goals into executable sequences of actions. It involves reasoning about the current state, desired outcomes, available actions, and constraints to create optimal or satisfactory execution plans.

### Key Characteristics:
- **Goal Decomposition**: Breaking complex goals into manageable sub-goals
- **Action Sequencing**: Determining optimal order of operations
- **Resource Management**: Considering available resources and constraints
- **Adaptive Replanning**: Adjusting plans based on changing conditions

## 🔧 Core Implementation Patterns

### 1. Hierarchical Task Network (HTN) Planning
```python
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import time
import copy

class TaskType(Enum):
    PRIMITIVE = "primitive"
    COMPOUND = "compound"

class TaskStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    BLOCKED = "blocked"

@dataclass
class Task:
    id: str
    name: str
    task_type: TaskType
    status: TaskStatus = TaskStatus.PENDING
    prerequisites: List[str] = None
    parameters: Dict[str, Any] = None
    estimated_duration: float = 1.0
    priority: int = 1
    resources_required: List[str] = None
    
    def __post_init__(self):
        if self.prerequisites is None:
            self.prerequisites = []
        if self.parameters is None:
            self.parameters = {}
        if self.resources_required is None:
            self.resources_required = []

@dataclass
class Method:
    name: str
    task_name: str
    preconditions: List[str]
    subtasks: List[Task]
    postconditions: List[str]
    
class HTNPlanner:
    def __init__(self):
        self.methods: Dict[str, List[Method]] = {}
        self.primitive_actions: Dict[str, callable] = {}
        self.world_state: Dict[str, Any] = {}
        self.planning_history = []
    
    def register_method(self, method: Method):
        """Register a method for decomposing compound tasks"""
        if method.task_name not in self.methods:
            self.methods[method.task_name] = []
        self.methods[method.task_name].append(method)
    
    def register_primitive_action(self, action_name: str, action_func: callable):
        """Register a primitive action that can be executed"""
        self.primitive_actions[action_name] = action_func
    
    def plan(self, goal_tasks: List[Task], initial_state: Dict[str, Any]) -> Dict[str, Any]:
        """Create a plan to achieve the given goals"""
        self.world_state = copy.deepcopy(initial_state)
        
        planning_result = {
            'success': False,
            'plan': [],
            'total_tasks': 0,
            'estimated_duration': 0.0,
            'planning_time': 0.0
        }
        
        start_time = time.time()
        
        try:
            # Decompose compound tasks into primitive actions
            primitive_plan = []
            for goal_task in goal_tasks:
                decomposed_tasks = self._decompose_task(goal_task)
                primitive_plan.extend(decomposed_tasks)
            
            # Order tasks based on dependencies and priorities
            ordered_plan = self._order_tasks(primitive_plan)
            
            # Validate plan feasibility
            if self._validate_plan(ordered_plan):
                planning_result.update({
                    'success': True,
                    'plan': ordered_plan,
                    'total_tasks': len(ordered_plan),
                    'estimated_duration': sum(task.estimated_duration for task in ordered_plan)
                })
            else:
                planning_result['error'] = 'Plan validation failed'
                
        except Exception as e:
            planning_result['error'] = str(e)
        
        planning_result['planning_time'] = time.time() - start_time
        self.planning_history.append(planning_result)
        
        return planning_result
    
    def _decompose_task(self, task: Task) -> List[Task]:
        """Recursively decompose a task into primitive actions"""
        if task.task_type == TaskType.PRIMITIVE:
            return [task]
        
        # Find applicable methods for this compound task
        applicable_methods = self._find_applicable_methods(task)
        
        if not applicable_methods:
            raise ValueError(f"No applicable methods found for task: {task.name}")
        
        # Choose the best method (simplified selection)
        chosen_method = applicable_methods[0]
        
        # Recursively decompose subtasks
        primitive_tasks = []
        for subtask in chosen_method.subtasks:
            # Inherit parameters from parent task
            subtask.parameters.update(task.parameters)
            decomposed = self._decompose_task(subtask)
            primitive_tasks.extend(decomposed)
        
        return primitive_tasks
    
    def _find_applicable_methods(self, task: Task) -> List[Method]:
        """Find methods that can be applied to decompose the task"""
        applicable = []
        
        if task.name not in self.methods:
            return applicable
        
        for method in self.methods[task.name]:
            if self._check_preconditions(method.preconditions):
                applicable.append(method)
        
        return applicable
    
    def _check_preconditions(self, preconditions: List[str]) -> bool:
        """Check if preconditions are satisfied in current world state"""
        for condition in preconditions:
            if not self._evaluate_condition(condition):
                return False
        return True
    
    def _evaluate_condition(self, condition: str) -> bool:
        """Evaluate a single condition against world state"""
        # Simplified condition evaluation
        # In practice, this would be more sophisticated
        if '=' in condition:
            var, value = condition.split('=', 1)
            return self.world_state.get(var.strip()) == value.strip()
        elif condition.startswith('has_'):
            resource = condition[4:]
            return resource in self.world_state.get('resources', [])
        else:
            return self.world_state.get(condition, False)
    
    def _order_tasks(self, tasks: List[Task]) -> List[Task]:
        """Order tasks based on dependencies and priorities"""
        ordered = []
        remaining = tasks.copy()
        
        while remaining:
            # Find tasks with no unmet dependencies
            ready_tasks = []
            for task in remaining:
                dependencies_met = all(
                    any(completed_task.id == dep_id for completed_task in ordered)
                    for dep_id in task.prerequisites
                )
                if dependencies_met:
                    ready_tasks.append(task)
            
            if not ready_tasks:
                # Circular dependency or missing prerequisite
                raise ValueError("Circular dependency detected or missing prerequisites")
            
            # Sort ready tasks by priority (higher priority first)
            ready_tasks.sort(key=lambda t: t.priority, reverse=True)
            
            # Add highest priority task to ordered list
            next_task = ready_tasks[0]
            ordered.append(next_task)
            remaining.remove(next_task)
        
        return ordered
    
    def _validate_plan(self, plan: List[Task]) -> bool:
        """Validate that the plan is feasible"""
        # Check resource availability
        available_resources = set(self.world_state.get('resources', []))
        
        for task in plan:
            required_resources = set(task.resources_required)
            if not required_resources.issubset(available_resources):
                return False
            
            # Check if primitive action exists
            if task.name not in self.primitive_actions:
                return False
        
        return True

# Example usage of HTN Planner
class ProjectPlanningSystem:
    def __init__(self):
        self.planner = HTNPlanner()
        self._setup_planning_domain()
    
    def _setup_planning_domain(self):
        """Setup the planning domain with methods and actions"""
        # Register methods for compound tasks
        
        # Method: Develop Software Project
        develop_project_method = Method(
            name="standard_development",
            task_name="develop_software_project",
            preconditions=["has_requirements", "has_team"],
            subtasks=[
                Task("plan_architecture", "plan_architecture", TaskType.COMPOUND, 
                     estimated_duration=2.0, priority=3),
                Task("setup_environment", "setup_development_environment", TaskType.PRIMITIVE,
                     estimated_duration=1.0, priority=2),
                Task("implement_features", "implement_features", TaskType.COMPOUND,
                     estimated_duration=8.0, priority=1, prerequisites=["plan_architecture", "setup_environment"]),
                Task("test_system", "test_system", TaskType.COMPOUND,
                     estimated_duration=3.0, priority=1, prerequisites=["implement_features"]),
                Task("deploy_system", "deploy_system", TaskType.PRIMITIVE,
                     estimated_duration=1.0, priority=1, prerequisites=["test_system"])
            ],
            postconditions=["project_completed"]
        )
        self.planner.register_method(develop_project_method)
        
        # Method: Plan Architecture
        plan_architecture_method = Method(
            name="standard_architecture_planning",
            task_name="plan_architecture",
            preconditions=["has_requirements"],
            subtasks=[
                Task("analyze_requirements", "analyze_requirements", TaskType.PRIMITIVE,
                     estimated_duration=1.0, priority=3),
                Task("design_system", "design_system_architecture", TaskType.PRIMITIVE,
                     estimated_duration=1.0, priority=2, prerequisites=["analyze_requirements"])
            ],
            postconditions=["architecture_planned"]
        )
        self.planner.register_method(plan_architecture_method)
        
        # Method: Implement Features
        implement_features_method = Method(
            name="agile_implementation",
            task_name="implement_features",
            preconditions=["architecture_planned", "environment_ready"],
            subtasks=[
                Task("implement_core", "implement_core_features", TaskType.PRIMITIVE,
                     estimated_duration=4.0, priority=3),
                Task("implement_ui", "implement_user_interface", TaskType.PRIMITIVE,
                     estimated_duration=3.0, priority=2, prerequisites=["implement_core"]),
                Task("integrate_components", "integrate_components", TaskType.PRIMITIVE,
                     estimated_duration=1.0, priority=1, prerequisites=["implement_core", "implement_ui"])
            ],
            postconditions=["features_implemented"]
        )
        self.planner.register_method(implement_features_method)
        
        # Method: Test System
        test_system_method = Method(
            name="comprehensive_testing",
            task_name="test_system",
            preconditions=["features_implemented"],
            subtasks=[
                Task("unit_tests", "run_unit_tests", TaskType.PRIMITIVE,
                     estimated_duration=1.0, priority=3),
                Task("integration_tests", "run_integration_tests", TaskType.PRIMITIVE,
                     estimated_duration=1.0, priority=2, prerequisites=["unit_tests"]),
                Task("user_acceptance_tests", "run_user_acceptance_tests", TaskType.PRIMITIVE,
                     estimated_duration=1.0, priority=1, prerequisites=["integration_tests"])
            ],
            postconditions=["system_tested"]
        )
        self.planner.register_method(test_system_method)
        
        # Register primitive actions
        self.planner.register_primitive_action("analyze_requirements", self._analyze_requirements)
        self.planner.register_primitive_action("design_system_architecture", self._design_architecture)
        self.planner.register_primitive_action("setup_development_environment", self._setup_environment)
        self.planner.register_primitive_action("implement_core_features", self._implement_core)
        self.planner.register_primitive_action("implement_user_interface", self._implement_ui)
        self.planner.register_primitive_action("integrate_components", self._integrate_components)
        self.planner.register_primitive_action("run_unit_tests", self._run_unit_tests)
        self.planner.register_primitive_action("run_integration_tests", self._run_integration_tests)
        self.planner.register_primitive_action("run_user_acceptance_tests", self._run_uat)
        self.planner.register_primitive_action("deploy_system", self._deploy_system)
    
    def plan_project(self, project_requirements: Dict[str, Any]) -> Dict[str, Any]:
        """Plan a software development project"""
        # Define the main goal
        main_goal = Task(
            id="main_project",
            name="develop_software_project",
            task_type=TaskType.COMPOUND,
            parameters=project_requirements
        )
        
        # Define initial world state
        initial_state = {
            'has_requirements': True,
            'has_team': True,
            'resources': ['developers', 'infrastructure', 'tools'],
            'project_type': project_requirements.get('type', 'web_application')
        }
        
        # Create the plan
        planning_result = self.planner.plan([main_goal], initial_state)
        
        return planning_result
    
    # Primitive action implementations (simplified)
    def _analyze_requirements(self, **kwargs):
        return {'success': True, 'result': 'Requirements analyzed'}
    
    def _design_architecture(self, **kwargs):
        return {'success': True, 'result': 'Architecture designed'}
    
    def _setup_environment(self, **kwargs):
        return {'success': True, 'result': 'Environment setup complete'}
    
    def _implement_core(self, **kwargs):
        return {'success': True, 'result': 'Core features implemented'}
    
    def _implement_ui(self, **kwargs):
        return {'success': True, 'result': 'UI implemented'}
    
    def _integrate_components(self, **kwargs):
        return {'success': True, 'result': 'Components integrated'}
    
    def _run_unit_tests(self, **kwargs):
        return {'success': True, 'result': 'Unit tests passed'}
    
    def _run_integration_tests(self, **kwargs):
        return {'success': True, 'result': 'Integration tests passed'}
    
    def _run_uat(self, **kwargs):
        return {'success': True, 'result': 'User acceptance tests passed'}
    
    def _deploy_system(self, **kwargs):
        return {'success': True, 'result': 'System deployed successfully'}
```

### 2. Goal-Oriented Action Planning (GOAP)
```python
from dataclasses import dataclass
from typing import Set, Dict, List, Optional
import heapq

@dataclass
class WorldState:
    """Represents the current state of the world"""
    conditions: Dict[str, bool]
    
    def satisfies(self, required_conditions: Dict[str, bool]) -> bool:
        """Check if this state satisfies the required conditions"""
        for condition, required_value in required_conditions.items():
            if self.conditions.get(condition, False) != required_value:
                return False
        return True
    
    def apply_effects(self, effects: Dict[str, bool]) -> 'WorldState':
        """Apply effects to create a new world state"""
        new_conditions = self.conditions.copy()
        new_conditions.update(effects)
        return WorldState(new_conditions)
    
    def distance_to(self, target_state: 'WorldState') -> int:
        """Calculate heuristic distance to target state"""
        distance = 0
        for condition, target_value in target_state.conditions.items():
            if self.conditions.get(condition, False) != target_value:
                distance += 1
        return distance

@dataclass
class Action:
    """Represents an action that can be performed"""
    name: str
    preconditions: Dict[str, bool]
    effects: Dict[str, bool]
    cost: float = 1.0
    
    def is_applicable(self, world_state: WorldState) -> bool:
        """Check if this action can be applied in the given world state"""
        return world_state.satisfies(self.preconditions)
    
    def apply(self, world_state: WorldState) -> WorldState:
        """Apply this action to a world state"""
        if not self.is_applicable(world_state):
            raise ValueError(f"Action {self.name} cannot be applied in current state")
        return world_state.apply_effects(self.effects)

@dataclass
class PlanNode:
    """Node in the planning search space"""
    world_state: WorldState
    actions_taken: List[Action]
    total_cost: float
    heuristic_cost: float
    
    @property
    def f_score(self) -> float:
        """Total estimated cost (g + h)"""
        return self.total_cost + self.heuristic_cost
    
    def __lt__(self, other):
        return self.f_score < other.f_score

class GOAPPlanner:
    def __init__(self):
        self.actions: List[Action] = []
        self.max_search_depth = 20
        self.max_nodes_explored = 1000
    
    def add_action(self, action: Action):
        """Add an action to the planner's repertoire"""
        self.actions.append(action)
    
    def plan(self, initial_state: WorldState, goal_state: WorldState) -> Optional[List[Action]]:
        """Find a plan to reach the goal state from the initial state"""
        if initial_state.satisfies(goal_state.conditions):
            return []  # Goal already achieved
        
        # A* search
        open_set = []
        closed_set = set()
        nodes_explored = 0
        
        # Create initial node
        initial_node = PlanNode(
            world_state=initial_state,
            actions_taken=[],
            total_cost=0.0,
            heuristic_cost=initial_state.distance_to(goal_state)
        )
        
        heapq.heappush(open_set, initial_node)
        
        while open_set and nodes_explored < self.max_nodes_explored:
            current_node = heapq.heappop(open_set)
            nodes_explored += 1
            
            # Convert world state to hashable representation for closed set
            state_key = tuple(sorted(current_node.world_state.conditions.items()))
            
            if state_key in closed_set:
                continue
            
            closed_set.add(state_key)
            
            # Check if goal is reached
            if current_node.world_state.satisfies(goal_state.conditions):
                return current_node.actions_taken
            
            # Don't search too deep
            if len(current_node.actions_taken) >= self.max_search_depth:
                continue
            
            # Expand node with applicable actions
            for action in self.actions:
                if action.is_applicable(current_node.world_state):
                    new_state = action.apply(current_node.world_state)
                    new_actions = current_node.actions_taken + [action]
                    new_cost = current_node.total_cost + action.cost
                    new_heuristic = new_state.distance_to(goal_state)
                    
                    new_node = PlanNode(
                        world_state=new_state,
                        actions_taken=new_actions,
                        total_cost=new_cost,
                        heuristic_cost=new_heuristic
                    )
                    
                    heapq.heappush(open_set, new_node)
        
        return None  # No plan found

# Example: Home Automation Planning System
class HomeAutomationPlanner:
    def __init__(self):
        self.planner = GOAPPlanner()
        self._setup_actions()
    
    def _setup_actions(self):
        """Setup actions for home automation"""
        # Action: Turn on lights
        turn_on_lights = Action(
            name="turn_on_lights",
            preconditions={"lights_on": False, "power_available": True},
            effects={"lights_on": True, "room_bright": True},
            cost=1.0
        )
        self.planner.add_action(turn_on_lights)
        
        # Action: Turn off lights
        turn_off_lights = Action(
            name="turn_off_lights",
            preconditions={"lights_on": True},
            effects={"lights_on": False, "room_bright": False},
            cost=1.0
        )
        self.planner.add_action(turn_off_lights)
        
        # Action: Open curtains
        open_curtains = Action(
            name="open_curtains",
            preconditions={"curtains_open": False, "daytime": True},
            effects={"curtains_open": True, "room_bright": True},
            cost=0.5
        )
        self.planner.add_action(open_curtains)
        
        # Action: Close curtains
        close_curtains = Action(
            name="close_curtains",
            preconditions={"curtains_open": True},
            effects={"curtains_open": False, "room_bright": False},
            cost=0.5
        )
        self.planner.add_action(close_curtains)
        
        # Action: Turn on heating
        turn_on_heating = Action(
            name="turn_on_heating",
            preconditions={"heating_on": False, "power_available": True},
            effects={"heating_on": True, "room_warm": True},
            cost=3.0
        )
        self.planner.add_action(turn_on_heating)
        
        # Action: Turn off heating
        turn_off_heating = Action(
            name="turn_off_heating",
            preconditions={"heating_on": True},
            effects={"heating_on": False, "room_warm": False},
            cost=1.0
        )
        self.planner.add_action(turn_off_heating)
        
        # Action: Open windows
        open_windows = Action(
            name="open_windows",
            preconditions={"windows_open": False, "outside_temperature_ok": True},
            effects={"windows_open": True, "room_fresh": True},
            cost=0.5
        )
        self.planner.add_action(open_windows)
    
    def plan_comfort_settings(self, current_conditions: Dict[str, bool], 
                            desired_conditions: Dict[str, bool]) -> Optional[List[str]]:
        """Plan actions to achieve desired comfort settings"""
        initial_state = WorldState(current_conditions)
        goal_state = WorldState(desired_conditions)
        
        plan = self.planner.plan(initial_state, goal_state)
        
        if plan:
            return [action.name for action in plan]
        else:
            return None
```

### 3. Adaptive Replanning System
```python
class AdaptivePlanner:
    def __init__(self, base_planner):
        self.base_planner = base_planner
        self.current_plan = None
        self.execution_state = {}
        self.monitoring_enabled = True
        self.replanning_triggers = {
            'action_failure': True,
            'environment_change': True,
            'resource_unavailable': True,
            'priority_change': True
        }
        self.replanning_history = []
    
    def execute_plan_with_monitoring(self, initial_plan: List[Action], 
                                   initial_state: WorldState, 
                                   goal_state: WorldState) -> Dict[str, Any]:
        """Execute a plan with continuous monitoring and replanning"""
        self.current_plan = initial_plan.copy()
        current_state = initial_state
        executed_actions = []
        replanning_events = []
        
        plan_index = 0
        max_replanning_attempts = 5
        replanning_count = 0
        
        while plan_index < len(self.current_plan) and replanning_count < max_replanning_attempts:
            current_action = self.current_plan[plan_index]
            
            # Monitor environment before action execution
            monitoring_result = self._monitor_environment(current_state, current_action)
            
            if monitoring_result['replanning_needed']:
                # Trigger replanning
                replanning_result = self._replan(
                    current_state, 
                    goal_state, 
                    executed_actions,
                    monitoring_result['trigger_reason']
                )
                
                replanning_events.append({
                    'trigger': monitoring_result['trigger_reason'],
                    'at_action_index': plan_index,
                    'replanning_successful': replanning_result['success']
                })
                
                if replanning_result['success']:
                    self.current_plan = replanning_result['new_plan']
                    plan_index = 0  # Start from beginning of new plan
                    replanning_count += 1
                    continue
                else:
                    # Replanning failed, try to continue with current plan
                    pass
            
            # Execute current action
            execution_result = self._execute_action(current_action, current_state)
            
            if execution_result['success']:
                current_state = execution_result['new_state']
                executed_actions.append(current_action)
                plan_index += 1
                
                # Check if goal is achieved early
                if current_state.satisfies(goal_state.conditions):
                    break
            else:
                # Action execution failed, trigger replanning
                replanning_result = self._replan(
                    current_state,
                    goal_state,
                    executed_actions,
                    f"Action failure: {execution_result['error']}"
                )
                
                replanning_events.append({
                    'trigger': 'action_failure',
                    'failed_action': current_action.name,
                    'error': execution_result['error'],
                    'replanning_successful': replanning_result['success']
                })
                
                if replanning_result['success']:
                    self.current_plan = replanning_result['new_plan']
                    plan_index = 0
                    replanning_count += 1
                else:
                    # Cannot recover, abort execution
                    break
        
        # Determine final execution status
        goal_achieved = current_state.satisfies(goal_state.conditions)
        
        return {
            'goal_achieved': goal_achieved,
            'executed_actions': [action.name for action in executed_actions],
            'final_state': current_state,
            'replanning_events': replanning_events,
            'total_replanning_attempts': replanning_count
        }
    
    def _monitor_environment(self, current_state: WorldState, next_action: Action) -> Dict[str, Any]:
        """Monitor environment for changes that might require replanning"""
        monitoring_result = {
            'replanning_needed': False,
            'trigger_reason': None,
            'detected_changes': []
        }
        
        # Check if action is still applicable
        if not next_action.is_applicable(current_state):
            monitoring_result.update({
                'replanning_needed': True,
                'trigger_reason': 'action_preconditions_not_met',
                'detected_changes': ['preconditions_changed']
            })
        
        # Simulate environment change detection
        # In a real system, this would involve sensors, APIs, etc.
        environmental_changes = self._detect_environmental_changes()
        
        if environmental_changes:
            monitoring_result.update({
                'replanning_needed': True,
                'trigger_reason': 'environment_change',
                'detected_changes': environmental_changes
            })
        
        return monitoring_result
    
    def _detect_environmental_changes(self) -> List[str]:
        """Detect changes in the environment (simplified simulation)"""
        # This is a simplified simulation
        # In practice, this would involve real sensors and monitoring systems
        import random
        
        if random.random() < 0.1:  # 10% chance of environmental change
            possible_changes = [
                'resource_unavailable',
                'new_obstacle_detected',
                'priority_change',
                'external_constraint_added'
            ]
            return [random.choice(possible_changes)]
        
        return []
    
    def _replan(self, current_state: WorldState, goal_state: WorldState, 
               executed_actions: List[Action], trigger_reason: str) -> Dict[str, Any]:
        """Generate a new plan from the current state"""
        replanning_start_time = time.time()
        
        try:
            # Use base planner to generate new plan
            new_plan = self.base_planner.plan(current_state, goal_state)
            
            replanning_time = time.time() - replanning_start_time
            
            if new_plan is not None:
                # Record replanning event
                self.replanning_history.append({
                    'trigger_reason': trigger_reason,
                    'executed_actions_count': len(executed_actions),
                    'new_plan_length': len(new_plan),
                    'replanning_time': replanning_time,
                    'timestamp': time.time()
                })
                
                return {
                    'success': True,
                    'new_plan': new_plan,
                    'replanning_time': replanning_time
                }
            else:
                return {
                    'success': False,
                    'error': 'No valid plan found during replanning',
                    'replanning_time': replanning_time
                }
        
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'replanning_time': time.time() - replanning_start_time
            }
    
    def _execute_action(self, action: Action, current_state: WorldState) -> Dict[str, Any]:
        """Execute an action and return the result"""
        try:
            # Simulate action execution with possible failure
            import random
            
            if random.random() < 0.05:  # 5% chance of action failure
                return {
                    'success': False,
                    'error': f'Action {action.name} failed due to unexpected error'
                }
            
            new_state = action.apply(current_state)
            return {
                'success': True,
                'new_state': new_state
            }
        
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_replanning_statistics(self) -> Dict[str, Any]:
        """Get statistics about replanning events"""
        if not self.replanning_history:
            return {'total_replanning_events': 0}
        
        trigger_counts = {}
        total_replanning_time = 0
        
        for event in self.replanning_history:
            trigger = event['trigger_reason']
            trigger_counts[trigger] = trigger_counts.get(trigger, 0) + 1
            total_replanning_time += event['replanning_time']
        
        return {
            'total_replanning_events': len(self.replanning_history),
            'trigger_distribution': trigger_counts,
            'average_replanning_time': total_replanning_time / len(self.replanning_history),
            'total_replanning_time': total_replanning_time
        }
```

### 4. Resource-Aware Planning
```python
class Resource:
    def __init__(self, name: str, capacity: float, renewable: bool = False, 
                 renewal_rate: float = 0.0):
        self.name = name
        self.capacity = capacity
        self.available = capacity
        self.renewable = renewable
        self.renewal_rate = renewal_rate  # units per time unit
        self.reservations = []  # List of (start_time, end_time, amount) tuples
    
    def is_available(self, amount: float, start_time: float, duration: float) -> bool:
        """Check if resource is available for the specified period"""
        end_time = start_time + duration
        
        # Check against existing reservations
        for res_start, res_end, res_amount in self.reservations:
            if not (end_time <= res_start or start_time >= res_end):
                # Overlapping reservation
                if self.available - res_amount < amount:
                    return False
        
        return self.available >= amount
    
    def reserve(self, amount: float, start_time: float, duration: float) -> bool:
        """Reserve resource for the specified period"""
        if self.is_available(amount, start_time, duration):
            end_time = start_time + duration
            self.reservations.append((start_time, end_time, amount))
            return True
        return False
    
    def release(self, amount: float, start_time: float, duration: float):
        """Release a resource reservation"""
        end_time = start_time + duration
        reservation = (start_time, end_time, amount)
        if reservation in self.reservations:
            self.reservations.remove(reservation)

class ResourceManager:
    def __init__(self):
        self.resources: Dict[str, Resource] = {}
        self.current_time = 0.0
    
    def add_resource(self, resource: Resource):
        """Add a resource to the manager"""
        self.resources[resource.name] = resource
    
    def check_resource_availability(self, resource_requirements: Dict[str, float],
                                  start_time: float, duration: float) -> bool:
        """Check if all required resources are available"""
        for resource_name, amount in resource_requirements.items():
            if resource_name not in self.resources:
                return False
            
            resource = self.resources[resource_name]
            if not resource.is_available(amount, start_time, duration):
                return False
        
        return True
    
    def reserve_resources(self, resource_requirements: Dict[str, float],
                         start_time: float, duration: float) -> bool:
        """Reserve all required resources"""
        if not self.check_resource_availability(resource_requirements, start_time, duration):
            return False
        
        # Reserve all resources
        reserved = []
        try:
            for resource_name, amount in resource_requirements.items():
                resource = self.resources[resource_name]
                if resource.reserve(amount, start_time, duration):
                    reserved.append((resource_name, amount, start_time, duration))
                else:
                    # Rollback previous reservations
                    for res_name, res_amount, res_start, res_duration in reserved:
                        self.resources[res_name].release(res_amount, res_start, res_duration)
                    return False
            return True
        except Exception:
            # Rollback on any error
            for res_name, res_amount, res_start, res_duration in reserved:
                self.resources[res_name].release(res_amount, res_start, res_duration)
            return False

class ResourceAwarePlanner:
    def __init__(self, resource_manager: ResourceManager):
        self.resource_manager = resource_manager
        self.scheduling_horizon = 100.0  # Time units
    
    def plan_with_resources(self, tasks: List[Task], 
                          resource_requirements: Dict[str, Dict[str, float]]) -> Dict[str, Any]:
        """Plan task execution considering resource constraints"""
        # Sort tasks by priority and dependencies
        sorted_tasks = self._sort_tasks_by_priority_and_dependencies(tasks)
        
        scheduled_tasks = []
        current_time = 0.0
        
        for task in sorted_tasks:
            # Find earliest time this task can be scheduled
            earliest_start = self._find_earliest_start_time(
                task, scheduled_tasks, resource_requirements.get(task.id, {})
            )
            
            if earliest_start is None:
                # Cannot schedule this task within the horizon
                continue
            
            # Reserve resources for this task
            task_resources = resource_requirements.get(task.id, {})
            if self.resource_manager.reserve_resources(
                task_resources, earliest_start, task.estimated_duration
            ):
                scheduled_task = {
                    'task': task,
                    'start_time': earliest_start,
                    'end_time': earliest_start + task.estimated_duration,
                    'resources_used': task_resources
                }
                scheduled_tasks.append(scheduled_task)
            else:
                # Resource reservation failed
                continue
        
        return {
            'scheduled_tasks': scheduled_tasks,
            'total_duration': max(st['end_time'] for st in scheduled_tasks) if scheduled_tasks else 0,
            'resource_utilization': self._calculate_resource_utilization(scheduled_tasks)
        }
    
    def _sort_tasks_by_priority_and_dependencies(self, tasks: List[Task]) -> List[Task]:
        """Sort tasks considering both priority and dependencies"""
        # Topological sort with priority consideration
        sorted_tasks = []
        remaining_tasks = tasks.copy()
        
        while remaining_tasks:
            # Find tasks with no unmet dependencies
            ready_tasks = []
            for task in remaining_tasks:
                dependencies_met = all(
                    any(completed_task.id == dep_id for completed_task in 
                        [st['task'] for st in sorted_tasks])
                    for dep_id in task.prerequisites
                )
                if dependencies_met:
                    ready_tasks.append(task)
            
            if not ready_tasks:
                break  # Circular dependency or error
            
            # Sort ready tasks by priority
            ready_tasks.sort(key=lambda t: t.priority, reverse=True)
            
            # Add highest priority task
            next_task = ready_tasks[0]
            sorted_tasks.append({'task': next_task})
            remaining_tasks.remove(next_task)
        
        return [st['task'] for st in sorted_tasks]
    
    def _find_earliest_start_time(self, task: Task, scheduled_tasks: List[Dict],
                                 resource_requirements: Dict[str, float]) -> Optional[float]:
        """Find the earliest time a task can start given constraints"""
        # Consider dependency constraints
        min_start_time = 0.0
        for dep_id in task.prerequisites:
            for scheduled_task in scheduled_tasks:
                if scheduled_task['task'].id == dep_id:
                    min_start_time = max(min_start_time, scheduled_task['end_time'])
                    break
        
        # Find earliest time when resources are available
        search_time = min_start_time
        time_step = 0.1  # Search granularity
        
        while search_time <= self.scheduling_horizon:
            if self.resource_manager.check_resource_availability(
                resource_requirements, search_time, task.estimated_duration
            ):
                return search_time
            search_time += time_step
        
        return None  # Cannot schedule within horizon
    
    def _calculate_resource_utilization(self, scheduled_tasks: List[Dict]) -> Dict[str, float]:
        """Calculate resource utilization statistics"""
        utilization = {}
        
        if not scheduled_tasks:
            return utilization
        
        total_duration = max(st['end_time'] for st in scheduled_tasks)
        
        for resource_name, resource in self.resource_manager.resources.items():
            total_usage = 0.0
            
            for scheduled_task in scheduled_tasks:
                if resource_name in scheduled_task['resources_used']:
                    usage = scheduled_task['resources_used'][resource_name]
                    duration = scheduled_task['end_time'] - scheduled_task['start_time']
                    total_usage += usage * duration
            
            max_possible_usage = resource.capacity * total_duration
            utilization[resource_name] = total_usage / max_possible_usage if max_possible_usage > 0 else 0
        
        return utilization
```

## 🎯 Practical Use Cases

### 1. Manufacturing Process Planning
```python
class ManufacturingPlanner:
    def __init__(self):
        self.resource_manager = ResourceManager()
        self.planner = ResourceAwarePlanner(self.resource_manager)
        self._setup_manufacturing_resources()
    
    def _setup_manufacturing_resources(self):
        """Setup manufacturing resources"""
        # Machines
        self.resource_manager.add_resource(Resource("cnc_machine_1", 1.0))
        self.resource_manager.add_resource(Resource("cnc_machine_2", 1.0))
        self.resource_manager.add_resource(Resource("assembly_station", 2.0))
        
        # Materials
        self.resource_manager.add_resource(Resource("steel_sheets", 100.0, renewable=True, renewal_rate=10.0))
        self.resource_manager.add_resource(Resource("aluminum_bars", 50.0, renewable=True, renewal_rate=5.0))
        
        # Human resources
        self.resource_manager.add_resource(Resource("skilled_operators", 3.0))
        self.resource_manager.add_resource(Resource("quality_inspectors", 1.0))
    
    def plan_production_order(self, order_details: Dict[str, Any]) -> Dict[str, Any]:
        """Plan production for a specific order"""
        # Define production tasks
        tasks = [
            Task("cut_materials", "cut_materials", TaskType.PRIMITIVE,
                 estimated_duration=2.0, priority=3),
            Task("machine_parts", "machine_parts", TaskType.PRIMITIVE,
                 estimated_duration=4.0, priority=2, prerequisites=["cut_materials"]),
            Task("assemble_product", "assemble_product", TaskType.PRIMITIVE,
                 estimated_duration=3.0, priority=2, prerequisites=["machine_parts"]),
            Task("quality_check", "quality_check", TaskType.PRIMITIVE,
                 estimated_duration=1.0, priority=1, prerequisites=["assemble_product"]),
            Task("package_product", "package_product", TaskType.PRIMITIVE,
                 estimated_duration=0.5, priority=1, prerequisites=["quality_check"])
        ]
        
        # Define resource requirements for each task
        resource_requirements = {
            "cut_materials": {
                "steel_sheets": order_details.get("steel_needed", 10.0),
                "skilled_operators": 1.0
            },
            "machine_parts": {
                "cnc_machine_1": 1.0,
                "skilled_operators": 1.0
            },
            "assemble_product": {
                "assembly_station": 1.0,
                "skilled_operators": 2.0
            },
            "quality_check": {
                "quality_inspectors": 1.0
            },
            "package_product": {
                "skilled_operators": 1.0
            }
        }
        
        # Create production plan
        plan_result = self.planner.plan_with_resources(tasks, resource_requirements)
        
        return {
            'order_id': order_details.get('order_id'),
            'production_plan': plan_result,
            'estimated_completion': plan_result.get('total_duration', 0),
            'resource_efficiency': plan_result.get('resource_utilization', {})
        }
```

### 2. Event Planning System
```python
class EventPlanningSystem:
    def __init__(self):
        self.planner = HTNPlanner()
        self._setup_event_planning_domain()
    
    def _setup_event_planning_domain(self):
        """Setup planning domain for event organization"""
        # Method: Organize Conference
        organize_conference_method = Method(
            name="standard_conference_organization",
            task_name="organize_conference",
            preconditions=["has_budget", "has_date"],
            subtasks=[
                Task("book_venue", "book_venue", TaskType.PRIMITIVE,
                     estimated_duration=1.0, priority=3),
                Task("arrange_catering", "arrange_catering", TaskType.PRIMITIVE,
                     estimated_duration=0.5, priority=2, prerequisites=["book_venue"]),
                Task("invite_speakers", "invite_speakers", TaskType.PRIMITIVE,
                     estimated_duration=2.0, priority=3),
                Task("setup_registration", "setup_registration", TaskType.PRIMITIVE,
                     estimated_duration=0.5, priority=2),
                Task("prepare_materials", "prepare_materials", TaskType.PRIMITIVE,
                     estimated_duration=1.0, priority=1, prerequisites=["invite_speakers"]),
                Task("setup_av_equipment", "setup_av_equipment", TaskType.PRIMITIVE,
                     estimated_duration=0.5, priority=1, prerequisites=["book_venue"])
            ],
            postconditions=["conference_organized"]
        )
        self.planner.register_method(organize_conference_method)
        
        # Register primitive actions
        self.planner.register_primitive_action("book_venue", self._book_venue)
        self.planner.register_primitive_action("arrange_catering", self._arrange_catering)
        self.planner.register_primitive_action("invite_speakers", self._invite_speakers)
        self.planner.register_primitive_action("setup_registration", self._setup_registration)
        self.planner.register_primitive_action("prepare_materials", self._prepare_materials)
        self.planner.register_primitive_action("setup_av_equipment", self._setup_av_equipment)
    
    def plan_event(self, event_details: Dict[str, Any]) -> Dict[str, Any]:
        """Plan an event based on requirements"""
        main_goal = Task(
            id="main_event",
            name="organize_conference",
            task_type=TaskType.COMPOUND,
            parameters=event_details
        )
        
        initial_state = {
            'has_budget': True,
            'has_date': True,
            'event_type': event_details.get('type', 'conference'),
            'expected_attendees': event_details.get('attendees', 100)
        }
        
        planning_result = self.planner.plan([main_goal], initial_state)
        
        return planning_result
    
    # Primitive action implementations
    def _book_venue(self, **kwargs):
        return {'success': True, 'result': 'Venue booked successfully'}
    
    def _arrange_catering(self, **kwargs):
        return {'success': True, 'result': 'Catering arranged'}
    
    def _invite_speakers(self, **kwargs):
        return {'success': True, 'result': 'Speakers invited'}
    
    def _setup_registration(self, **kwargs):
        return {'success': True, 'result': 'Registration system setup'}
    
    def _prepare_materials(self, **kwargs):
        return {'success': True, 'result': 'Materials prepared'}
    
    def _setup_av_equipment(self, **kwargs):
        return {'success': True, 'result': 'AV equipment setup complete'}
```

## 📊 Performance Monitoring and Optimization

### Planning Analytics
```python
class PlanningAnalytics:
    def __init__(self):
        self.planning_sessions = []
        self.execution_results = []
    
    def record_planning_session(self, session_data: Dict[str, Any]):
        """Record a planning session for analysis"""
        self.planning_sessions.append({
            'timestamp': time.time(),
            'planning_time': session_data.get('planning_time', 0),
            'plan_length': session_data.get('plan_length', 0),
            'goal_complexity': session_data.get('goal_complexity', 1),
            'success': session_data.get('success', False)
        })
    
    def record_execution_result(self, execution_data: Dict[str, Any]):
        """Record plan execution results"""
        self.execution_results.append({
            'timestamp': time.time(),
            'plan_length': execution_data.get('plan_length', 0),
            'executed_actions': execution_data.get('executed_actions', 0),
            'goal_achieved': execution_data.get('goal_achieved', False),
            'execution_time': execution_data.get('execution_time', 0),
            'replanning_events': execution_data.get('replanning_events', 0)
        })
    
    def generate_performance_report(self) -> Dict[str, Any]:
        """Generate comprehensive performance analysis"""
        if not self.planning_sessions and not self.execution_results:
            return {'error': 'No data available for analysis'}
        
        report = {}
        
        # Planning performance
        if self.planning_sessions:
            successful_plans = [s for s in self.planning_sessions if s['success']]
            
            report['planning_performance'] = {
                'total_planning_sessions': len(self.planning_sessions),
                'successful_plans': len(successful_plans),
                'success_rate': len(successful_plans) / len(self.planning_sessions),
                'average_planning_time': sum(s['planning_time'] for s in self.planning_sessions) / len(self.planning_sessions),
                'average_plan_length': sum(s['plan_length'] for s in successful_plans) / len(successful_plans) if successful_plans else 0
            }
        
        # Execution performance
        if self.execution_results:
            successful_executions = [e for e in self.execution_results if e['goal_achieved']]
            
            report['execution_performance'] = {
                'total_executions': len(self.execution_results),
                'successful_executions': len(successful_executions),
                'execution_success_rate': len(successful_executions) / len(self.execution_results),
                'average_execution_time': sum(e['execution_time'] for e in self.execution_results) / len(self.execution_results),
                'average_replanning_events': sum(e['replanning_events'] for e in self.execution_results) / len(self.execution_results)
            }
        
        # Efficiency metrics
        if self.planning_sessions and self.execution_results:
            report['efficiency_metrics'] = {
                'plan_completion_rate': sum(1 for e in self.execution_results if e['executed_actions'] == e['plan_length']) / len(self.execution_results),
                'replanning_frequency': sum(e['replanning_events'] for e in self.execution_results) / len(self.execution_results)
            }
        
        return report
```

## 🎓 Best Practices

### 1. Planning Strategy Selection
- **Problem Complexity**: Choose appropriate planning algorithm based on problem complexity
- **Time Constraints**: Balance planning time with plan quality
- **Resource Availability**: Consider computational resources for planning
- **Domain Knowledge**: Leverage domain-specific knowledge in planning

### 2. Plan Quality
- **Optimality vs. Satisficing**: Balance optimal solutions with acceptable solutions
- **Robustness**: Create plans that can handle uncertainty
- **Flexibility**: Design plans that can be easily modified
- **Resource Efficiency**: Optimize resource utilization

### 3. Execution Monitoring
- **Continuous Monitoring**: Monitor plan execution continuously
- **Early Detection**: Detect deviations and failures early
- **Adaptive Response**: Implement appropriate responses to plan failures
- **Learning Integration**: Learn from execution outcomes

## 🎯 Chapter Summary

Planning enables agentic systems to break down complex goals into executable action sequences while considering constraints and resources. Key takeaways:

- **Goal Decomposition**: Break complex goals into manageable sub-goals
- **Action Sequencing**: Determine optimal order of operations
- **Resource Management**: Consider resource constraints and availability
- **Adaptive Replanning**: Adjust plans based on changing conditions
- **Performance Monitoring**: Track and optimize planning effectiveness

Master planning to build systems that can systematically achieve complex objectives through strategic action sequences.

---

**Next Chapter**: [Chapter 7: Multi-Agent](./chapter-07-multi-agent.md) - Learn how to coordinate multiple agents for collaborative problem-solving.