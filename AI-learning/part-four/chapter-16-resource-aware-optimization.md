# Chapter 16: Resource-Aware Optimization

## Learning Objectives

By the end of this chapter, you will understand:

1. **Resource Management Fundamentals**: Core principles of computational resource optimization
2. **Dynamic Resource Allocation**: Adaptive allocation strategies for varying workloads
3. **Performance Monitoring**: Real-time tracking and optimization of system resources
4. **Cost-Aware Computing**: Balancing performance with computational costs
5. **Scalability Patterns**: Designing systems that scale efficiently with resources

## Overview

Resource-aware optimization is crucial for building efficient agentic systems that can adapt to varying computational constraints, costs, and performance requirements. This chapter explores techniques for monitoring, managing, and optimizing the use of computational resources including CPU, memory, network bandwidth, and external API calls.

### Key Characteristics

1. **Dynamic Resource Monitoring**: Real-time tracking of resource utilization
2. **Adaptive Allocation**: Intelligent distribution of resources based on demand
3. **Cost Optimization**: Balancing performance with operational costs
4. **Predictive Scaling**: Anticipating resource needs before bottlenecks occur
5. **Graceful Degradation**: Maintaining functionality under resource constraints

## Core Implementation Patterns

### Pattern 1: Resource Monitor and Allocator

```python
import psutil
import time
import threading
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass
from enum import Enum
import logging
from collections import deque

class ResourceType(Enum):
    CPU = "cpu"
    MEMORY = "memory"
    DISK = "disk"
    NETWORK = "network"
    API_CALLS = "api_calls"
    GPU = "gpu"

@dataclass
class ResourceMetrics:
    """Resource utilization metrics"""
    timestamp: float
    cpu_percent: float
    memory_percent: float
    memory_available: int
    disk_usage: float
    network_io: Dict[str, int]
    api_calls_count: int
    gpu_utilization: Optional[float] = None

@dataclass
class ResourceLimit:
    """Resource usage limits"""
    resource_type: ResourceType
    soft_limit: float  # Warning threshold
    hard_limit: float  # Maximum allowed
    current_usage: float = 0.0
    
    def is_exceeded(self, usage: float) -> bool:
        return usage > self.hard_limit
    
    def is_warning(self, usage: float) -> bool:
        return usage > self.soft_limit

class ResourceMonitor:
    """Comprehensive resource monitoring system"""
    
    def __init__(self, monitoring_interval: float = 1.0):
        self.monitoring_interval = monitoring_interval
        self.metrics_history: deque = deque(maxlen=1000)
        self.resource_limits: Dict[ResourceType, ResourceLimit] = {}
        self.callbacks: Dict[str, Callable] = {}
        self.monitoring_active = False
        self.monitor_thread: Optional[threading.Thread] = None
        self.logger = logging.getLogger(__name__)
        
        # API call tracking
        self.api_call_count = 0
        self.api_call_window = deque(maxlen=100)
        
        # Set default limits
        self._set_default_limits()
    
    def _set_default_limits(self):
        """Set default resource limits"""
        self.resource_limits = {
            ResourceType.CPU: ResourceLimit(ResourceType.CPU, 70.0, 90.0),
            ResourceType.MEMORY: ResourceLimit(ResourceType.MEMORY, 80.0, 95.0),
            ResourceType.DISK: ResourceLimit(ResourceType.DISK, 85.0, 95.0),
            ResourceType.API_CALLS: ResourceLimit(ResourceType.API_CALLS, 80.0, 100.0)
        }
    
    def set_resource_limit(self, resource_type: ResourceType, soft_limit: float, hard_limit: float):
        """Set custom resource limits"""
        self.resource_limits[resource_type] = ResourceLimit(
            resource_type, soft_limit, hard_limit
        )
    
    def register_callback(self, event_type: str, callback: Callable):
        """Register callback for resource events"""
        self.callbacks[event_type] = callback
    
    def start_monitoring(self):
        """Start resource monitoring"""
        if not self.monitoring_active:
            self.monitoring_active = True
            self.monitor_thread = threading.Thread(target=self._monitoring_loop)
            self.monitor_thread.daemon = True
            self.monitor_thread.start()
            self.logger.info("Resource monitoring started")
    
    def stop_monitoring(self):
        """Stop resource monitoring"""
        self.monitoring_active = False
        if self.monitor_thread:
            self.monitor_thread.join()
        self.logger.info("Resource monitoring stopped")
    
    def _monitoring_loop(self):
        """Main monitoring loop"""
        while self.monitoring_active:
            try:
                metrics = self._collect_metrics()
                self.metrics_history.append(metrics)
                self._check_limits(metrics)
                time.sleep(self.monitoring_interval)
            except Exception as e:
                self.logger.error(f"Error in monitoring loop: {str(e)}")
                time.sleep(self.monitoring_interval)
    
    def _collect_metrics(self) -> ResourceMetrics:
        """Collect current resource metrics"""
        # CPU metrics
        cpu_percent = psutil.cpu_percent(interval=None)
        
        # Memory metrics
        memory = psutil.virtual_memory()
        memory_percent = memory.percent
        memory_available = memory.available
        
        # Disk metrics
        disk = psutil.disk_usage('/')
        disk_usage = (disk.used / disk.total) * 100
        
        # Network metrics
        network_io = psutil.net_io_counters()._asdict()
        
        return ResourceMetrics(
            timestamp=time.time(),
            cpu_percent=cpu_percent,
            memory_percent=memory_percent,
            memory_available=memory_available,
            disk_usage=disk_usage,
            network_io=network_io,
            api_calls_count=self.api_call_count
        )
    
    def _check_limits(self, metrics: ResourceMetrics):
        """Check if resource limits are exceeded"""
        # Check CPU
        cpu_limit = self.resource_limits.get(ResourceType.CPU)
        if cpu_limit:
            cpu_limit.current_usage = metrics.cpu_percent
            if cpu_limit.is_exceeded(metrics.cpu_percent):
                self._trigger_callback("cpu_limit_exceeded", metrics)
            elif cpu_limit.is_warning(metrics.cpu_percent):
                self._trigger_callback("cpu_warning", metrics)
        
        # Check Memory
        memory_limit = self.resource_limits.get(ResourceType.MEMORY)
        if memory_limit:
            memory_limit.current_usage = metrics.memory_percent
            if memory_limit.is_exceeded(metrics.memory_percent):
                self._trigger_callback("memory_limit_exceeded", metrics)
            elif memory_limit.is_warning(metrics.memory_percent):
                self._trigger_callback("memory_warning", metrics)
        
        # Check API calls
        api_limit = self.resource_limits.get(ResourceType.API_CALLS)
        if api_limit:
            api_rate = self._calculate_api_rate()
            api_limit.current_usage = api_rate
            if api_limit.is_exceeded(api_rate):
                self._trigger_callback("api_limit_exceeded", metrics)
            elif api_limit.is_warning(api_rate):
                self._trigger_callback("api_warning", metrics)
    
    def _calculate_api_rate(self) -> float:
        """Calculate API call rate per minute"""
        current_time = time.time()
        # Remove old entries (older than 1 minute)
        while self.api_call_window and current_time - self.api_call_window[0] > 60:
            self.api_call_window.popleft()
        
        return len(self.api_call_window)
    
    def _trigger_callback(self, event_type: str, metrics: ResourceMetrics):
        """Trigger registered callback"""
        callback = self.callbacks.get(event_type)
        if callback:
            try:
                callback(event_type, metrics)
            except Exception as e:
                self.logger.error(f"Error in callback {event_type}: {str(e)}")
    
    def record_api_call(self):
        """Record an API call for rate limiting"""
        self.api_call_count += 1
        self.api_call_window.append(time.time())
    
    def get_current_metrics(self) -> Optional[ResourceMetrics]:
        """Get the most recent metrics"""
        return self.metrics_history[-1] if self.metrics_history else None
    
    def get_resource_summary(self) -> Dict[str, Any]:
        """Get comprehensive resource summary"""
        if not self.metrics_history:
            return {"status": "no_data"}
        
        recent_metrics = list(self.metrics_history)[-10:]  # Last 10 readings
        
        return {
            "current": self.get_current_metrics().__dict__,
            "averages": {
                "cpu_percent": sum(m.cpu_percent for m in recent_metrics) / len(recent_metrics),
                "memory_percent": sum(m.memory_percent for m in recent_metrics) / len(recent_metrics),
                "disk_usage": sum(m.disk_usage for m in recent_metrics) / len(recent_metrics)
            },
            "limits": {rt.value: {
                "soft_limit": limit.soft_limit,
                "hard_limit": limit.hard_limit,
                "current_usage": limit.current_usage
            } for rt, limit in self.resource_limits.items()},
            "api_rate": self._calculate_api_rate()
        }

class ResourceAllocator:
    """Dynamic resource allocation system"""
    
    def __init__(self, monitor: ResourceMonitor):
        self.monitor = monitor
        self.allocation_strategies: Dict[str, Callable] = {}
        self.active_allocations: Dict[str, Dict[str, Any]] = {}
        self.logger = logging.getLogger(__name__)
        
        # Register default callbacks
        self._register_default_callbacks()
    
    def _register_default_callbacks(self):
        """Register default resource management callbacks"""
        self.monitor.register_callback("cpu_warning", self._handle_cpu_warning)
        self.monitor.register_callback("cpu_limit_exceeded", self._handle_cpu_limit_exceeded)
        self.monitor.register_callback("memory_warning", self._handle_memory_warning)
        self.monitor.register_callback("memory_limit_exceeded", self._handle_memory_limit_exceeded)
        self.monitor.register_callback("api_warning", self._handle_api_warning)
        self.monitor.register_callback("api_limit_exceeded", self._handle_api_limit_exceeded)
    
    def register_allocation_strategy(self, strategy_name: str, strategy_func: Callable):
        """Register a custom allocation strategy"""
        self.allocation_strategies[strategy_name] = strategy_func
    
    def allocate_resources(self, task_id: str, resource_requirements: Dict[ResourceType, float]) -> bool:
        """Allocate resources for a specific task"""
        current_metrics = self.monitor.get_current_metrics()
        if not current_metrics:
            self.logger.warning("No metrics available for resource allocation")
            return False
        
        # Check if resources are available
        if self._can_allocate(resource_requirements, current_metrics):
            self.active_allocations[task_id] = {
                "requirements": resource_requirements,
                "allocated_at": time.time(),
                "status": "active"
            }
            self.logger.info(f"Resources allocated for task {task_id}")
            return True
        else:
            self.logger.warning(f"Insufficient resources for task {task_id}")
            return False
    
    def deallocate_resources(self, task_id: str):
        """Deallocate resources for a completed task"""
        if task_id in self.active_allocations:
            del self.active_allocations[task_id]
            self.logger.info(f"Resources deallocated for task {task_id}")
    
    def _can_allocate(self, requirements: Dict[ResourceType, float], current_metrics: ResourceMetrics) -> bool:
        """Check if required resources can be allocated"""
        # Check CPU availability
        if ResourceType.CPU in requirements:
            available_cpu = 100 - current_metrics.cpu_percent
            if requirements[ResourceType.CPU] > available_cpu:
                return False
        
        # Check Memory availability
        if ResourceType.MEMORY in requirements:
            available_memory = 100 - current_metrics.memory_percent
            if requirements[ResourceType.MEMORY] > available_memory:
                return False
        
        # Check API rate limits
        if ResourceType.API_CALLS in requirements:
            current_api_rate = self.monitor._calculate_api_rate()
            api_limit = self.monitor.resource_limits.get(ResourceType.API_CALLS)
            if api_limit and current_api_rate + requirements[ResourceType.API_CALLS] > api_limit.hard_limit:
                return False
        
        return True
    
    def _handle_cpu_warning(self, event_type: str, metrics: ResourceMetrics):
        """Handle CPU usage warning"""
        self.logger.warning(f"CPU usage warning: {metrics.cpu_percent}%")
        self._apply_cpu_optimization()
    
    def _handle_cpu_limit_exceeded(self, event_type: str, metrics: ResourceMetrics):
        """Handle CPU limit exceeded"""
        self.logger.error(f"CPU limit exceeded: {metrics.cpu_percent}%")
        self._apply_emergency_cpu_measures()
    
    def _handle_memory_warning(self, event_type: str, metrics: ResourceMetrics):
        """Handle memory usage warning"""
        self.logger.warning(f"Memory usage warning: {metrics.memory_percent}%")
        self._apply_memory_optimization()
    
    def _handle_memory_limit_exceeded(self, event_type: str, metrics: ResourceMetrics):
        """Handle memory limit exceeded"""
        self.logger.error(f"Memory limit exceeded: {metrics.memory_percent}%")
        self._apply_emergency_memory_measures()
    
    def _handle_api_warning(self, event_type: str, metrics: ResourceMetrics):
        """Handle API rate warning"""
        api_rate = self.monitor._calculate_api_rate()
        self.logger.warning(f"API rate warning: {api_rate} calls/minute")
        self._apply_api_throttling()
    
    def _handle_api_limit_exceeded(self, event_type: str, metrics: ResourceMetrics):
        """Handle API limit exceeded"""
        api_rate = self.monitor._calculate_api_rate()
        self.logger.error(f"API limit exceeded: {api_rate} calls/minute")
        self._apply_emergency_api_measures()
    
    def _apply_cpu_optimization(self):
        """Apply CPU optimization strategies"""
        # Reduce concurrent operations
        # Lower processing priorities
        # Defer non-critical tasks
        self.logger.info("Applying CPU optimization strategies")
    
    def _apply_emergency_cpu_measures(self):
        """Apply emergency CPU conservation measures"""
        # Pause non-critical processes
        # Reduce update frequencies
        # Enable aggressive caching
        self.logger.info("Applying emergency CPU measures")
    
    def _apply_memory_optimization(self):
        """Apply memory optimization strategies"""
        # Clear caches
        # Reduce buffer sizes
        # Compress data structures
        self.logger.info("Applying memory optimization strategies")
    
    def _apply_emergency_memory_measures(self):
        """Apply emergency memory conservation measures"""
        # Force garbage collection
        # Serialize large objects to disk
        # Reduce memory-intensive operations
        self.logger.info("Applying emergency memory measures")
    
    def _apply_api_throttling(self):
        """Apply API throttling strategies"""
        # Increase delays between calls
        # Batch API requests
        # Use cached responses when possible
        self.logger.info("Applying API throttling strategies")
    
    def _apply_emergency_api_measures(self):
        """Apply emergency API conservation measures"""
        # Pause all non-critical API calls
        # Use only cached data
        # Defer API-dependent operations
        self.logger.info("Applying emergency API measures")
    
    def get_allocation_summary(self) -> Dict[str, Any]:
        """Get summary of current resource allocations"""
        return {
            "active_allocations": len(self.active_allocations),
            "allocations": self.active_allocations.copy(),
            "total_allocated": self._calculate_total_allocated()
        }
    
    def _calculate_total_allocated(self) -> Dict[str, float]:
        """Calculate total allocated resources by type"""
        totals = {rt.value: 0.0 for rt in ResourceType}
        
        for allocation in self.active_allocations.values():
            requirements = allocation["requirements"]
            for resource_type, amount in requirements.items():
                totals[resource_type.value] += amount
        
        return totals
```

