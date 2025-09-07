# Chapter 20: Prioritization

## Learning Objectives

By the end of this chapter, you will be able to:
- Implement dynamic task prioritization systems for agentic workflows
- Design multi-criteria decision frameworks for resource allocation
- Build adaptive priority management systems that evolve with context
- Create priority-aware scheduling and execution engines
- Integrate prioritization with other agentic patterns for optimal performance

## Overview

Prioritization is a critical capability for agentic systems operating in dynamic environments with limited resources. This chapter explores sophisticated prioritization patterns that enable AI agents to make intelligent decisions about task ordering, resource allocation, and attention management. These patterns ensure that agents focus on the most important activities while maintaining system efficiency and goal alignment.

## Key Characteristics

### Dynamic Assessment
Prioritization systems must continuously evaluate and re-evaluate task importance based on changing conditions, new information, and evolving objectives.

### Multi-Criteria Decision Making
Effective prioritization considers multiple factors simultaneously, including urgency, importance, resource requirements, dependencies, and strategic alignment.

### Context Awareness
Priority decisions must account for current system state, available resources, environmental conditions, and stakeholder requirements.

## Core Implementation Patterns

### Pattern 1: Multi-Criteria Priority Framework

```python
from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Callable
import time
import logging
import math

class PriorityLevel(Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    DEFERRED = "deferred"

class TaskStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    BLOCKED = "blocked"

@dataclass
class PriorityCriteria:
    """Represents a single priority criterion"""
    name: str
    weight: float
    value_function: Callable[[Dict[str, Any]], float]
    min_value: float = 0.0
    max_value: float = 1.0
    description: str = ""
    
    def evaluate(self, task_data: Dict[str, Any]) -> float:
        """Evaluate this criterion for given task data"""
        raw_value = self.value_function(task_data)
        # Normalize to [0, 1] range
        normalized = (raw_value - self.min_value) / (self.max_value - self.min_value)
        return max(0.0, min(1.0, normalized))

@dataclass
class Task:
    """Represents a task with priority information"""
    task_id: str
    name: str
    description: str
    created_at: float
    deadline: Optional[float] = None
    estimated_duration: float = 0.0
    resource_requirements: Dict[str, float] = field(default_factory=dict)
    dependencies: List[str] = field(default_factory=list)
    status: TaskStatus = TaskStatus.PENDING
    priority_score: float = 0.0
    priority_level: PriorityLevel = PriorityLevel.MEDIUM
    metadata: Dict[str, Any] = field(default_factory=dict)
    last_updated: float = field(default_factory=time.time)
    
    def update_priority(self, score: float, level: PriorityLevel):
        """Update task priority information"""
        self.priority_score = score
        self.priority_level = level
        self.last_updated = time.time()

class PriorityCalculator:
    """Calculate task priorities using multiple criteria"""
    
    def __init__(self):
        self.criteria: Dict[str, PriorityCriteria] = {}
        self.calculation_history: List[Dict[str, Any]] = []
        
    def add_criterion(self, criterion: PriorityCriteria):
        """Add a priority criterion"""
        self.criteria[criterion.name] = criterion
        logging.info(f"Added priority criterion: {criterion.name} (weight: {criterion.weight})")
    
    def calculate_priority(self, task: Task) -> Dict[str, Any]:
        """Calculate priority score for a task"""
        if not self.criteria:
            return {"score": 0.5, "breakdown": {}, "level": PriorityLevel.MEDIUM}
        
        # Prepare task data for evaluation
        task_data = {
            "task_id": task.task_id,
            "created_at": task.created_at,
            "deadline": task.deadline,
            "estimated_duration": task.estimated_duration,
            "resource_requirements": task.resource_requirements,
            "dependencies": task.dependencies,
            "status": task.status,
            "metadata": task.metadata,
            "current_time": time.time()
        }
        
        # Calculate weighted score
        total_weight = sum(criterion.weight for criterion in self.criteria.values())
        weighted_score = 0.0
        criterion_scores = {}
        
        for name, criterion in self.criteria.items():
            try:
                criterion_value = criterion.evaluate(task_data)
                weighted_contribution = (criterion.weight / total_weight) * criterion_value
                weighted_score += weighted_contribution
                
                criterion_scores[name] = {
                    "raw_value": criterion_value,
                    "weight": criterion.weight,
                    "contribution": weighted_contribution
                }
            except Exception as e:
                logging.warning(f"Error evaluating criterion {name}: {e}")
                criterion_scores[name] = {
                    "raw_value": 0.0,
                    "weight": criterion.weight,
                    "contribution": 0.0,
                    "error": str(e)
                }
        
        # Determine priority level
        priority_level = self._score_to_level(weighted_score)
        
        calculation_result = {
            "task_id": task.task_id,
            "score": weighted_score,
            "level": priority_level,
            "breakdown": criterion_scores,
            "timestamp": time.time()
        }
        
        self.calculation_history.append(calculation_result)
        return calculation_result
    
    def _score_to_level(self, score: float) -> PriorityLevel:
        """Convert numeric score to priority level"""
        if score >= 0.9:
            return PriorityLevel.CRITICAL
        elif score >= 0.7:
            return PriorityLevel.HIGH
        elif score >= 0.4:
            return PriorityLevel.MEDIUM
        elif score >= 0.2:
            return PriorityLevel.LOW
        else:
            return PriorityLevel.DEFERRED
    
    def get_criterion_statistics(self) -> Dict[str, Any]:
        """Get statistics about criterion performance"""
        if not self.calculation_history:
            return {}
        
        stats = {}
        for criterion_name in self.criteria.keys():
            values = []
            for calc in self.calculation_history:
                if criterion_name in calc["breakdown"]:
                    values.append(calc["breakdown"][criterion_name]["raw_value"])
            
            if values:
                stats[criterion_name] = {
                    "count": len(values),
                    "mean": sum(values) / len(values),
                    "min": min(values),
                    "max": max(values),
                    "std": math.sqrt(sum((x - sum(values)/len(values))**2 for x in values) / len(values))
                }
        
        return stats

class MultiCriteriaPriorityFramework:
    """Framework for multi-criteria task prioritization"""
    
    def __init__(self):
        self.priority_calculator = PriorityCalculator()
        self.tasks: Dict[str, Task] = {}
        self.priority_queue: List[Task] = []
        self.recalculation_interval = 300  # 5 minutes
        self.last_recalculation = time.time()
        
        # Setup default criteria
        self._setup_default_criteria()
    
    def _setup_default_criteria(self):
        """Setup default priority criteria"""
        # Urgency criterion (based on deadline)
        def urgency_function(data):
            if not data.get("deadline"):
                return 0.3  # Medium urgency if no deadline
            
            current_time = data["current_time"]
            deadline = data["deadline"]
            duration = data.get("estimated_duration", 0)
            
            time_remaining = deadline - current_time
            if time_remaining <= 0:
                return 1.0  # Overdue = maximum urgency
            elif time_remaining <= duration:
                return 0.9  # Very urgent
            elif time_remaining <= duration * 2:
                return 0.7  # Urgent
            elif time_remaining <= duration * 5:
                return 0.5  # Moderate urgency
            else:
                return 0.2  # Low urgency
        
        urgency_criterion = PriorityCriteria(
            name="urgency",
            weight=0.3,
            value_function=urgency_function,
            description="Task urgency based on deadline proximity"
        )
        
        # Importance criterion (based on metadata)
        def importance_function(data):
            metadata = data.get("metadata", {})
            business_value = metadata.get("business_value", 0.5)
            stakeholder_priority = metadata.get("stakeholder_priority", 0.5)
            strategic_alignment = metadata.get("strategic_alignment", 0.5)
            
            # Weighted combination of importance factors
            return (business_value * 0.4 + stakeholder_priority * 0.3 + strategic_alignment * 0.3)
        
        importance_criterion = PriorityCriteria(
            name="importance",
            weight=0.4,
            value_function=importance_function,
            description="Task importance based on business value and alignment"
        )
        
        # Effort criterion (inverse of resource requirements)
        def effort_function(data):
            duration = data.get("estimated_duration", 1.0)
            resources = data.get("resource_requirements", {})
            
            # Calculate total resource cost
            total_cost = sum(resources.values()) + duration / 3600  # Convert to hours
            
            # Return inverse (lower effort = higher priority)
            max_cost = 100  # Assume max cost of 100 units
            return max(0.0, 1.0 - (total_cost / max_cost))
        
        effort_criterion = PriorityCriteria(
            name="effort",
            weight=0.2,
            value_function=effort_function,
            description="Task effort (inverse of resource requirements)"
        )
        
        # Dependency criterion
        def dependency_function(data):
            dependencies = data.get("dependencies", [])
            
            # Fewer dependencies = higher priority
            if not dependencies:
                return 1.0
            elif len(dependencies) <= 2:
                return 0.7
            elif len(dependencies) <= 5:
                return 0.4
            else:
                return 0.1
        
        dependency_criterion = PriorityCriteria(
            name="dependencies",
            weight=0.1,
            value_function=dependency_function,
            description="Task dependency complexity (fewer dependencies = higher priority)"
        )
        
        # Add all criteria
        self.priority_calculator.add_criterion(urgency_criterion)
        self.priority_calculator.add_criterion(importance_criterion)
        self.priority_calculator.add_criterion(effort_criterion)
        self.priority_calculator.add_criterion(dependency_criterion)
    
    def add_task(self, task: Task):
        """Add a task to the framework"""
        self.tasks[task.task_id] = task
        
        # Calculate initial priority
        priority_result = self.priority_calculator.calculate_priority(task)
        task.update_priority(priority_result["score"], priority_result["level"])
        
        # Insert into priority queue
        self._insert_into_queue(task)
        
        logging.info(f"Added task {task.task_id} with priority {task.priority_level.value} (score: {task.priority_score:.3f})")
    
    def update_task_priority(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Update priority for a specific task"""
        if task_id not in self.tasks:
            return None
        
        task = self.tasks[task_id]
        priority_result = self.priority_calculator.calculate_priority(task)
        
        old_score = task.priority_score
        old_level = task.priority_level
        
        task.update_priority(priority_result["score"], priority_result["level"])
        
        # Update position in queue
        self._update_queue_position(task)
        
        return {
            "task_id": task_id,
            "old_priority": {"score": old_score, "level": old_level.value},
            "new_priority": {"score": task.priority_score, "level": task.priority_level.value},
            "priority_result": priority_result
        }
    
    def recalculate_all_priorities(self) -> Dict[str, Any]:
        """Recalculate priorities for all tasks"""
        updates = []
        
        for task_id in self.tasks.keys():
            update_result = self.update_task_priority(task_id)
            if update_result:
                updates.append(update_result)
        
        self.last_recalculation = time.time()
        
        return {
            "recalculation_time": self.last_recalculation,
            "tasks_updated": len(updates),
            "updates": updates
        }
    
    def get_next_task(self, resource_constraints: Optional[Dict[str, float]] = None) -> Optional[Task]:
        """Get the next highest priority task"""
        # Check if recalculation is needed
        if time.time() - self.last_recalculation > self.recalculation_interval:
            self.recalculate_all_priorities()
        
        # Find highest priority task that meets resource constraints
        for task in self.priority_queue:
            if task.status != TaskStatus.PENDING:
                continue
            
            # Check resource constraints
            if resource_constraints:
                can_execute = True
                for resource, required in task.resource_requirements.items():
                    available = resource_constraints.get(resource, 0)
                    if required > available:
                        can_execute = False
                        break
                
                if not can_execute:
                    continue
            
            return task
        
        return None
    
    def _insert_into_queue(self, task: Task):
        """Insert task into priority queue maintaining order"""
        # Remove task if already in queue
        self.priority_queue = [t for t in self.priority_queue if t.task_id != task.task_id]
        
        # Insert in correct position (highest priority first)
        inserted = False
        for i, existing_task in enumerate(self.priority_queue):
            if task.priority_score > existing_task.priority_score:
                self.priority_queue.insert(i, task)
                inserted = True
                break
        
        if not inserted:
            self.priority_queue.append(task)
    
    def _update_queue_position(self, task: Task):
        """Update task position in priority queue"""
        self._insert_into_queue(task)
    
    def get_priority_statistics(self) -> Dict[str, Any]:
        """Get comprehensive priority statistics"""
        if not self.tasks:
            return {"total_tasks": 0}
        
        # Count tasks by priority level
        level_counts = {level.value: 0 for level in PriorityLevel}
        status_counts = {status.value: 0 for status in TaskStatus}
        
        total_score = 0.0
        scores = []
        
        for task in self.tasks.values():
            level_counts[task.priority_level.value] += 1
            status_counts[task.status.value] += 1
            total_score += task.priority_score
            scores.append(task.priority_score)
        
        avg_score = total_score / len(self.tasks)
        
        return {
            "total_tasks": len(self.tasks),
            "priority_distribution": level_counts,
            "status_distribution": status_counts,
            "average_priority_score": avg_score,
            "score_range": {"min": min(scores), "max": max(scores)} if scores else {},
            "queue_length": len(self.priority_queue),
            "last_recalculation": self.last_recalculation,
            "criterion_statistics": self.priority_calculator.get_criterion_statistics()
        }
```

