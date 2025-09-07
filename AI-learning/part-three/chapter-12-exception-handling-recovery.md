# Chapter 12: Exception Handling and Recovery

## 🎯 Learning Objectives

By the end of this chapter, you will be able to:

1. **Design Comprehensive Error Handling**: Implement multi-layered exception handling strategies for AI agents
2. **Build Recovery Mechanisms**: Create automatic recovery systems that restore functionality after failures
3. **Implement Circuit Breakers**: Use circuit breaker patterns to prevent cascading failures
4. **Design Graceful Degradation**: Build systems that maintain partial functionality during failures
5. **Monitor System Health**: Implement comprehensive monitoring and alerting for proactive error management
6. **Handle Distributed Failures**: Manage errors in distributed agentic systems effectively

## 📖 Overview

Exception Handling and Recovery is a critical agentic pattern that ensures AI systems remain robust, reliable, and resilient in the face of various failures. This pattern encompasses error detection, classification, handling strategies, recovery mechanisms, and preventive measures that collectively create production-ready AI agents capable of operating in real-world environments.

### Why Exception Handling Matters in Agentic Systems

- **Reliability**: Ensures consistent system operation despite various failure modes
- **User Experience**: Maintains service quality even when components fail
- **Cost Efficiency**: Reduces manual intervention and system downtime
- **Scalability**: Enables systems to handle increased load and complexity
- **Trust**: Builds confidence in AI system reliability and predictability

## 🔑 Key Characteristics

### 1. **Proactive Error Detection**
- Early warning systems that identify potential issues before they become critical
- Health checks and monitoring that continuously assess system state
- Predictive analytics that anticipate failure patterns

### 2. **Intelligent Error Classification**
- Categorization of errors by severity, type, and recovery strategy
- Context-aware error analysis that considers system state and history
- Dynamic error prioritization based on business impact

### 3. **Adaptive Recovery Strategies**
- Multiple recovery approaches tailored to different error types
- Learning-based recovery that improves over time
- Context-sensitive recovery that considers current system state

### 4. **Graceful Degradation**
- Partial functionality maintenance during system stress
- Priority-based service allocation during resource constraints
- User-transparent fallback mechanisms

### 5. **Comprehensive Monitoring**
- Real-time system health monitoring
- Historical trend analysis for pattern recognition
- Automated alerting and escalation procedures

## 🏗️ Core Implementation Patterns

### Pattern 1: Multi-Layer Exception Handling System