### Pattern 2: Cost-Aware Task Scheduler

```python
from typing import Dict, List, Optional, Callable, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
import heapq
import time
import threading
from abc import ABC, abstractmethod

class TaskPriority(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4

class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

@dataclass
class CostModel:
    """Cost model for different operations"""
    cpu_cost_per_second: float = 0.001  # Cost per CPU second
    memory_cost_per_gb_hour: float = 0.01  # Cost per GB-hour
    api_call_cost: float = 0.002  # Cost per API call
    storage_cost_per_gb_hour: float = 0.0001  # Cost per GB-hour storage
    network_cost_per_gb: float = 0.05  # Cost per GB transferred

@dataclass
class TaskRequirements:
    """Resource requirements for a task"""
    estimated_cpu_seconds: float
    estimated_memory_gb: float
    estimated_duration_seconds: float
    api_calls_needed: int = 0
    storage_gb_needed: float = 0.0
    network_gb_needed: float = 0.0
    
    def calculate_estimated_cost(self, cost_model: CostModel) -> float:
        """Calculate estimated cost for this task"""
        cpu_cost = self.estimated_cpu_seconds * cost_model.cpu_cost_per_second
        memory_cost = self.estimated_memory_gb * (self.estimated_duration_seconds / 3600) * cost_model.memory_cost_per_gb_hour
        api_cost = self.api_calls_needed * cost_model.api_call_cost
        storage_cost = self.storage_gb_needed * (self.estimated_duration_seconds / 3600) * cost_model.storage_cost_per_gb_hour
        network_cost = self.network_gb_needed * cost_model.network_cost_per_gb
        
        return cpu_cost + memory_cost + api_cost + storage_cost + network_cost

@dataclass
class Task:
    """Represents a task to be executed"""
    task_id: str
    name: str
    priority: TaskPriority
    requirements: TaskRequirements
    callback: Callable
    created_at: float = field(default_factory=time.time)
    deadline: Optional[float] = None
    status: TaskStatus = TaskStatus.PENDING
    result: Any = None
    error: Optional[str] = None
    actual_cost: float = 0.0
    started_at: Optional[float] = None
    completed_at: Optional[float] = None
    
    def __lt__(self, other):
        # For priority queue ordering
        return (self.priority.value, self.created_at) > (other.priority.value, other.created_at)

class SchedulingStrategy(ABC):
    """Abstract base class for scheduling strategies"""
    
    @abstractmethod
    def should_execute_now(self, task: Task, current_resources: ResourceMetrics, 
                          cost_model: CostModel) -> Tuple[bool, str]:
        """Determine if a task should be executed now"""
        pass

class CostAwareSchedulingStrategy(SchedulingStrategy):
    """Cost-aware scheduling strategy"""
    
    def __init__(self, max_cost_per_hour: float = 10.0, cost_efficiency_threshold: float = 0.8):
        self.max_cost_per_hour = max_cost_per_hour
        self.cost_efficiency_threshold = cost_efficiency_threshold
        self.hourly_cost_tracker = deque(maxlen=60)  # Track cost per minute for last hour
    
    def should_execute_now(self, task: Task, current_resources: ResourceMetrics, 
                          cost_model: CostModel) -> Tuple[bool, str]:
        """Determine if task should execute based on cost considerations"""
        
        # Calculate estimated cost
        estimated_cost = task.requirements.calculate_estimated_cost(cost_model)
        
        # Check if we're within hourly budget
        current_hourly_cost = sum(self.hourly_cost_tracker)
        if current_hourly_cost + estimated_cost > self.max_cost_per_hour:
            return False, f"Would exceed hourly budget: {current_hourly_cost + estimated_cost:.4f} > {self.max_cost_per_hour}"
        
        # Check resource availability vs cost efficiency
        resource_efficiency = self._calculate_resource_efficiency(current_resources)
        if resource_efficiency < self.cost_efficiency_threshold:
            return False, f"Resource efficiency too low: {resource_efficiency:.2f} < {self.cost_efficiency_threshold}"
        
        # Check if it's a cost-effective time to run (e.g., avoid peak hours)
        if self._is_peak_cost_time():
            if task.priority.value < TaskPriority.HIGH.value:
                return False, "Deferring non-high-priority task during peak cost time"
        
        return True, "Cost constraints satisfied"
    
    def _calculate_resource_efficiency(self, metrics: ResourceMetrics) -> float:
        """Calculate current resource utilization efficiency"""
        # Higher efficiency when resources are well-utilized but not overloaded
        cpu_efficiency = min(metrics.cpu_percent / 70.0, 1.0)  # Optimal around 70%
        memory_efficiency = min(metrics.memory_percent / 80.0, 1.0)  # Optimal around 80%
        
        return (cpu_efficiency + memory_efficiency) / 2.0
    
    def _is_peak_cost_time(self) -> bool:
        """Check if current time is during peak cost hours"""
        current_hour = time.localtime().tm_hour
        # Assume peak hours are 9 AM to 5 PM
        return 9 <= current_hour <= 17
    
    def record_task_cost(self, cost: float):
        """Record actual task cost for budget tracking"""
        self.hourly_cost_tracker.append(cost)

class ResourceAwareSchedulingStrategy(SchedulingStrategy):
    """Resource-aware scheduling strategy"""
    
    def __init__(self, cpu_threshold: float = 80.0, memory_threshold: float = 85.0):
        self.cpu_threshold = cpu_threshold
        self.memory_threshold = memory_threshold
    
    def should_execute_now(self, task: Task, current_resources: ResourceMetrics, 
                          cost_model: CostModel) -> Tuple[bool, str]:
        """Determine if task should execute based on resource availability"""
        
        # Check CPU availability
        required_cpu = (task.requirements.estimated_cpu_seconds / 
                       task.requirements.estimated_duration_seconds) * 100
        
        if current_resources.cpu_percent + required_cpu > self.cpu_threshold:
            return False, f"Insufficient CPU: {current_resources.cpu_percent + required_cpu:.1f}% > {self.cpu_threshold}%"
        
        # Check memory availability
        required_memory_percent = (task.requirements.estimated_memory_gb / 
                                 (current_resources.memory_available / (1024**3))) * 100
        
        if current_resources.memory_percent + required_memory_percent > self.memory_threshold:
            return False, f"Insufficient memory: {current_resources.memory_percent + required_memory_percent:.1f}% > {self.memory_threshold}%"
        
        return True, "Resource constraints satisfied"

class CostAwareTaskScheduler:
    """Advanced task scheduler with cost and resource awareness"""
    
    def __init__(self, resource_monitor: ResourceMonitor, cost_model: CostModel):
        self.resource_monitor = resource_monitor
        self.cost_model = cost_model
        self.task_queue: List[Task] = []
        self.running_tasks: Dict[str, Task] = {}
        self.completed_tasks: List[Task] = []
        self.scheduling_strategies: List[SchedulingStrategy] = []
        
        self.scheduler_active = False
        self.scheduler_thread: Optional[threading.Thread] = None
        self.max_concurrent_tasks = 5
        
        self.logger = logging.getLogger(__name__)
        
        # Add default strategies
        self.add_scheduling_strategy(CostAwareSchedulingStrategy())
        self.add_scheduling_strategy(ResourceAwareSchedulingStrategy())
    
    def add_scheduling_strategy(self, strategy: SchedulingStrategy):
        """Add a scheduling strategy"""
        self.scheduling_strategies.append(strategy)
    
    def submit_task(self, task: Task) -> bool:
        """Submit a task for scheduling"""
        heapq.heappush(self.task_queue, task)
        self.logger.info(f"Task {task.task_id} submitted for scheduling")
        return True
    
    def start_scheduler(self):
        """Start the task scheduler"""
        if not self.scheduler_active:
            self.scheduler_active = True
            self.scheduler_thread = threading.Thread(target=self._scheduling_loop)
            self.scheduler_thread.daemon = True
            self.scheduler_thread.start()
            self.logger.info("Task scheduler started")
    
    def stop_scheduler(self):
        """Stop the task scheduler"""
        self.scheduler_active = False
        if self.scheduler_thread:
            self.scheduler_thread.join()
        self.logger.info("Task scheduler stopped")
    
    def _scheduling_loop(self):
        """Main scheduling loop"""
        while self.scheduler_active:
            try:
                self._process_queue()
                self._check_running_tasks()
                time.sleep(1.0)  # Check every second
            except Exception as e:
                self.logger.error(f"Error in scheduling loop: {str(e)}")
                time.sleep(1.0)
    
    def _process_queue(self):
        """Process pending tasks in the queue"""
        if not self.task_queue or len(self.running_tasks) >= self.max_concurrent_tasks:
            return
        
        current_resources = self.resource_monitor.get_current_metrics()
        if not current_resources:
            return
        
        # Try to schedule the highest priority task
        task = heapq.heappop(self.task_queue)
        
        # Check if task has expired
        if task.deadline and time.time() > task.deadline:
            task.status = TaskStatus.CANCELLED
            task.error = "Task deadline exceeded"
            self.completed_tasks.append(task)
            self.logger.warning(f"Task {task.task_id} cancelled due to deadline")
            return
        
        # Check all scheduling strategies
        can_execute = True
        reasons = []
        
        for strategy in self.scheduling_strategies:
            should_execute, reason = strategy.should_execute_now(task, current_resources, self.cost_model)
            if not should_execute:
                can_execute = False
                reasons.append(reason)
        
        if can_execute:
            self._execute_task(task)
        else:
            # Put task back in queue
            heapq.heappush(self.task_queue, task)
            self.logger.debug(f"Task {task.task_id} deferred: {'; '.join(reasons)}")
    
    def _execute_task(self, task: Task):
        """Execute a task"""
        task.status = TaskStatus.RUNNING
        task.started_at = time.time()
        self.running_tasks[task.task_id] = task
        
        # Execute task in a separate thread
        execution_thread = threading.Thread(target=self._run_task, args=(task,))
        execution_thread.daemon = True
        execution_thread.start()
        
        self.logger.info(f"Task {task.task_id} started execution")
    
    def _run_task(self, task: Task):
        """Run a task and handle completion"""
        start_time = time.time()
        
        try:
            # Execute the task callback
            result = task.callback()
            
            # Calculate actual cost
            execution_time = time.time() - start_time
            actual_cost = self._calculate_actual_cost(task, execution_time)
            
            # Update task
            task.result = result
            task.status = TaskStatus.COMPLETED
            task.completed_at = time.time()
            task.actual_cost = actual_cost
            
            self.logger.info(f"Task {task.task_id} completed successfully. Cost: ${actual_cost:.4f}")
            
        except Exception as e:
            task.status = TaskStatus.FAILED
            task.error = str(e)
            task.completed_at = time.time()
            
            self.logger.error(f"Task {task.task_id} failed: {str(e)}")
        
        finally:
            # Remove from running tasks
            if task.task_id in self.running_tasks:
                del self.running_tasks[task.task_id]
            
            # Add to completed tasks
            self.completed_tasks.append(task)
            
            # Update cost tracking
            for strategy in self.scheduling_strategies:
                if isinstance(strategy, CostAwareSchedulingStrategy):
                    strategy.record_task_cost(task.actual_cost)
    
    def _calculate_actual_cost(self, task: Task, execution_time: float) -> float:
        """Calculate actual cost of task execution"""
        # This is a simplified calculation - in practice, you'd track actual resource usage
        cpu_cost = execution_time * self.cost_model.cpu_cost_per_second
        memory_cost = task.requirements.estimated_memory_gb * (execution_time / 3600) * self.cost_model.memory_cost_per_gb_hour
        api_cost = task.requirements.api_calls_needed * self.cost_model.api_call_cost
        
        return cpu_cost + memory_cost + api_cost
    
    def _check_running_tasks(self):
        """Check for tasks that may have timed out"""
        current_time = time.time()
        
        for task_id, task in list(self.running_tasks.items()):
            if task.started_at:
                runtime = current_time - task.started_at
                # If task is running much longer than estimated, log a warning
                if runtime > task.requirements.estimated_duration_seconds * 2:
                    self.logger.warning(f"Task {task_id} running longer than expected: {runtime:.1f}s")
    
    def get_scheduler_status(self) -> Dict[str, Any]:
        """Get comprehensive scheduler status"""
        total_cost = sum(task.actual_cost for task in self.completed_tasks)
        
        return {
            "active": self.scheduler_active,
            "queue_size": len(self.task_queue),
            "running_tasks": len(self.running_tasks),
            "completed_tasks": len(self.completed_tasks),
            "total_cost": total_cost,
            "average_cost_per_task": total_cost / max(len(self.completed_tasks), 1),
            "running_task_details": {
                task_id: {
                    "name": task.name,
                    "priority": task.priority.name,
                    "runtime": time.time() - task.started_at if task.started_at else 0
                } for task_id, task in self.running_tasks.items()
            }
        }
    
    def cancel_task(self, task_id: str) -> bool:
        """Cancel a pending or running task"""
        # Check if task is in queue
        for i, task in enumerate(self.task_queue):
            if task.task_id == task_id:
                task.status = TaskStatus.CANCELLED
                self.task_queue.pop(i)
                heapq.heapify(self.task_queue)
                self.completed_tasks.append(task)
                self.logger.info(f"Task {task_id} cancelled from queue")
                return True
        
        # Check if task is running (more complex to cancel)
        if task_id in self.running_tasks:
            task = self.running_tasks[task_id]
            task.status = TaskStatus.CANCELLED
            # Note: Actual thread cancellation would require more sophisticated handling
            self.logger.warning(f"Task {task_id} marked for cancellation (may still be running)")
            return True
        
        return False
```