### Pattern 2: Dynamic Priority Adjustment System

```python
class PriorityAdjustmentTrigger(Enum):
    TIME_BASED = "time_based"
    EVENT_BASED = "event_based"
    PERFORMANCE_BASED = "performance_based"
    RESOURCE_BASED = "resource_based"
    EXTERNAL_SIGNAL = "external_signal"

@dataclass
class PriorityAdjustmentRule:
    """Rule for automatic priority adjustments"""
    rule_id: str
    name: str
    trigger: PriorityAdjustmentTrigger
    condition: Callable[[Dict[str, Any]], bool]
    adjustment: Callable[[Task, Dict[str, Any]], Dict[str, Any]]
    active: bool = True
    created_at: float = field(default_factory=time.time)
    last_triggered: Optional[float] = None
    trigger_count: int = 0

class PriorityEvent:
    """Represents an event that may trigger priority adjustments"""
    
    def __init__(self, event_type: str, data: Dict[str, Any], timestamp: Optional[float] = None):
        self.event_type = event_type
        self.data = data
        self.timestamp = timestamp or time.time()
        self.processed = False

class DynamicPriorityAdjustmentSystem:
    """System for dynamic priority adjustments based on changing conditions"""
    
    def __init__(self, priority_framework: MultiCriteriaPriorityFramework):
        self.priority_framework = priority_framework
        self.adjustment_rules: Dict[str, PriorityAdjustmentRule] = {}
        self.event_queue: List[PriorityEvent] = []
        self.adjustment_history: List[Dict[str, Any]] = []
        self.monitoring_active = True
        
        # Setup default adjustment rules
        self._setup_default_rules()
    
    def _setup_default_rules(self):
        """Setup default priority adjustment rules"""
        
        # Deadline approaching rule
        def deadline_condition(context):
            task = context.get("task")
            if not task or not task.deadline:
                return False
            
            current_time = time.time()
            time_remaining = task.deadline - current_time
            duration = task.estimated_duration or 3600  # Default 1 hour
            
            return time_remaining <= duration * 1.5 and task.priority_level != PriorityLevel.CRITICAL
        
        def deadline_adjustment(task, context):
            # Boost priority for approaching deadlines
            boost_factor = 1.3
            new_score = min(1.0, task.priority_score * boost_factor)
            
            return {
                "score_adjustment": new_score - task.priority_score,
                "new_score": new_score,
                "reason": "Deadline approaching"
            }
        
        deadline_rule = PriorityAdjustmentRule(
            rule_id="deadline_boost",
            name="Deadline Approaching Boost",
            trigger=PriorityAdjustmentTrigger.TIME_BASED,
            condition=deadline_condition,
            adjustment=deadline_adjustment
        )
        
        # Resource availability rule
        def resource_condition(context):
            task = context.get("task")
            available_resources = context.get("available_resources", {})
            
            if not task or not available_resources:
                return False
            
            # Check if task requires resources that are now abundant
            for resource, required in task.resource_requirements.items():
                available = available_resources.get(resource, 0)
                if available > required * 3:  # Resource is abundant
                    return True
            
            return False
        
        def resource_adjustment(task, context):
            # Boost priority when resources are abundant
            boost_factor = 1.2
            new_score = min(1.0, task.priority_score * boost_factor)
            
            return {
                "score_adjustment": new_score - task.priority_score,
                "new_score": new_score,
                "reason": "Abundant resources available"
            }
        
        resource_rule = PriorityAdjustmentRule(
            rule_id="resource_boost",
            name="Resource Availability Boost",
            trigger=PriorityAdjustmentTrigger.RESOURCE_BASED,
            condition=resource_condition,
            adjustment=resource_adjustment
        )
        
        # Performance degradation rule
        def performance_condition(context):
            system_performance = context.get("system_performance", {})
            cpu_usage = system_performance.get("cpu_usage", 0)
            memory_usage = system_performance.get("memory_usage", 0)
            
            # Reduce priority for resource-intensive tasks when system is under load
            return cpu_usage > 0.8 or memory_usage > 0.8
        
        def performance_adjustment(task, context):
            # Reduce priority for resource-intensive tasks
            total_resources = sum(task.resource_requirements.values())
            if total_resources > 10:  # High resource task
                reduction_factor = 0.8
                new_score = task.priority_score * reduction_factor
                
                return {
                    "score_adjustment": new_score - task.priority_score,
                    "new_score": new_score,
                    "reason": "System under high load"
                }
            
            return {"score_adjustment": 0, "new_score": task.priority_score, "reason": "No adjustment needed"}
        
        performance_rule = PriorityAdjustmentRule(
            rule_id="performance_throttle",
            name="Performance-Based Throttling",
            trigger=PriorityAdjustmentTrigger.PERFORMANCE_BASED,
            condition=performance_condition,
            adjustment=performance_adjustment
        )
        
        # Add rules
        self.add_adjustment_rule(deadline_rule)
        self.add_adjustment_rule(resource_rule)
        self.add_adjustment_rule(performance_rule)
    
    def add_adjustment_rule(self, rule: PriorityAdjustmentRule):
        """Add a priority adjustment rule"""
        self.adjustment_rules[rule.rule_id] = rule
        logging.info(f"Added priority adjustment rule: {rule.name}")
    
    def process_event(self, event: PriorityEvent):
        """Process an event that may trigger priority adjustments"""
        self.event_queue.append(event)
        
        if self.monitoring_active:
            self._process_event_queue()
    
    def _process_event_queue(self):
        """Process all pending events"""
        for event in self.event_queue:
            if event.processed:
                continue
            
            self._handle_event(event)
            event.processed = True
        
        # Clean up processed events
        self.event_queue = [e for e in self.event_queue if not e.processed]
    
    def _handle_event(self, event: PriorityEvent):
        """Handle a specific event"""
        context = {
            "event": event,
            "current_time": time.time(),
            **event.data
        }
        
        # Check all tasks for potential adjustments
        for task in self.priority_framework.tasks.values():
            if task.status not in [TaskStatus.PENDING, TaskStatus.IN_PROGRESS]:
                continue
            
            task_context = {**context, "task": task}
            
            # Check each adjustment rule
            for rule in self.adjustment_rules.values():
                if not rule.active:
                    continue
                
                try:
                    if rule.condition(task_context):
                        adjustment = rule.adjustment(task, task_context)
                        self._apply_adjustment(task, rule, adjustment, event)
                        
                        rule.last_triggered = time.time()
                        rule.trigger_count += 1
                        
                except Exception as e:
                    logging.error(f"Error processing adjustment rule {rule.rule_id}: {e}")
    
    def _apply_adjustment(self, task: Task, rule: PriorityAdjustmentRule, 
                        adjustment: Dict[str, Any], event: PriorityEvent):
        """Apply priority adjustment to a task"""
        old_score = task.priority_score
        old_level = task.priority_level
        
        new_score = adjustment.get("new_score", task.priority_score)
        new_level = self.priority_framework.priority_calculator._score_to_level(new_score)
        
        task.update_priority(new_score, new_level)
        
        # Update queue position
        self.priority_framework._update_queue_position(task)
        
        # Record adjustment
        adjustment_record = {
            "timestamp": time.time(),
            "task_id": task.task_id,
            "rule_id": rule.rule_id,
            "rule_name": rule.name,
            "event_type": event.event_type,
            "old_priority": {"score": old_score, "level": old_level.value},
            "new_priority": {"score": new_score, "level": new_level.value},
            "adjustment_details": adjustment,
            "trigger": rule.trigger.value
        }
        
        self.adjustment_history.append(adjustment_record)
        
        logging.info(f"Applied priority adjustment to task {task.task_id}: {old_level.value} -> {new_level.value} (rule: {rule.name})")
    
    def monitor_system_conditions(self, system_data: Dict[str, Any]):
        """Monitor system conditions and trigger adjustments"""
        # Create system condition event
        condition_event = PriorityEvent(
            event_type="system_condition",
            data=system_data
        )
        
        self.process_event(condition_event)
    
    def get_adjustment_statistics(self) -> Dict[str, Any]:
        """Get statistics about priority adjustments"""
        if not self.adjustment_history:
            return {"total_adjustments": 0}
        
        # Count adjustments by rule
        rule_counts = {}
        trigger_counts = {}
        
        for adjustment in self.adjustment_history:
            rule_id = adjustment["rule_id"]
            trigger = adjustment["trigger"]
            
            rule_counts[rule_id] = rule_counts.get(rule_id, 0) + 1
            trigger_counts[trigger] = trigger_counts.get(trigger, 0) + 1
        
        # Recent adjustments (last hour)
        recent_time = time.time() - 3600
        recent_adjustments = [a for a in self.adjustment_history if a["timestamp"] > recent_time]
        
        return {
            "total_adjustments": len(self.adjustment_history),
            "recent_adjustments": len(recent_adjustments),
            "adjustments_by_rule": rule_counts,
            "adjustments_by_trigger": trigger_counts,
            "active_rules": len([r for r in self.adjustment_rules.values() if r.active]),
            "total_rules": len(self.adjustment_rules)
        }
```