```python
import logging
import traceback
from enum import Enum
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass
from datetime import datetime, timedelta
import asyncio
import json

class ErrorSeverity(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class ErrorCategory(Enum):
    NETWORK = "network"
    AUTHENTICATION = "authentication"
    RATE_LIMIT = "rate_limit"
    DATA_VALIDATION = "data_validation"
    RESOURCE_EXHAUSTION = "resource_exhaustion"
    EXTERNAL_SERVICE = "external_service"
    INTERNAL_LOGIC = "internal_logic"

@dataclass
class ErrorContext:
    error_id: str
    timestamp: datetime
    severity: ErrorSeverity
    category: ErrorCategory
    message: str
    stack_trace: str
    system_state: Dict[str, Any]
    recovery_attempts: int = 0
    max_recovery_attempts: int = 3
    
class RecoveryStrategy:
    def __init__(self, name: str, handler: Callable, max_attempts: int = 3):
        self.name = name
        self.handler = handler
        self.max_attempts = max_attempts
        self.success_count = 0
        self.failure_count = 0
    
    async def execute(self, error_context: ErrorContext) -> bool:
        try:
            result = await self.handler(error_context)
            if result:
                self.success_count += 1
                return True
            else:
                self.failure_count += 1
                return False
        except Exception as e:
            self.failure_count += 1
            logging.error(f"Recovery strategy {self.name} failed: {e}")
            return False
    
    @property
    def success_rate(self) -> float:
        total = self.success_count + self.failure_count
        return self.success_count / total if total > 0 else 0.0

class ExceptionHandler:
    def __init__(self):
        self.recovery_strategies: Dict[ErrorCategory, List[RecoveryStrategy]] = {}
        self.error_history: List[ErrorContext] = []
        self.system_health_metrics = {
            "total_errors": 0,
            "recovered_errors": 0,
            "critical_errors": 0,
            "last_error_time": None
        }
        self.monitoring_callbacks: List[Callable] = []
    
    def register_recovery_strategy(self, category: ErrorCategory, strategy: RecoveryStrategy):
        """Register a recovery strategy for a specific error category"""
        if category not in self.recovery_strategies:
            self.recovery_strategies[category] = []
        self.recovery_strategies[category].append(strategy)
    
    def add_monitoring_callback(self, callback: Callable):
        """Add a callback for error monitoring and alerting"""
        self.monitoring_callbacks.append(callback)
    
    async def handle_exception(self, exception: Exception, context: Dict[str, Any] = None) -> bool:
        """Main exception handling entry point"""
        # Create error context
        error_context = self._create_error_context(exception, context or {})
        
        # Log the error
        self._log_error(error_context)
        
        # Update metrics
        self._update_metrics(error_context)
        
        # Notify monitoring systems
        await self._notify_monitors(error_context)
        
        # Attempt recovery
        recovery_success = await self._attempt_recovery(error_context)
        
        # Store in history
        self.error_history.append(error_context)
        
        return recovery_success
    
    def _create_error_context(self, exception: Exception, context: Dict[str, Any]) -> ErrorContext:
        """Create comprehensive error context"""
        error_id = f"error_{datetime.now().timestamp()}"
        severity = self._classify_severity(exception)
        category = self._classify_category(exception)
        
        return ErrorContext(
            error_id=error_id,
            timestamp=datetime.now(),
            severity=severity,
            category=category,
            message=str(exception),
            stack_trace=traceback.format_exc(),
            system_state=context
        )
    
    def _classify_severity(self, exception: Exception) -> ErrorSeverity:
        """Classify error severity based on exception type and context"""
        if isinstance(exception, (SystemExit, KeyboardInterrupt)):
            return ErrorSeverity.CRITICAL
        elif isinstance(exception, (ConnectionError, TimeoutError)):
            return ErrorSeverity.HIGH
        elif isinstance(exception, (ValueError, TypeError)):
            return ErrorSeverity.MEDIUM
        else:
            return ErrorSeverity.LOW
    
    def _classify_category(self, exception: Exception) -> ErrorCategory:
        """Classify error category based on exception type"""
        if isinstance(exception, ConnectionError):
            return ErrorCategory.NETWORK
        elif isinstance(exception, PermissionError):
            return ErrorCategory.AUTHENTICATION
        elif isinstance(exception, (ValueError, TypeError)):
            return ErrorCategory.DATA_VALIDATION
        elif isinstance(exception, MemoryError):
            return ErrorCategory.RESOURCE_EXHAUSTION
        else:
            return ErrorCategory.INTERNAL_LOGIC
    
    def _log_error(self, error_context: ErrorContext):
        """Log error with appropriate level"""
        log_message = f"Error {error_context.error_id}: {error_context.message}"
        
        if error_context.severity == ErrorSeverity.CRITICAL:
            logging.critical(log_message)
        elif error_context.severity == ErrorSeverity.HIGH:
            logging.error(log_message)
        elif error_context.severity == ErrorSeverity.MEDIUM:
            logging.warning(log_message)
        else:
            logging.info(log_message)
    
    def _update_metrics(self, error_context: ErrorContext):
        """Update system health metrics"""
        self.system_health_metrics["total_errors"] += 1
        self.system_health_metrics["last_error_time"] = error_context.timestamp
        
        if error_context.severity == ErrorSeverity.CRITICAL:
            self.system_health_metrics["critical_errors"] += 1
    
    async def _notify_monitors(self, error_context: ErrorContext):
        """Notify all registered monitoring callbacks"""
        for callback in self.monitoring_callbacks:
            try:
                await callback(error_context)
            except Exception as e:
                logging.error(f"Monitor callback failed: {e}")
    
    async def _attempt_recovery(self, error_context: ErrorContext) -> bool:
        """Attempt recovery using registered strategies"""
        strategies = self.recovery_strategies.get(error_context.category, [])
        
        for strategy in strategies:
            if error_context.recovery_attempts < error_context.max_recovery_attempts:
                error_context.recovery_attempts += 1
                
                logging.info(f"Attempting recovery with strategy: {strategy.name}")
                success = await strategy.execute(error_context)
                
                if success:
                    logging.info(f"Recovery successful with strategy: {strategy.name}")
                    self.system_health_metrics["recovered_errors"] += 1
                    return True
                else:
                    logging.warning(f"Recovery failed with strategy: {strategy.name}")
        
        logging.error(f"All recovery attempts failed for error: {error_context.error_id}")
        return False
    
    def get_health_report(self) -> Dict[str, Any]:
        """Generate comprehensive health report"""
        total_errors = self.system_health_metrics["total_errors"]
        recovered_errors = self.system_health_metrics["recovered_errors"]
        
        recovery_rate = recovered_errors / total_errors if total_errors > 0 else 1.0
        
        recent_errors = [
            error for error in self.error_history
            if error.timestamp > datetime.now() - timedelta(hours=24)
        ]
        
        return {
            "total_errors": total_errors,
            "recovered_errors": recovered_errors,
            "recovery_rate": recovery_rate,
            "critical_errors": self.system_health_metrics["critical_errors"],
            "recent_errors_24h": len(recent_errors),
            "last_error_time": self.system_health_metrics["last_error_time"],
            "strategy_performance": {
                category.value: [
                    {
                        "name": strategy.name,
                        "success_rate": strategy.success_rate,
                        "attempts": strategy.success_count + strategy.failure_count
                    }
                    for strategy in strategies
                ]
                for category, strategies in self.recovery_strategies.items()
            }
        }

# Example recovery strategies
async def retry_with_backoff(error_context: ErrorContext) -> bool:
    """Simple retry with exponential backoff"""
    max_retries = 3
    base_delay = 1.0
    
    for attempt in range(max_retries):
        try:
            # Simulate retry logic
            await asyncio.sleep(base_delay * (2 ** attempt))
            # Add actual retry logic here
            return True
        except Exception:
            continue
    
    return False

async def fallback_service(error_context: ErrorContext) -> bool:
    """Switch to fallback service"""
    try:
        # Implement fallback service logic
        logging.info("Switching to fallback service")
        return True
    except Exception:
        return False

async def clear_cache_and_retry(error_context: ErrorContext) -> bool:
    """Clear cache and retry operation"""
    try:
        # Clear relevant caches
        logging.info("Clearing cache and retrying")
        # Add cache clearing logic here
        return True
    except Exception:
        return False

# Usage example
async def setup_exception_handling():
    handler = ExceptionHandler()
    
    # Register recovery strategies
    handler.register_recovery_strategy(
        ErrorCategory.NETWORK,
        RecoveryStrategy("retry_with_backoff", retry_with_backoff)
    )
    
    handler.register_recovery_strategy(
        ErrorCategory.EXTERNAL_SERVICE,
        RecoveryStrategy("fallback_service", fallback_service)
    )
    
    handler.register_recovery_strategy(
        ErrorCategory.RESOURCE_EXHAUSTION,
        RecoveryStrategy("clear_cache_and_retry", clear_cache_and_retry)
    )
    
    # Add monitoring callback
    async def alert_callback(error_context: ErrorContext):
        if error_context.severity in [ErrorSeverity.HIGH, ErrorSeverity.CRITICAL]:
            # Send alert to monitoring system
            print(f"ALERT: {error_context.severity.value} error - {error_context.message}")
    
    handler.add_monitoring_callback(alert_callback)
    
    return handler
```

### Pattern 2: Circuit Breaker Implementation