### Pattern 3: Adaptive Performance Optimizer

```python
from typing import Dict, List, Optional, Callable, Any, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np
from collections import defaultdict, deque
import time
import threading
import json

class OptimizationTarget(Enum):
    MINIMIZE_COST = "minimize_cost"
    MAXIMIZE_THROUGHPUT = "maximize_throughput"
    MINIMIZE_LATENCY = "minimize_latency"
    BALANCE_ALL = "balance_all"

@dataclass
class PerformanceMetrics:
    """Performance metrics for optimization"""
    timestamp: float
    throughput: float  # Tasks per second
    latency: float     # Average response time
    cost_per_task: float
    resource_utilization: Dict[str, float]
    error_rate: float
    user_satisfaction: float = 0.0

@dataclass
class OptimizationParameter:
    """Represents a parameter that can be optimized"""
    name: str
    current_value: float
    min_value: float
    max_value: float
    step_size: float
    impact_weight: float = 1.0  # How much this parameter affects performance

class AdaptiveOptimizer:
    """Adaptive performance optimizer using reinforcement learning principles"""
    
    def __init__(self, target: OptimizationTarget = OptimizationTarget.BALANCE_ALL):
        self.target = target
        self.parameters: Dict[str, OptimizationParameter] = {}
        self.performance_history: deque = deque(maxlen=1000)
        self.optimization_history: List[Dict[str, Any]] = []
        
        # Learning parameters
        self.learning_rate = 0.1
        self.exploration_rate = 0.2
        self.exploration_decay = 0.995
        
        # Performance tracking
        self.baseline_performance: Optional[PerformanceMetrics] = None
        self.best_performance: Optional[PerformanceMetrics] = None
        self.current_performance: Optional[PerformanceMetrics] = None
        
        self.logger = logging.getLogger(__name__)
        
        # Optimization thread
        self.optimization_active = False
        self.optimization_thread: Optional[threading.Thread] = None
        self.optimization_interval = 60.0  # Optimize every minute
    
    def add_parameter(self, param: OptimizationParameter):
        """Add a parameter to optimize"""
        self.parameters[param.name] = param
        self.logger.info(f"Added optimization parameter: {param.name}")
    
    def record_performance(self, metrics: PerformanceMetrics):
        """Record current performance metrics"""
        self.performance_history.append(metrics)
        self.current_performance = metrics
        
        # Update baseline if this is the first measurement
        if self.baseline_performance is None:
            self.baseline_performance = metrics
        
        # Update best performance if this is better
        if self._is_better_performance(metrics, self.best_performance):
            self.best_performance = metrics
            self.logger.info(f"New best performance recorded: {self._calculate_performance_score(metrics):.4f}")
    
    def start_optimization(self):
        """Start the adaptive optimization process"""
        if not self.optimization_active:
            self.optimization_active = True
            self.optimization_thread = threading.Thread(target=self._optimization_loop)
            self.optimization_thread.daemon = True
            self.optimization_thread.start()
            self.logger.info("Adaptive optimization started")
    
    def stop_optimization(self):
        """Stop the adaptive optimization process"""
        self.optimization_active = False
        if self.optimization_thread:
            self.optimization_thread.join()
        self.logger.info("Adaptive optimization stopped")
    
    def _optimization_loop(self):
        """Main optimization loop"""
        while self.optimization_active:
            try:
                if len(self.performance_history) >= 10:  # Need some history to optimize
                    self._perform_optimization_step()
                time.sleep(self.optimization_interval)
            except Exception as e:
                self.logger.error(f"Error in optimization loop: {str(e)}")
                time.sleep(self.optimization_interval)
    
    def _perform_optimization_step(self):
        """Perform one optimization step"""
        if not self.parameters:
            return
        
        # Calculate current performance score
        current_score = self._calculate_performance_score(self.current_performance)
        
        # Decide whether to explore or exploit
        if np.random.random() < self.exploration_rate:
            # Exploration: try random parameter changes
            self._explore_parameters()
        else:
            # Exploitation: make targeted improvements
            self._exploit_best_parameters()
        
        # Decay exploration rate
        self.exploration_rate *= self.exploration_decay
        self.exploration_rate = max(self.exploration_rate, 0.05)  # Minimum exploration
        
        # Record optimization step
        self.optimization_history.append({
            "timestamp": time.time(),
            "performance_score": current_score,
            "parameters": {name: param.current_value for name, param in self.parameters.items()},
            "exploration_rate": self.exploration_rate
        })
    
    def _explore_parameters(self):
        """Explore by making random parameter adjustments"""
        # Select a random parameter to adjust
        param_name = np.random.choice(list(self.parameters.keys()))
        param = self.parameters[param_name]
        
        # Make a random adjustment within bounds
        adjustment = np.random.uniform(-param.step_size, param.step_size)
        new_value = np.clip(
            param.current_value + adjustment,
            param.min_value,
            param.max_value
        )
        
        param.current_value = new_value
        self.logger.debug(f"Exploration: adjusted {param_name} to {new_value:.4f}")
    
    def _exploit_best_parameters(self):
        """Exploit by making targeted improvements based on historical performance"""
        if len(self.optimization_history) < 5:
            return
        
        # Analyze recent performance trends
        recent_history = self.optimization_history[-10:]
        
        # Find parameters that correlate with better performance
        parameter_impacts = self._analyze_parameter_impacts(recent_history)
        
        # Adjust the parameter with the highest positive impact
        best_param = max(parameter_impacts.items(), key=lambda x: abs(x[1]))
        param_name, impact = best_param
        
        if param_name in self.parameters:
            param = self.parameters[param_name]
            
            # Adjust in the direction of positive impact
            adjustment = param.step_size if impact > 0 else -param.step_size
            new_value = np.clip(
                param.current_value + adjustment,
                param.min_value,
                param.max_value
            )
            
            param.current_value = new_value
            self.logger.debug(f"Exploitation: adjusted {param_name} to {new_value:.4f} (impact: {impact:.4f})")
    
    def _analyze_parameter_impacts(self, history: List[Dict[str, Any]]) -> Dict[str, float]:
        """Analyze how parameter changes impact performance"""
        impacts = defaultdict(float)
        
        for i in range(1, len(history)):
            prev_entry = history[i-1]
            curr_entry = history[i]
            
            performance_change = curr_entry["performance_score"] - prev_entry["performance_score"]
            
            for param_name in self.parameters.keys():
                param_change = (curr_entry["parameters"][param_name] - 
                              prev_entry["parameters"][param_name])
                
                if param_change != 0:
                    # Calculate correlation between parameter change and performance change
                    impact = performance_change / param_change
                    impacts[param_name] += impact
        
        # Average the impacts
        for param_name in impacts:
            impacts[param_name] /= (len(history) - 1)
        
        return dict(impacts)
    
    def _calculate_performance_score(self, metrics: Optional[PerformanceMetrics]) -> float:
        """Calculate a single performance score based on optimization target"""
        if not metrics:
            return 0.0
        
        if self.target == OptimizationTarget.MINIMIZE_COST:
            return 1.0 / (1.0 + metrics.cost_per_task)
        
        elif self.target == OptimizationTarget.MAXIMIZE_THROUGHPUT:
            return metrics.throughput
        
        elif self.target == OptimizationTarget.MINIMIZE_LATENCY:
            return 1.0 / (1.0 + metrics.latency)
        
        elif self.target == OptimizationTarget.BALANCE_ALL:
            # Weighted combination of all factors
            throughput_score = metrics.throughput / 100.0  # Normalize
            latency_score = 1.0 / (1.0 + metrics.latency)
            cost_score = 1.0 / (1.0 + metrics.cost_per_task)
            error_score = 1.0 - metrics.error_rate
            
            return (throughput_score * 0.3 + latency_score * 0.3 + 
                   cost_score * 0.2 + error_score * 0.2)
        
        return 0.0
    
    def _is_better_performance(self, new_metrics: PerformanceMetrics, 
                              current_best: Optional[PerformanceMetrics]) -> bool:
        """Check if new metrics represent better performance"""
        if current_best is None:
            return True
        
        new_score = self._calculate_performance_score(new_metrics)
        best_score = self._calculate_performance_score(current_best)
        
        return new_score > best_score
    
    def get_optimization_report(self) -> Dict[str, Any]:
        """Generate comprehensive optimization report"""
        if not self.performance_history:
            return {"status": "no_data"}
        
        current_score = self._calculate_performance_score(self.current_performance)
        baseline_score = self._calculate_performance_score(self.baseline_performance)
        best_score = self._calculate_performance_score(self.best_performance)
        
        improvement = ((current_score - baseline_score) / baseline_score * 100 
                      if baseline_score > 0 else 0)
        
        return {
            "optimization_target": self.target.value,
            "current_performance_score": current_score,
            "baseline_performance_score": baseline_score,
            "best_performance_score": best_score,
            "improvement_percentage": improvement,
            "optimization_steps": len(self.optimization_history),
            "current_parameters": {
                name: param.current_value 
                for name, param in self.parameters.items()
            },
            "exploration_rate": self.exploration_rate,
            "recent_performance_trend": self._calculate_performance_trend()
        }
    
    def _calculate_performance_trend(self) -> str:
        """Calculate recent performance trend"""
        if len(self.performance_history) < 10:
            return "insufficient_data"
        
        recent_scores = [self._calculate_performance_score(metrics) 
                        for metrics in list(self.performance_history)[-10:]]
        
        # Simple linear trend calculation
        x = np.arange(len(recent_scores))
        slope = np.polyfit(x, recent_scores, 1)[0]
        
        if slope > 0.01:
            return "improving"
        elif slope < -0.01:
            return "declining"
        else:
            return "stable"
    
    def reset_optimization(self):
        """Reset optimization state"""
        self.performance_history.clear()
        self.optimization_history.clear()
        self.baseline_performance = None
        self.best_performance = None
        self.current_performance = None
        self.exploration_rate = 0.2
        self.logger.info("Optimization state reset")

class ResourceOptimizationManager:
    """Comprehensive resource optimization manager"""
    
    def __init__(self, resource_monitor: ResourceMonitor, 
                 task_scheduler: CostAwareTaskScheduler):
        self.resource_monitor = resource_monitor
        self.task_scheduler = task_scheduler
        self.optimizer = AdaptiveOptimizer()
        
        # Optimization parameters
        self._setup_optimization_parameters()
        
        # Performance tracking
        self.performance_tracker_active = False
        self.performance_thread: Optional[threading.Thread] = None
        
        self.logger = logging.getLogger(__name__)
    
    def _setup_optimization_parameters(self):
        """Setup default optimization parameters"""
        # Task scheduler parameters
        self.optimizer.add_parameter(OptimizationParameter(
            name="max_concurrent_tasks",
            current_value=5.0,
            min_value=1.0,
            max_value=20.0,
            step_size=1.0
        ))
        
        # Resource monitoring parameters
        self.optimizer.add_parameter(OptimizationParameter(
            name="monitoring_interval",
            current_value=1.0,
            min_value=0.1,
            max_value=10.0,
            step_size=0.1
        ))
        
        # Cost model parameters
        self.optimizer.add_parameter(OptimizationParameter(
            name="cpu_cost_multiplier",
            current_value=1.0,
            min_value=0.5,
            max_value=2.0,
            step_size=0.1
        ))
    
    def start_optimization(self):
        """Start comprehensive optimization"""
        # Start performance tracking
        self.performance_tracker_active = True
        self.performance_thread = threading.Thread(target=self._performance_tracking_loop)
        self.performance_thread.daemon = True
        self.performance_thread.start()
        
        # Start adaptive optimizer
        self.optimizer.start_optimization()
        
        self.logger.info("Resource optimization manager started")
    
    def stop_optimization(self):
        """Stop comprehensive optimization"""
        # Stop performance tracking
        self.performance_tracker_active = False
        if self.performance_thread:
            self.performance_thread.join()
        
        # Stop adaptive optimizer
        self.optimizer.stop_optimization()
        
        self.logger.info("Resource optimization manager stopped")
    
    def _performance_tracking_loop(self):
        """Track performance metrics for optimization"""
        while self.performance_tracker_active:
            try:
                metrics = self._collect_performance_metrics()
                if metrics:
                    self.optimizer.record_performance(metrics)
                    self._apply_optimized_parameters()
                
                time.sleep(5.0)  # Collect metrics every 5 seconds
            except Exception as e:
                self.logger.error(f"Error in performance tracking: {str(e)}")
                time.sleep(5.0)
    
    def _collect_performance_metrics(self) -> Optional[PerformanceMetrics]:
        """Collect current performance metrics"""
        resource_metrics = self.resource_monitor.get_current_metrics()
        scheduler_status = self.task_scheduler.get_scheduler_status()
        
        if not resource_metrics:
            return None
        
        # Calculate throughput (tasks completed per second)
        completed_tasks = scheduler_status["completed_tasks"]
        throughput = completed_tasks / max(time.time() - self.task_scheduler.resource_monitor.start_time, 1)
        
        # Calculate average latency (simplified)
        avg_latency = resource_metrics.cpu_percent / 100.0 * 2.0  # Rough approximation
        
        # Calculate cost per task
        total_cost = scheduler_status["total_cost"]
        cost_per_task = total_cost / max(completed_tasks, 1)
        
        # Calculate error rate (simplified)
        error_rate = 0.0  # Would need actual error tracking
        
        return PerformanceMetrics(
            timestamp=time.time(),
            throughput=throughput,
            latency=avg_latency,
            cost_per_task=cost_per_task,
            resource_utilization={
                "cpu": resource_metrics.cpu_percent,
                "memory": resource_metrics.memory_percent,
                "disk": resource_metrics.disk_usage
            },
            error_rate=error_rate
        )
    
    def _apply_optimized_parameters(self):
        """Apply optimized parameters to system components"""
        # Apply task scheduler parameters
        max_concurrent = int(self.optimizer.parameters["max_concurrent_tasks"].current_value)
        if max_concurrent != self.task_scheduler.max_concurrent_tasks:
            self.task_scheduler.max_concurrent_tasks = max_concurrent
            self.logger.debug(f"Updated max_concurrent_tasks to {max_concurrent}")
        
        # Apply monitoring parameters
        monitoring_interval = self.optimizer.parameters["monitoring_interval"].current_value
        if abs(monitoring_interval - self.resource_monitor.monitoring_interval) > 0.01:
            self.resource_monitor.monitoring_interval = monitoring_interval
            self.logger.debug(f"Updated monitoring_interval to {monitoring_interval:.2f}")
        
        # Apply cost model parameters
        cost_multiplier = self.optimizer.parameters["cpu_cost_multiplier"].current_value
        base_cpu_cost = 0.001
        new_cpu_cost = base_cpu_cost * cost_multiplier
        if abs(new_cpu_cost - self.task_scheduler.cost_model.cpu_cost_per_second) > 0.0001:
            self.task_scheduler.cost_model.cpu_cost_per_second = new_cpu_cost
            self.logger.debug(f"Updated CPU cost to {new_cpu_cost:.6f}")
    
    def get_comprehensive_report(self) -> Dict[str, Any]:
        """Get comprehensive optimization report"""
        return {
            "resource_summary": self.resource_monitor.get_resource_summary(),
            "scheduler_status": self.task_scheduler.get_scheduler_status(),
            "optimization_report": self.optimizer.get_optimization_report(),
            "system_health": self._assess_system_health()
        }
    
    def _assess_system_health(self) -> Dict[str, Any]:
        """Assess overall system health"""
        resource_summary = self.resource_monitor.get_resource_summary()
        scheduler_status = self.task_scheduler.get_scheduler_status()
        
        health_score = 100.0
        issues = []
        
        # Check resource utilization
        if "current" in resource_summary:
            cpu_usage = resource_summary["current"]["cpu_percent"]
            memory_usage = resource_summary["current"]["memory_percent"]
            
            if cpu_usage > 90:
                health_score -= 20
                issues.append(f"High CPU usage: {cpu_usage:.1f}%")
            elif cpu_usage > 80:
                health_score -= 10
                issues.append(f"Elevated CPU usage: {cpu_usage:.1f}%")
            
            if memory_usage > 95:
                health_score -= 25
                issues.append(f"Critical memory usage: {memory_usage:.1f}%")
            elif memory_usage > 85:
                health_score -= 15
                issues.append(f"High memory usage: {memory_usage:.1f}%")
        
        # Check task queue health
        queue_size = scheduler_status["queue_size"]
        if queue_size > 100:
            health_score -= 15
            issues.append(f"Large task queue: {queue_size} tasks")
        elif queue_size > 50:
            health_score -= 5
            issues.append(f"Growing task queue: {queue_size} tasks")
        
        # Determine health status
        if health_score >= 90:
            status = "excellent"
        elif health_score >= 75:
            status = "good"
        elif health_score >= 60:
            status = "fair"
        elif health_score >= 40:
            status = "poor"
        else:
            status = "critical"
        
        return {
            "health_score": health_score,
            "status": status,
            "issues": issues,
            "recommendations": self._generate_recommendations(issues)
        }
    
    def _generate_recommendations(self, issues: List[str]) -> List[str]:
        """Generate recommendations based on identified issues"""
        recommendations = []
        
        for issue in issues:
            if "CPU usage" in issue:
                recommendations.append("Consider reducing concurrent tasks or optimizing CPU-intensive operations")
            elif "memory usage" in issue:
                recommendations.append("Clear caches, reduce memory buffers, or increase available memory")
            elif "task queue" in issue:
                recommendations.append("Increase concurrent task limit or optimize task processing speed")
        
        if not recommendations:
            recommendations.append("System is performing well - continue monitoring")
        
        return recommendations
```

