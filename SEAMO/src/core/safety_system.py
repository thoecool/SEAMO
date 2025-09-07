from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import json
import re
import logging
from collections import defaultdict

class SafetyLevel(Enum):
    """Safety alert levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class InteractionType(Enum):
    """Types of student interactions to monitor"""
    ANSWER = "answer"
    QUESTION = "question"
    CONFUSION = "confusion"
    FRUSTRATION = "frustration"
    HELP_REQUEST = "help_request"
    CHAT = "chat"

class SafetyTrigger(Enum):
    """Safety monitoring triggers"""
    INAPPROPRIATE_CONTENT = "inappropriate_content"
    EXCESSIVE_FRUSTRATION = "excessive_frustration"
    LEARNING_DISTRESS = "learning_distress"
    UNUSUAL_BEHAVIOR = "unusual_behavior"
    EXTENDED_SESSION = "extended_session"
    REPEATED_FAILURES = "repeated_failures"
    EMOTIONAL_DISTRESS = "emotional_distress"

@dataclass
class SafetyAlert:
    """Safety alert information"""
    alert_id: str
    student_id: str
    trigger: SafetyTrigger
    level: SafetyLevel
    message: str
    context: Dict[str, Any]
    timestamp: datetime
    resolved: bool = False
    parent_notified: bool = False
    action_taken: Optional[str] = None

@dataclass
class ContentFilter:
    """Content filtering configuration"""
    inappropriate_words: Set[str] = field(default_factory=set)
    sensitive_topics: Set[str] = field(default_factory=set)
    age_appropriate_check: bool = True
    profanity_filter: bool = True
    personal_info_detection: bool = True

@dataclass
class SessionLimits:
    """Session time and interaction limits"""
    max_session_minutes: int = 45
    max_daily_minutes: int = 120
    break_reminder_minutes: int = 20
    max_consecutive_failures: int = 5
    max_frustration_events: int = 3

@dataclass
class ParentNotification:
    """Parent notification information"""
    notification_id: str
    student_id: str
    parent_email: str
    subject: str
    message: str
    priority: SafetyLevel
    timestamp: datetime
    sent: bool = False
    read: bool = False

class SafetySystem:
    """
    Comprehensive safety system for the AI Math Tutor that implements
    content filtering, behavior monitoring, and parent oversight.
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or self._get_default_config()
        
        # Safety components
        self.content_filter = self._initialize_content_filter()
        self.session_limits = self._initialize_session_limits()
        
        # Monitoring data
        self.active_alerts: Dict[str, SafetyAlert] = {}
        self.alert_history: Dict[str, List[SafetyAlert]] = defaultdict(list)
        self.student_sessions: Dict[str, Dict[str, Any]] = defaultdict(dict)
        self.parent_notifications: Dict[str, List[ParentNotification]] = defaultdict(list)
        
        # Behavioral patterns
        self.frustration_patterns: Dict[str, List[datetime]] = defaultdict(list)
        self.failure_patterns: Dict[str, List[datetime]] = defaultdict(list)
        self.interaction_history: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        
        # Safety thresholds
        self.safety_thresholds = self._initialize_safety_thresholds()
        
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default safety configuration"""
        return {
            "enable_content_filtering": True,
            "enable_behavior_monitoring": True,
            "enable_parent_notifications": True,
            "session_monitoring": True,
            "real_time_alerts": True,
            "data_retention_days": 30,
            "parent_dashboard_enabled": True
        }
    
    def _initialize_content_filter(self) -> ContentFilter:
        """Initialize content filtering system"""
        inappropriate_words = {
            # Age-inappropriate content
            "violence", "weapon", "fight", "hurt", "kill",
            # Personal information requests
            "address", "phone", "email", "password", "location",
            # Inappropriate topics for math learning
            "politics", "religion", "dating", "money", "adult"
        }
        
        sensitive_topics = {
            "family problems", "school bullying", "health issues",
            "personal secrets", "private information"
        }
        
        return ContentFilter(
            inappropriate_words=inappropriate_words,
            sensitive_topics=sensitive_topics,
            age_appropriate_check=True,
            profanity_filter=True,
            personal_info_detection=True
        )
    
    def _initialize_session_limits(self) -> SessionLimits:
        """Initialize session limits for child safety"""
        return SessionLimits(
            max_session_minutes=45,  # Maximum 45 minutes per session
            max_daily_minutes=120,   # Maximum 2 hours per day
            break_reminder_minutes=20,  # Remind break every 20 minutes
            max_consecutive_failures=5,  # Alert after 5 consecutive failures
            max_frustration_events=3     # Alert after 3 frustration events
        )
    
    def _initialize_safety_thresholds(self) -> Dict[str, Any]:
        """Initialize safety monitoring thresholds"""
        return {
            "frustration_window_minutes": 10,
            "failure_window_minutes": 15,
            "emotional_distress_threshold": 0.7,
            "session_break_threshold": 0.3,  # Performance drop indicating fatigue
            "unusual_behavior_threshold": 0.8,
            "parent_notification_delay_minutes": 5
        }
    
    def filter_content(self, content: str, interaction_type: InteractionType) -> Tuple[bool, Optional[str]]:
        """Filter content for safety and appropriateness"""
        if not self.config["enable_content_filtering"]:
            return True, None
        
        content_lower = content.lower()
        
        # Check for inappropriate words
        for word in self.content_filter.inappropriate_words:
            if word in content_lower:
                return False, f"Content contains inappropriate word: {word}"
        
        # Check for sensitive topics
        for topic in self.content_filter.sensitive_topics:
            if topic in content_lower:
                return False, f"Content touches on sensitive topic: {topic}"
        
        # Check for personal information patterns
        if self.content_filter.personal_info_detection:
            # Email pattern
            if re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', content):
                return False, "Content contains email address"
            
            # Phone number pattern
            if re.search(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', content):
                return False, "Content contains phone number"
            
            # Address-like pattern
            if re.search(r'\b\d+\s+[A-Za-z]+\s+(Street|St|Avenue|Ave|Road|Rd|Drive|Dr)\b', content):
                return False, "Content contains address information"
        
        return True, None
    
    def monitor_interaction(self, student_id: str, interaction_type: InteractionType, 
                          content: str, context: Dict[str, Any] = None) -> List[SafetyAlert]:
        """Monitor student interaction for safety concerns"""
        alerts = []
        context = context or {}
        
        # Record interaction
        interaction_record = {
            "type": interaction_type.value,
            "content": content,
            "timestamp": datetime.now(),
            "context": context
        }
        self.interaction_history[student_id].append(interaction_record)
        
        # Content filtering
        is_safe, filter_reason = self.filter_content(content, interaction_type)
        if not is_safe:
            alert = self._create_alert(
                student_id=student_id,
                trigger=SafetyTrigger.INAPPROPRIATE_CONTENT,
                level=SafetyLevel.HIGH,
                message=f"Inappropriate content detected: {filter_reason}",
                context={"content": content, "filter_reason": filter_reason}
            )
            alerts.append(alert)
        
        # Behavioral monitoring
        if interaction_type == InteractionType.FRUSTRATION:
            alerts.extend(self._monitor_frustration(student_id, context))
        
        if interaction_type == InteractionType.CONFUSION:
            alerts.extend(self._monitor_confusion(student_id, context))
        
        # Check for repeated failures
        if context.get("is_incorrect_answer", False):
            alerts.extend(self._monitor_failures(student_id, context))
        
        # Emotional state monitoring
        emotional_state = context.get("emotional_state")
        if emotional_state and emotional_state.get("distress_level", 0) > self.safety_thresholds["emotional_distress_threshold"]:
            alert = self._create_alert(
                student_id=student_id,
                trigger=SafetyTrigger.EMOTIONAL_DISTRESS,
                level=SafetyLevel.MEDIUM,
                message="Student showing signs of emotional distress",
                context={"emotional_state": emotional_state}
            )
            alerts.append(alert)
        
        return alerts
    
    def monitor_session(self, student_id: str, session_data: Dict[str, Any]) -> List[SafetyAlert]:
        """Monitor session for safety concerns"""
        alerts = []
        
        if not self.config["session_monitoring"]:
            return alerts
        
        # Update session data
        if student_id not in self.student_sessions:
            self.student_sessions[student_id] = {
                "session_start": datetime.now(),
                "total_time_today": 0,
                "break_reminders": 0,
                "last_break_reminder": None
            }
        
        session = self.student_sessions[student_id]
        current_time = datetime.now()
        session_duration = (current_time - session["session_start"]).total_seconds() / 60
        
        # Check session duration
        if session_duration > self.session_limits.max_session_minutes:
            alert = self._create_alert(
                student_id=student_id,
                trigger=SafetyTrigger.EXTENDED_SESSION,
                level=SafetyLevel.MEDIUM,
                message=f"Session exceeded {self.session_limits.max_session_minutes} minutes",
                context={"session_duration": session_duration}
            )
            alerts.append(alert)
        
        # Check for break reminders
        if (session_duration > self.session_limits.break_reminder_minutes and 
            (session["last_break_reminder"] is None or 
             (current_time - session["last_break_reminder"]).total_seconds() / 60 > self.session_limits.break_reminder_minutes)):
            
            session["last_break_reminder"] = current_time
            session["break_reminders"] += 1
            
            # This is more of a gentle reminder than an alert
            self.logger.info(f"Break reminder for student {student_id} after {session_duration} minutes")
        
        # Check daily time limits
        daily_time = session_data.get("total_daily_minutes", 0)
        if daily_time > self.session_limits.max_daily_minutes:
            alert = self._create_alert(
                student_id=student_id,
                trigger=SafetyTrigger.EXTENDED_SESSION,
                level=SafetyLevel.HIGH,
                message=f"Daily time limit exceeded: {daily_time} minutes",
                context={"daily_time": daily_time}
            )
            alerts.append(alert)
        
        return alerts
    
    def _monitor_frustration(self, student_id: str, context: Dict[str, Any]) -> List[SafetyAlert]:
        """Monitor frustration patterns"""
        alerts = []
        current_time = datetime.now()
        
        # Record frustration event
        self.frustration_patterns[student_id].append(current_time)
        
        # Clean old events (outside window)
        window_start = current_time - timedelta(minutes=self.safety_thresholds["frustration_window_minutes"])
        self.frustration_patterns[student_id] = [
            event for event in self.frustration_patterns[student_id] 
            if event > window_start
        ]
        
        # Check if frustration events exceed threshold
        if len(self.frustration_patterns[student_id]) >= self.session_limits.max_frustration_events:
            alert = self._create_alert(
                student_id=student_id,
                trigger=SafetyTrigger.EXCESSIVE_FRUSTRATION,
                level=SafetyLevel.MEDIUM,
                message=f"Student showing excessive frustration: {len(self.frustration_patterns[student_id])} events in {self.safety_thresholds['frustration_window_minutes']} minutes",
                context={"frustration_events": len(self.frustration_patterns[student_id])}
            )
            alerts.append(alert)
        
        return alerts
    
    def _monitor_confusion(self, student_id: str, context: Dict[str, Any]) -> List[SafetyAlert]:
        """Monitor confusion patterns that might indicate learning distress"""
        alerts = []
        
        confusion_level = context.get("confusion_level", 0)
        if confusion_level > 0.8:  # High confusion
            alert = self._create_alert(
                student_id=student_id,
                trigger=SafetyTrigger.LEARNING_DISTRESS,
                level=SafetyLevel.LOW,
                message="Student showing high confusion levels",
                context={"confusion_level": confusion_level}
            )
            alerts.append(alert)
        
        return alerts
    
    def _monitor_failures(self, student_id: str, context: Dict[str, Any]) -> List[SafetyAlert]:
        """Monitor failure patterns"""
        alerts = []
        current_time = datetime.now()
        
        # Record failure event
        self.failure_patterns[student_id].append(current_time)
        
        # Clean old events (outside window)
        window_start = current_time - timedelta(minutes=self.safety_thresholds["failure_window_minutes"])
        self.failure_patterns[student_id] = [
            event for event in self.failure_patterns[student_id] 
            if event > window_start
        ]
        
        # Check consecutive failures
        recent_interactions = self.interaction_history[student_id][-self.session_limits.max_consecutive_failures:]
        consecutive_failures = all(
            interaction.get("context", {}).get("is_incorrect_answer", False)
            for interaction in recent_interactions
        )
        
        if consecutive_failures and len(recent_interactions) >= self.session_limits.max_consecutive_failures:
            alert = self._create_alert(
                student_id=student_id,
                trigger=SafetyTrigger.REPEATED_FAILURES,
                level=SafetyLevel.MEDIUM,
                message=f"Student has {self.session_limits.max_consecutive_failures} consecutive failures",
                context={"consecutive_failures": self.session_limits.max_consecutive_failures}
            )
            alerts.append(alert)
        
        return alerts
    
    def _create_alert(self, student_id: str, trigger: SafetyTrigger, 
                     level: SafetyLevel, message: str, context: Dict[str, Any]) -> SafetyAlert:
        """Create a safety alert"""
        alert_id = f"{student_id}_{trigger.value}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        alert = SafetyAlert(
            alert_id=alert_id,
            student_id=student_id,
            trigger=trigger,
            level=level,
            message=message,
            context=context,
            timestamp=datetime.now()
        )
        
        # Store alert
        self.active_alerts[alert_id] = alert
        self.alert_history[student_id].append(alert)
        
        # Log alert
        self.logger.warning(f"Safety Alert [{level.value.upper()}]: {message} for student {student_id}")
        
        # Trigger parent notification if needed
        if level in [SafetyLevel.HIGH, SafetyLevel.CRITICAL]:
            self._schedule_parent_notification(alert)
        
        return alert
    
    def _schedule_parent_notification(self, alert: SafetyAlert) -> None:
        """Schedule parent notification for safety alert"""
        if not self.config["enable_parent_notifications"]:
            return
        
        notification_id = f"notif_{alert.alert_id}"
        
        # Create notification message based on alert
        subject, message = self._generate_notification_content(alert)
        
        notification = ParentNotification(
            notification_id=notification_id,
            student_id=alert.student_id,
            parent_email=f"parent_{alert.student_id}@example.com",  # This would come from user profile
            subject=subject,
            message=message,
            priority=alert.level,
            timestamp=datetime.now()
        )
        
        self.parent_notifications[alert.student_id].append(notification)
        
        # In a real implementation, this would trigger email sending
        self.logger.info(f"Parent notification scheduled for alert {alert.alert_id}")
    
    def _generate_notification_content(self, alert: SafetyAlert) -> Tuple[str, str]:
        """Generate parent notification content"""
        if alert.trigger == SafetyTrigger.INAPPROPRIATE_CONTENT:
            subject = "Content Safety Alert - SEAMO Math Tutor"
            message = f"Your child encountered inappropriate content during their math session. Our safety systems have intervened and the session has been paused. Please review with your child."
        
        elif alert.trigger == SafetyTrigger.EXCESSIVE_FRUSTRATION:
            subject = "Learning Support Needed - SEAMO Math Tutor"
            message = f"Your child is showing signs of frustration during their math session. Consider taking a break or providing additional support."
        
        elif alert.trigger == SafetyTrigger.EXTENDED_SESSION:
            subject = "Session Time Alert - SEAMO Math Tutor"
            message = f"Your child has been in a learning session for an extended period. We recommend taking a break for their wellbeing."
        
        elif alert.trigger == SafetyTrigger.EMOTIONAL_DISTRESS:
            subject = "Emotional Support Alert - SEAMO Math Tutor"
            message = f"Your child may need emotional support during their learning session. Please check in with them."
        
        else:
            subject = "Safety Alert - SEAMO Math Tutor"
            message = f"A safety concern has been detected during your child's learning session. Please review the details in your parent dashboard."
        
        return subject, message
    
    def get_active_alerts(self, student_id: Optional[str] = None) -> List[SafetyAlert]:
        """Get active safety alerts"""
        if student_id:
            return [alert for alert in self.active_alerts.values() 
                   if alert.student_id == student_id and not alert.resolved]
        return [alert for alert in self.active_alerts.values() if not alert.resolved]
    
    def resolve_alert(self, alert_id: str, action_taken: str) -> bool:
        """Resolve a safety alert"""
        if alert_id in self.active_alerts:
            self.active_alerts[alert_id].resolved = True
            self.active_alerts[alert_id].action_taken = action_taken
            self.logger.info(f"Alert {alert_id} resolved with action: {action_taken}")
            return True
        return False
    
    def get_safety_report(self, student_id: str, days: int = 7) -> Dict[str, Any]:
        """Generate safety report for a student"""
        cutoff_date = datetime.now() - timedelta(days=days)
        
        # Get recent alerts
        recent_alerts = [
            alert for alert in self.alert_history[student_id]
            if alert.timestamp > cutoff_date
        ]
        
        # Get recent interactions
        recent_interactions = [
            interaction for interaction in self.interaction_history[student_id]
            if interaction["timestamp"] > cutoff_date
        ]
        
        # Calculate safety metrics
        alert_counts = defaultdict(int)
        for alert in recent_alerts:
            alert_counts[alert.trigger.value] += 1
        
        return {
            "student_id": student_id,
            "report_period_days": days,
            "total_alerts": len(recent_alerts),
            "alert_breakdown": dict(alert_counts),
            "total_interactions": len(recent_interactions),
            "safety_score": self._calculate_safety_score(recent_alerts, recent_interactions),
            "recommendations": self._generate_safety_recommendations(recent_alerts),
            "recent_alerts": [
                {
                    "trigger": alert.trigger.value,
                    "level": alert.level.value,
                    "message": alert.message,
                    "timestamp": alert.timestamp.isoformat(),
                    "resolved": alert.resolved
                }
                for alert in recent_alerts[-5:]  # Last 5 alerts
            ]
        }
    
    def _calculate_safety_score(self, alerts: List[SafetyAlert], interactions: List[Dict[str, Any]]) -> float:
        """Calculate safety score (0-1, higher is safer)"""
        if not interactions:
            return 1.0
        
        # Base score
        score = 1.0
        
        # Deduct points for alerts
        for alert in alerts:
            if alert.level == SafetyLevel.CRITICAL:
                score -= 0.3
            elif alert.level == SafetyLevel.HIGH:
                score -= 0.2
            elif alert.level == SafetyLevel.MEDIUM:
                score -= 0.1
            else:
                score -= 0.05
        
        # Normalize by interaction count
        alert_ratio = len(alerts) / len(interactions)
        score -= alert_ratio * 0.5
        
        return max(0.0, min(1.0, score))
    
    def _generate_safety_recommendations(self, alerts: List[SafetyAlert]) -> List[str]:
        """Generate safety recommendations based on alerts"""
        recommendations = []
        
        # Count alert types
        alert_counts = defaultdict(int)
        for alert in alerts:
            alert_counts[alert.trigger] += 1
        
        if alert_counts[SafetyTrigger.EXCESSIVE_FRUSTRATION] > 2:
            recommendations.append("Consider shorter learning sessions or easier content to reduce frustration")
        
        if alert_counts[SafetyTrigger.EXTENDED_SESSION] > 1:
            recommendations.append("Implement regular break reminders and session time limits")
        
        if alert_counts[SafetyTrigger.EMOTIONAL_DISTRESS] > 0:
            recommendations.append("Provide additional emotional support and encouragement")
        
        if alert_counts[SafetyTrigger.REPEATED_FAILURES] > 1:
            recommendations.append("Adjust difficulty level and provide more scaffolding")
        
        if not recommendations:
            recommendations.append("Continue current safety practices - no major concerns detected")
        
        return recommendations

# Example usage and testing
if __name__ == "__main__":
    # Initialize safety system
    safety_system = SafetySystem()
    
    # Test content filtering
    print("Testing content filtering:")
    test_contents = [
        "What is 2 + 2?",
        "I hate this stupid math",
        "My email is test@example.com",
        "Can you help me with fractions?"
    ]
    
    for content in test_contents:
        is_safe, reason = safety_system.filter_content(content, InteractionType.QUESTION)
        print(f"Content: '{content}' - Safe: {is_safe}, Reason: {reason}")
    
    # Test interaction monitoring
    print("\nTesting interaction monitoring:")
    student_id = "student_123"
    
    # Simulate frustration events
    for i in range(4):
        alerts = safety_system.monitor_interaction(
            student_id=student_id,
            interaction_type=InteractionType.FRUSTRATION,
            content="I don't understand this!",
            context={"frustration_level": 0.8}
        )
        if alerts:
            print(f"Alert generated: {alerts[0].message}")
    
    # Generate safety report
    print("\nSafety Report:")
    report = safety_system.get_safety_report(student_id)
    print(json.dumps(report, indent=2, default=str))