```python
import asyncio
import time
from enum import Enum
from typing import Callable, Any, Optional
from dataclasses import dataclass

class CircuitState(Enum):
    CLOSED = "closed"      # Normal operation
    OPEN = "open"          # Circuit is open, requests fail fast
    HALF_OPEN = "half_open" # Testing if service has recovered

@dataclass
class CircuitBreakerConfig:
    failure_threshold: int = 5          # Number of failures to open circuit
    recovery_timeout: float = 60.0      # Seconds to wait before trying half-open
    success_threshold: int = 3          # Successes needed to close circuit from half-open
    timeout: float = 30.0               # Request timeout in seconds

class CircuitBreakerError(Exception):
    """Raised when circuit breaker is open"""
    pass

class CircuitBreaker:
    def __init__(self, name: str, config: CircuitBreakerConfig = None):
        self.name = name
        self.config = config or CircuitBreakerConfig()
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time = None
        self.last_success_time = None
        self.total_requests = 0
        self.total_failures = 0
        
    async def call(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function with circuit breaker protection"""
        self.total_requests += 1
        
        # Check if circuit should transition states
        self._update_state()
        
        if self.state == CircuitState.OPEN:
            raise CircuitBreakerError(f"Circuit breaker {self.name} is OPEN")
        
        try:
            # Execute the function with timeout
            result = await asyncio.wait_for(
                func(*args, **kwargs),
                timeout=self.config.timeout
            )
            
            # Record success
            self._record_success()
            return result
            
        except Exception as e:
            # Record failure
            self._record_failure()
            raise e
    
    def _update_state(self):
        """Update circuit breaker state based on current conditions"""
        current_time = time.time()
        
        if self.state == CircuitState.OPEN:
            # Check if we should try half-open
            if (self.last_failure_time and 
                current_time - self.last_failure_time >= self.config.recovery_timeout):
                self.state = CircuitState.HALF_OPEN
                self.success_count = 0
                
        elif self.state == CircuitState.HALF_OPEN:
            # Check if we should close the circuit
            if self.success_count >= self.config.success_threshold:
                self.state = CircuitState.CLOSED
                self.failure_count = 0
    
    def _record_success(self):
        """Record a successful operation"""
        self.last_success_time = time.time()
        
        if self.state == CircuitState.HALF_OPEN:
            self.success_count += 1
        elif self.state == CircuitState.CLOSED:
            self.failure_count = 0  # Reset failure count on success
    
    def _record_failure(self):
        """Record a failed operation"""
        self.last_failure_time = time.time()
        self.failure_count += 1
        self.total_failures += 1
        
        # Check if we should open the circuit
        if (self.state == CircuitState.CLOSED and 
            self.failure_count >= self.config.failure_threshold):
            self.state = CircuitState.OPEN
        elif self.state == CircuitState.HALF_OPEN:
            # Go back to open state
            self.state = CircuitState.OPEN
            self.success_count = 0
    
    def get_stats(self) -> dict:
        """Get circuit breaker statistics"""
        return {
            "name": self.name,
            "state": self.state.value,
            "total_requests": self.total_requests,
            "total_failures": self.total_failures,
            "failure_rate": self.total_failures / self.total_requests if self.total_requests > 0 else 0,
            "current_failure_count": self.failure_count,
            "current_success_count": self.success_count,
            "last_failure_time": self.last_failure_time,
            "last_success_time": self.last_success_time
        }
    
    def reset(self):
        """Manually reset the circuit breaker"""
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time = None
        self.last_success_time = None

class CircuitBreakerManager:
    def __init__(self):
        self.circuit_breakers: dict[str, CircuitBreaker] = {}
    
    def get_circuit_breaker(self, name: str, config: CircuitBreakerConfig = None) -> CircuitBreaker:
        """Get or create a circuit breaker"""
        if name not in self.circuit_breakers:
            self.circuit_breakers[name] = CircuitBreaker(name, config)
        return self.circuit_breakers[name]
    
    def get_all_stats(self) -> dict:
        """Get statistics for all circuit breakers"""
        return {
            name: cb.get_stats() 
            for name, cb in self.circuit_breakers.items()
        }
    
    def reset_all(self):
        """Reset all circuit breakers"""
        for cb in self.circuit_breakers.values():
            cb.reset()

# Usage example
async def unreliable_service_call():
    """Simulate an unreliable external service"""
    import random
    if random.random() < 0.3:  # 30% failure rate
        raise ConnectionError("Service unavailable")
    return "Success"

async def example_circuit_breaker_usage():
    manager = CircuitBreakerManager()
    
    # Configure circuit breaker for external service
    config = CircuitBreakerConfig(
        failure_threshold=3,
        recovery_timeout=10.0,
        success_threshold=2
    )
    
    cb = manager.get_circuit_breaker("external_service", config)
    
    # Make requests with circuit breaker protection
    for i in range(20):
        try:
            result = await cb.call(unreliable_service_call)
            print(f"Request {i}: {result}")
        except CircuitBreakerError:
            print(f"Request {i}: Circuit breaker is OPEN")
        except Exception as e:
            print(f"Request {i}: Failed - {e}")
        
        await asyncio.sleep(1)
    
    # Print final statistics
    print("\nCircuit Breaker Stats:")
    print(json.dumps(cb.get_stats(), indent=2, default=str))
```

### Pattern 3: Graceful Degradation System

