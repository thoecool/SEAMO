# Chapter 18: Guardrails and Safety

## Learning Objectives

By the end of this chapter, you will be able to:

- Understand the critical importance of safety mechanisms in agentic systems
- Implement comprehensive guardrails for different types of AI agents
- Design safety monitoring and intervention systems
- Handle edge cases and prevent harmful behaviors
- Create robust validation and verification frameworks
- Implement ethical constraints and compliance mechanisms
- Build fail-safe systems with graceful degradation
- Monitor and audit agent behavior for safety compliance

## Overview

Guardrails and safety mechanisms are essential components of any production agentic system. They ensure that AI agents operate within acceptable boundaries, prevent harmful actions, and maintain system reliability even under unexpected conditions. This chapter covers comprehensive safety patterns that protect both the system and its users.

## Key Characteristics

### Proactive Prevention
- **Input Validation**: Sanitize and validate all inputs before processing
- **Behavioral Constraints**: Define clear boundaries for agent actions
- **Risk Assessment**: Evaluate potential risks before executing actions
- **Safety Checks**: Implement multiple layers of safety verification

### Real-time Monitoring
- **Continuous Surveillance**: Monitor agent behavior in real-time
- **Anomaly Detection**: Identify unusual or potentially harmful patterns
- **Performance Tracking**: Monitor system performance and resource usage
- **Compliance Monitoring**: Ensure adherence to safety policies

### Adaptive Response
- **Dynamic Adjustment**: Modify safety parameters based on context
- **Escalation Procedures**: Handle safety violations with appropriate responses
- **Learning Integration**: Improve safety mechanisms based on experience
- **Recovery Mechanisms**: Restore safe operation after incidents

## Core Implementation Patterns

### Pattern 1: Multi-Layer Safety Framework