## Practical Use Cases

### Use Case 1: Cloud-Based AI Service

```python
# Example: Optimizing a cloud-based AI inference service
class AIInferenceService:
    """Cloud-based AI inference service with resource optimization"""
    
    def __init__(self):
        # Initialize resource monitoring
        self.resource_monitor = ResourceMonitor()
        self.resource_monitor.add_limit(ResourceLimit(
            resource_type=ResourceType.CPU,
            max_value=80.0,  # 80% CPU threshold
            warning_callback=self._handle_cpu_warning
        ))
        
        # Initialize cost model for cloud resources
        cost_model = CostModel(
            cpu_cost_per_second=0.002,    # $0.002 per CPU second
            memory_cost_per_gb_hour=0.05, # $0.05 per GB-hour
            api_cost_per_call=0.001,      # $0.001 per API call
            storage_cost_per_gb_month=0.02, # $0.02 per GB-month
            network_cost_per_gb=0.01      # $0.01 per GB transfer
        )
        
        # Initialize task scheduler
        self.task_scheduler = CostAwareTaskScheduler(
            resource_monitor=self.resource_monitor,
            cost_model=cost_model,
            max_concurrent_tasks=10,
            hourly_budget=50.0  # $50/hour budget
        )
        
        # Initialize optimization manager
        self.optimization_manager = ResourceOptimizationManager(
            resource_monitor=self.resource_monitor,
            task_scheduler=self.task_scheduler
        )
        
        # Service state
        self.active_models = {}
        self.request_queue = []
        
    def start_service(self):
        """Start the AI inference service"""
        self.resource_monitor.start_monitoring()
        self.task_scheduler.start()
        self.optimization_manager.start_optimization()
        print("AI Inference Service started with resource optimization")
    
    def stop_service(self):
        """Stop the AI inference service"""
        self.optimization_manager.stop_optimization()
        self.task_scheduler.stop()
        self.resource_monitor.stop_monitoring()
        print("AI Inference Service stopped")
    
    def process_inference_request(self, model_name: str, input_data: Any) -> str:
        """Process an AI inference request"""
        # Create inference task
        task_requirements = TaskRequirements(
            cpu_seconds=2.0,      # Estimated 2 seconds of CPU
            memory_gb=1.5,        # 1.5 GB memory requirement
            api_calls=1,          # One inference API call
            storage_gb=0.1,       # 100 MB temporary storage
            network_gb=0.01       # 10 MB network transfer
        )
        
        task = Task(
            task_id=f"inference_{int(time.time() * 1000)}",
            priority=TaskPriority.NORMAL,
            requirements=task_requirements,
            task_function=self._run_inference,
            task_args=(model_name, input_data)
        )
        
        # Submit task to scheduler
        task_id = self.task_scheduler.submit_task(task)
        return task_id
    
    def _run_inference(self, model_name: str, input_data: Any) -> Dict[str, Any]:
        """Run AI model inference"""
        start_time = time.time()
        
        try:
            # Simulate model loading if not cached
            if model_name not in self.active_models:
                print(f"Loading model: {model_name}")
                time.sleep(0.5)  # Simulate model loading time
                self.active_models[model_name] = f"model_instance_{model_name}"
            
            # Simulate inference processing
            print(f"Running inference with {model_name}")
            time.sleep(1.5)  # Simulate inference time
            
            # Generate mock result
            result = {
                "model": model_name,
                "prediction": f"result_for_{hash(str(input_data)) % 1000}",
                "confidence": 0.95,
                "processing_time": time.time() - start_time
            }
            
            return result
            
        except Exception as e:
            return {
                "error": str(e),
                "model": model_name,
                "processing_time": time.time() - start_time
            }
    
    def _handle_cpu_warning(self, metrics: ResourceMetrics):
        """Handle CPU usage warning"""
        print(f"CPU usage warning: {metrics.cpu_percent:.1f}%")
        # Temporarily reduce concurrent tasks
        if self.task_scheduler.max_concurrent_tasks > 2:
            self.task_scheduler.max_concurrent_tasks -= 1
            print(f"Reduced concurrent tasks to {self.task_scheduler.max_concurrent_tasks}")
    
    def get_service_status(self) -> Dict[str, Any]:
        """Get comprehensive service status"""
        return {
            "service_status": "running",
            "active_models": list(self.active_models.keys()),
            "optimization_report": self.optimization_manager.get_comprehensive_report()
        }

# Usage example
if __name__ == "__main__":
    service = AIInferenceService()
    service.start_service()
    
    # Process some inference requests
    for i in range(5):
        task_id = service.process_inference_request(
            model_name=f"model_{i % 3}",
            input_data={"text": f"sample input {i}"}
        )
        print(f"Submitted inference task: {task_id}")
        time.sleep(0.1)
    
    # Let it run for a bit
    time.sleep(10)
    
    # Check status
    status = service.get_service_status()
    print(f"Service Status: {json.dumps(status, indent=2)}")
    
    service.stop_service()
```