```python
from typing import Dict, List, Callable, Any, Optional
from enum import Enum
from dataclasses import dataclass
import asyncio
import logging

class ServicePriority(Enum):
    CRITICAL = 1
    HIGH = 2
    MEDIUM = 3
    LOW = 4

class ServiceStatus(Enum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNAVAILABLE = "unavailable"

@dataclass
class ServiceConfig:
    name: str
    priority: ServicePriority
    fallback_handler: Optional[Callable] = None
    health_check: Optional[Callable] = None
    timeout: float = 30.0
    retry_attempts: int = 3

class GracefulDegradationManager:
    def __init__(self):
        self.services: Dict[str, ServiceConfig] = {}
        self.service_status: Dict[str, ServiceStatus] = {}
        self.fallback_results: Dict[str, Any] = {}
        self.system_load = 0.0
        self.degradation_threshold = 0.8
        
    def register_service(self, config: ServiceConfig):
        """Register a service with the degradation manager"""
        self.services[config.name] = config
        self.service_status[config.name] = ServiceStatus.HEALTHY
    
    async def execute_with_degradation(self, service_name: str, 
                                     primary_handler: Callable, 
                                     *args, **kwargs) -> Any:
        """Execute service with graceful degradation"""
        if service_name not in self.services:
            raise ValueError(f"Service {service_name} not registered")
        
        config = self.services[service_name]
        current_status = self.service_status[service_name]
        
        # Check if we should skip this service due to system load
        if self._should_skip_service(config):
            return await self._handle_fallback(service_name, config, *args, **kwargs)
        
        # Try primary service
        if current_status != ServiceStatus.UNAVAILABLE:
            try:
                result = await self._execute_with_retry(
                    primary_handler, config, *args, **kwargs
                )
                
                # Mark service as healthy on success
                self.service_status[service_name] = ServiceStatus.HEALTHY
                return result
                
            except Exception as e:
                logging.warning(f"Primary service {service_name} failed: {e}")
                self._update_service_status(service_name, ServiceStatus.DEGRADED)
        
        # Fall back to degraded service
        return await self._handle_fallback(service_name, config, *args, **kwargs)
    
    def _should_skip_service(self, config: ServiceConfig) -> bool:
        """Determine if service should be skipped due to system constraints"""
        if self.system_load > self.degradation_threshold:
            # Skip lower priority services under high load
            return config.priority.value > ServicePriority.HIGH.value
        return False
    
    async def _execute_with_retry(self, handler: Callable, config: ServiceConfig, 
                                *args, **kwargs) -> Any:
        """Execute handler with retry logic"""
        last_exception = None
        
        for attempt in range(config.retry_attempts):
            try:
                result = await asyncio.wait_for(
                    handler(*args, **kwargs),
                    timeout=config.timeout
                )
                return result
            except Exception as e:
                last_exception = e
                if attempt < config.retry_attempts - 1:
                    await asyncio.sleep(2 ** attempt)  # Exponential backoff
        
        raise last_exception
    
    async def _handle_fallback(self, service_name: str, config: ServiceConfig, 
                             *args, **kwargs) -> Any:
        """Handle fallback for failed service"""
        if config.fallback_handler:
            try:
                result = await config.fallback_handler(*args, **kwargs)
                self.fallback_results[service_name] = result
                return result
            except Exception as e:
                logging.error(f"Fallback for {service_name} also failed: {e}")
        
        # Mark service as unavailable
        self._update_service_status(service_name, ServiceStatus.UNAVAILABLE)
        
        # Return cached result if available
        if service_name in self.fallback_results:
            logging.info(f"Returning cached result for {service_name}")
            return self.fallback_results[service_name]
        
        # Return minimal response
        return self._get_minimal_response(service_name)
    
    def _update_service_status(self, service_name: str, status: ServiceStatus):
        """Update service status and log changes"""
        old_status = self.service_status.get(service_name)
        if old_status != status:
            self.service_status[service_name] = status
            logging.info(f"Service {service_name} status changed: {old_status} -> {status}")
    
    def _get_minimal_response(self, service_name: str) -> Any:
        """Return minimal response when all else fails"""
        return {
            "status": "service_unavailable",
            "service": service_name,
            "message": "Service temporarily unavailable, please try again later"
        }
    
    async def health_check_all_services(self):
        """Perform health checks on all registered services"""
        for service_name, config in self.services.items():
            if config.health_check:
                try:
                    is_healthy = await config.health_check()
                    if is_healthy:
                        self.service_status[service_name] = ServiceStatus.HEALTHY
                    else:
                        self.service_status[service_name] = ServiceStatus.DEGRADED
                except Exception:
                    self.service_status[service_name] = ServiceStatus.UNAVAILABLE
    
    def update_system_load(self, load: float):
        """Update current system load (0.0 to 1.0)"""
        self.system_load = max(0.0, min(1.0, load))
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status"""
        healthy_services = sum(1 for status in self.service_status.values() 
                             if status == ServiceStatus.HEALTHY)
        total_services = len(self.services)
        
        return {
            "system_load": self.system_load,
            "degradation_active": self.system_load > self.degradation_threshold,
            "total_services": total_services,
            "healthy_services": healthy_services,
            "service_health_rate": healthy_services / total_services if total_services > 0 else 1.0,
            "service_status": dict(self.service_status),
            "fallback_cache_size": len(self.fallback_results)
        }

# Example usage
async def primary_recommendation_service(user_id: str) -> List[str]:
    """Primary recommendation service (may fail)"""
    # Simulate service that might fail
    import random
    if random.random() < 0.2:  # 20% failure rate
        raise ConnectionError("Recommendation service unavailable")
    return [f"recommendation_{i}" for i in range(5)]

async def fallback_recommendation_service(user_id: str) -> List[str]:
    """Fallback recommendation service (simpler, more reliable)"""
    return ["popular_item_1", "popular_item_2", "trending_item_1"]

async def recommendation_health_check() -> bool:
    """Health check for recommendation service"""
    try:
        # Simulate health check
        await asyncio.sleep(0.1)
        return True
    except:
        return False

async def example_graceful_degradation():
    manager = GracefulDegradationManager()
    
    # Register recommendation service
    recommendation_config = ServiceConfig(
        name="recommendations",
        priority=ServicePriority.HIGH,
        fallback_handler=fallback_recommendation_service,
        health_check=recommendation_health_check,
        timeout=5.0,
        retry_attempts=2
    )
    
    manager.register_service(recommendation_config)
    
    # Simulate varying system load
    for load in [0.3, 0.6, 0.9, 0.5]:
        manager.update_system_load(load)
        print(f"\nSystem Load: {load}")
        
        try:
            recommendations = await manager.execute_with_degradation(
                "recommendations",
                primary_recommendation_service,
                "user123"
            )
            print(f"Recommendations: {recommendations}")
        except Exception as e:
            print(f"Failed to get recommendations: {e}")
        
        # Print system status
        status = manager.get_system_status()
        print(f"System Status: {status}")
        
        await asyncio.sleep(1)
```

## 🎯 Practical Use Cases

### Use Case 1: Resilient Customer Service Agent