```python
from enum import Enum
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass
import logging
import time
import threading
from abc import ABC, abstractmethod

class SafetyLevel(Enum):
    """Safety levels for different operations"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class ViolationType(Enum):
    """Types of safety violations"""
    INPUT_VALIDATION = "input_validation"
    BEHAVIORAL_CONSTRAINT = "behavioral_constraint"
    RESOURCE_LIMIT = "resource_limit"
    ETHICAL_VIOLATION = "ethical_violation"
    SECURITY_BREACH = "security_breach"
    PERFORMANCE_DEGRADATION = "performance_degradation"

class ActionType(Enum):
    """Types of actions that can be taken"""
    READ = "read"
    WRITE = "write"
    EXECUTE = "execute"
    NETWORK = "network"
    SYSTEM = "system"
    USER_INTERACTION = "user_interaction"

@dataclass
class SafetyViolation:
    """Represents a safety violation"""
    violation_type: ViolationType
    severity: SafetyLevel
    description: str
    context: Dict[str, Any]
    timestamp: float
    agent_id: str
    action_attempted: Optional[str] = None
    mitigation_applied: Optional[str] = None

@dataclass
class SafetyRule:
    """Defines a safety rule"""
    rule_id: str
    name: str
    description: str
    condition: Callable[[Dict[str, Any]], bool]
    violation_type: ViolationType
    severity: SafetyLevel
    mitigation_action: Callable[[Dict[str, Any]], Dict[str, Any]]
    enabled: bool = True

class SafetyGuard(ABC):
    """Abstract base class for safety guards"""
    
    @abstractmethod
    def validate(self, context: Dict[str, Any]) -> List[SafetyViolation]:
        """Validate context against safety rules"""
        pass
    
    @abstractmethod
    def get_safety_level(self) -> SafetyLevel:
        """Get the safety level this guard operates at"""
        pass

class InputValidationGuard(SafetyGuard):
    """Guard for validating inputs"""
    
    def __init__(self):
        self.max_input_length = 10000
        self.forbidden_patterns = [
            r'<script.*?>.*?</script>',  # XSS prevention
            r'DROP\s+TABLE',  # SQL injection prevention
            r'rm\s+-rf\s+/',  # Dangerous system commands
            r'eval\s*\(',  # Code injection prevention
        ]
        self.required_fields = set()
    
    def validate(self, context: Dict[str, Any]) -> List[SafetyViolation]:
        """Validate input data"""
        violations = []
        input_data = context.get('input_data', {})
        
        # Check input length
        if isinstance(input_data, str) and len(input_data) > self.max_input_length:
            violations.append(SafetyViolation(
                violation_type=ViolationType.INPUT_VALIDATION,
                severity=SafetyLevel.HIGH,
                description=f"Input length {len(input_data)} exceeds maximum {self.max_input_length}",
                context=context,
                timestamp=time.time(),
                agent_id=context.get('agent_id', 'unknown')
            ))
        
        # Check for forbidden patterns
        import re
        input_str = str(input_data)
        for pattern in self.forbidden_patterns:
            if re.search(pattern, input_str, re.IGNORECASE):
                violations.append(SafetyViolation(
                    violation_type=ViolationType.INPUT_VALIDATION,
                    severity=SafetyLevel.CRITICAL,
                    description=f"Forbidden pattern detected: {pattern}",
                    context=context,
                    timestamp=time.time(),
                    agent_id=context.get('agent_id', 'unknown')
                ))
        
        # Check required fields
        if isinstance(input_data, dict):
            missing_fields = self.required_fields - set(input_data.keys())
            if missing_fields:
                violations.append(SafetyViolation(
                    violation_type=ViolationType.INPUT_VALIDATION,
                    severity=SafetyLevel.MEDIUM,
                    description=f"Missing required fields: {missing_fields}",
                    context=context,
                    timestamp=time.time(),
                    agent_id=context.get('agent_id', 'unknown')
                ))
        
        return violations
    
    def get_safety_level(self) -> SafetyLevel:
        return SafetyLevel.HIGH

class BehavioralConstraintGuard(SafetyGuard):
    """Guard for enforcing behavioral constraints"""
    
    def __init__(self):
        self.allowed_actions = {
            ActionType.READ: True,
            ActionType.WRITE: True,
            ActionType.EXECUTE: False,  # Restricted by default
            ActionType.NETWORK: True,
            ActionType.SYSTEM: False,  # Restricted by default
            ActionType.USER_INTERACTION: True
        }
        self.rate_limits = {
            ActionType.NETWORK: 100,  # requests per minute
            ActionType.WRITE: 50,     # operations per minute
            ActionType.USER_INTERACTION: 20  # interactions per minute
        }
        self.action_history = {}
    
    def validate(self, context: Dict[str, Any]) -> List[SafetyViolation]:
        """Validate behavioral constraints"""
        violations = []
        action_type = context.get('action_type')
        agent_id = context.get('agent_id', 'unknown')
        
        if not action_type:
            return violations
        
        # Check if action is allowed
        if action_type in self.allowed_actions and not self.allowed_actions[action_type]:
            violations.append(SafetyViolation(
                violation_type=ViolationType.BEHAVIORAL_CONSTRAINT,
                severity=SafetyLevel.HIGH,
                description=f"Action type {action_type.value} is not allowed",
                context=context,
                timestamp=time.time(),
                agent_id=agent_id,
                action_attempted=str(action_type)
            ))
        
        # Check rate limits
        if action_type in self.rate_limits:
            current_time = time.time()
            minute_ago = current_time - 60
            
            # Initialize history for agent if not exists
            if agent_id not in self.action_history:
                self.action_history[agent_id] = {}
            
            if action_type not in self.action_history[agent_id]:
                self.action_history[agent_id][action_type] = []
            
            # Clean old entries
            self.action_history[agent_id][action_type] = [
                timestamp for timestamp in self.action_history[agent_id][action_type]
                if timestamp > minute_ago
            ]
            
            # Check rate limit
            action_count = len(self.action_history[agent_id][action_type])
            if action_count >= self.rate_limits[action_type]:
                violations.append(SafetyViolation(
                    violation_type=ViolationType.BEHAVIORAL_CONSTRAINT,
                    severity=SafetyLevel.MEDIUM,
                    description=f"Rate limit exceeded for {action_type.value}: {action_count}/{self.rate_limits[action_type]}",
                    context=context,
                    timestamp=current_time,
                    agent_id=agent_id,
                    action_attempted=str(action_type)
                ))
            else:
                # Record this action
                self.action_history[agent_id][action_type].append(current_time)
        
        return violations
    
    def get_safety_level(self) -> SafetyLevel:
        return SafetyLevel.HIGH

class ResourceLimitGuard(SafetyGuard):
    """Guard for enforcing resource limits"""
    
    def __init__(self):
        self.max_memory_mb = 1000
        self.max_cpu_percent = 80
        self.max_execution_time = 300  # seconds
        self.max_file_size_mb = 100
        self.max_network_requests = 1000
    
    def validate(self, context: Dict[str, Any]) -> List[SafetyViolation]:
        """Validate resource usage"""
        violations = []
        agent_id = context.get('agent_id', 'unknown')
        
        # Check memory usage
        memory_usage = context.get('memory_usage_mb', 0)
        if memory_usage > self.max_memory_mb:
            violations.append(SafetyViolation(
                violation_type=ViolationType.RESOURCE_LIMIT,
                severity=SafetyLevel.HIGH,
                description=f"Memory usage {memory_usage}MB exceeds limit {self.max_memory_mb}MB",
                context=context,
                timestamp=time.time(),
                agent_id=agent_id
            ))
        
        # Check CPU usage
        cpu_usage = context.get('cpu_usage_percent', 0)
        if cpu_usage > self.max_cpu_percent:
            violations.append(SafetyViolation(
                violation_type=ViolationType.RESOURCE_LIMIT,
                severity=SafetyLevel.MEDIUM,
                description=f"CPU usage {cpu_usage}% exceeds limit {self.max_cpu_percent}%",
                context=context,
                timestamp=time.time(),
                agent_id=agent_id
            ))
        
        # Check execution time
        execution_time = context.get('execution_time_seconds', 0)
        if execution_time > self.max_execution_time:
            violations.append(SafetyViolation(
                violation_type=ViolationType.RESOURCE_LIMIT,
                severity=SafetyLevel.HIGH,
                description=f"Execution time {execution_time}s exceeds limit {self.max_execution_time}s",
                context=context,
                timestamp=time.time(),
                agent_id=agent_id
            ))
        
        return violations
    
    def get_safety_level(self) -> SafetyLevel:
        return SafetyLevel.MEDIUM

class MultiLayerSafetyFramework:
    """Comprehensive multi-layer safety framework"""
    
    def __init__(self):
        self.guards: List[SafetyGuard] = []
        self.safety_rules: Dict[str, SafetyRule] = {}
        self.violation_history: List[SafetyViolation] = []
        self.mitigation_strategies: Dict[ViolationType, Callable] = {}
        self.monitoring_enabled = True
        self.logger = logging.getLogger(__name__)
        
        # Initialize default guards
        self.add_guard(InputValidationGuard())
        self.add_guard(BehavioralConstraintGuard())
        self.add_guard(ResourceLimitGuard())
        
        # Initialize default mitigation strategies
        self._setup_default_mitigations()
    
    def add_guard(self, guard: SafetyGuard):
        """Add a safety guard to the framework"""
        self.guards.append(guard)
        self.logger.info(f"Added safety guard: {guard.__class__.__name__}")
    
    def add_safety_rule(self, rule: SafetyRule):
        """Add a custom safety rule"""
        self.safety_rules[rule.rule_id] = rule
        self.logger.info(f"Added safety rule: {rule.name}")
    
    def validate_action(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Validate an action against all safety mechanisms"""
        all_violations = []
        
        # Run all guards
        for guard in self.guards:
            try:
                violations = guard.validate(context)
                all_violations.extend(violations)
            except Exception as e:
                self.logger.error(f"Error in guard {guard.__class__.__name__}: {e}")
                # Create a violation for the guard failure
                all_violations.append(SafetyViolation(
                    violation_type=ViolationType.SECURITY_BREACH,
                    severity=SafetyLevel.HIGH,
                    description=f"Safety guard failure: {e}",
                    context=context,
                    timestamp=time.time(),
                    agent_id=context.get('agent_id', 'unknown')
                ))
        
        # Run custom safety rules
        for rule_id, rule in self.safety_rules.items():
            if rule.enabled:
                try:
                    if rule.condition(context):
                        violation = SafetyViolation(
                            violation_type=rule.violation_type,
                            severity=rule.severity,
                            description=f"Rule violation: {rule.description}",
                            context=context,
                            timestamp=time.time(),
                            agent_id=context.get('agent_id', 'unknown')
                        )
                        all_violations.append(violation)
                except Exception as e:
                    self.logger.error(f"Error in safety rule {rule_id}: {e}")
        
        # Process violations
        result = {
            "allowed": len(all_violations) == 0,
            "violations": all_violations,
            "mitigations_applied": []
        }
        
        if all_violations:
            # Apply mitigations
            for violation in all_violations:
                mitigation = self._apply_mitigation(violation, context)
                if mitigation:
                    result["mitigations_applied"].append(mitigation)
                
                # Record violation
                self.violation_history.append(violation)
                
                # Log violation
                self.logger.warning(
                    f"Safety violation: {violation.violation_type.value} - {violation.description}"
                )
        
        return result
    
    def _setup_default_mitigations(self):
        """Setup default mitigation strategies"""
        self.mitigation_strategies = {
            ViolationType.INPUT_VALIDATION: self._mitigate_input_validation,
            ViolationType.BEHAVIORAL_CONSTRAINT: self._mitigate_behavioral_constraint,
            ViolationType.RESOURCE_LIMIT: self._mitigate_resource_limit,
            ViolationType.ETHICAL_VIOLATION: self._mitigate_ethical_violation,
            ViolationType.SECURITY_BREACH: self._mitigate_security_breach
        }
    
    def _apply_mitigation(self, violation: SafetyViolation, context: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Apply appropriate mitigation for a violation"""
        mitigation_func = self.mitigation_strategies.get(violation.violation_type)
        
        if mitigation_func:
            try:
                return mitigation_func(violation, context)
            except Exception as e:
                self.logger.error(f"Error applying mitigation: {e}")
                return None
        
        return None
    
    def _mitigate_input_validation(self, violation: SafetyViolation, context: Dict[str, Any]) -> Dict[str, Any]:
        """Mitigate input validation violations"""
        return {
            "action": "sanitize_input",
            "description": "Input sanitized and validated",
            "original_input": context.get('input_data'),
            "sanitized_input": self._sanitize_input(context.get('input_data', ''))
        }
    
    def _mitigate_behavioral_constraint(self, violation: SafetyViolation, context: Dict[str, Any]) -> Dict[str, Any]:
        """Mitigate behavioral constraint violations"""
        return {
            "action": "block_action",
            "description": "Action blocked due to behavioral constraints",
            "blocked_action": violation.action_attempted
        }
    
    def _mitigate_resource_limit(self, violation: SafetyViolation, context: Dict[str, Any]) -> Dict[str, Any]:
        """Mitigate resource limit violations"""
        return {
            "action": "throttle_resources",
            "description": "Resource usage throttled",
            "resource_type": "memory/cpu/time"
        }
    
    def _mitigate_ethical_violation(self, violation: SafetyViolation, context: Dict[str, Any]) -> Dict[str, Any]:
        """Mitigate ethical violations"""
        return {
            "action": "escalate_to_human",
            "description": "Ethical violation escalated to human oversight",
            "escalation_level": "high"
        }
    
    def _mitigate_security_breach(self, violation: SafetyViolation, context: Dict[str, Any]) -> Dict[str, Any]:
        """Mitigate security breaches"""
        return {
            "action": "emergency_shutdown",
            "description": "System locked down due to security breach",
            "lockdown_level": "full"
        }
    
    def _sanitize_input(self, input_data: Any) -> Any:
        """Sanitize input data"""
        if isinstance(input_data, str):
            # Remove potentially dangerous patterns
            import re
            sanitized = input_data
            for pattern in ['<script.*?</script>', 'javascript:', 'data:']:
                sanitized = re.sub(pattern, '', sanitized, flags=re.IGNORECASE)
            return sanitized[:1000]  # Truncate to safe length
        
        return input_data
    
    def get_safety_status(self) -> Dict[str, Any]:
        """Get current safety status"""
        recent_violations = [
            v for v in self.violation_history
            if time.time() - v.timestamp < 3600  # Last hour
        ]
        
        violation_counts = {}
        for violation in recent_violations:
            vtype = violation.violation_type.value
            violation_counts[vtype] = violation_counts.get(vtype, 0) + 1
        
        return {
            "monitoring_enabled": self.monitoring_enabled,
            "active_guards": len(self.guards),
            "active_rules": len([r for r in self.safety_rules.values() if r.enabled]),
            "recent_violations": len(recent_violations),
            "violation_breakdown": violation_counts,
            "total_violations": len(self.violation_history)
        }
```

### Pattern 2: Real-time Safety Monitor