### Use Case 2: Distributed Data Processing Pipeline

```python
# Example: Resource-aware distributed data processing
class DataProcessingPipeline:
    """Distributed data processing pipeline with resource optimization"""
    
    def __init__(self, worker_nodes: List[str]):
        self.worker_nodes = worker_nodes
        self.node_optimizers = {}
        
        # Initialize optimization for each worker node
        for node in worker_nodes:
            resource_monitor = ResourceMonitor()
            cost_model = CostModel(
                cpu_cost_per_second=0.001,
                memory_cost_per_gb_hour=0.02,
                storage_cost_per_gb_month=0.01,
                network_cost_per_gb=0.005
            )
            
            task_scheduler = CostAwareTaskScheduler(
                resource_monitor=resource_monitor,
                cost_model=cost_model,
                max_concurrent_tasks=8,
                hourly_budget=20.0
            )
            
            optimizer = ResourceOptimizationManager(
                resource_monitor=resource_monitor,
                task_scheduler=task_scheduler
            )
            
            self.node_optimizers[node] = {
                "monitor": resource_monitor,
                "scheduler": task_scheduler,
                "optimizer": optimizer
            }
        
        # Pipeline state
        self.pipeline_active = False
        self.processed_batches = 0
        self.total_cost = 0.0
    
    def start_pipeline(self):
        """Start the data processing pipeline"""
        for node, components in self.node_optimizers.items():
            components["monitor"].start_monitoring()
            components["scheduler"].start()
            components["optimizer"].start_optimization()
            print(f"Started optimization on node: {node}")
        
        self.pipeline_active = True
        print("Data processing pipeline started")
    
    def stop_pipeline(self):
        """Stop the data processing pipeline"""
        self.pipeline_active = False
        
        for node, components in self.node_optimizers.items():
            components["optimizer"].stop_optimization()
            components["scheduler"].stop()
            components["monitor"].stop_monitoring()
            print(f"Stopped optimization on node: {node}")
        
        print("Data processing pipeline stopped")
    
    def process_data_batch(self, batch_data: List[Dict[str, Any]], 
                          processing_type: str = "standard") -> str:
        """Process a batch of data across worker nodes"""
        if not self.pipeline_active:
            raise RuntimeError("Pipeline is not active")
        
        # Determine resource requirements based on processing type
        if processing_type == "heavy":
            cpu_per_item = 0.5
            memory_per_item = 0.2
        elif processing_type == "light":
            cpu_per_item = 0.1
            memory_per_item = 0.05
        else:  # standard
            cpu_per_item = 0.2
            memory_per_item = 0.1
        
        # Split batch across available nodes
        batch_size = len(batch_data)
        items_per_node = max(1, batch_size // len(self.worker_nodes))
        
        task_ids = []
        
        for i, node in enumerate(self.worker_nodes):
            start_idx = i * items_per_node
            end_idx = min(start_idx + items_per_node, batch_size)
            
            if start_idx >= batch_size:
                break
            
            node_batch = batch_data[start_idx:end_idx]
            
            # Create processing task
            task_requirements = TaskRequirements(
                cpu_seconds=len(node_batch) * cpu_per_item,
                memory_gb=len(node_batch) * memory_per_item,
                storage_gb=len(node_batch) * 0.01,  # 10 MB per item
                network_gb=len(node_batch) * 0.001  # 1 MB per item
            )
            
            task = Task(
                task_id=f"batch_{self.processed_batches}_{node}_{int(time.time())}",
                priority=TaskPriority.NORMAL,
                requirements=task_requirements,
                task_function=self._process_node_batch,
                task_args=(node_batch, processing_type, node)
            )
            
            # Submit to appropriate node scheduler
            scheduler = self.node_optimizers[node]["scheduler"]
            task_id = scheduler.submit_task(task)
            task_ids.append(task_id)
        
        self.processed_batches += 1
        return f"batch_{self.processed_batches}_tasks_{len(task_ids)}"
    
    def _process_node_batch(self, batch_data: List[Dict[str, Any]], 
                           processing_type: str, node: str) -> Dict[str, Any]:
        """Process a batch of data on a specific node"""
        start_time = time.time()
        processed_items = []
        
        try:
            for item in batch_data:
                # Simulate different processing types
                if processing_type == "heavy":
                    time.sleep(0.3)  # Heavy processing
                    result = {"processed": item, "type": "heavy", "node": node}
                elif processing_type == "light":
                    time.sleep(0.05)  # Light processing
                    result = {"processed": item, "type": "light", "node": node}
                else:
                    time.sleep(0.1)  # Standard processing
                    result = {"processed": item, "type": "standard", "node": node}
                
                processed_items.append(result)
            
            return {
                "node": node,
                "processed_count": len(processed_items),
                "processing_type": processing_type,
                "processing_time": time.time() - start_time,
                "results": processed_items
            }
            
        except Exception as e:
            return {
                "node": node,
                "error": str(e),
                "processing_time": time.time() - start_time
            }
    
    def get_pipeline_status(self) -> Dict[str, Any]:
        """Get comprehensive pipeline status"""
        node_statuses = {}
        total_cost = 0.0
        
        for node, components in self.node_optimizers.items():
            report = components["optimizer"].get_comprehensive_report()
            node_statuses[node] = report
            
            if "scheduler_status" in report:
                total_cost += report["scheduler_status"].get("total_cost", 0.0)
        
        return {
            "pipeline_active": self.pipeline_active,
            "processed_batches": self.processed_batches,
            "total_cost": total_cost,
            "worker_nodes": len(self.worker_nodes),
            "node_statuses": node_statuses
        }

# Usage example
if __name__ == "__main__":
    # Initialize pipeline with worker nodes
    pipeline = DataProcessingPipeline(["worker-1", "worker-2", "worker-3"])
    pipeline.start_pipeline()
    
    # Process some data batches
    sample_data = [
        {"id": i, "data": f"sample_data_{i}"} 
        for i in range(20)
    ]
    
    # Process different types of batches
    batch_id_1 = pipeline.process_data_batch(sample_data[:10], "standard")
    batch_id_2 = pipeline.process_data_batch(sample_data[10:15], "heavy")
    batch_id_3 = pipeline.process_data_batch(sample_data[15:], "light")
    
    print(f"Submitted batches: {batch_id_1}, {batch_id_2}, {batch_id_3}")
    
    # Let it process for a while
    time.sleep(15)
    
    # Check pipeline status
    status = pipeline.get_pipeline_status()
    print(f"Pipeline Status: {json.dumps(status, indent=2)}")
    
    pipeline.stop_pipeline()
```