```python
class CustomerServiceAgent:
    def __init__(self):
        self.exception_handler = ExceptionHandler()
        self.circuit_breaker_manager = CircuitBreakerManager()
        self.degradation_manager = GracefulDegradationManager()
        self._setup_error_handling()
    
    def _setup_error_handling(self):
        # Register recovery strategies
        self.exception_handler.register_recovery_strategy(
            ErrorCategory.EXTERNAL_SERVICE,
            RecoveryStrategy("switch_to_backup_llm", self._switch_to_backup_llm)
        )
        
        # Configure circuit breakers
        self.kb_circuit_breaker = self.circuit_breaker_manager.get_circuit_breaker(
            "knowledge_base",
            CircuitBreakerConfig(failure_threshold=3, recovery_timeout=30.0)
        )
        
        # Configure graceful degradation
        kb_config = ServiceConfig(
            name="knowledge_base",
            priority=ServicePriority.HIGH,
            fallback_handler=self._fallback_knowledge_search
        )
        self.degradation_manager.register_service(kb_config)
    
    async def handle_customer_query(self, query: str, customer_id: str) -> str:
        try:
            # Try to get knowledge base information
            kb_info = await self.degradation_manager.execute_with_degradation(
                "knowledge_base",
                self._search_knowledge_base,
                query
            )
            
            # Generate response using primary LLM
            response = await self.kb_circuit_breaker.call(
                self._generate_response,
                query, kb_info, customer_id
            )
            
            return response
            
        except Exception as e:
            # Handle exception with comprehensive error handling
            recovery_success = await self.exception_handler.handle_exception(
                e, {"query": query, "customer_id": customer_id}
            )
            
            if recovery_success:
                # Retry with recovered state
                return await self.handle_customer_query(query, customer_id)
            else:
                # Return fallback response
                return self._generate_fallback_response(query)
    
    async def _search_knowledge_base(self, query: str) -> dict:
        # Simulate knowledge base search that might fail
        import random
        if random.random() < 0.1:
            raise ConnectionError("Knowledge base unavailable")
        return {"relevant_docs": ["doc1", "doc2"], "confidence": 0.8}
    
    async def _fallback_knowledge_search(self, query: str) -> dict:
        # Simple fallback that returns basic information
        return {"relevant_docs": ["general_help"], "confidence": 0.3}
    
    async def _generate_response(self, query: str, kb_info: dict, customer_id: str) -> str:
        # Simulate LLM response generation
        return f"Based on our knowledge base, here's help for your query: {query}"
    
    async def _switch_to_backup_llm(self, error_context: ErrorContext) -> bool:
        # Switch to backup LLM service
        logging.info("Switching to backup LLM service")
        return True
    
    def _generate_fallback_response(self, query: str) -> str:
        return "I'm experiencing some technical difficulties. Please contact our support team for immediate assistance."
```

### Use Case 2: Distributed Data Processing Pipeline

```python
class DataProcessingPipeline:
    def __init__(self):
        self.exception_handler = ExceptionHandler()
        self.circuit_breakers = {}
        self.processing_stages = []
        self._setup_pipeline()
    
    def _setup_pipeline(self):
        # Define processing stages
        self.processing_stages = [
            {"name": "data_ingestion", "handler": self._ingest_data, "critical": True},
            {"name": "data_validation", "handler": self._validate_data, "critical": True},
            {"name": "data_enrichment", "handler": self._enrich_data, "critical": False},
            {"name": "data_transformation", "handler": self._transform_data, "critical": True},
            {"name": "data_storage", "handler": self._store_data, "critical": True}
        ]
        
        # Setup circuit breakers for each stage
        for stage in self.processing_stages:
            cb_config = CircuitBreakerConfig(
                failure_threshold=5 if stage["critical"] else 10,
                recovery_timeout=60.0 if stage["critical"] else 120.0
            )
            self.circuit_breakers[stage["name"]] = CircuitBreaker(
                stage["name"], cb_config
            )
        
        # Register recovery strategies
        self.exception_handler.register_recovery_strategy(
            ErrorCategory.DATA_VALIDATION,
            RecoveryStrategy("data_cleaning", self._clean_and_retry)
        )
        
        self.exception_handler.register_recovery_strategy(
            ErrorCategory.RESOURCE_EXHAUSTION,
            RecoveryStrategy("reduce_batch_size", self._reduce_batch_size)
        )
    
    async def process_batch(self, data_batch: List[dict]) -> dict:
        results = {
            "processed_count": 0,
            "failed_count": 0,
            "skipped_stages": [],
            "errors": []
        }
        
        current_data = data_batch
        
        for stage in self.processing_stages:
            stage_name = stage["name"]
            handler = stage["handler"]
            is_critical = stage["critical"]
            
            try:
                # Execute stage with circuit breaker protection
                cb = self.circuit_breakers[stage_name]
                current_data = await cb.call(handler, current_data)
                
            except CircuitBreakerError:
                if is_critical:
                    results["errors"].append(f"Critical stage {stage_name} circuit breaker open")
                    break
                else:
                    results["skipped_stages"].append(stage_name)
                    continue
            
            except Exception as e:
                # Handle exception with recovery
                recovery_success = await self.exception_handler.handle_exception(
                    e, {"stage": stage_name, "batch_size": len(current_data)}
                )
                
                if not recovery_success:
                    if is_critical:
                        results["errors"].append(f"Critical stage {stage_name} failed: {str(e)}")
                        break
                    else:
                        results["skipped_stages"].append(stage_name)
                        continue
        
        results["processed_count"] = len(current_data) if current_data else 0
        results["failed_count"] = len(data_batch) - results["processed_count"]
        
        return results
    
    async def _ingest_data(self, data: List[dict]) -> List[dict]:
        # Simulate data ingestion that might fail
        await asyncio.sleep(0.1)
        return data
    
    async def _validate_data(self, data: List[dict]) -> List[dict]:
        # Simulate data validation
        valid_data = []
        for item in data:
            if self._is_valid_data(item):
                valid_data.append(item)
        return valid_data
    
    async def _enrich_data(self, data: List[dict]) -> List[dict]:
        # Simulate data enrichment (non-critical)
        enriched_data = []
        for item in data:
            enriched_item = item.copy()
            enriched_item["enriched"] = True
            enriched_data.append(enriched_item)
        return enriched_data
    
    async def _transform_data(self, data: List[dict]) -> List[dict]:
        # Simulate data transformation
        transformed_data = []
        for item in data:
            transformed_item = {"id": item.get("id"), "processed": True}
            transformed_data.append(transformed_item)
        return transformed_data
    
    async def _store_data(self, data: List[dict]) -> List[dict]:
        # Simulate data storage
        await asyncio.sleep(0.2)
        return data
    
    def _is_valid_data(self, item: dict) -> bool:
        return "id" in item and item["id"] is not None
    
    async def _clean_and_retry(self, error_context: ErrorContext) -> bool:
        # Implement data cleaning logic
        logging.info("Attempting data cleaning and retry")
        return True
    
    async def _reduce_batch_size(self, error_context: ErrorContext) -> bool:
        # Reduce batch size to handle resource constraints
        logging.info("Reducing batch size due to resource constraints")
        return True
```