### Pattern 3: Adaptive Priority Learning System

```python
class PriorityLearningMetric(Enum):
    COMPLETION_TIME = "completion_time"
    SUCCESS_RATE = "success_rate"
    RESOURCE_EFFICIENCY = "resource_efficiency"
    STAKEHOLDER_SATISFACTION = "stakeholder_satisfaction"
    DEADLINE_ADHERENCE = "deadline_adherence"

@dataclass
class PriorityOutcome:
    """Represents the outcome of a prioritized task"""
    task_id: str
    predicted_priority: float
    actual_performance: Dict[str, float]
    completion_time: float
    resource_usage: Dict[str, float]
    success: bool
    stakeholder_feedback: Optional[float] = None
    timestamp: float = field(default_factory=time.time)

class PriorityLearningEngine:
    """Engine for learning and improving priority decisions"""
    
    def __init__(self):
        self.outcomes: List[PriorityOutcome] = []
        self.learning_metrics: Dict[str, float] = {}
        self.criterion_performance: Dict[str, Dict[str, float]] = {}
        self.learning_rate = 0.1
        self.min_samples = 10
        
    def record_outcome(self, outcome: PriorityOutcome):
        """Record the outcome of a prioritized task"""
        self.outcomes.append(outcome)
        self._update_learning_metrics(outcome)
        
        logging.info(f"Recorded outcome for task {outcome.task_id}: success={outcome.success}")
    
    def _update_learning_metrics(self, outcome: PriorityOutcome):
        """Update learning metrics based on new outcome"""
        # Calculate prediction accuracy
        if len(self.outcomes) >= self.min_samples:
            recent_outcomes = self.outcomes[-self.min_samples:]
            
            # Success rate correlation with priority
            high_priority_tasks = [o for o in recent_outcomes if o.predicted_priority > 0.7]
            low_priority_tasks = [o for o in recent_outcomes if o.predicted_priority < 0.3]
            
            if high_priority_tasks and low_priority_tasks:
                high_success_rate = sum(1 for o in high_priority_tasks if o.success) / len(high_priority_tasks)
                low_success_rate = sum(1 for o in low_priority_tasks if o.success) / len(low_priority_tasks)
                
                self.learning_metrics["priority_success_correlation"] = high_success_rate - low_success_rate
            
            # Average completion time by priority
            completion_times = [(o.predicted_priority, o.completion_time) for o in recent_outcomes if o.success]
            if completion_times:
                avg_completion = sum(ct for _, ct in completion_times) / len(completion_times)
                self.learning_metrics["average_completion_time"] = avg_completion
    
    def analyze_criterion_effectiveness(self, criterion_name: str, 
                                     criterion_values: List[float]) -> Dict[str, float]:
        """Analyze the effectiveness of a specific priority criterion"""
        if len(self.outcomes) < self.min_samples or len(criterion_values) != len(self.outcomes):
            return {}
        
        # Correlate criterion values with outcomes
        correlations = {}
        
        # Success rate correlation
        success_values = [1.0 if o.success else 0.0 for o in self.outcomes]
        correlation = self._calculate_correlation(criterion_values, success_values)
        correlations["success_correlation"] = correlation
        
        # Completion time correlation (negative is better)
        completion_times = [o.completion_time for o in self.outcomes if o.success]
        if len(completion_times) == len(criterion_values):
            time_correlation = self._calculate_correlation(criterion_values, completion_times)
            correlations["completion_time_correlation"] = -time_correlation  # Negative because faster is better
        
        # Resource efficiency correlation
        resource_efficiencies = []
        for outcome in self.outcomes:
            if outcome.success and outcome.resource_usage:
                total_used = sum(outcome.resource_usage.values())
                efficiency = 1.0 / (total_used + 1)  # Higher efficiency for lower resource usage
                resource_efficiencies.append(efficiency)
        
        if len(resource_efficiencies) == len(criterion_values):
            efficiency_correlation = self._calculate_correlation(criterion_values, resource_efficiencies)
            correlations["resource_efficiency_correlation"] = efficiency_correlation
        
        self.criterion_performance[criterion_name] = correlations
        return correlations
    
    def _calculate_correlation(self, x: List[float], y: List[float]) -> float:
        """Calculate Pearson correlation coefficient"""
        if len(x) != len(y) or len(x) < 2:
            return 0.0
        
        n = len(x)
        sum_x = sum(x)
        sum_y = sum(y)
        sum_xy = sum(x[i] * y[i] for i in range(n))
        sum_x2 = sum(x[i] ** 2 for i in range(n))
        sum_y2 = sum(y[i] ** 2 for i in range(n))
        
        numerator = n * sum_xy - sum_x * sum_y
        denominator = math.sqrt((n * sum_x2 - sum_x ** 2) * (n * sum_y2 - sum_y ** 2))
        
        if denominator == 0:
            return 0.0
        
        return numerator / denominator
    
    def suggest_criterion_adjustments(self) -> Dict[str, Dict[str, float]]:
        """Suggest adjustments to criterion weights based on learning"""
        suggestions = {}
        
        for criterion_name, performance in self.criterion_performance.items():
            if not performance:
                continue
            
            # Calculate overall effectiveness score
            success_corr = performance.get("success_correlation", 0)
            time_corr = performance.get("completion_time_correlation", 0)
            efficiency_corr = performance.get("resource_efficiency_correlation", 0)
            
            overall_effectiveness = (success_corr + time_corr + efficiency_corr) / 3
            
            # Suggest weight adjustment
            if overall_effectiveness > 0.3:
                weight_adjustment = min(0.2, overall_effectiveness * self.learning_rate)
                suggestion = "increase"
            elif overall_effectiveness < -0.3:
                weight_adjustment = max(-0.2, overall_effectiveness * self.learning_rate)
                suggestion = "decrease"
            else:
                weight_adjustment = 0.0
                suggestion = "maintain"
            
            suggestions[criterion_name] = {
                "current_effectiveness": overall_effectiveness,
                "suggested_weight_change": weight_adjustment,
                "suggestion": suggestion,
                "confidence": min(1.0, len(self.outcomes) / 50)  # Higher confidence with more data
            }
        
        return suggestions
    
    def get_learning_summary(self) -> Dict[str, Any]:
        """Get comprehensive learning summary"""
        if not self.outcomes:
            return {"total_outcomes": 0}
        
        # Overall statistics
        total_outcomes = len(self.outcomes)
        successful_outcomes = sum(1 for o in self.outcomes if o.success)
        success_rate = successful_outcomes / total_outcomes
        
        # Recent performance (last 20 outcomes)
        recent_outcomes = self.outcomes[-20:] if len(self.outcomes) >= 20 else self.outcomes
        recent_success_rate = sum(1 for o in recent_outcomes if o.success) / len(recent_outcomes)
        
        # Average metrics
        avg_completion_time = sum(o.completion_time for o in self.outcomes if o.success) / max(1, successful_outcomes)
        
        return {
            "total_outcomes": total_outcomes,
            "overall_success_rate": success_rate,
            "recent_success_rate": recent_success_rate,
            "average_completion_time": avg_completion_time,
            "learning_metrics": self.learning_metrics,
            "criterion_performance": self.criterion_performance,
            "data_quality": {
                "sufficient_data": total_outcomes >= self.min_samples,
                "learning_confidence": min(1.0, total_outcomes / 100)
            }
        }

class AdaptivePriorityLearningSystem:
    """System that learns and adapts priority decisions based on outcomes"""
    
    def __init__(self, priority_framework: MultiCriteriaPriorityFramework):
        self.priority_framework = priority_framework
        self.learning_engine = PriorityLearningEngine()
        self.adaptation_enabled = True
        self.adaptation_threshold = 0.1  # Minimum effectiveness change to trigger adaptation
        self.last_adaptation = time.time()
        self.adaptation_interval = 86400  # 24 hours
        
    def record_task_outcome(self, task_id: str, performance_data: Dict[str, Any]):
        """Record the outcome of a completed task"""
        if task_id not in self.priority_framework.tasks:
            logging.warning(f"Task {task_id} not found for outcome recording")
            return
        
        task = self.priority_framework.tasks[task_id]
        
        outcome = PriorityOutcome(
            task_id=task_id,
            predicted_priority=task.priority_score,
            actual_performance=performance_data.get("performance_metrics", {}),
            completion_time=performance_data.get("completion_time", 0),
            resource_usage=performance_data.get("resource_usage", {}),
            success=performance_data.get("success", False),
            stakeholder_feedback=performance_data.get("stakeholder_feedback")
        )
        
        self.learning_engine.record_outcome(outcome)
        
        # Check if adaptation is needed
        if self.adaptation_enabled and self._should_adapt():
            self._perform_adaptation()
    
    def _should_adapt(self) -> bool:
        """Determine if priority criteria should be adapted"""
        # Check time-based adaptation
        if time.time() - self.last_adaptation < self.adaptation_interval:
            return False
        
        # Check if we have sufficient data
        if len(self.learning_engine.outcomes) < self.learning_engine.min_samples:
            return False
        
        # Check if recent performance suggests adaptation is needed
        recent_outcomes = self.learning_engine.outcomes[-10:]
        recent_success_rate = sum(1 for o in recent_outcomes if o.success) / len(recent_outcomes)
        
        # Adapt if success rate is below threshold
        return recent_success_rate < 0.7
    
    def _perform_adaptation(self):
        """Perform adaptation of priority criteria"""
        logging.info("Performing priority criteria adaptation")
        
        # Get criterion adjustment suggestions
        suggestions = self.learning_engine.suggest_criterion_adjustments()
        
        adaptations_made = 0
        
        for criterion_name, suggestion in suggestions.items():
            if criterion_name not in self.priority_framework.priority_calculator.criteria:
                continue
            
            criterion = self.priority_framework.priority_calculator.criteria[criterion_name]
            suggested_change = suggestion["suggested_weight_change"]
            confidence = suggestion["confidence"]
            
            # Apply adaptation if confidence is high enough and change is significant
            if confidence > 0.5 and abs(suggested_change) > self.adaptation_threshold:
                old_weight = criterion.weight
                new_weight = max(0.01, min(1.0, old_weight + suggested_change))
                
                criterion.weight = new_weight
                adaptations_made += 1
                
                logging.info(f"Adapted criterion {criterion_name}: weight {old_weight:.3f} -> {new_weight:.3f}")
        
        if adaptations_made > 0:
            # Recalculate all task priorities with new weights
            self.priority_framework.recalculate_all_priorities()
        
        self.last_adaptation = time.time()
        
        return {
            "adaptations_made": adaptations_made,
            "suggestions_applied": suggestions,
            "timestamp": self.last_adaptation
        }
    
    def force_adaptation(self) -> Dict[str, Any]:
        """Force immediate adaptation regardless of timing"""
        return self._perform_adaptation()
    
    def get_adaptation_status(self) -> Dict[str, Any]:
        """Get current adaptation status and recommendations"""
        suggestions = self.learning_engine.suggest_criterion_adjustments()
        learning_summary = self.learning_engine.get_learning_summary()
        
        return {
            "adaptation_enabled": self.adaptation_enabled,
            "last_adaptation": self.last_adaptation,
            "next_adaptation_due": self.last_adaptation + self.adaptation_interval,
            "should_adapt_now": self._should_adapt(),
            "current_suggestions": suggestions,
            "learning_summary": learning_summary
        }
```