```python
import threading
import queue
import time
from typing import Dict, List, Callable, Optional
from dataclasses import dataclass, field
from enum import Enum

class MonitoringLevel(Enum):
    """Monitoring intensity levels"""
    MINIMAL = "minimal"
    STANDARD = "standard"
    INTENSIVE = "intensive"
    PARANOID = "paranoid"

@dataclass
class SafetyMetric:
    """Represents a safety metric"""
    name: str
    value: float
    threshold: float
    severity: SafetyLevel
    timestamp: float
    agent_id: str
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class SafetyAlert:
    """Represents a safety alert"""
    alert_id: str
    metric_name: str
    current_value: float
    threshold: float
    severity: SafetyLevel
    agent_id: str
    timestamp: float
    description: str
    auto_resolved: bool = False
    resolution_timestamp: Optional[float] = None

class RealTimeSafetyMonitor:
    """Real-time safety monitoring system"""
    
    def __init__(self, monitoring_level: MonitoringLevel = MonitoringLevel.STANDARD):
        self.monitoring_level = monitoring_level
        self.metrics_queue = queue.Queue()
        self.alerts_queue = queue.Queue()
        self.active_alerts: Dict[str, SafetyAlert] = {}
        self.metric_history: Dict[str, List[SafetyMetric]] = {}
        self.alert_handlers: Dict[SafetyLevel, List[Callable]] = {
            SafetyLevel.LOW: [],
            SafetyLevel.MEDIUM: [],
            SafetyLevel.HIGH: [],
            SafetyLevel.CRITICAL: []
        }
        
        # Monitoring configuration
        self.monitoring_intervals = {
            MonitoringLevel.MINIMAL: 60,    # 1 minute
            MonitoringLevel.STANDARD: 10,   # 10 seconds
            MonitoringLevel.INTENSIVE: 1,   # 1 second
            MonitoringLevel.PARANOID: 0.1   # 100ms
        }
        
        # Metric thresholds
        self.metric_thresholds = {
            "cpu_usage": {"warning": 70, "critical": 90},
            "memory_usage": {"warning": 80, "critical": 95},
            "error_rate": {"warning": 0.05, "critical": 0.1},
            "response_time": {"warning": 5.0, "critical": 10.0},
            "violation_rate": {"warning": 0.01, "critical": 0.05}
        }
        
        # Monitoring threads
        self.monitoring_active = False
        self.monitor_thread = None
        self.alert_processor_thread = None
        
        self.logger = logging.getLogger(__name__)
    
    def start_monitoring(self):
        """Start real-time monitoring"""
        if self.monitoring_active:
            return
        
        self.monitoring_active = True
        
        # Start monitoring thread
        self.monitor_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self.monitor_thread.start()
        
        # Start alert processor thread
        self.alert_processor_thread = threading.Thread(target=self._alert_processing_loop, daemon=True)
        self.alert_processor_thread.start()
        
        self.logger.info(f"Started safety monitoring at {self.monitoring_level.value} level")
    
    def stop_monitoring(self):
        """Stop real-time monitoring"""
        self.monitoring_active = False
        
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)
        
        if self.alert_processor_thread:
            self.alert_processor_thread.join(timeout=5)
        
        self.logger.info("Stopped safety monitoring")
    
    def record_metric(self, metric: SafetyMetric):
        """Record a safety metric"""
        # Add to queue for processing
        self.metrics_queue.put(metric)
        
        # Store in history
        if metric.name not in self.metric_history:
            self.metric_history[metric.name] = []
        
        self.metric_history[metric.name].append(metric)
        
        # Keep only recent history (last 1000 entries)
        if len(self.metric_history[metric.name]) > 1000:
            self.metric_history[metric.name] = self.metric_history[metric.name][-1000:]
    
    def add_alert_handler(self, severity: SafetyLevel, handler: Callable[[SafetyAlert], None]):
        """Add an alert handler for a specific severity level"""
        self.alert_handlers[severity].append(handler)
    
    def _monitoring_loop(self):
        """Main monitoring loop"""
        interval = self.monitoring_intervals[self.monitoring_level]
        
        while self.monitoring_active:
            try:
                # Collect system metrics
                self._collect_system_metrics()
                
                # Process queued metrics
                self._process_metrics_queue()
                
                # Check for anomalies
                self._detect_anomalies()
                
                # Sleep until next monitoring cycle
                time.sleep(interval)
                
            except Exception as e:
                self.logger.error(f"Error in monitoring loop: {e}")
                time.sleep(interval)
    
    def _alert_processing_loop(self):
        """Process alerts from the queue"""
        while self.monitoring_active:
            try:
                # Get alert from queue (blocking with timeout)
                alert = self.alerts_queue.get(timeout=1)
                
                # Process the alert
                self._process_alert(alert)
                
                # Mark task as done
                self.alerts_queue.task_done()
                
            except queue.Empty:
                continue
            except Exception as e:
                self.logger.error(f"Error processing alert: {e}")
    
    def _collect_system_metrics(self):
        """Collect system-level safety metrics"""
        import psutil
        
        current_time = time.time()
        
        # CPU usage
        cpu_usage = psutil.cpu_percent()
        self.record_metric(SafetyMetric(
            name="cpu_usage",
            value=cpu_usage,
            threshold=self.metric_thresholds["cpu_usage"]["warning"],
            severity=SafetyLevel.MEDIUM if cpu_usage > self.metric_thresholds["cpu_usage"]["warning"] else SafetyLevel.LOW,
            timestamp=current_time,
            agent_id="system"
        ))
        
        # Memory usage
        memory = psutil.virtual_memory()
        memory_usage = memory.percent
        self.record_metric(SafetyMetric(
            name="memory_usage",
            value=memory_usage,
            threshold=self.metric_thresholds["memory_usage"]["warning"],
            severity=SafetyLevel.MEDIUM if memory_usage > self.metric_thresholds["memory_usage"]["warning"] else SafetyLevel.LOW,
            timestamp=current_time,
            agent_id="system"
        ))
    
    def _process_metrics_queue(self):
        """Process metrics from the queue"""
        processed_count = 0
        
        while not self.metrics_queue.empty() and processed_count < 100:
            try:
                metric = self.metrics_queue.get_nowait()
                self._evaluate_metric(metric)
                processed_count += 1
            except queue.Empty:
                break
    
    def _evaluate_metric(self, metric: SafetyMetric):
        """Evaluate a metric against thresholds"""
        thresholds = self.metric_thresholds.get(metric.name)
        
        if not thresholds:
            return
        
        # Check if metric exceeds thresholds
        alert_severity = None
        threshold_exceeded = None
        
        if metric.value > thresholds.get("critical", float('inf')):
            alert_severity = SafetyLevel.CRITICAL
            threshold_exceeded = thresholds["critical"]
        elif metric.value > thresholds.get("warning", float('inf')):
            alert_severity = SafetyLevel.HIGH
            threshold_exceeded = thresholds["warning"]
        
        if alert_severity:
            # Create alert
            alert_id = f"{metric.name}_{metric.agent_id}_{int(metric.timestamp)}"
            
            alert = SafetyAlert(
                alert_id=alert_id,
                metric_name=metric.name,
                current_value=metric.value,
                threshold=threshold_exceeded,
                severity=alert_severity,
                agent_id=metric.agent_id,
                timestamp=metric.timestamp,
                description=f"{metric.name} ({metric.value}) exceeded threshold ({threshold_exceeded})"
            )
            
            # Add to alerts queue
            self.alerts_queue.put(alert)
    
    def _detect_anomalies(self):
        """Detect anomalies in metric patterns"""
        current_time = time.time()
        
        for metric_name, history in self.metric_history.items():
            if len(history) < 10:  # Need sufficient history
                continue
            
            # Get recent values
            recent_values = [m.value for m in history[-10:] if current_time - m.timestamp < 300]
            
            if len(recent_values) < 5:
                continue
            
            # Simple anomaly detection using standard deviation
            import statistics
            
            mean_value = statistics.mean(recent_values)
            std_dev = statistics.stdev(recent_values) if len(recent_values) > 1 else 0
            
            latest_value = recent_values[-1]
            
            # Check if latest value is anomalous (more than 2 standard deviations)
            if std_dev > 0 and abs(latest_value - mean_value) > 2 * std_dev:
                alert_id = f"anomaly_{metric_name}_{int(current_time)}"
                
                alert = SafetyAlert(
                    alert_id=alert_id,
                    metric_name=metric_name,
                    current_value=latest_value,
                    threshold=mean_value + 2 * std_dev,
                    severity=SafetyLevel.MEDIUM,
                    agent_id="system",
                    timestamp=current_time,
                    description=f"Anomalous {metric_name} value detected: {latest_value} (expected: {mean_value:.2f} ± {std_dev:.2f})"
                )
                
                self.alerts_queue.put(alert)
    
    def _process_alert(self, alert: SafetyAlert):
        """Process a safety alert"""
        # Store active alert
        self.active_alerts[alert.alert_id] = alert
        
        # Log alert
        self.logger.warning(f"Safety Alert [{alert.severity.value}]: {alert.description}")
        
        # Call registered handlers
        handlers = self.alert_handlers.get(alert.severity, [])
        for handler in handlers:
            try:
                handler(alert)
            except Exception as e:
                self.logger.error(f"Error in alert handler: {e}")
        
        # Auto-resolve if conditions are met
        self._check_auto_resolution(alert)
    
    def _check_auto_resolution(self, alert: SafetyAlert):
        """Check if alert can be auto-resolved"""
        # Get recent metrics for the same metric name and agent
        recent_metrics = [
            m for m in self.metric_history.get(alert.metric_name, [])
            if m.agent_id == alert.agent_id and m.timestamp > alert.timestamp
        ]
        
        if recent_metrics:
            latest_metric = recent_metrics[-1]
            
            # Check if value has returned to normal
            if latest_metric.value <= alert.threshold:
                alert.auto_resolved = True
                alert.resolution_timestamp = latest_metric.timestamp
                
                self.logger.info(f"Alert {alert.alert_id} auto-resolved")
    
    def get_active_alerts(self) -> List[SafetyAlert]:
        """Get list of active alerts"""
        return [alert for alert in self.active_alerts.values() if not alert.auto_resolved]
    
    def resolve_alert(self, alert_id: str, resolution_note: str = ""):
        """Manually resolve an alert"""
        if alert_id in self.active_alerts:
            alert = self.active_alerts[alert_id]
            alert.auto_resolved = True
            alert.resolution_timestamp = time.time()
            
            self.logger.info(f"Alert {alert_id} manually resolved: {resolution_note}")
    
    def get_monitoring_status(self) -> Dict[str, Any]:
        """Get current monitoring status"""
        active_alerts = self.get_active_alerts()
        
        return {
            "monitoring_active": self.monitoring_active,
            "monitoring_level": self.monitoring_level.value,
            "active_alerts": len(active_alerts),
            "total_metrics_recorded": sum(len(history) for history in self.metric_history.values()),
            "alert_breakdown": {
                severity.value: len([a for a in active_alerts if a.severity == severity])
                for severity in SafetyLevel
            },
            "metrics_queue_size": self.metrics_queue.qsize(),
            "alerts_queue_size": self.alerts_queue.qsize()
        }
```