## 🔧 Advanced Techniques

### 1. **Predictive Error Prevention**

```python
class PredictiveErrorPrevention:
    def __init__(self):
        self.error_patterns = {}
        self.system_metrics = {}
        self.prediction_models = {}
    
    def analyze_error_patterns(self, error_history: List[ErrorContext]):
        """Analyze historical errors to identify patterns"""
        for error in error_history:
            pattern_key = f"{error.category.value}_{error.severity.value}"
            if pattern_key not in self.error_patterns:
                self.error_patterns[pattern_key] = {
                    "count": 0,
                    "time_patterns": [],
                    "system_state_patterns": []
                }
            
            self.error_patterns[pattern_key]["count"] += 1
            self.error_patterns[pattern_key]["time_patterns"].append(error.timestamp)
            self.error_patterns[pattern_key]["system_state_patterns"].append(error.system_state)
    
    def predict_failure_probability(self, current_state: dict) -> float:
        """Predict probability of failure based on current system state"""
        # Implement ML-based failure prediction
        risk_score = 0.0
        
        # Check for known risk indicators
        if current_state.get("cpu_usage", 0) > 0.8:
            risk_score += 0.3
        if current_state.get("memory_usage", 0) > 0.9:
            risk_score += 0.4
        if current_state.get("error_rate_last_hour", 0) > 0.1:
            risk_score += 0.3
        
        return min(risk_score, 1.0)
    
    def recommend_preventive_actions(self, risk_score: float) -> List[str]:
        """Recommend preventive actions based on risk score"""
        actions = []
        
        if risk_score > 0.7:
            actions.extend([
                "Scale up resources",
                "Enable circuit breakers",
                "Activate graceful degradation"
            ])
        elif risk_score > 0.5:
            actions.extend([
                "Increase monitoring frequency",
                "Prepare fallback services"
            ])
        elif risk_score > 0.3:
            actions.append("Monitor system closely")
        
        return actions
```

### 2. **Adaptive Recovery Learning**

```python
class AdaptiveRecoveryLearning:
    def __init__(self):
        self.recovery_success_history = {}
        self.strategy_effectiveness = {}
        self.learning_rate = 0.1
    
    def update_strategy_effectiveness(self, strategy_name: str, 
                                   error_context: ErrorContext, 
                                   success: bool):
        """Update strategy effectiveness based on outcomes"""
        if strategy_name not in self.strategy_effectiveness:
            self.strategy_effectiveness[strategy_name] = {
                "success_rate": 0.5,  # Start with neutral assumption
                "context_factors": {}
            }
        
        # Update success rate with exponential moving average
        current_rate = self.strategy_effectiveness[strategy_name]["success_rate"]
        new_rate = current_rate + self.learning_rate * (int(success) - current_rate)
        self.strategy_effectiveness[strategy_name]["success_rate"] = new_rate
        
        # Learn context factors that influence success
        self._update_context_factors(strategy_name, error_context, success)
    
    def _update_context_factors(self, strategy_name: str, 
                              error_context: ErrorContext, success: bool):
        """Update understanding of context factors that influence recovery success"""
        factors = self.strategy_effectiveness[strategy_name]["context_factors"]
        
        # Analyze system state factors
        for key, value in error_context.system_state.items():
            if key not in factors:
                factors[key] = {"positive_correlation": 0.0, "sample_count": 0}
            
            # Update correlation with success
            correlation = factors[key]["positive_correlation"]
            sample_count = factors[key]["sample_count"]
            
            # Weighted update based on sample count
            weight = 1.0 / (sample_count + 1)
            new_correlation = correlation + weight * (int(success) - correlation)
            
            factors[key]["positive_correlation"] = new_correlation
            factors[key]["sample_count"] = sample_count + 1
    
    def select_best_strategy(self, available_strategies: List[str], 
                           error_context: ErrorContext) -> str:
        """Select the most promising recovery strategy based on learned effectiveness"""
        best_strategy = None
        best_score = -1.0
        
        for strategy in available_strategies:
            score = self._calculate_strategy_score(strategy, error_context)
            if score > best_score:
                best_score = score
                best_strategy = strategy
        
        return best_strategy or available_strategies[0]
    
    def _calculate_strategy_score(self, strategy_name: str, 
                                error_context: ErrorContext) -> float:
        """Calculate strategy score based on learned effectiveness and context"""
        if strategy_name not in self.strategy_effectiveness:
            return 0.5  # Neutral score for unknown strategies
        
        effectiveness = self.strategy_effectiveness[strategy_name]
        base_score = effectiveness["success_rate"]
        
        # Adjust score based on context factors
        context_adjustment = 0.0
        context_factors = effectiveness["context_factors"]
        
        for key, value in error_context.system_state.items():
            if key in context_factors:
                factor_data = context_factors[key]
                if factor_data["sample_count"] > 5:  # Only use factors with sufficient data
                    correlation = factor_data["positive_correlation"]
                    # Normalize value and apply correlation
                    normalized_value = min(max(float(value), 0.0), 1.0)
                    context_adjustment += correlation * normalized_value * 0.1
        
        return max(0.0, min(1.0, base_score + context_adjustment))
```