## Practical Use Cases

### Use Case 1: Project Management System

```python
class ProjectTask(Task):
    """Extended task class for project management"""
    
    def __init__(self, task_id: str, name: str, description: str, 
                 project_id: str, assignee: str, **kwargs):
        super().__init__(task_id, name, description, **kwargs)
        self.project_id = project_id
        self.assignee = assignee
        self.story_points = kwargs.get('story_points', 1)
        self.sprint_id = kwargs.get('sprint_id')
        self.task_type = kwargs.get('task_type', 'feature')

class ProjectManagementPrioritySystem:
    """Priority system for project management workflows"""
    
    def __init__(self):
        self.priority_framework = MultiCriteriaPriorityFramework()
        self.adjustment_system = DynamicPriorityAdjustmentSystem(self.priority_framework)
        self.learning_system = AdaptivePriorityLearningSystem(self.priority_framework)
        
        # Setup project-specific criteria
        self._setup_project_criteria()
        self._setup_project_rules()
    
    def _setup_project_criteria(self):
        """Setup project management specific criteria"""
        
        # Sprint deadline criterion
        def sprint_deadline_function(data):
            metadata = data.get("metadata", {})
            sprint_end = metadata.get("sprint_end_date")
            
            if not sprint_end:
                return 0.5
            
            current_time = data["current_time"]
            days_remaining = (sprint_end - current_time) / 86400  # Convert to days
            
            if days_remaining <= 1:
                return 1.0
            elif days_remaining <= 3:
                return 0.8
            elif days_remaining <= 7:
                return 0.6
            else:
                return 0.3
        
        sprint_criterion = PriorityCriteria(
            name="sprint_deadline",
            weight=0.25,
            value_function=sprint_deadline_function,
            description="Priority based on sprint deadline proximity"
        )
        
        # Story points (complexity) criterion
        def story_points_function(data):
            metadata = data.get("metadata", {})
            story_points = metadata.get("story_points", 1)
            
            # Prefer smaller tasks (easier to complete)
            if story_points <= 1:
                return 1.0
            elif story_points <= 3:
                return 0.8
            elif story_points <= 5:
                return 0.6
            elif story_points <= 8:
                return 0.4
            else:
                return 0.2
        
        story_points_criterion = PriorityCriteria(
            name="story_points",
            weight=0.15,
            value_function=story_points_function,
            description="Priority based on task complexity (story points)"
        )
        
        # Stakeholder priority criterion
        def stakeholder_function(data):
            metadata = data.get("metadata", {})
            return metadata.get("stakeholder_priority", 0.5)
        
        stakeholder_criterion = PriorityCriteria(
            name="stakeholder_priority",
            weight=0.3,
            value_function=stakeholder_function,
            description="Priority set by stakeholders"
        )
        
        # Blocker resolution criterion
        def blocker_function(data):
            metadata = data.get("metadata", {})
            task_type = metadata.get("task_type", "feature")
            blocks_others = metadata.get("blocks_other_tasks", False)
            
            if task_type == "blocker" or blocks_others:
                return 1.0
            elif task_type == "bug":
                severity = metadata.get("bug_severity", "medium")
                if severity == "critical":
                    return 0.9
                elif severity == "high":
                    return 0.7
                else:
                    return 0.5
            else:
                return 0.3
        
        blocker_criterion = PriorityCriteria(
            name="blocker_resolution",
            weight=0.3,
            value_function=blocker_function,
            description="Priority for tasks that block others or fix critical issues"
        )
        
        # Add criteria to framework
        self.priority_framework.priority_calculator.add_criterion(sprint_criterion)
        self.priority_framework.priority_calculator.add_criterion(story_points_criterion)
        self.priority_framework.priority_calculator.add_criterion(stakeholder_criterion)
        self.priority_framework.priority_calculator.add_criterion(blocker_criterion)
    
    def _setup_project_rules(self):
        """Setup project-specific adjustment rules"""
        
        # Sprint burndown rule
        def burndown_condition(context):
            sprint_data = context.get("sprint_data", {})
            days_remaining = sprint_data.get("days_remaining", 0)
            work_remaining = sprint_data.get("work_remaining", 0)
            
            # If behind schedule, boost high-value tasks
            if days_remaining > 0:
                work_per_day_needed = work_remaining / days_remaining
                historical_velocity = sprint_data.get("historical_velocity", work_per_day_needed)
                
                return work_per_day_needed > historical_velocity * 1.2
            
            return False
        
        def burndown_adjustment(task, context):
            metadata = task.metadata
            stakeholder_priority = metadata.get("stakeholder_priority", 0.5)
            
            if stakeholder_priority > 0.7:  # High stakeholder priority
                boost_factor = 1.4
                new_score = min(1.0, task.priority_score * boost_factor)
                
                return {
                    "score_adjustment": new_score - task.priority_score,
                    "new_score": new_score,
                    "reason": "Sprint behind schedule - boosting high-value tasks"
                }
            
            return {"score_adjustment": 0, "new_score": task.priority_score, "reason": "No adjustment needed"}
        
        burndown_rule = PriorityAdjustmentRule(
            rule_id="sprint_burndown",
            name="Sprint Burndown Adjustment",
            trigger=PriorityAdjustmentTrigger.EVENT_BASED,
            condition=burndown_condition,
            adjustment=burndown_adjustment
        )
        
        self.adjustment_system.add_adjustment_rule(burndown_rule)
    
    def add_project_task(self, project_task: ProjectTask):
        """Add a project task with enhanced metadata"""
        # Enhance metadata with project-specific information
        project_task.metadata.update({
            "project_id": project_task.project_id,
            "assignee": project_task.assignee,
            "story_points": project_task.story_points,
            "sprint_id": project_task.sprint_id,
            "task_type": project_task.task_type
        })
        
        self.priority_framework.add_task(project_task)
    
    def update_sprint_status(self, sprint_data: Dict[str, Any]):
        """Update sprint status and trigger priority adjustments"""
        event = PriorityEvent(
            event_type="sprint_update",
            data={"sprint_data": sprint_data}
        )
        
        self.adjustment_system.process_event(event)
    
    def complete_task(self, task_id: str, completion_data: Dict[str, Any]):
        """Mark task as complete and record outcome for learning"""
        if task_id in self.priority_framework.tasks:
            task = self.priority_framework.tasks[task_id]
            task.status = TaskStatus.COMPLETED
            
            # Record outcome for learning
            self.learning_system.record_task_outcome(task_id, completion_data)
    
    def get_sprint_dashboard(self) -> Dict[str, Any]:
        """Get comprehensive sprint dashboard data"""
        priority_stats = self.priority_framework.get_priority_statistics()
        adjustment_stats = self.adjustment_system.get_adjustment_statistics()
        learning_status = self.learning_system.get_adaptation_status()
        
        # Calculate sprint-specific metrics
        pending_tasks = [t for t in self.priority_framework.tasks.values() 
                        if t.status == TaskStatus.PENDING]
        
        total_story_points = sum(t.metadata.get("story_points", 1) for t in pending_tasks)
        
        return {
            "priority_statistics": priority_stats,
            "adjustment_statistics": adjustment_stats,
            "learning_status": learning_status,
            "sprint_metrics": {
                "pending_tasks": len(pending_tasks),
                "total_story_points_remaining": total_story_points,
                "high_priority_tasks": len([t for t in pending_tasks if t.priority_level == PriorityLevel.HIGH]),
                "critical_tasks": len([t for t in pending_tasks if t.priority_level == PriorityLevel.CRITICAL])
            }
        }
```