## Advanced Techniques

### Predictive Resource Scaling

```python
class PredictiveScaler:
    """Predictive resource scaling based on historical patterns"""
    
    def __init__(self, lookback_hours: int = 24):
        self.lookback_hours = lookback_hours
        self.usage_history: deque = deque(maxlen=lookback_hours * 60)  # Minute-level data
        self.scaling_predictions: Dict[str, float] = {}
        
    def record_usage(self, timestamp: float, cpu_usage: float, 
                    memory_usage: float, task_count: int):
        """Record resource usage data point"""
        self.usage_history.append({
            "timestamp": timestamp,
            "cpu_usage": cpu_usage,
            "memory_usage": memory_usage,
            "task_count": task_count
        })
    
    def predict_scaling_needs(self, horizon_minutes: int = 30) -> Dict[str, Any]:
        """Predict resource scaling needs for the next horizon"""
        if len(self.usage_history) < 60:  # Need at least 1 hour of data
            return {"status": "insufficient_data"}
        
        # Extract time series data
        timestamps = [point["timestamp"] for point in self.usage_history]
        cpu_usage = [point["cpu_usage"] for point in self.usage_history]
        memory_usage = [point["memory_usage"] for point in self.usage_history]
        task_counts = [point["task_count"] for point in self.usage_history]
        
        # Simple trend-based prediction
        current_time = time.time()
        future_time = current_time + (horizon_minutes * 60)
        
        # Predict CPU usage
        cpu_trend = self._calculate_trend(timestamps, cpu_usage)
        predicted_cpu = cpu_usage[-1] + (cpu_trend * horizon_minutes)
        
        # Predict memory usage
        memory_trend = self._calculate_trend(timestamps, memory_usage)
        predicted_memory = memory_usage[-1] + (memory_trend * horizon_minutes)
        
        # Predict task load
        task_trend = self._calculate_trend(timestamps, task_counts)
        predicted_tasks = max(0, task_counts[-1] + (task_trend * horizon_minutes))
        
        # Generate scaling recommendations
        recommendations = self._generate_scaling_recommendations(
            predicted_cpu, predicted_memory, predicted_tasks
        )
        
        return {
            "horizon_minutes": horizon_minutes,
            "predictions": {
                "cpu_usage": max(0, min(100, predicted_cpu)),
                "memory_usage": max(0, min(100, predicted_memory)),
                "task_count": int(predicted_tasks)
            },
            "current_values": {
                "cpu_usage": cpu_usage[-1],
                "memory_usage": memory_usage[-1],
                "task_count": task_counts[-1]
            },
            "recommendations": recommendations
        }
    
    def _calculate_trend(self, timestamps: List[float], values: List[float]) -> float:
        """Calculate trend using simple linear regression"""
        if len(timestamps) < 2:
            return 0.0
        
        # Use last 30 minutes for trend calculation
        recent_count = min(30, len(timestamps))
        recent_timestamps = timestamps[-recent_count:]
        recent_values = values[-recent_count:]
        
        # Normalize timestamps to minutes from start
        start_time = recent_timestamps[0]
        x = [(t - start_time) / 60.0 for t in recent_timestamps]
        y = recent_values
        
        # Simple linear regression
        n = len(x)
        sum_x = sum(x)
        sum_y = sum(y)
        sum_xy = sum(x[i] * y[i] for i in range(n))
        sum_x2 = sum(xi * xi for xi in x)
        
        if n * sum_x2 - sum_x * sum_x == 0:
            return 0.0
        
        slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x * sum_x)
        return slope
    
    def _generate_scaling_recommendations(self, predicted_cpu: float, 
                                        predicted_memory: float, 
                                        predicted_tasks: float) -> List[str]:
        """Generate scaling recommendations based on predictions"""
        recommendations = []
        
        if predicted_cpu > 80:
            recommendations.append("Scale up CPU resources - high usage predicted")
        elif predicted_cpu < 20:
            recommendations.append("Consider scaling down CPU resources - low usage predicted")
        
        if predicted_memory > 85:
            recommendations.append("Scale up memory resources - high usage predicted")
        elif predicted_memory < 25:
            recommendations.append("Consider scaling down memory resources - low usage predicted")
        
        if predicted_tasks > 50:
            recommendations.append("Increase concurrent task limit - high load predicted")
        elif predicted_tasks < 5:
            recommendations.append("Consider reducing concurrent task limit - low load predicted")
        
        if not recommendations:
            recommendations.append("Current resource allocation appears optimal")
        
        return recommendations
```