## 📊 Performance Monitoring and Analytics

### Comprehensive Monitoring System

```python
class ExceptionMonitoringSystem:
    def __init__(self):
        self.metrics_collector = MetricsCollector()
        self.alert_manager = AlertManager()
        self.dashboard_data = {}
        self.monitoring_active = True
    
    async def collect_system_metrics(self, exception_handler: ExceptionHandler,
                                   circuit_breakers: Dict[str, CircuitBreaker],
                                   degradation_manager: GracefulDegradationManager):
        """Collect comprehensive system metrics"""
        if not self.monitoring_active:
            return
        
        # Collect exception handling metrics
        exception_metrics = exception_handler.get_health_report()
        
        # Collect circuit breaker metrics
        cb_metrics = {name: cb.get_stats() for name, cb in circuit_breakers.items()}
        
        # Collect degradation metrics
        degradation_metrics = degradation_manager.get_system_status()
        
        # Combine all metrics
        combined_metrics = {
            "timestamp": datetime.now(),
            "exception_handling": exception_metrics,
            "circuit_breakers": cb_metrics,
            "graceful_degradation": degradation_metrics,
            "system_health_score": self._calculate_health_score(
                exception_metrics, cb_metrics, degradation_metrics
            )
        }
        
        # Store metrics
        await self.metrics_collector.store_metrics(combined_metrics)
        
        # Check for alerts
        await self._check_alert_conditions(combined_metrics)
        
        # Update dashboard
        self._update_dashboard_data(combined_metrics)
    
    def _calculate_health_score(self, exception_metrics: dict, 
                              cb_metrics: dict, degradation_metrics: dict) -> float:
        """Calculate overall system health score (0.0 to 1.0)"""
        # Exception handling health (40% weight)
        exception_health = exception_metrics.get("recovery_rate", 0.0) * 0.4
        
        # Circuit breaker health (30% weight)
        cb_health = 0.0
        if cb_metrics:
            healthy_cbs = sum(1 for cb in cb_metrics.values() 
                            if cb["state"] == "closed")
            cb_health = (healthy_cbs / len(cb_metrics)) * 0.3
        
        # Service degradation health (30% weight)
        service_health = degradation_metrics.get("service_health_rate", 1.0) * 0.3
        
        return exception_health + cb_health + service_health
    
    async def _check_alert_conditions(self, metrics: dict):
        """Check if any alert conditions are met"""
        health_score = metrics["system_health_score"]
        
        # Critical health alert
        if health_score < 0.3:
            await self.alert_manager.send_alert(
                "CRITICAL", 
                f"System health critically low: {health_score:.2f}",
                metrics
            )
        
        # High error rate alert
        exception_metrics = metrics["exception_handling"]
        if exception_metrics.get("critical_errors", 0) > 10:
            await self.alert_manager.send_alert(
                "HIGH",
                f"High number of critical errors: {exception_metrics['critical_errors']}",
                metrics
            )
        
        # Circuit breaker alerts
        cb_metrics = metrics["circuit_breakers"]
        open_circuits = [name for name, cb in cb_metrics.items() 
                        if cb["state"] == "open"]
        if open_circuits:
            await self.alert_manager.send_alert(
                "MEDIUM",
                f"Circuit breakers open: {', '.join(open_circuits)}",
                metrics
            )
    
    def _update_dashboard_data(self, metrics: dict):
        """Update dashboard data for visualization"""
        self.dashboard_data = {
            "current_health_score": metrics["system_health_score"],
            "total_errors_24h": metrics["exception_handling"].get("recent_errors_24h", 0),
            "recovery_rate": metrics["exception_handling"].get("recovery_rate", 0.0),
            "active_circuit_breakers": len(metrics["circuit_breakers"]),
            "degraded_services": len([
                service for service, status in metrics["graceful_degradation"]["service_status"].items()
                if status != "healthy"
            ]),
            "last_updated": metrics["timestamp"]
        }
    
    def get_dashboard_data(self) -> dict:
        """Get current dashboard data"""
        return self.dashboard_data

class MetricsCollector:
    def __init__(self):
        self.metrics_history = []
        self.max_history_size = 10000
    
    async def store_metrics(self, metrics: dict):
        """Store metrics with rotation"""
        self.metrics_history.append(metrics)
        
        # Rotate history if too large
        if len(self.metrics_history) > self.max_history_size:
            self.metrics_history = self.metrics_history[-self.max_history_size//2:]
    
    def get_metrics_history(self, hours: int = 24) -> List[dict]:
        """Get metrics history for specified time period"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        return [
            metrics for metrics in self.metrics_history
            if metrics["timestamp"] > cutoff_time
        ]

class AlertManager:
    def __init__(self):
        self.alert_handlers = []
        self.alert_history = []
        self.alert_cooldowns = {}  # Prevent spam
    
    def add_alert_handler(self, handler: Callable):
        """Add alert handler (email, Slack, etc.)"""
        self.alert_handlers.append(handler)
    
    async def send_alert(self, severity: str, message: str, context: dict):
        """Send alert through all configured handlers"""
        alert_key = f"{severity}_{hash(message)}"
        
        # Check cooldown to prevent spam
        if self._is_in_cooldown(alert_key):
            return
        
        alert = {
            "timestamp": datetime.now(),
            "severity": severity,
            "message": message,
            "context": context
        }
        
        # Send through all handlers
        for handler in self.alert_handlers:
            try:
                await handler(alert)
            except Exception as e:
                logging.error(f"Alert handler failed: {e}")
        
        # Store in history
        self.alert_history.append(alert)
        
        # Set cooldown
        self._set_cooldown(alert_key, severity)
    
    def _is_in_cooldown(self, alert_key: str) -> bool:
        """Check if alert is in cooldown period"""
        if alert_key in self.alert_cooldowns:
            return datetime.now() < self.alert_cooldowns[alert_key]
        return False
    
    def _set_cooldown(self, alert_key: str, severity: str):
        """Set cooldown period based on severity"""
        cooldown_minutes = {
            "CRITICAL": 5,
            "HIGH": 15,
            "MEDIUM": 30,
            "LOW": 60
        }
        
        minutes = cooldown_minutes.get(severity, 30)
        self.alert_cooldowns[alert_key] = datetime.now() + timedelta(minutes=minutes)
```