### Use Case 2: Customer Support Ticket System

```python
class SupportTicket(Task):
    """Support ticket with customer service specific attributes"""
    
    def __init__(self, task_id: str, name: str, description: str,
                 customer_tier: str, issue_type: str, **kwargs):
        super().__init__(task_id, name, description, **kwargs)
        self.customer_tier = customer_tier
        self.issue_type = issue_type
        self.escalation_level = kwargs.get('escalation_level', 0)
        self.customer_satisfaction = kwargs.get('customer_satisfaction')

class CustomerSupportPrioritySystem:
    """Priority system for customer support operations"""
    
    def __init__(self):
        self.priority_framework = MultiCriteriaPriorityFramework()
        self.adjustment_system = DynamicPriorityAdjustmentSystem(self.priority_framework)
        self.learning_system = AdaptivePriorityLearningSystem(self.priority_framework)
        
        self._setup_support_criteria()
        self._setup_support_rules()
    
    def _setup_support_criteria(self):
        """Setup customer support specific criteria"""
        
        # Customer tier criterion
        def customer_tier_function(data):
            metadata = data.get("metadata", {})
            tier = metadata.get("customer_tier", "standard")
            
            tier_priorities = {
                "enterprise": 1.0,
                "premium": 0.8,
                "standard": 0.5,
                "free": 0.2
            }
            
            return tier_priorities.get(tier, 0.5)
        
        customer_tier_criterion = PriorityCriteria(
            name="customer_tier",
            weight=0.3,
            value_function=customer_tier_function,
            description="Priority based on customer subscription tier"
        )
        
        # Issue severity criterion
        def issue_severity_function(data):
            metadata = data.get("metadata", {})
            issue_type = metadata.get("issue_type", "general")
            escalation_level = metadata.get("escalation_level", 0)
            
            base_severity = {
                "outage": 1.0,
                "security": 0.95,
                "data_loss": 0.9,
                "performance": 0.7,
                "bug": 0.6,
                "feature_request": 0.3,
                "general": 0.4
            }.get(issue_type, 0.4)
            
            # Escalation multiplier
            escalation_multiplier = 1.0 + (escalation_level * 0.2)
            
            return min(1.0, base_severity * escalation_multiplier)
        
        issue_severity_criterion = PriorityCriteria(
            name="issue_severity",
            weight=0.4,
            value_function=issue_severity_function,
            description="Priority based on issue type and escalation level"
        )
        
        # Response time SLA criterion
        def sla_function(data):
            metadata = data.get("metadata", {})
            customer_tier = metadata.get("customer_tier", "standard")
            created_at = data.get("created_at", time.time())
            current_time = data.get("current_time", time.time())
            
            # SLA response times (in seconds)
            sla_times = {
                "enterprise": 3600,    # 1 hour
                "premium": 7200,       # 2 hours
                "standard": 14400,     # 4 hours
                "free": 86400          # 24 hours
            }
            
            sla_time = sla_times.get(customer_tier, 14400)
            elapsed_time = current_time - created_at
            
            if elapsed_time >= sla_time:
                return 1.0  # SLA breached
            elif elapsed_time >= sla_time * 0.8:
                return 0.8  # Approaching SLA breach
            elif elapsed_time >= sla_time * 0.5:
                return 0.6  # Half way to SLA
            else:
                return 0.3  # Well within SLA
        
        sla_criterion = PriorityCriteria(
            name="sla_urgency",
            weight=0.3,
            value_function=sla_function,
            description="Priority based on SLA response time requirements"
        )
        
        # Add criteria
        self.priority_framework.priority_calculator.add_criterion(customer_tier_criterion)
        self.priority_framework.priority_calculator.add_criterion(issue_severity_criterion)
        self.priority_framework.priority_calculator.add_criterion(sla_criterion)
    
    def _setup_support_rules(self):
        """Setup support-specific adjustment rules"""
        
        # Escalation rule
        def escalation_condition(context):
            event = context.get("event")
            return event and event.event_type == "ticket_escalated"
        
        def escalation_adjustment(task, context):
            # Significant boost for escalated tickets
            boost_factor = 1.5
            new_score = min(1.0, task.priority_score * boost_factor)
            
            return {
                "score_adjustment": new_score - task.priority_score,
                "new_score": new_score,
                "reason": "Ticket escalated by customer or manager"
            }
        
        escalation_rule = PriorityAdjustmentRule(
            rule_id="ticket_escalation",
            name="Ticket Escalation Boost",
            trigger=PriorityAdjustmentTrigger.EVENT_BASED,
            condition=escalation_condition,
            adjustment=escalation_adjustment
        )
        
        self.adjustment_system.add_adjustment_rule(escalation_rule)
    
    def add_support_ticket(self, ticket: SupportTicket):
        """Add a support ticket with enhanced metadata"""
        ticket.metadata.update({
            "customer_tier": ticket.customer_tier,
            "issue_type": ticket.issue_type,
            "escalation_level": ticket.escalation_level,
            "customer_satisfaction": ticket.customer_satisfaction
        })
        
        self.priority_framework.add_task(ticket)
    
    def escalate_ticket(self, ticket_id: str, escalation_reason: str):
        """Escalate a support ticket"""
        if ticket_id in self.priority_framework.tasks:
            ticket = self.priority_framework.tasks[ticket_id]
            ticket.escalation_level += 1
            ticket.metadata["escalation_level"] = ticket.escalation_level
            ticket.metadata["escalation_reason"] = escalation_reason
            
            # Trigger escalation event
            escalation_event = PriorityEvent(
                event_type="ticket_escalated",
                data={"ticket_id": ticket_id, "reason": escalation_reason}
            )
            
            self.adjustment_system.process_event(escalation_event)
    
    def resolve_ticket(self, ticket_id: str, resolution_data: Dict[str, Any]):
        """Resolve a support ticket and record outcome"""
        if ticket_id in self.priority_framework.tasks:
            ticket = self.priority_framework.tasks[ticket_id]
            ticket.status = TaskStatus.COMPLETED
            
            # Record outcome for learning
            self.learning_system.record_task_outcome(ticket_id, resolution_data)
    
    def get_support_dashboard(self) -> Dict[str, Any]:
        """Get comprehensive support dashboard"""
        priority_stats = self.priority_framework.get_priority_statistics()
        
        # Support-specific metrics
        open_tickets = [t for t in self.priority_framework.tasks.values() 
                       if t.status in [TaskStatus.PENDING, TaskStatus.IN_PROGRESS]]
        
        # SLA breach analysis
        current_time = time.time()
        sla_breaches = 0
        approaching_sla = 0
        
        for ticket in open_tickets:
            customer_tier = ticket.metadata.get("customer_tier", "standard")
            sla_times = {
                "enterprise": 3600,
                "premium": 7200,
                "standard": 14400,
                "free": 86400
            }
            
            sla_time = sla_times.get(customer_tier, 14400)
            elapsed_time = current_time - ticket.created_at
            
            if elapsed_time >= sla_time:
                sla_breaches += 1
            elif elapsed_time >= sla_time * 0.8:
                approaching_sla += 1
        
        return {
            "priority_statistics": priority_stats,
            "support_metrics": {
                "open_tickets": len(open_tickets),
                "sla_breaches": sla_breaches,
                "approaching_sla": approaching_sla,
                "escalated_tickets": len([t for t in open_tickets if t.metadata.get("escalation_level", 0) > 0]),
                "critical_tickets": len([t for t in open_tickets if t.priority_level == PriorityLevel.CRITICAL])
            }
        }
```