### Multi-Objective Optimization

```python
from typing import List, Tuple
import numpy as np

class MultiObjectiveOptimizer:
    """Multi-objective optimization using Pareto efficiency"""
    
    def __init__(self, objectives: List[str]):
        self.objectives = objectives  # e.g., ["cost", "latency", "throughput"]
        self.pareto_solutions: List[Dict[str, Any]] = []
        self.current_solution: Optional[Dict[str, Any]] = None
        
    def evaluate_solution(self, parameters: Dict[str, float], 
                         metrics: Dict[str, float]) -> Dict[str, Any]:
        """Evaluate a solution against all objectives"""
        solution = {
            "parameters": parameters.copy(),
            "metrics": metrics.copy(),
            "objective_scores": {}
        }
        
        # Calculate objective scores (lower is better for all)
        for objective in self.objectives:
            if objective == "cost":
                solution["objective_scores"][objective] = metrics.get("cost_per_task", 1.0)
            elif objective == "latency":
                solution["objective_scores"][objective] = metrics.get("latency", 1.0)
            elif objective == "throughput":
                # Invert throughput since higher is better
                solution["objective_scores"][objective] = 1.0 / max(metrics.get("throughput", 1.0), 0.1)
            elif objective == "error_rate":
                solution["objective_scores"][objective] = metrics.get("error_rate", 0.0)
        
        return solution
    
    def update_pareto_front(self, new_solution: Dict[str, Any]):
        """Update Pareto front with new solution"""
        # Check if new solution is dominated by existing solutions
        is_dominated = False
        solutions_to_remove = []
        
        for i, existing_solution in enumerate(self.pareto_solutions):
            dominance = self._compare_solutions(new_solution, existing_solution)
            
            if dominance == "dominated":
                is_dominated = True
                break
            elif dominance == "dominates":
                solutions_to_remove.append(i)
        
        # Remove dominated solutions
        for i in reversed(solutions_to_remove):
            self.pareto_solutions.pop(i)
        
        # Add new solution if it's not dominated
        if not is_dominated:
            self.pareto_solutions.append(new_solution)
    
    def _compare_solutions(self, solution1: Dict[str, Any], 
                          solution2: Dict[str, Any]) -> str:
        """Compare two solutions for Pareto dominance"""
        scores1 = solution1["objective_scores"]
        scores2 = solution2["objective_scores"]
        
        better_count = 0
        worse_count = 0
        
        for objective in self.objectives:
            score1 = scores1.get(objective, float('inf'))
            score2 = scores2.get(objective, float('inf'))
            
            if score1 < score2:
                better_count += 1
            elif score1 > score2:
                worse_count += 1
        
        if better_count > 0 and worse_count == 0:
            return "dominates"  # solution1 dominates solution2
        elif worse_count > 0 and better_count == 0:
            return "dominated"  # solution1 is dominated by solution2
        else:
            return "non_dominated"  # Neither dominates
    
    def select_best_solution(self, preference_weights: Dict[str, float] = None) -> Dict[str, Any]:
        """Select best solution from Pareto front based on preferences"""
        if not self.pareto_solutions:
            return None
        
        if preference_weights is None:
            # Equal weights for all objectives
            preference_weights = {obj: 1.0 / len(self.objectives) for obj in self.objectives}
        
        best_solution = None
        best_weighted_score = float('inf')
        
        for solution in self.pareto_solutions:
            weighted_score = 0.0
            
            for objective in self.objectives:
                score = solution["objective_scores"].get(objective, float('inf'))
                weight = preference_weights.get(objective, 0.0)
                weighted_score += score * weight
            
            if weighted_score < best_weighted_score:
                best_weighted_score = weighted_score
                best_solution = solution
        
        return best_solution
    
    def get_pareto_analysis(self) -> Dict[str, Any]:
        """Get analysis of Pareto front"""
        if not self.pareto_solutions:
            return {"status": "no_solutions"}
        
        # Calculate statistics for each objective
        objective_stats = {}
        
        for objective in self.objectives:
            scores = [sol["objective_scores"].get(objective, 0) for sol in self.pareto_solutions]
            objective_stats[objective] = {
                "min": min(scores),
                "max": max(scores),
                "mean": sum(scores) / len(scores),
                "std": np.std(scores) if len(scores) > 1 else 0.0
            }
        
        return {
            "pareto_front_size": len(self.pareto_solutions),
            "objective_statistics": objective_stats,
            "solutions": self.pareto_solutions
        }
```

## Performance Monitoring and Analytics