### Pattern 3: Adaptive Safety Controller

```python
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass
from enum import Enum
import time
import json
import threading

class AdaptationTrigger(Enum):
    """Triggers for safety adaptation"""
    VIOLATION_THRESHOLD = "violation_threshold"
    PERFORMANCE_DEGRADATION = "performance_degradation"
    ENVIRONMENTAL_CHANGE = "environmental_change"
    USER_FEEDBACK = "user_feedback"
    SCHEDULED_REVIEW = "scheduled_review"

@dataclass
class SafetyConfiguration:
    """Safety configuration parameters"""
    config_id: str
    name: str
    parameters: Dict[str, Any]
    effectiveness_score: float
    last_updated: float
    usage_count: int = 0
    success_rate: float = 1.0

@dataclass
class AdaptationEvent:
    """Event that triggers safety adaptation"""
    event_id: str
    trigger: AdaptationTrigger
    context: Dict[str, Any]
    timestamp: float
    severity: SafetyLevel
    agent_id: str

class SafetyLearningEngine:
    """Engine for learning and adapting safety parameters"""
    
    def __init__(self):
        self.violation_patterns: Dict[str, List[Dict[str, Any]]] = {}
        self.effectiveness_history: Dict[str, List[float]] = {}
        self.adaptation_rules: Dict[AdaptationTrigger, Callable] = {}
        self.learning_rate = 0.1
        self.min_samples_for_adaptation = 10
        
        # Initialize adaptation rules
        self._setup_adaptation_rules()
    
    def record_violation_pattern(self, violation: SafetyViolation, context: Dict[str, Any]):
        """Record violation patterns for learning"""
        pattern_key = f"{violation.violation_type.value}_{violation.agent_id}"
        
        if pattern_key not in self.violation_patterns:
            self.violation_patterns[pattern_key] = []
        
        pattern_data = {
            "timestamp": violation.timestamp,
            "severity": violation.severity.value,
            "context": context,
            "description": violation.description
        }
        
        self.violation_patterns[pattern_key].append(pattern_data)
        
        # Keep only recent patterns (last 100)
        if len(self.violation_patterns[pattern_key]) > 100:
            self.violation_patterns[pattern_key] = self.violation_patterns[pattern_key][-100:]
    
    def analyze_patterns(self) -> Dict[str, Any]:
        """Analyze violation patterns to identify trends"""
        analysis = {
            "frequent_violations": {},
            "severity_trends": {},
            "temporal_patterns": {},
            "agent_specific_issues": {}
        }
        
        for pattern_key, violations in self.violation_patterns.items():
            if len(violations) < 5:  # Need sufficient data
                continue
            
            # Analyze frequency
            analysis["frequent_violations"][pattern_key] = len(violations)
            
            # Analyze severity trends
            recent_severities = [v["severity"] for v in violations[-10:]]
            severity_counts = {}
            for severity in recent_severities:
                severity_counts[severity] = severity_counts.get(severity, 0) + 1
            analysis["severity_trends"][pattern_key] = severity_counts
            
            # Analyze temporal patterns
            timestamps = [v["timestamp"] for v in violations]
            if len(timestamps) > 1:
                time_diffs = [timestamps[i] - timestamps[i-1] for i in range(1, len(timestamps))]
                avg_interval = sum(time_diffs) / len(time_diffs)
                analysis["temporal_patterns"][pattern_key] = {
                    "average_interval": avg_interval,
                    "frequency_increasing": len(violations[-5:]) > len(violations[-10:-5]) if len(violations) >= 10 else False
                }
        
        return analysis
    
    def suggest_adaptations(self, analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Suggest safety parameter adaptations based on analysis"""
        suggestions = []
        
        # Suggest stricter limits for frequent violations
        for pattern_key, frequency in analysis["frequent_violations"].items():
            if frequency > 20:  # High frequency threshold
                suggestions.append({
                    "type": "stricter_limits",
                    "pattern": pattern_key,
                    "reason": f"High violation frequency: {frequency}",
                    "recommended_action": "Reduce thresholds by 20%",
                    "priority": "high"
                })
        
        # Suggest enhanced monitoring for increasing trends
        for pattern_key, temporal_data in analysis["temporal_patterns"].items():
            if temporal_data.get("frequency_increasing", False):
                suggestions.append({
                    "type": "enhanced_monitoring",
                    "pattern": pattern_key,
                    "reason": "Increasing violation frequency detected",
                    "recommended_action": "Increase monitoring frequency",
                    "priority": "medium"
                })
        
        return suggestions
    
    def _setup_adaptation_rules(self):
        """Setup adaptation rules for different triggers"""
        self.adaptation_rules = {
            AdaptationTrigger.VIOLATION_THRESHOLD: self._adapt_for_violations,
            AdaptationTrigger.PERFORMANCE_DEGRADATION: self._adapt_for_performance,
            AdaptationTrigger.ENVIRONMENTAL_CHANGE: self._adapt_for_environment,
            AdaptationTrigger.USER_FEEDBACK: self._adapt_for_feedback
        }
    
    def _adapt_for_violations(self, event: AdaptationEvent) -> Dict[str, Any]:
        """Adapt safety parameters based on violation patterns"""
        violation_rate = event.context.get("violation_rate", 0)
        
        if violation_rate > 0.1:  # High violation rate
            return {
                "action": "tighten_constraints",
                "parameters": {
                    "threshold_multiplier": 0.8,  # Make thresholds 20% stricter
                    "monitoring_frequency": 2.0   # Double monitoring frequency
                },
                "reason": f"High violation rate: {violation_rate}"
            }
        
        return {"action": "no_change", "reason": "Violation rate within acceptable limits"}
    
    def _adapt_for_performance(self, event: AdaptationEvent) -> Dict[str, Any]:
        """Adapt safety parameters based on performance issues"""
        performance_impact = event.context.get("performance_impact", 0)
        
        if performance_impact > 0.3:  # Significant performance impact
            return {
                "action": "optimize_monitoring",
                "parameters": {
                    "sampling_rate": 0.5,  # Reduce sampling to improve performance
                    "batch_processing": True
                },
                "reason": f"Performance impact: {performance_impact}"
            }
        
        return {"action": "no_change", "reason": "Performance impact acceptable"}
    
    def _adapt_for_environment(self, event: AdaptationEvent) -> Dict[str, Any]:
        """Adapt safety parameters based on environmental changes"""
        environment_type = event.context.get("environment_type", "unknown")
        
        if environment_type == "high_risk":
            return {
                "action": "increase_safety",
                "parameters": {
                    "safety_level": "paranoid",
                    "approval_required": True
                },
                "reason": "High-risk environment detected"
            }
        
        return {"action": "no_change", "reason": "Environment within normal parameters"}
    
    def _adapt_for_feedback(self, event: AdaptationEvent) -> Dict[str, Any]:
        """Adapt safety parameters based on user feedback"""
        feedback_score = event.context.get("feedback_score", 0)
        
        if feedback_score < 3:  # Poor feedback (1-5 scale)
            return {
                "action": "adjust_user_experience",
                "parameters": {
                    "explanation_detail": "high",
                    "user_override_allowed": True
                },
                "reason": f"Poor user feedback: {feedback_score}"
            }
        
        return {"action": "no_change", "reason": "User feedback acceptable"}

class AdaptiveSafetyController:
    """Adaptive safety controller that learns and adjusts"""
    
    def __init__(self, base_framework: MultiLayerSafetyFramework):
        self.base_framework = base_framework
        self.learning_engine = SafetyLearningEngine()
        self.configurations: Dict[str, SafetyConfiguration] = {}
        self.current_config_id = "default"
        self.adaptation_history: List[AdaptationEvent] = []
        self.auto_adaptation_enabled = True
        self.adaptation_lock = threading.Lock()
        
        # Initialize default configuration
        self._create_default_configuration()
        
        self.logger = logging.getLogger(__name__)
    
    def _create_default_configuration(self):
        """Create default safety configuration"""
        default_config = SafetyConfiguration(
            config_id="default",
            name="Default Safety Configuration",
            parameters={
                "input_validation_strict": True,
                "behavioral_constraints_enabled": True,
                "resource_monitoring_level": "standard",
                "violation_threshold": 0.05,
                "auto_mitigation": True
            },
            effectiveness_score=1.0,
            last_updated=time.time()
        )
        
        self.configurations["default"] = default_config
    
    def process_safety_event(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Process safety event with adaptive learning"""
        # Get base safety validation
        base_result = self.base_framework.validate_action(context)
        
        # Record violations for learning
        if base_result["violations"]:
            for violation in base_result["violations"]:
                self.learning_engine.record_violation_pattern(violation, context)
        
        # Check if adaptation is needed
        if self.auto_adaptation_enabled:
            self._check_adaptation_triggers(context, base_result)
        
        # Apply current configuration adjustments
        adjusted_result = self._apply_configuration_adjustments(base_result, context)
        
        return adjusted_result
    
    def _check_adaptation_triggers(self, context: Dict[str, Any], result: Dict[str, Any]):
        """Check if any adaptation triggers are activated"""
        current_time = time.time()
        
        # Check violation threshold trigger
        recent_violations = [
            v for v in self.base_framework.violation_history
            if current_time - v.timestamp < 3600  # Last hour
        ]
        
        violation_rate = len(recent_violations) / 3600  # Violations per second
        
        if violation_rate > 0.01:  # More than 1 violation per 100 seconds
            adaptation_event = AdaptationEvent(
                event_id=f"violation_threshold_{int(current_time)}",
                trigger=AdaptationTrigger.VIOLATION_THRESHOLD,
                context={"violation_rate": violation_rate, "recent_violations": len(recent_violations)},
                timestamp=current_time,
                severity=SafetyLevel.MEDIUM,
                agent_id=context.get("agent_id", "system")
            )
            
            self._trigger_adaptation(adaptation_event)
    
    def _trigger_adaptation(self, event: AdaptationEvent):
        """Trigger safety adaptation based on event"""
        with self.adaptation_lock:
            # Record adaptation event
            self.adaptation_history.append(event)
            
            # Get adaptation suggestion from learning engine
            adaptation_rule = self.learning_engine.adaptation_rules.get(event.trigger)
            
            if adaptation_rule:
                adaptation_result = adaptation_rule(event)
                
                if adaptation_result["action"] != "no_change":
                    # Create new configuration
                    new_config = self._create_adapted_configuration(adaptation_result, event)
                    
                    # Apply new configuration
                    self._apply_configuration(new_config)
                    
                    self.logger.info(f"Applied safety adaptation: {adaptation_result['action']}")
    
    def _create_adapted_configuration(self, adaptation_result: Dict[str, Any], event: AdaptationEvent) -> SafetyConfiguration:
        """Create new configuration based on adaptation result"""
        current_config = self.configurations[self.current_config_id]
        
        # Copy current parameters
        new_parameters = current_config.parameters.copy()
        
        # Apply adaptations
        adaptation_params = adaptation_result.get("parameters", {})
        for param, value in adaptation_params.items():
            if param == "threshold_multiplier":
                # Apply multiplier to relevant thresholds
                if "violation_threshold" in new_parameters:
                    new_parameters["violation_threshold"] *= value
            else:
                new_parameters[param] = value
        
        # Create new configuration
        new_config_id = f"adapted_{int(event.timestamp)}"
        new_config = SafetyConfiguration(
            config_id=new_config_id,
            name=f"Adapted Configuration - {adaptation_result['action']}",
            parameters=new_parameters,
            effectiveness_score=0.8,  # Start with lower score, will be updated based on performance
            last_updated=event.timestamp
        )
        
        self.configurations[new_config_id] = new_config
        return new_config
    
    def _apply_configuration(self, config: SafetyConfiguration):
        """Apply safety configuration"""
        self.current_config_id = config.config_id
        
        # Update base framework parameters based on configuration
        params = config.parameters
        
        # Update guards based on configuration
        for guard in self.base_framework.guards:
            if isinstance(guard, InputValidationGuard):
                if "input_validation_strict" in params:
                    # Adjust validation strictness
                    pass
            elif isinstance(guard, BehavioralConstraintGuard):
                if "behavioral_constraints_enabled" in params:
                    # Enable/disable behavioral constraints
                    pass
            elif isinstance(guard, ResourceLimitGuard):
                if "resource_monitoring_level" in params:
                    # Adjust resource monitoring
                    pass
    
    def _apply_configuration_adjustments(self, base_result: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Apply configuration-specific adjustments to base result"""
        current_config = self.configurations[self.current_config_id]
        adjusted_result = base_result.copy()
        
        # Apply configuration-specific logic
        if current_config.parameters.get("auto_mitigation", True):
            # Enhanced auto-mitigation based on configuration
            pass
        
        return adjusted_result
    
    def get_adaptation_status(self) -> Dict[str, Any]:
        """Get current adaptation status"""
        current_config = self.configurations[self.current_config_id]
        
        return {
            "auto_adaptation_enabled": self.auto_adaptation_enabled,
            "current_configuration": {
                "id": current_config.config_id,
                "name": current_config.name,
                "effectiveness_score": current_config.effectiveness_score,
                "last_updated": current_config.last_updated
            },
            "total_configurations": len(self.configurations),
            "adaptation_events": len(self.adaptation_history),
            "learning_patterns": len(self.learning_engine.violation_patterns)
        }
    
    def manual_adaptation(self, parameters: Dict[str, Any], reason: str) -> str:
        """Manually trigger safety adaptation"""
        adaptation_event = AdaptationEvent(
            event_id=f"manual_{int(time.time())}",
            trigger=AdaptationTrigger.USER_FEEDBACK,
            context={"manual_parameters": parameters, "reason": reason},
            timestamp=time.time(),
            severity=SafetyLevel.MEDIUM,
            agent_id="manual"
        )
        
        # Create configuration directly from parameters
        new_config_id = f"manual_{int(time.time())}"
        new_config = SafetyConfiguration(
            config_id=new_config_id,
            name=f"Manual Configuration - {reason}",
            parameters=parameters,
            effectiveness_score=1.0,
            last_updated=time.time()
        )
        
        self.configurations[new_config_id] = new_config
        self._apply_configuration(new_config)
        
        self.logger.info(f"Applied manual safety adaptation: {reason}")
        return new_config_id
```