## Advanced Techniques

### Hierarchical Priority Management

```python
class PriorityHierarchy:
    """Manages hierarchical priority structures with parent-child relationships"""
    
    def __init__(self):
        self.hierarchy: Dict[str, List[str]] = {}  # parent_id -> [child_ids]
        self.parent_map: Dict[str, str] = {}  # child_id -> parent_id
        self.priority_inheritance_rules: Dict[str, Callable] = {}
        
    def add_hierarchy_level(self, parent_id: str, child_ids: List[str]):
        """Add a hierarchy level"""
        self.hierarchy[parent_id] = child_ids
        for child_id in child_ids:
            self.parent_map[child_id] = parent_id
    
    def calculate_inherited_priority(self, task_id: str, base_priority: float) -> float:
        """Calculate priority considering hierarchical inheritance"""
        if task_id not in self.parent_map:
            return base_priority
        
        parent_id = self.parent_map[task_id]
        
        # Apply inheritance rules
        if parent_id in self.priority_inheritance_rules:
            inheritance_func = self.priority_inheritance_rules[parent_id]
            return inheritance_func(base_priority, parent_id, task_id)
        
        # Default inheritance: boost child priority based on parent importance
        parent_boost = 0.1  # 10% boost from parent
        return min(1.0, base_priority + parent_boost)

class MultiObjectivePriorityOptimizer:
    """Optimizes priorities across multiple competing objectives"""
    
    def __init__(self):
        self.objectives: Dict[str, Dict[str, Any]] = {}
        self.pareto_solutions: List[Dict[str, Any]] = []
        
    def add_objective(self, name: str, weight: float, maximize: bool = True):
        """Add an optimization objective"""
        self.objectives[name] = {
            "weight": weight,
            "maximize": maximize,
            "values": []
        }
    
    def evaluate_pareto_frontier(self, task_priorities: Dict[str, float]) -> List[Dict[str, Any]]:
        """Find Pareto-optimal priority configurations"""
        solutions = []
        
        # Generate multiple priority configurations
        for i in range(100):  # Sample 100 configurations
            config = self._generate_priority_configuration(task_priorities)
            objective_values = self._evaluate_objectives(config)
            
            solutions.append({
                "configuration": config,
                "objectives": objective_values,
                "dominated": False
            })
        
        # Find Pareto frontier
        for i, solution_a in enumerate(solutions):
            for j, solution_b in enumerate(solutions):
                if i != j and self._dominates(solution_b, solution_a):
                    solution_a["dominated"] = True
                    break
        
        pareto_solutions = [s for s in solutions if not s["dominated"]]
        self.pareto_solutions = pareto_solutions
        
        return pareto_solutions
    
    def _generate_priority_configuration(self, base_priorities: Dict[str, float]) -> Dict[str, float]:
        """Generate a priority configuration with random variations"""
        import random
        
        config = {}
        for task_id, base_priority in base_priorities.items():
            # Add random variation (±20%)
            variation = random.uniform(-0.2, 0.2)
            new_priority = max(0.0, min(1.0, base_priority + variation))
            config[task_id] = new_priority
        
        return config
    
    def _evaluate_objectives(self, config: Dict[str, float]) -> Dict[str, float]:
        """Evaluate all objectives for a given configuration"""
        # Placeholder implementation - would be customized based on specific objectives
        return {
            "throughput": sum(config.values()) / len(config),
            "fairness": 1.0 - (max(config.values()) - min(config.values())),
            "urgency_satisfaction": sum(p for p in config.values() if p > 0.7) / len(config)
        }
    
    def _dominates(self, solution_a: Dict[str, Any], solution_b: Dict[str, Any]) -> bool:
        """Check if solution A dominates solution B (Pareto dominance)"""
        objectives_a = solution_a["objectives"]
        objectives_b = solution_b["objectives"]
        
        better_in_all = True
        better_in_at_least_one = False
        
        for obj_name, obj_config in self.objectives.items():
            value_a = objectives_a.get(obj_name, 0)
            value_b = objectives_b.get(obj_name, 0)
            
            if obj_config["maximize"]:
                if value_a < value_b:
                    better_in_all = False
                elif value_a > value_b:
                    better_in_at_least_one = True
            else:  # minimize
                if value_a > value_b:
                    better_in_all = False
                elif value_a < value_b:
                    better_in_at_least_one = True
        
        return better_in_all and better_in_at_least_one
```

### Distributed Priority Consensus

```python
class DistributedPriorityConsensus:
    """Manages priority consensus across distributed agents"""
    
    def __init__(self, agent_id: str):
        self.agent_id = agent_id
        self.peer_agents: Dict[str, Dict[str, Any]] = {}
        self.consensus_threshold = 0.7
        self.priority_proposals: Dict[str, Dict[str, float]] = {}  # task_id -> {agent_id -> priority}
        
    def propose_priority(self, task_id: str, priority: float):
        """Propose a priority for a task"""
        if task_id not in self.priority_proposals:
            self.priority_proposals[task_id] = {}
        
        self.priority_proposals[task_id][self.agent_id] = priority
    
    def receive_priority_proposal(self, task_id: str, agent_id: str, priority: float):
        """Receive a priority proposal from another agent"""
        if task_id not in self.priority_proposals:
            self.priority_proposals[task_id] = {}
        
        self.priority_proposals[task_id][agent_id] = priority
    
    def calculate_consensus_priority(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Calculate consensus priority using weighted voting"""
        if task_id not in self.priority_proposals:
            return None
        
        proposals = self.priority_proposals[task_id]
        
        if len(proposals) < 2:
            return None
        
        # Calculate weighted average (equal weights for simplicity)
        total_weight = len(proposals)
        weighted_sum = sum(proposals.values())
        consensus_priority = weighted_sum / total_weight
        
        # Calculate agreement level
        priorities = list(proposals.values())
        mean_priority = sum(priorities) / len(priorities)
        variance = sum((p - mean_priority) ** 2 for p in priorities) / len(priorities)
        agreement_level = max(0.0, 1.0 - variance)
        
        # Check if consensus is reached
        consensus_reached = agreement_level >= self.consensus_threshold
        
        return {
            "task_id": task_id,
            "consensus_priority": consensus_priority,
            "agreement_level": agreement_level,
            "consensus_reached": consensus_reached,
            "participating_agents": list(proposals.keys()),
            "individual_proposals": proposals
        }
    
    def resolve_priority_conflicts(self, task_id: str) -> Dict[str, Any]:
        """Resolve priority conflicts using conflict resolution strategies"""
        consensus_result = self.calculate_consensus_priority(task_id)
        
        if not consensus_result or consensus_result["consensus_reached"]:
            return consensus_result or {"resolution": "no_conflict"}
        
        proposals = consensus_result["individual_proposals"]
        
        # Strategy 1: Use median instead of mean
        sorted_priorities = sorted(proposals.values())
        n = len(sorted_priorities)
        median_priority = sorted_priorities[n // 2] if n % 2 == 1 else (sorted_priorities[n // 2 - 1] + sorted_priorities[n // 2]) / 2
        
        # Strategy 2: Remove outliers and recalculate
        mean_priority = sum(proposals.values()) / len(proposals)
        std_dev = (sum((p - mean_priority) ** 2 for p in proposals.values()) / len(proposals)) ** 0.5
        
        filtered_proposals = {agent: priority for agent, priority in proposals.items() 
                            if abs(priority - mean_priority) <= 2 * std_dev}
        
        if filtered_proposals:
            filtered_consensus = sum(filtered_proposals.values()) / len(filtered_proposals)
        else:
            filtered_consensus = mean_priority
        
        return {
            "task_id": task_id,
            "original_consensus": consensus_result,
            "resolution_strategies": {
                "median_priority": median_priority,
                "outlier_filtered_priority": filtered_consensus,
                "filtered_agents": list(filtered_proposals.keys())
            },
            "recommended_priority": median_priority,
            "resolution_method": "median_consensus"
        }
```

## Best Practices

### Priority Design Principles