```python
class ResourceOptimizationAnalytics:
    """Advanced analytics for resource optimization"""
    
    def __init__(self):
        self.optimization_events: List[Dict[str, Any]] = []
        self.performance_snapshots: List[Dict[str, Any]] = []
        self.cost_tracking: Dict[str, List[float]] = defaultdict(list)
        
    def record_optimization_event(self, event_type: str, details: Dict[str, Any]):
        """Record an optimization event"""
        event = {
            "timestamp": time.time(),
            "event_type": event_type,
            "details": details
        }
        self.optimization_events.append(event)
    
    def take_performance_snapshot(self, system_metrics: Dict[str, Any]):
        """Take a snapshot of current system performance"""
        snapshot = {
            "timestamp": time.time(),
            "metrics": system_metrics.copy()
        }
        self.performance_snapshots.append(snapshot)
    
    def track_costs(self, cost_category: str, cost_value: float):
        """Track costs by category"""
        self.cost_tracking[cost_category].append(cost_value)
    
    def generate_optimization_report(self, time_window_hours: int = 24) -> Dict[str, Any]:
        """Generate comprehensive optimization report"""
        current_time = time.time()
        window_start = current_time - (time_window_hours * 3600)
        
        # Filter events and snapshots to time window
        recent_events = [
            event for event in self.optimization_events 
            if event["timestamp"] >= window_start
        ]
        
        recent_snapshots = [
            snapshot for snapshot in self.performance_snapshots 
            if snapshot["timestamp"] >= window_start
        ]
        
        # Analyze optimization effectiveness
        effectiveness_analysis = self._analyze_optimization_effectiveness(recent_snapshots)
        
        # Analyze cost trends
        cost_analysis = self._analyze_cost_trends(time_window_hours)
        
        # Analyze event patterns
        event_analysis = self._analyze_event_patterns(recent_events)
        
        return {
            "report_period": {
                "start_time": window_start,
                "end_time": current_time,
                "duration_hours": time_window_hours
            },
            "optimization_effectiveness": effectiveness_analysis,
            "cost_analysis": cost_analysis,
            "event_analysis": event_analysis,
            "recommendations": self._generate_optimization_recommendations(
                effectiveness_analysis, cost_analysis, event_analysis
            )
        }
    
    def _analyze_optimization_effectiveness(self, snapshots: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze how effective optimization has been"""
        if len(snapshots) < 2:
            return {"status": "insufficient_data"}
        
        # Calculate performance trends
        timestamps = [s["timestamp"] for s in snapshots]
        
        # Extract key metrics if available
        metrics_trends = {}
        
        for metric_name in ["cpu_usage", "memory_usage", "throughput", "latency", "cost_per_task"]:
            values = []
            for snapshot in snapshots:
                if "metrics" in snapshot and metric_name in snapshot["metrics"]:
                    values.append(snapshot["metrics"][metric_name])
            
            if len(values) >= 2:
                # Calculate trend
                start_value = values[0]
                end_value = values[-1]
                change_percent = ((end_value - start_value) / start_value * 100) if start_value != 0 else 0
                
                metrics_trends[metric_name] = {
                    "start_value": start_value,
                    "end_value": end_value,
                    "change_percent": change_percent,
                    "trend": "improving" if change_percent < 0 and metric_name in ["cpu_usage", "memory_usage", "latency", "cost_per_task"] 
                            or change_percent > 0 and metric_name == "throughput" else "declining"
                }
        
        return {
            "snapshots_analyzed": len(snapshots),
            "metrics_trends": metrics_trends,
            "overall_effectiveness": self._calculate_overall_effectiveness(metrics_trends)
        }
    
    def _analyze_cost_trends(self, time_window_hours: int) -> Dict[str, Any]:
        """Analyze cost trends across categories"""
        cost_analysis = {}
        
        for category, costs in self.cost_tracking.items():
            if costs:
                recent_costs = costs[-int(time_window_hours * 10):]  # Approximate recent costs
                
                cost_analysis[category] = {
                    "total_cost": sum(recent_costs),
                    "average_cost": sum(recent_costs) / len(recent_costs),
                    "cost_trend": "increasing" if len(recent_costs) > 1 and recent_costs[-1] > recent_costs[0] else "stable",
                    "cost_samples": len(recent_costs)
                }
        
        return cost_analysis
    
    def _analyze_event_patterns(self, events: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze patterns in optimization events"""
        event_counts = defaultdict(int)
        event_timeline = []
        
        for event in events:
            event_type = event["event_type"]
            event_counts[event_type] += 1
            event_timeline.append({
                "timestamp": event["timestamp"],
                "type": event_type
            })
        
        return {
            "total_events": len(events),
            "event_types": dict(event_counts),
            "most_common_event": max(event_counts.items(), key=lambda x: x[1])[0] if event_counts else None,
            "event_frequency": len(events) / 24.0 if events else 0  # Events per hour
        }
    
    def _calculate_overall_effectiveness(self, metrics_trends: Dict[str, Any]) -> str:
        """Calculate overall optimization effectiveness"""
        if not metrics_trends:
            return "unknown"
        
        improving_count = 0
        declining_count = 0
        
        for metric, trend_data in metrics_trends.items():
            if trend_data["trend"] == "improving":
                improving_count += 1
            elif trend_data["trend"] == "declining":
                declining_count += 1
        
        if improving_count > declining_count:
            return "effective"
        elif declining_count > improving_count:
            return "ineffective"
        else:
            return "neutral"
    
    def _generate_optimization_recommendations(self, effectiveness: Dict[str, Any], 
                                             costs: Dict[str, Any], 
                                             events: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on analysis"""
        recommendations = []
        
        # Effectiveness-based recommendations
        if effectiveness.get("overall_effectiveness") == "ineffective":
            recommendations.append("Review optimization parameters - current strategy may not be effective")
        
        # Cost-based recommendations
        for category, cost_data in costs.items():
            if cost_data.get("cost_trend") == "increasing":
                recommendations.append(f"Monitor {category} costs - showing increasing trend")
        
        # Event-based recommendations
        event_frequency = events.get("event_frequency", 0)
        if event_frequency > 10:  # More than 10 events per hour
            recommendations.append("High optimization event frequency - consider adjusting optimization intervals")
        elif event_frequency < 0.1:  # Less than 1 event per 10 hours
            recommendations.append("Low optimization activity - verify optimization is running correctly")
        
        if not recommendations:
            recommendations.append("System optimization appears to be functioning well")
        
        return recommendations
```

## Best Practices

### Resource Optimization Best Practices

1. **Monitoring and Measurement**
   - Implement comprehensive resource monitoring from the start
   - Use multiple metrics to get a complete picture
   - Set up alerting for resource threshold breaches
   - Regularly review and adjust monitoring thresholds

2. **Cost Management**
   - Track costs at granular levels (per task, per user, per feature)
   - Set up budget alerts and automatic cost controls
   - Regularly review cost allocation and optimization opportunities
   - Consider different pricing models (on-demand vs. reserved capacity)

3. **Performance Optimization**
   - Start with baseline measurements before optimization
   - Use A/B testing for optimization strategies
   - Implement gradual changes rather than dramatic shifts
   - Monitor for unintended consequences of optimizations

4. **Scalability Planning**
   - Design for horizontal scaling from the beginning
   - Use predictive scaling based on historical patterns
   - Implement graceful degradation under resource constraints
   - Plan for peak load scenarios

5. **Security and Compliance**
   - Ensure resource optimization doesn't compromise security
   - Maintain audit trails for resource allocation decisions
   - Consider compliance requirements in optimization strategies
   - Implement proper access controls for optimization systems

## Common Pitfalls

### Pitfalls to Avoid

1. **Over-Optimization**
   - Optimizing too frequently can cause system instability
   - Making too many changes simultaneously makes it hard to identify what works
   - Focusing on micro-optimizations while ignoring major inefficiencies

2. **Insufficient Monitoring**
   - Not monitoring the right metrics
   - Monitoring at too coarse a granularity
   - Ignoring resource utilization patterns
   - Not setting up proper alerting

3. **Cost Blindness**
   - Not tracking costs in real-time
   - Ignoring hidden costs (network, storage, API calls)
   - Not considering total cost of ownership
   - Optimizing for performance without considering cost impact

4. **Scalability Issues**
   - Not planning for growth
   - Creating bottlenecks in the optimization system itself
   - Not testing optimization under load
   - Ignoring resource contention between different workloads

5. **Poor Error Handling**
   - Not handling resource exhaustion gracefully
   - Failing to recover from optimization failures
   - Not providing fallback mechanisms
   - Inadequate logging and debugging information

## Integration with Other Patterns

### Multi-Agent Systems
Resource-aware optimization integrates with multi-agent systems by:
- Coordinating resource allocation across multiple agents
- Implementing fair resource sharing policies
- Optimizing communication costs between agents
- Managing distributed resource pools

### Memory Management
Combines with memory management patterns through:
- Optimizing memory allocation strategies
- Implementing memory-aware task scheduling
- Coordinating garbage collection with resource optimization
- Managing memory pools across different workloads

### Exception Handling
Works with exception handling by:
- Implementing resource-aware error recovery
- Handling resource exhaustion scenarios
- Providing graceful degradation under constraints
- Managing optimization failures

### Planning
Integrates with planning systems through:
- Resource-aware task planning
- Optimizing execution plans based on resource availability
- Incorporating resource costs into planning decisions
- Dynamic replanning based on resource changes

## Success Metrics

### Resource Efficiency Metrics
- **Resource Utilization**: CPU, memory, disk, network utilization rates
- **Resource Waste**: Unused or underutilized resources
- **Scaling Efficiency**: How well the system scales with load
- **Resource Contention**: Conflicts and bottlenecks in resource access

### Cost Optimization Metrics
- **Cost per Task**: Average cost to complete a task
- **Cost Trends**: How costs change over time
- **Budget Adherence**: Staying within allocated budgets
- **Cost Efficiency**: Value delivered per dollar spent

### Performance Metrics
- **Throughput**: Tasks completed per unit time
- **Latency**: Response time for individual tasks
- **Availability**: System uptime and reliability
- **Quality of Service**: Meeting performance SLAs

### Optimization Effectiveness
- **Optimization Impact**: Measurable improvements from optimization
- **Convergence Time**: How quickly optimization reaches stable state
- **Stability**: Consistency of optimized performance
- **Adaptability**: How well optimization responds to changing conditions

## Chapter Summary

Resource-Aware Optimization is a critical pattern for building efficient and cost-effective agentic systems. This chapter covered:

### Core Concepts
- **Dynamic Resource Monitoring**: Real-time tracking of system resources
- **Adaptive Resource Allocation**: Intelligent distribution of resources based on demand
- **Cost-Aware Decision Making**: Incorporating cost considerations into all optimization decisions
- **Predictive Scaling**: Using historical data to anticipate resource needs
- **Multi-Objective Optimization**: Balancing multiple competing objectives

### Advanced Techniques
- **Reinforcement Learning-Based Optimization**: Using RL principles for adaptive optimization
- **Pareto-Efficient Resource Allocation**: Finding optimal trade-offs between objectives
- **Predictive Resource Scaling**: Anticipating future resource needs
- **Multi-Objective Optimization**: Balancing cost, performance, and reliability

### Implementation Patterns
- **Resource Monitor and Allocator**: Foundation for resource tracking and allocation
- **Cost-Aware Task Scheduler**: Intelligent task scheduling with cost considerations
- **Adaptive Performance Optimizer**: Self-improving optimization system
- **Comprehensive Optimization Manager**: Integrated optimization solution

### Best Practices
- Implement comprehensive monitoring from the start
- Use gradual optimization changes
- Consider total cost of ownership
- Plan for scalability and growth
- Implement proper error handling and recovery

### Next Steps
1. Implement basic resource monitoring in your system
2. Add cost tracking and budget controls
3. Experiment with adaptive optimization strategies
4. Integrate with other agentic patterns
5. Develop comprehensive analytics and reporting

### Practice Exercise
Build a resource-aware optimization system for a distributed computing cluster:
1. Implement resource monitoring across multiple nodes
2. Create a cost-aware task scheduler
3. Add predictive scaling capabilities
4. Implement multi-objective optimization
5. Create comprehensive monitoring and analytics
6. Test the system under various load conditions
7. Measure and report on optimization effectiveness

This foundation in resource-aware optimization will enable you to build efficient, cost-effective agentic systems that can adapt to changing conditions and scale effectively with demand.