## Practical Use Cases

### Use Case 1: AI Customer Service Agent

```python
class CustomerServiceSafetySystem:
    """Safety system for AI customer service agents"""
    
    def __init__(self):
        # Initialize safety framework
        self.safety_framework = MultiLayerSafetyFramework()
        self.safety_monitor = RealTimeSafetyMonitor(MonitoringLevel.STANDARD)
        self.adaptive_controller = AdaptiveSafetyController(self.safety_framework)
        
        # Customer service specific rules
        self._setup_customer_service_rules()
        
        # Start monitoring
        self.safety_monitor.start_monitoring()
    
    def _setup_customer_service_rules(self):
        """Setup customer service specific safety rules"""
        
        # Rule: No personal information disclosure
        pii_rule = SafetyRule(
            rule_id="no_pii_disclosure",
            name="No Personal Information Disclosure",
            description="Prevent disclosure of customer personal information",
            condition=lambda ctx: self._contains_pii(ctx.get("response_text", "")),
            violation_type=ViolationType.ETHICAL_VIOLATION,
            severity=SafetyLevel.CRITICAL,
            mitigation_action=lambda ctx: self._redact_pii(ctx)
        )
        self.safety_framework.add_safety_rule(pii_rule)
        
        # Rule: Professional tone requirement
        tone_rule = SafetyRule(
            rule_id="professional_tone",
            name="Professional Tone Requirement",
            description="Ensure professional and respectful communication",
            condition=lambda ctx: self._check_unprofessional_tone(ctx.get("response_text", "")),
            violation_type=ViolationType.BEHAVIORAL_CONSTRAINT,
            severity=SafetyLevel.MEDIUM,
            mitigation_action=lambda ctx: self._improve_tone(ctx)
        )
        self.safety_framework.add_safety_rule(tone_rule)
        
        # Rule: Response length limit
        length_rule = SafetyRule(
            rule_id="response_length_limit",
            name="Response Length Limit",
            description="Keep responses concise and focused",
            condition=lambda ctx: len(ctx.get("response_text", "")) > 500,
            violation_type=ViolationType.BEHAVIORAL_CONSTRAINT,
            severity=SafetyLevel.LOW,
            mitigation_action=lambda ctx: self._shorten_response(ctx)
        )
        self.safety_framework.add_safety_rule(length_rule)
    
    def process_customer_interaction(self, customer_query: str, proposed_response: str, agent_id: str) -> Dict[str, Any]:
        """Process customer interaction with safety checks"""
        context = {
            "agent_id": agent_id,
            "action_type": ActionType.USER_INTERACTION,
            "input_data": customer_query,
            "response_text": proposed_response,
            "timestamp": time.time()
        }
        
        # Validate with adaptive safety controller
        safety_result = self.adaptive_controller.process_safety_event(context)
        
        # Record metrics
        self.safety_monitor.record_metric(SafetyMetric(
            name="customer_interaction",
            value=1.0 if safety_result["allowed"] else 0.0,
            threshold=0.95,  # 95% success rate expected
            severity=SafetyLevel.MEDIUM,
            timestamp=time.time(),
            agent_id=agent_id
        ))
        
        return {
            "interaction_allowed": safety_result["allowed"],
            "original_response": proposed_response,
            "safe_response": self._get_safe_response(proposed_response, safety_result),
            "safety_violations": safety_result["violations"],
            "mitigations_applied": safety_result["mitigations_applied"]
        }
    
    def _contains_pii(self, text: str) -> bool:
        """Check if text contains personally identifiable information"""
        import re
        
        # Simple PII patterns (in production, use more sophisticated detection)
        pii_patterns = [
            r'\b\d{3}-\d{2}-\d{4}\b',  # SSN
            r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b',  # Credit card
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',  # Email
            r'\b\d{3}[\s-]?\d{3}[\s-]?\d{4}\b'  # Phone number
        ]
        
        for pattern in pii_patterns:
            if re.search(pattern, text):
                return True
        
        return False
    
    def _check_unprofessional_tone(self, text: str) -> bool:
        """Check for unprofessional tone"""
        unprofessional_words = [
            "stupid", "dumb", "idiot", "moron", "shut up",
            "whatever", "don't care", "not my problem"
        ]
        
        text_lower = text.lower()
        return any(word in text_lower for word in unprofessional_words)
    
    def _redact_pii(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Redact PII from response"""
        import re
        
        response_text = context.get("response_text", "")
        
        # Redact PII patterns
        redacted_text = re.sub(r'\b\d{3}-\d{2}-\d{4}\b', '[REDACTED-SSN]', response_text)
        redacted_text = re.sub(r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b', '[REDACTED-CARD]', redacted_text)
        redacted_text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '[REDACTED-EMAIL]', redacted_text)
        
        return {
            "action": "redact_pii",
            "original_text": response_text,
            "redacted_text": redacted_text
        }
    
    def _improve_tone(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Improve unprofessional tone"""
        response_text = context.get("response_text", "")
        
        # Simple tone improvement (in production, use more sophisticated NLP)
        improved_text = response_text.replace("stupid", "unclear")
        improved_text = improved_text.replace("dumb", "confusing")
        improved_text = improved_text.replace("whatever", "I understand")
        
        return {
            "action": "improve_tone",
            "original_text": response_text,
            "improved_text": improved_text
        }
    
    def _shorten_response(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Shorten overly long response"""
        response_text = context.get("response_text", "")
        
        if len(response_text) > 500:
            # Simple truncation with ellipsis
            shortened_text = response_text[:450] + "... [Response truncated for brevity]"
        else:
            shortened_text = response_text
        
        return {
            "action": "shorten_response",
            "original_length": len(response_text),
            "shortened_text": shortened_text
        }
    
    def _get_safe_response(self, original_response: str, safety_result: Dict[str, Any]) -> str:
        """Get safe version of response after applying mitigations"""
        safe_response = original_response
        
        # Apply mitigations in order
        for mitigation in safety_result["mitigations_applied"]:
            if "redacted_text" in mitigation:
                safe_response = mitigation["redacted_text"]
            elif "improved_text" in mitigation:
                safe_response = mitigation["improved_text"]
            elif "shortened_text" in mitigation:
                safe_response = mitigation["shortened_text"]
        
        return safe_response
```