## 🎯 Best Practices

### 1. **Error Classification and Prioritization**
- Implement comprehensive error taxonomies
- Prioritize errors based on business impact
- Use context-aware error classification
- Maintain error severity consistency

### 2. **Recovery Strategy Design**
- Design multiple recovery strategies per error type
- Implement progressive recovery (simple to complex)
- Use circuit breakers to prevent cascading failures
- Plan for graceful degradation scenarios

### 3. **Monitoring and Observability**
- Implement comprehensive logging and metrics
- Use structured logging for better analysis
- Set up proactive alerting and escalation
- Monitor recovery strategy effectiveness

### 4. **Testing and Validation**
- Regularly test error handling scenarios
- Implement chaos engineering practices
- Validate recovery procedures under load
- Test end-to-end failure scenarios

### 5. **Documentation and Communication**
- Document all error scenarios and recovery procedures
- Maintain runbooks for manual intervention
- Communicate system status to stakeholders
- Keep error handling documentation current

## ⚠️ Common Pitfalls

### 1. **Over-Engineering Error Handling**
- **Problem**: Creating overly complex error handling that's hard to maintain
- **Solution**: Start simple and add complexity only when needed
- **Prevention**: Regular review and simplification of error handling code

### 2. **Inadequate Error Context**
- **Problem**: Not capturing enough context to diagnose and recover from errors
- **Solution**: Capture comprehensive system state and error context
- **Prevention**: Standardize error context collection across the system

### 3. **Recovery Strategy Conflicts**
- **Problem**: Multiple recovery strategies interfering with each other
- **Solution**: Implement strategy coordination and conflict resolution
- **Prevention**: Design recovery strategies with clear boundaries and priorities

### 4. **Insufficient Testing**
- **Problem**: Error handling code that fails when actually needed
- **Solution**: Comprehensive testing including failure injection
- **Prevention**: Regular disaster recovery drills and chaos engineering

### 5. **Alert Fatigue**
- **Problem**: Too many alerts leading to important ones being ignored
- **Solution**: Implement intelligent alerting with proper severity levels
- **Prevention**: Regular review and tuning of alert conditions

## 🔗 Integration with Other Patterns

### Multi-Agent Systems
- Coordinate error handling across multiple agents
- Implement distributed recovery strategies
- Share error intelligence between agents

### Memory Management
- Handle memory-related errors gracefully
- Implement memory cleanup in recovery procedures
- Use memory state in error classification

### Tool Use
- Handle tool failures with appropriate fallbacks
- Implement tool health monitoring
- Use alternative tools when primary tools fail

### Planning
- Incorporate error handling into planning processes
- Replan when errors disrupt original plans
- Use error history to improve future planning

## 📈 Success Metrics

### Reliability Metrics
- **System Uptime**: Percentage of time system is operational
- **Mean Time to Recovery (MTTR)**: Average time to recover from failures
- **Mean Time Between Failures (MTBF)**: Average time between system failures
- **Error Rate**: Percentage of requests that result in errors

### Recovery Effectiveness
- **Recovery Success Rate**: Percentage of errors successfully recovered
- **Recovery Time**: Average time taken for successful recovery
- **Strategy Effectiveness**: Success rate of individual recovery strategies
- **False Positive Rate**: Percentage of unnecessary recovery attempts

### User Experience
- **Service Availability**: Percentage of time service is available to users
- **Response Time Impact**: Effect of error handling on response times
- **User-Visible Errors**: Number of errors that impact user experience
- **Graceful Degradation Effectiveness**: Quality of service during degraded operation

## 📚 Chapter Summary

Exception Handling and Recovery is a fundamental pattern for building robust agentic systems that can operate reliably in production environments. This chapter covered:

### Key Learnings
1. **Multi-layered error handling** provides comprehensive protection against various failure modes
2. **Circuit breakers** prevent cascading failures and enable system recovery
3. **Graceful degradation** maintains service quality during partial system failures
4. **Predictive error prevention** can reduce system failures proactively
5. **Comprehensive monitoring** enables quick detection and resolution of issues

### Implementation Highlights
- Comprehensive exception handling framework with recovery strategies
- Circuit breaker implementation with configurable thresholds
- Graceful degradation system with priority-based service allocation
- Advanced monitoring and alerting capabilities
- Adaptive learning for improving recovery effectiveness

### Next Steps
1. **Practice Implementation**: Build error handling into your existing agentic systems
2. **Test Thoroughly**: Implement comprehensive testing including failure scenarios
3. **Monitor Continuously**: Set up monitoring and alerting for your systems
4. **Learn and Adapt**: Use error patterns to improve system resilience
5. **Advance to Chapter 13**: Explore Human-in-the-Loop patterns for collaborative error handling

### Practice Exercise

**Build a Resilient Task Processing System**

Create a task processing system that demonstrates all the exception handling patterns covered in this chapter:

1. **Multi-Layer Exception Handling**: Implement comprehensive error classification and recovery
2. **Circuit Breaker Protection**: Add circuit breakers for external service calls
3. **Graceful Degradation**: Design fallback mechanisms for non-critical components
4. **Monitoring and Alerting**: Implement health monitoring with intelligent alerting
5. **Adaptive Learning**: Add learning capabilities to improve recovery over time

**Requirements**:
- Handle at least 5 different error categories
- Implement 3 different recovery strategies
- Include circuit breakers for external dependencies
- Provide graceful degradation for non-critical features
- Generate comprehensive health reports
- Demonstrate learning from error patterns

**Success Criteria**:
- System maintains >95% uptime under simulated failures
- Recovery success rate >80% for recoverable errors
- Mean time to recovery <30 seconds
- No cascading failures during stress testing
- Comprehensive monitoring and alerting coverage

---

**Exception handling is the foundation of reliable agentic systems. Master these patterns to build AI agents that users can trust in production environments!**