```python
class PriorityBestPractices:
    """Collection of best practices for priority system design"""
    
    @staticmethod
    def validate_criterion_design(criterion: PriorityCriteria) -> Dict[str, Any]:
        """Validate priority criterion design"""
        issues = []
        recommendations = []
        
        # Check weight range
        if criterion.weight <= 0 or criterion.weight > 1:
            issues.append(f"Weight {criterion.weight} is outside valid range (0, 1]")
        
        # Check value function properties
        test_inputs = [
            {"current_time": time.time(), "created_at": time.time() - 3600},
            {"current_time": time.time(), "created_at": time.time() - 86400},
            {"current_time": time.time(), "metadata": {"priority": 0.5}}
        ]
        
        try:
            test_outputs = [criterion.evaluate(inp) for inp in test_inputs]
            
            # Check output range
            if any(out < 0 or out > 1 for out in test_outputs):
                issues.append("Value function produces outputs outside [0, 1] range")
            
            # Check for constant output (potential issue)
            if len(set(test_outputs)) == 1:
                recommendations.append("Value function produces constant output - consider adding variability")
            
        except Exception as e:
            issues.append(f"Value function error: {str(e)}")
        
        # Check description quality
        if not criterion.description or len(criterion.description) < 10:
            recommendations.append("Add more detailed description for better maintainability")
        
        return {
            "criterion_name": criterion.name,
            "issues": issues,
            "recommendations": recommendations,
            "valid": len(issues) == 0
        }
    
    @staticmethod
    def analyze_priority_distribution(tasks: List[Task]) -> Dict[str, Any]:
        """Analyze priority distribution for potential issues"""
        if not tasks:
            return {"analysis": "no_tasks"}
        
        priorities = [task.priority_score for task in tasks]
        levels = [task.priority_level for task in tasks]
        
        # Statistical analysis
        mean_priority = sum(priorities) / len(priorities)
        variance = sum((p - mean_priority) ** 2 for p in priorities) / len(priorities)
        std_dev = variance ** 0.5
        
        # Level distribution
        level_counts = {}
        for level in levels:
            level_counts[level.value] = level_counts.get(level.value, 0) + 1
        
        # Identify potential issues
        issues = []
        recommendations = []
        
        # Check for priority clustering
        if std_dev < 0.1:
            issues.append("Low priority variance - tasks may not be well differentiated")
            recommendations.append("Review criteria weights and value functions for better discrimination")
        
        # Check for extreme skewness
        high_priority_ratio = sum(1 for p in priorities if p > 0.8) / len(priorities)
        low_priority_ratio = sum(1 for p in priorities if p < 0.2) / len(priorities)
        
        if high_priority_ratio > 0.5:
            issues.append("Too many high-priority tasks - may indicate priority inflation")
            recommendations.append("Review criteria to ensure proper priority distribution")
        
        if low_priority_ratio > 0.5:
            issues.append("Too many low-priority tasks - may indicate under-prioritization")
            recommendations.append("Consider adjusting criteria to better identify important tasks")
        
        return {
            "statistics": {
                "mean_priority": mean_priority,
                "std_deviation": std_dev,
                "min_priority": min(priorities),
                "max_priority": max(priorities)
            },
            "level_distribution": level_counts,
            "issues": issues,
            "recommendations": recommendations,
            "health_score": max(0.0, 1.0 - len(issues) * 0.2)
        }
    
    @staticmethod
    def optimize_recalculation_frequency(framework: MultiCriteriaPriorityFramework, 
                                       performance_data: Dict[str, Any]) -> Dict[str, Any]:
        """Optimize priority recalculation frequency based on performance data"""
        current_interval = framework.recalculation_interval
        
        # Analyze performance metrics
        avg_calculation_time = performance_data.get("avg_calculation_time", 0.1)
        priority_change_rate = performance_data.get("priority_change_rate", 0.1)
        system_load = performance_data.get("system_load", 0.5)
        
        # Calculate optimal interval
        base_interval = 300  # 5 minutes
        
        # Adjust based on calculation cost
        if avg_calculation_time > 1.0:  # Expensive calculations
            cost_multiplier = min(3.0, avg_calculation_time)
        else:
            cost_multiplier = 1.0
        
        # Adjust based on change rate
        if priority_change_rate > 0.2:  # High change rate
            change_multiplier = 0.5
        elif priority_change_rate < 0.05:  # Low change rate
            change_multiplier = 2.0
        else:
            change_multiplier = 1.0
        
        # Adjust based on system load
        if system_load > 0.8:  # High load
            load_multiplier = 2.0
        elif system_load < 0.3:  # Low load
            load_multiplier = 0.7
        else:
            load_multiplier = 1.0
        
        optimal_interval = base_interval * cost_multiplier * change_multiplier * load_multiplier
        optimal_interval = max(60, min(3600, optimal_interval))  # Clamp between 1 minute and 1 hour
        
        return {
            "current_interval": current_interval,
            "recommended_interval": optimal_interval,
            "adjustment_needed": abs(optimal_interval - current_interval) > 30,
            "factors": {
                "calculation_cost": cost_multiplier,
                "change_rate": change_multiplier,
                "system_load": load_multiplier
            },
            "performance_impact": {
                "estimated_cpu_savings": max(0, (current_interval - optimal_interval) / current_interval * 100),
                "estimated_responsiveness": min(100, optimal_interval / current_interval * 100)
            }
        }
```

## Common Pitfalls

### Priority System Pitfalls

1. **Priority Inflation**
   - Everything becomes "high priority"
   - Solution: Implement forced ranking and quotas

2. **Criterion Correlation**
   - Multiple criteria measuring the same thing
   - Solution: Use correlation analysis and factor reduction

3. **Static Weight Assignment**
   - Weights don't adapt to changing conditions
   - Solution: Implement adaptive weight learning

4. **Ignoring Dependencies**
   - Not considering task interdependencies
   - Solution: Include dependency analysis in prioritization

5. **Over-Optimization**
   - Too frequent priority recalculation
   - Solution: Balance responsiveness with computational cost

## Integration with Other Patterns

### Multi-Agent Systems Integration

```python
class MultiAgentPriorityCoordinator:
    """Coordinates priority decisions across multiple agents"""
    
    def __init__(self):
        self.agent_priorities: Dict[str, MultiCriteriaPriorityFramework] = {}
        self.global_consensus = DistributedPriorityConsensus("coordinator")
        self.coordination_strategy = "consensus"  # consensus, hierarchical, market
        
    def register_agent(self, agent_id: str, priority_framework: MultiCriteriaPriorityFramework):
        """Register an agent's priority framework"""
        self.agent_priorities[agent_id] = priority_framework
    
    def coordinate_task_priority(self, task_id: str) -> Dict[str, Any]:
        """Coordinate priority for a task across all agents"""
        agent_priorities = {}
        
        # Collect priorities from all agents
        for agent_id, framework in self.agent_priorities.items():
            if task_id in framework.tasks:
                task = framework.tasks[task_id]
                agent_priorities[agent_id] = task.priority_score
        
        if not agent_priorities:
            return {"error": "Task not found in any agent"}
        
        # Apply coordination strategy
        if self.coordination_strategy == "consensus":
            return self._consensus_coordination(task_id, agent_priorities)
        elif self.coordination_strategy == "hierarchical":
            return self._hierarchical_coordination(task_id, agent_priorities)
        else:
            return self._market_coordination(task_id, agent_priorities)
    
    def _consensus_coordination(self, task_id: str, agent_priorities: Dict[str, float]) -> Dict[str, Any]:
        """Use consensus-based coordination"""
        for agent_id, priority in agent_priorities.items():
            self.global_consensus.receive_priority_proposal(task_id, agent_id, priority)
        
        consensus_result = self.global_consensus.calculate_consensus_priority(task_id)
        
        if consensus_result and not consensus_result["consensus_reached"]:
            # Resolve conflicts
            resolution = self.global_consensus.resolve_priority_conflicts(task_id)
            return resolution
        
        return consensus_result
```

### Memory Management Integration

```python
class PriorityAwareMemoryManager:
    """Memory manager that considers task priorities for resource allocation"""
    
    def __init__(self, priority_framework: MultiCriteriaPriorityFramework):
        self.priority_framework = priority_framework
        self.memory_pools: Dict[str, Dict[str, Any]] = {
            "high_priority": {"size": 1024 * 1024 * 100, "used": 0},  # 100MB
            "medium_priority": {"size": 1024 * 1024 * 50, "used": 0},   # 50MB
            "low_priority": {"size": 1024 * 1024 * 25, "used": 0}      # 25MB
        }
    
    def allocate_memory(self, task_id: str, size: int) -> Optional[Dict[str, Any]]:
        """Allocate memory based on task priority"""
        if task_id not in self.priority_framework.tasks:
            return None
        
        task = self.priority_framework.tasks[task_id]
        
        # Determine memory pool based on priority
        if task.priority_level in [PriorityLevel.CRITICAL, PriorityLevel.HIGH]:
            pool_name = "high_priority"
        elif task.priority_level == PriorityLevel.MEDIUM:
            pool_name = "medium_priority"
        else:
            pool_name = "low_priority"
        
        pool = self.memory_pools[pool_name]
        
        # Check availability
        if pool["used"] + size <= pool["size"]:
            pool["used"] += size
            
            return {
                "allocated": True,
                "pool": pool_name,
                "size": size,
                "task_id": task_id,
                "priority_level": task.priority_level.value
            }
        
        # Try to allocate from higher priority pool if available
        for higher_pool_name in ["high_priority", "medium_priority", "low_priority"]:
            if higher_pool_name == pool_name:
                continue
            
            higher_pool = self.memory_pools[higher_pool_name]
            if higher_pool["used"] + size <= higher_pool["size"]:
                higher_pool["used"] += size
                
                return {
                    "allocated": True,
                    "pool": higher_pool_name,
                    "size": size,
                    "task_id": task_id,
                    "priority_level": task.priority_level.value,
                    "fallback": True
                }
        
        return {
            "allocated": False,
            "reason": "insufficient_memory",
            "requested_size": size,
            "available_pools": {name: pool["size"] - pool["used"] for name, pool in self.memory_pools.items()}
        }
```