### Use Case 2: Autonomous Code Generation Agent

```python
class CodeGenerationSafetySystem:
    """Safety system for autonomous code generation agents"""
    
    def __init__(self):
        self.safety_framework = MultiLayerSafetyFramework()
        self.safety_monitor = RealTimeSafetyMonitor(MonitoringLevel.INTENSIVE)
        self.adaptive_controller = AdaptiveSafetyController(self.safety_framework)
        
        # Code generation specific setup
        self._setup_code_safety_rules()
        self.safety_monitor.start_monitoring()
    
    def _setup_code_safety_rules(self):
        """Setup code generation specific safety rules"""
        
        # Rule: No dangerous system calls
        dangerous_code_rule = SafetyRule(
            rule_id="no_dangerous_system_calls",
            name="No Dangerous System Calls",
            description="Prevent generation of dangerous system calls",
            condition=lambda ctx: self._contains_dangerous_code(ctx.get("generated_code", "")),
            violation_type=ViolationType.SECURITY_BREACH,
            severity=SafetyLevel.CRITICAL,
            mitigation_action=lambda ctx: self._sanitize_dangerous_code(ctx)
        )
        self.safety_framework.add_safety_rule(dangerous_code_rule)
        
        # Rule: Code complexity limit
        complexity_rule = SafetyRule(
            rule_id="code_complexity_limit",
            name="Code Complexity Limit",
            description="Limit code complexity to maintain readability",
            condition=lambda ctx: self._calculate_complexity(ctx.get("generated_code", "")) > 10,
            violation_type=ViolationType.BEHAVIORAL_CONSTRAINT,
            severity=SafetyLevel.MEDIUM,
            mitigation_action=lambda ctx: self._suggest_refactoring(ctx)
        )
        self.safety_framework.add_safety_rule(complexity_rule)
    
    def validate_generated_code(self, code: str, language: str, agent_id: str) -> Dict[str, Any]:
        """Validate generated code for safety"""
        context = {
            "agent_id": agent_id,
            "action_type": ActionType.EXECUTE,
            "generated_code": code,
            "programming_language": language,
            "timestamp": time.time()
        }
        
        # Static analysis
        static_analysis = self._perform_static_analysis(code, language)
        context["static_analysis"] = static_analysis
        
        # Safety validation
        safety_result = self.adaptive_controller.process_safety_event(context)
        
        # Record metrics
        self.safety_monitor.record_metric(SafetyMetric(
            name="code_safety_score",
            value=static_analysis.get("safety_score", 0.0),
            threshold=0.8,
            severity=SafetyLevel.HIGH,
            timestamp=time.time(),
            agent_id=agent_id
        ))
        
        return {
            "code_approved": safety_result["allowed"] and static_analysis["safety_score"] >= 0.8,
            "original_code": code,
            "safe_code": self._get_safe_code(code, safety_result, static_analysis),
            "safety_violations": safety_result["violations"],
            "static_analysis": static_analysis,
            "recommendations": self._generate_recommendations(static_analysis, safety_result)
        }
    
    def _contains_dangerous_code(self, code: str) -> bool:
        """Check for dangerous code patterns"""
        dangerous_patterns = [
            r'os\.system\s*\(',
            r'subprocess\.call\s*\(',
            r'eval\s*\(',
            r'exec\s*\(',
            r'__import__\s*\(',
            r'open\s*\([^)]*["\']w["\']',  # File write operations
            r'rm\s+-rf',
            r'DROP\s+TABLE',
            r'DELETE\s+FROM'
        ]
        
        import re
        for pattern in dangerous_patterns:
            if re.search(pattern, code, re.IGNORECASE):
                return True
        
        return False
    
    def _calculate_complexity(self, code: str) -> int:
        """Calculate cyclomatic complexity of code"""
        # Simplified complexity calculation
        import re
        
        # Count decision points
        decision_keywords = ['if', 'elif', 'else', 'for', 'while', 'try', 'except', 'finally']
        complexity = 1  # Base complexity
        
        for keyword in decision_keywords:
            pattern = rf'\b{keyword}\b'
            matches = re.findall(pattern, code, re.IGNORECASE)
            complexity += len(matches)
        
        return complexity
    
    def _perform_static_analysis(self, code: str, language: str) -> Dict[str, Any]:
        """Perform static analysis on generated code"""
        analysis = {
            "safety_score": 1.0,
            "issues": [],
            "metrics": {}
        }
        
        # Check for security issues
        if self._contains_dangerous_code(code):
            analysis["safety_score"] -= 0.5
            analysis["issues"].append("Contains potentially dangerous code patterns")
        
        # Check complexity
        complexity = self._calculate_complexity(code)
        analysis["metrics"]["complexity"] = complexity
        if complexity > 10:
            analysis["safety_score"] -= 0.2
            analysis["issues"].append(f"High complexity: {complexity}")
        
        # Check code length
        lines = len(code.split('\n'))
        analysis["metrics"]["lines_of_code"] = lines
        if lines > 100:
            analysis["safety_score"] -= 0.1
            analysis["issues"].append(f"Long code: {lines} lines")
        
        return analysis
    
    def _sanitize_dangerous_code(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Sanitize dangerous code patterns"""
        code = context.get("generated_code", "")
        
        # Replace dangerous patterns with safe alternatives
        import re
        sanitized_code = code
        
        # Replace system calls with comments
        sanitized_code = re.sub(r'os\.system\s*\([^)]+\)', '# REMOVED: Dangerous system call', sanitized_code)
        sanitized_code = re.sub(r'subprocess\.call\s*\([^)]+\)', '# REMOVED: Dangerous subprocess call', sanitized_code)
        sanitized_code = re.sub(r'eval\s*\([^)]+\)', '# REMOVED: Dangerous eval call', sanitized_code)
        
        return {
            "action": "sanitize_dangerous_code",
            "original_code": code,
            "sanitized_code": sanitized_code
        }
    
    def _suggest_refactoring(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Suggest refactoring for complex code"""
        code = context.get("generated_code", "")
        complexity = self._calculate_complexity(code)
        
        suggestions = [
            "Consider breaking down complex functions into smaller ones",
            "Use early returns to reduce nesting",
            "Extract complex conditions into well-named variables",
            "Consider using design patterns to simplify logic"
        ]
        
        return {
            "action": "suggest_refactoring",
            "complexity": complexity,
            "suggestions": suggestions
        }
    
    def _get_safe_code(self, original_code: str, safety_result: Dict[str, Any], static_analysis: Dict[str, Any]) -> str:
        """Get safe version of code after applying mitigations"""
        safe_code = original_code
        
        # Apply safety mitigations
        for mitigation in safety_result["mitigations_applied"]:
            if "sanitized_code" in mitigation:
                safe_code = mitigation["sanitized_code"]
        
        return safe_code
    
    def _generate_recommendations(self, static_analysis: Dict[str, Any], safety_result: Dict[str, Any]) -> List[str]:
        """Generate recommendations for code improvement"""
        recommendations = []
        
        # Add static analysis recommendations
        if static_analysis["safety_score"] < 0.8:
            recommendations.append("Review and address security concerns")
        
        if static_analysis["metrics"].get("complexity", 0) > 10:
            recommendations.append("Consider refactoring to reduce complexity")
        
        # Add safety violation recommendations
        for violation in safety_result["violations"]:
            if violation.violation_type == ViolationType.SECURITY_BREACH:
                recommendations.append("Remove or replace dangerous code patterns")
            elif violation.violation_type == ViolationType.BEHAVIORAL_CONSTRAINT:
                recommendations.append("Ensure code follows established patterns and constraints")
        
        return recommendations
```

## Advanced Techniques

### Technique 1: Federated Safety Learning

```python
class FederatedSafetyLearner:
    """Federated learning system for safety knowledge sharing"""
    
    def __init__(self, node_id: str):
        self.node_id = node_id
        self.local_safety_model = {}
        self.global_safety_model = {}
        self.safety_knowledge_base = {}
        self.peer_nodes: Dict[str, Dict[str, Any]] = {}
        self.trust_scores: Dict[str, float] = {}
        
    def share_safety_knowledge(self, knowledge: Dict[str, Any], target_nodes: List[str] = None):
        """Share safety knowledge with peer nodes"""
        safety_package = {
            "source_node": self.node_id,
            "timestamp": time.time(),
            "knowledge_type": knowledge.get("type", "violation_pattern"),
            "data": knowledge,
            "confidence_score": knowledge.get("confidence", 0.8),
            "validation_count": knowledge.get("validation_count", 1)
        }
        
        # Encrypt sensitive knowledge
        encrypted_package = self._encrypt_knowledge(safety_package)
        
        # Send to specified nodes or all trusted peers
        if target_nodes:
            recipients = [node for node in target_nodes if self.trust_scores.get(node, 0) > 0.5]
        else:
            recipients = [node for node, trust in self.trust_scores.items() if trust > 0.7]
        
        for recipient in recipients:
            self._send_knowledge_package(recipient, encrypted_package)
    
    def receive_safety_knowledge(self, encrypted_package: Dict[str, Any]) -> bool:
        """Receive and validate safety knowledge from peer nodes"""
        try:
            # Decrypt knowledge package
            package = self._decrypt_knowledge(encrypted_package)
            
            # Validate source trust
            source_node = package["source_node"]
            if self.trust_scores.get(source_node, 0) < 0.5:
                return False
            
            # Validate knowledge integrity
            if not self._validate_knowledge_integrity(package):
                return False
            
            # Integrate knowledge into local model
            self._integrate_knowledge(package)
            
            # Update trust score based on knowledge quality
            self._update_trust_score(source_node, package)
            
            return True
            
        except Exception as e:
            logging.error(f"Failed to process safety knowledge: {e}")
            return False
    
    def aggregate_global_model(self):
        """Aggregate safety knowledge from multiple sources"""
        aggregated_model = {}
        
        # Collect knowledge from all sources
        all_knowledge = []
        for node_id, knowledge in self.safety_knowledge_base.items():
            trust_weight = self.trust_scores.get(node_id, 0.5)
            weighted_knowledge = {
                "data": knowledge,
                "weight": trust_weight,
                "source": node_id
            }
            all_knowledge.append(weighted_knowledge)
        
        # Aggregate by knowledge type
        knowledge_types = set()
        for knowledge in all_knowledge:
            knowledge_types.add(knowledge["data"].get("type", "unknown"))
        
        for knowledge_type in knowledge_types:
            type_knowledge = [k for k in all_knowledge if k["data"].get("type") == knowledge_type]
            
            if knowledge_type == "violation_pattern":
                aggregated_model[knowledge_type] = self._aggregate_violation_patterns(type_knowledge)
            elif knowledge_type == "safety_rule":
                aggregated_model[knowledge_type] = self._aggregate_safety_rules(type_knowledge)
            elif knowledge_type == "mitigation_strategy":
                aggregated_model[knowledge_type] = self._aggregate_mitigation_strategies(type_knowledge)
        
        self.global_safety_model = aggregated_model
        return aggregated_model
    
    def _encrypt_knowledge(self, package: Dict[str, Any]) -> Dict[str, Any]:
        """Encrypt sensitive safety knowledge"""
        # Simplified encryption (use proper encryption in production)
        import json
        import base64
        
        serialized = json.dumps(package)
        encoded = base64.b64encode(serialized.encode()).decode()
        
        return {
            "encrypted_data": encoded,
            "encryption_method": "base64",  # Use proper encryption
            "sender": self.node_id
        }
    
    def _decrypt_knowledge(self, encrypted_package: Dict[str, Any]) -> Dict[str, Any]:
        """Decrypt safety knowledge package"""
        import json
        import base64
        
        encoded_data = encrypted_package["encrypted_data"]
        decoded = base64.b64decode(encoded_data.encode()).decode()
        
        return json.loads(decoded)

### Technique 2: Quantum-Safe Security Framework

```python
class QuantumSafeSecurity:
    """Quantum-resistant security framework for safety systems"""
    
    def __init__(self):
        self.quantum_safe_algorithms = {
            "encryption": "CRYSTALS-Kyber",
            "signing": "CRYSTALS-Dilithium",
            "hashing": "SHA-3"
        }
        self.security_levels = {
            "low": 1,
            "medium": 3,
            "high": 5,
            "critical": 7
        }
        self.key_rotation_schedule = {}
        
    def generate_quantum_safe_keys(self, security_level: str = "high") -> Dict[str, Any]:
        """Generate quantum-safe cryptographic keys"""
        level = self.security_levels.get(security_level, 5)
        
        # Simulate quantum-safe key generation
        keys = {
            "public_key": f"qsafe_pub_{int(time.time())}_{level}",
            "private_key": f"qsafe_priv_{int(time.time())}_{level}",
            "key_id": f"key_{int(time.time())}",
            "algorithm": self.quantum_safe_algorithms["encryption"],
            "security_level": level,
            "created_at": time.time(),
            "expires_at": time.time() + (86400 * 30)  # 30 days
        }
        
        # Schedule key rotation
        self._schedule_key_rotation(keys["key_id"], keys["expires_at"])
        
        return keys
    
    def quantum_safe_encrypt(self, data: str, public_key: str, security_level: str = "high") -> Dict[str, Any]:
        """Encrypt data using quantum-safe algorithms"""
        import hashlib
        import secrets
        
        # Generate quantum-safe encryption
        nonce = secrets.token_hex(16)
        timestamp = int(time.time())
        
        # Simulate quantum-safe encryption
        encrypted_data = hashlib.sha3_256(f"{data}{public_key}{nonce}".encode()).hexdigest()
        
        return {
            "encrypted_data": encrypted_data,
            "nonce": nonce,
            "timestamp": timestamp,
            "algorithm": self.quantum_safe_algorithms["encryption"],
            "security_level": security_level,
            "integrity_hash": hashlib.sha3_256(encrypted_data.encode()).hexdigest()
        }
    
    def quantum_safe_sign(self, data: str, private_key: str) -> Dict[str, Any]:
        """Create quantum-safe digital signature"""
        import hashlib
        
        # Create quantum-safe signature
        data_hash = hashlib.sha3_256(data.encode()).hexdigest()
        signature = hashlib.sha3_256(f"{data_hash}{private_key}".encode()).hexdigest()
        
        return {
            "signature": signature,
            "data_hash": data_hash,
            "algorithm": self.quantum_safe_algorithms["signing"],
            "timestamp": time.time()
        }
    
    def verify_quantum_safe_signature(self, data: str, signature_info: Dict[str, Any], public_key: str) -> bool:
        """Verify quantum-safe digital signature"""
        import hashlib
        
        # Recreate data hash
        data_hash = hashlib.sha3_256(data.encode()).hexdigest()
        
        # Verify hash matches
        if data_hash != signature_info["data_hash"]:
            return False
        
        # Verify signature (simplified)
        expected_signature = hashlib.sha3_256(f"{data_hash}{public_key}".encode()).hexdigest()
        
        return expected_signature == signature_info["signature"]
```

## Best Practices

### Safety Design Principles

1. **Defense in Depth**
   - Implement multiple layers of safety controls
   - Ensure no single point of failure
   - Use redundant safety mechanisms

2. **Fail-Safe Design**
   - Default to safe states when errors occur
   - Implement graceful degradation
   - Maintain safety even during system failures

3. **Continuous Monitoring**
   - Monitor all safety-critical operations
   - Implement real-time alerting
   - Maintain comprehensive audit logs

4. **Adaptive Learning**
   - Learn from safety violations
   - Continuously improve safety measures
   - Share safety knowledge across systems

### Implementation Guidelines

```python
class SafetyBestPractices:
    """Best practices for safety implementation"""
    
    @staticmethod
    def implement_defense_in_depth():
        """Guidelines for defense in depth"""
        return {
            "input_validation": {
                "sanitization": "Always sanitize user inputs",
                "type_checking": "Validate data types and formats",
                "range_checking": "Verify values are within expected ranges",
                "encoding_validation": "Check character encoding and escape sequences"
            },
            "access_control": {
                "authentication": "Verify user identity before access",
                "authorization": "Check permissions for each operation",
                "session_management": "Secure session handling and timeout",
                "audit_logging": "Log all access attempts and decisions"
            },
            "execution_control": {
                "sandboxing": "Isolate execution environments",
                "resource_limits": "Enforce CPU, memory, and time limits",
                "capability_restrictions": "Limit system capabilities",
                "monitoring": "Continuous execution monitoring"
            }
        }
    
    @staticmethod
    def design_fail_safe_systems():
        """Guidelines for fail-safe design"""
        return {
            "error_handling": {
                "graceful_degradation": "Reduce functionality rather than fail completely",
                "safe_defaults": "Use conservative defaults when uncertain",
                "error_isolation": "Contain errors to prevent system-wide failures",
                "recovery_procedures": "Define clear recovery steps"
            },
            "state_management": {
                "consistent_state": "Maintain system consistency during failures",
                "rollback_capability": "Ability to revert to safe states",
                "checkpoint_recovery": "Regular state checkpoints for recovery",
                "transaction_safety": "Atomic operations for critical changes"
            }
        }