## Success Metrics

### Priority Quality Metrics

```python
class PriorityMetricsCollector:
    """Collects and analyzes priority system performance metrics"""
    
    def __init__(self):
        self.metrics_history: List[Dict[str, Any]] = []
        self.performance_benchmarks = {
            "priority_accuracy": 0.8,
            "decision_speed": 0.1,  # seconds
            "adaptation_rate": 0.05,
            "consensus_rate": 0.7
        }
    
    def collect_priority_metrics(self, framework: MultiCriteriaPriorityFramework, 
                               learning_system: AdaptivePriorityLearningSystem) -> Dict[str, Any]:
        """Collect comprehensive priority metrics"""
        timestamp = time.time()
        
        # Priority distribution metrics
        priority_stats = framework.get_priority_statistics()
        
        # Learning performance metrics
        learning_summary = learning_system.get_adaptation_status()["learning_summary"]
        
        # Decision quality metrics
        decision_metrics = self._calculate_decision_quality(framework)
        
        # System performance metrics
        performance_metrics = self._calculate_system_performance(framework)
        
        metrics = {
            "timestamp": timestamp,
            "priority_distribution": priority_stats,
            "learning_performance": learning_summary,
            "decision_quality": decision_metrics,
            "system_performance": performance_metrics,
            "overall_health": self._calculate_overall_health(priority_stats, learning_summary, decision_metrics)
        }
        
        self.metrics_history.append(metrics)
        return metrics
    
    def _calculate_decision_quality(self, framework: MultiCriteriaPriorityFramework) -> Dict[str, float]:
        """Calculate decision quality metrics"""
        tasks = list(framework.tasks.values())
        
        if not tasks:
            return {"priority_variance": 0, "criterion_balance": 0}
        
        # Priority variance (good discrimination)
        priorities = [task.priority_score for task in tasks]
        mean_priority = sum(priorities) / len(priorities)
        variance = sum((p - mean_priority) ** 2 for p in priorities) / len(priorities)
        
        # Criterion balance (no single criterion dominates)
        criterion_stats = framework.priority_calculator.get_criterion_statistics()
        if criterion_stats:
            criterion_variances = [stats["std"] for stats in criterion_stats.values()]
            criterion_balance = 1.0 - (max(criterion_variances) - min(criterion_variances)) if criterion_variances else 1.0
        else:
            criterion_balance = 1.0
        
        return {
            "priority_variance": variance,
            "criterion_balance": max(0.0, min(1.0, criterion_balance)),
            "discrimination_quality": min(1.0, variance * 2)  # Scale variance to [0,1]
        }
    
    def _calculate_system_performance(self, framework: MultiCriteriaPriorityFramework) -> Dict[str, float]:
        """Calculate system performance metrics"""
        # Measure calculation time
        start_time = time.time()
        if framework.tasks:
            sample_task = next(iter(framework.tasks.values()))
            framework.priority_calculator.calculate_priority(sample_task)
        calculation_time = time.time() - start_time
        
        # Queue efficiency
        queue_length = len(framework.priority_queue)
        total_tasks = len(framework.tasks)
        queue_efficiency = queue_length / max(1, total_tasks)
        
        return {
            "calculation_speed": 1.0 / max(0.001, calculation_time),  # Inverse of time
            "queue_efficiency": queue_efficiency,
            "memory_efficiency": 1.0  # Placeholder - would measure actual memory usage
        }
    
    def _calculate_overall_health(self, priority_stats: Dict[str, Any], 
                                learning_summary: Dict[str, Any], 
                                decision_metrics: Dict[str, float]) -> float:
        """Calculate overall system health score"""
        health_components = []
        
        # Priority distribution health
        if "health_score" in priority_stats:
            health_components.append(priority_stats["health_score"])
        
        # Learning system health
        if "overall_success_rate" in learning_summary:
            health_components.append(learning_summary["overall_success_rate"])
        
        # Decision quality health
        health_components.append(decision_metrics.get("discrimination_quality", 0.5))
        health_components.append(decision_metrics.get("criterion_balance", 0.5))
        
        return sum(health_components) / len(health_components) if health_components else 0.5
    
    def generate_health_report(self) -> Dict[str, Any]:
        """Generate comprehensive health report"""
        if not self.metrics_history:
            return {"status": "no_data"}
        
        latest_metrics = self.metrics_history[-1]
        
        # Trend analysis (last 10 measurements)
        recent_metrics = self.metrics_history[-10:] if len(self.metrics_history) >= 10 else self.metrics_history
        
        health_trend = [m["overall_health"] for m in recent_metrics]
        trend_direction = "improving" if len(health_trend) > 1 and health_trend[-1] > health_trend[0] else "declining" if len(health_trend) > 1 and health_trend[-1] < health_trend[0] else "stable"
        
        return {
            "current_health": latest_metrics["overall_health"],
            "health_trend": trend_direction,
            "trend_data": health_trend,
            "key_metrics": {
                "priority_variance": latest_metrics["decision_quality"]["priority_variance"],
                "learning_success_rate": latest_metrics["learning_performance"].get("overall_success_rate", 0),
                "system_responsiveness": latest_metrics["system_performance"]["calculation_speed"]
            },
            "recommendations": self._generate_recommendations(latest_metrics)
        }
    
    def _generate_recommendations(self, metrics: Dict[str, Any]) -> List[str]:
        """Generate improvement recommendations based on metrics"""
        recommendations = []
        
        # Check priority variance
        if metrics["decision_quality"]["priority_variance"] < 0.1:
            recommendations.append("Increase criterion weights diversity to improve task discrimination")
        
        # Check learning performance
        if metrics["learning_performance"].get("overall_success_rate", 1.0) < 0.7:
            recommendations.append("Review and adjust priority criteria based on learning feedback")
        
        # Check system performance
        if metrics["system_performance"]["calculation_speed"] < 10:  # Less than 10 calculations per second
            recommendations.append("Optimize priority calculation functions for better performance")
        
        # Check overall health
        if metrics["overall_health"] < 0.6:
            recommendations.append("Conduct comprehensive priority system review and tuning")
        
        return recommendations
```

## Chapter Summary

### Core Concepts

1. **Multi-Criteria Decision Making**: Sophisticated frameworks that evaluate tasks using multiple weighted criteria, enabling nuanced priority calculations that consider urgency, importance, effort, and dependencies simultaneously.

2. **Dynamic Priority Adjustment**: Real-time priority modification systems that respond to changing conditions, events, and system performance, ensuring priorities remain relevant and accurate.

3. **Adaptive Learning**: Machine learning-enhanced prioritization that continuously improves decision quality by analyzing task outcomes and adjusting criteria weights based on historical performance.

### Advanced Techniques

1. **Hierarchical Priority Management**: Multi-level priority structures that handle complex organizational hierarchies and inheritance relationships between tasks and projects.

2. **Multi-Objective Optimization**: Pareto-optimal priority configurations that balance competing objectives like throughput, fairness, and urgency satisfaction.

3. **Distributed Consensus**: Coordination mechanisms for priority decisions across multiple agents, including conflict resolution and consensus-building algorithms.

### Implementation Patterns

1. **Priority Framework Architecture**: Modular design with separate components for calculation, adjustment, and learning, enabling flexible customization and extension.

2. **Event-Driven Adjustments**: Reactive priority updates triggered by system events, deadline changes, resource availability, and performance metrics.

3. **Learning Integration**: Seamless integration of outcome feedback into priority decision processes, creating self-improving prioritization systems.

### Best Practices

1. **Criterion Design**: Proper validation, normalization, and testing of priority criteria to ensure reliable and meaningful priority calculations.

2. **Distribution Analysis**: Regular monitoring of priority distributions to identify and correct issues like priority inflation or poor discrimination.

3. **Performance Optimization**: Balancing calculation accuracy with computational efficiency through adaptive recalculation intervals and optimized algorithms.

### Next Steps

1. **Explore Chapter 21**: Learn about Exploration and Discovery patterns for systematic investigation and knowledge acquisition in agentic systems.

2. **Practice Integration**: Combine prioritization patterns with other agentic capabilities like planning, memory management, and multi-agent coordination.

3. **Advanced Applications**: Implement domain-specific prioritization systems for areas like resource scheduling, task routing, and attention management.

### Practice Exercise

Implement a comprehensive prioritization system for a software development team that:

1. Uses multiple criteria including sprint deadlines, story points, stakeholder priority, and technical debt impact
2. Dynamically adjusts priorities based on sprint burndown, team velocity, and blocker resolution
3. Learns from completed task outcomes to improve future prioritization decisions
4. Provides real-time dashboards and health monitoring
5. Integrates with existing project management tools and workflows

This exercise will help you understand the practical challenges of implementing sophisticated prioritization systems and the importance of balancing multiple competing factors in dynamic environments.