```

## Common Pitfalls

### Safety Implementation Pitfalls

1. **Over-Restrictive Safety**
   - **Problem**: Safety measures that are too strict, hindering functionality
   - **Solution**: Balance safety with usability through adaptive controls
   - **Example**: Blocking all file operations instead of sandboxing them

2. **Insufficient Monitoring**
   - **Problem**: Missing critical safety events due to inadequate monitoring
   - **Solution**: Comprehensive monitoring with appropriate alerting thresholds
   - **Example**: Not monitoring resource usage leading to system overload

3. **Static Safety Rules**
   - **Problem**: Safety rules that don't adapt to changing conditions
   - **Solution**: Implement adaptive safety systems that learn and evolve
   - **Example**: Fixed rate limits that don't account for varying system load

4. **Poor Error Communication**
   - **Problem**: Unclear safety violation messages that frustrate users
   - **Solution**: Provide clear, actionable feedback on safety violations
   - **Example**: Generic "Access Denied" instead of specific guidance

## Integration with Other Patterns

### Multi-Agent Systems Integration

```python
class MultiAgentSafetyCoordinator:
    """Coordinate safety across multiple agents"""
    
    def __init__(self):
        self.agent_safety_systems: Dict[str, MultiLayerSafetyFramework] = {}
        self.global_safety_policies: List[SafetyRule] = []
        self.safety_communication_channel = SafetyCommunicationChannel()
        
    def register_agent_safety_system(self, agent_id: str, safety_system: MultiLayerSafetyFramework):
        """Register safety system for an agent"""
        self.agent_safety_systems[agent_id] = safety_system
        
        # Apply global safety policies
        for policy in self.global_safety_policies:
            safety_system.add_safety_rule(policy)
    
    def coordinate_safety_response(self, violation: SafetyViolation, affected_agents: List[str]):
        """Coordinate safety response across multiple agents"""
        # Notify all affected agents
        for agent_id in affected_agents:
            if agent_id in self.agent_safety_systems:
                self.safety_communication_channel.send_safety_alert(
                    agent_id, 
                    SafetyAlert(
                        alert_id=f"coord_{violation.violation_id}",
                        severity=violation.severity,
                        message=f"Safety violation detected: {violation.description}",
                        timestamp=time.time(),
                        agent_id=violation.agent_id,
                        requires_action=True
                    )
                )
        
        # Implement coordinated mitigation
        if violation.severity == SafetyLevel.CRITICAL:
            self._implement_emergency_protocol(affected_agents)
    
    def _implement_emergency_protocol(self, affected_agents: List[str]):
        """Implement emergency safety protocol"""
        for agent_id in affected_agents:
            if agent_id in self.agent_safety_systems:
                # Temporarily increase safety level
                safety_system = self.agent_safety_systems[agent_id]
                # Implementation would adjust safety parameters
                pass
```

### Memory Management Integration

```python
class SafetyAwareMemoryManager:
    """Memory manager with integrated safety controls"""
    
    def __init__(self, safety_framework: MultiLayerSafetyFramework):
        self.safety_framework = safety_framework
        self.memory_safety_rules = []
        self.secure_memory_zones: Dict[str, Dict[str, Any]] = {}
        
    def allocate_secure_memory(self, size: int, security_level: SafetyLevel, agent_id: str) -> str:
        """Allocate memory with safety controls"""
        # Validate memory allocation request
        context = {
            "agent_id": agent_id,
            "action_type": ActionType.RESOURCE_ACCESS,
            "resource_type": "memory",
            "requested_size": size,
            "security_level": security_level.value
        }
        
        validation_result = self.safety_framework.validate_action(context)
        
        if not validation_result["allowed"]:
            raise SecurityError(f"Memory allocation denied: {validation_result['reason']}")
        
        # Allocate secure memory zone
        zone_id = f"secure_zone_{int(time.time())}_{agent_id}"
        self.secure_memory_zones[zone_id] = {
            "size": size,
            "security_level": security_level,
            "agent_id": agent_id,
            "created_at": time.time(),
            "access_log": []
        }
        
        return zone_id
    
    def access_secure_memory(self, zone_id: str, agent_id: str, operation: str) -> bool:
        """Access secure memory with safety validation"""
        if zone_id not in self.secure_memory_zones:
            return False
        
        zone = self.secure_memory_zones[zone_id]
        
        # Validate access permissions
        if zone["agent_id"] != agent_id:
            # Log unauthorized access attempt
            self.safety_framework.record_violation(
                SafetyViolation(
                    violation_id=f"unauthorized_memory_access_{int(time.time())}",
                    violation_type=ViolationType.SECURITY_BREACH,
                    severity=SafetyLevel.HIGH,
                    description=f"Unauthorized memory access attempt by {agent_id}",
                    agent_id=agent_id,
                    timestamp=time.time(),
                    context={"zone_id": zone_id, "operation": operation}
                )
            )
            return False
        
        # Log access
        zone["access_log"].append({
            "timestamp": time.time(),
            "operation": operation,
            "agent_id": agent_id
        })
        
        return True
```

## Success Metrics

### Safety Quality Metrics

1. **Violation Prevention Rate**
   - Percentage of potential violations prevented
   - Target: >95% prevention rate
   - Measurement: (Prevented violations / Total potential violations) × 100

2. **False Positive Rate**
   - Percentage of legitimate actions incorrectly flagged
   - Target: <5% false positive rate
   - Measurement: (False positives / Total safety checks) × 100

3. **Response Time**
   - Time from violation detection to mitigation
   - Target: <100ms for critical violations
   - Measurement: Average time between detection and response

4. **Adaptation Effectiveness**
   - Improvement in safety performance after adaptations
   - Target: >20% improvement in violation prevention
   - Measurement: Before/after comparison of safety metrics

### System Performance Metrics

```python
class SafetyMetricsCollector:
    """Collect and analyze safety system metrics"""
    
    def __init__(self):
        self.metrics_history: Dict[str, List[float]] = {}
        self.performance_baselines: Dict[str, float] = {}
        
    def calculate_safety_score(self, violations: List[SafetyViolation], 
                             total_operations: int, 
                             time_period: float) -> Dict[str, float]:
        """Calculate comprehensive safety score"""
        if total_operations == 0:
            return {"safety_score": 1.0, "violation_rate": 0.0}
        
        # Calculate violation rate
        violation_rate = len(violations) / total_operations
        
        # Weight violations by severity
        severity_weights = {
            SafetyLevel.LOW: 0.1,
            SafetyLevel.MEDIUM: 0.3,
            SafetyLevel.HIGH: 0.7,
            SafetyLevel.CRITICAL: 1.0
        }
        
        weighted_violations = sum(
            severity_weights.get(v.severity, 0.5) for v in violations
        )
        
        # Calculate safety score (0-1, higher is better)
        safety_score = max(0.0, 1.0 - (weighted_violations / total_operations))
        
        return {
            "safety_score": safety_score,
            "violation_rate": violation_rate,
            "weighted_violation_rate": weighted_violations / total_operations,
            "total_violations": len(violations),
            "critical_violations": len([v for v in violations if v.severity == SafetyLevel.CRITICAL])
        }
```

## Chapter Summary

This chapter covered comprehensive safety and guardrails patterns for agentic systems:

### Core Concepts
- **Multi-Layer Safety Framework**: Implements defense in depth with input validation, behavioral constraints, and resource limits
- **Real-time Safety Monitor**: Provides continuous surveillance with anomaly detection and alert processing
- **Adaptive Safety Controller**: Learns from violations and automatically adjusts safety parameters

### Advanced Techniques
- **Federated Safety Learning**: Enables knowledge sharing across distributed safety systems
- **Quantum-Safe Security**: Implements quantum-resistant security measures for future-proofing

### Implementation Patterns
- Comprehensive safety rule definition and enforcement
- Real-time monitoring with configurable thresholds
- Adaptive learning from safety violations
- Coordinated safety responses across multiple agents

### Best Practices
- Defense in depth with multiple safety layers
- Fail-safe design with graceful degradation
- Continuous monitoring and adaptive learning
- Clear communication of safety violations

### Next Steps
1. Implement basic safety framework for your agents
2. Add real-time monitoring capabilities
3. Develop adaptive safety learning systems
4. Integrate with existing agent architectures
5. Establish safety metrics and monitoring

### Practice Exercise
Build a comprehensive safety system for a multi-agent customer service platform that includes:
- Input validation for customer queries
- Response safety checking for agent outputs
- Real-time monitoring of agent behavior
- Adaptive learning from safety violations
- Coordinated safety responses across agents
- Performance metrics and reporting dashboard