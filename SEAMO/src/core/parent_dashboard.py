from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import json
import logging
from collections import defaultdict

from core.safety_system import SafetySystem, SafetyAlert, SafetyLevel, ParentNotification
from memory.student_memory import StudentMemorySystem
from agents.assessment_agent import AssessmentAgent
from agents.curriculum_agent import CurriculumAgent

class DashboardPermission(Enum):
    """Parent dashboard permissions"""
    VIEW_PROGRESS = "view_progress"
    VIEW_SAFETY_ALERTS = "view_safety_alerts"
    MODIFY_SETTINGS = "modify_settings"
    PAUSE_SESSIONS = "pause_sessions"
    VIEW_DETAILED_LOGS = "view_detailed_logs"
    EXPORT_DATA = "export_data"

class SessionControl(Enum):
    """Session control actions"""
    PAUSE = "pause"
    RESUME = "resume"
    END = "end"
    LIMIT_TIME = "limit_time"
    ADJUST_DIFFICULTY = "adjust_difficulty"

class NotificationPreference(Enum):
    """Parent notification preferences"""
    IMMEDIATE = "immediate"
    DAILY_SUMMARY = "daily_summary"
    WEEKLY_SUMMARY = "weekly_summary"
    CRITICAL_ONLY = "critical_only"
    DISABLED = "disabled"

@dataclass
class ParentProfile:
    """Parent profile information"""
    parent_id: str
    name: str
    email: str
    phone: Optional[str] = None
    children: List[str] = field(default_factory=list)  # Student IDs
    permissions: List[DashboardPermission] = field(default_factory=list)
    notification_preferences: Dict[str, NotificationPreference] = field(default_factory=dict)
    dashboard_settings: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    last_login: Optional[datetime] = None

@dataclass
class StudentSettings:
    """Parent-controlled student settings"""
    student_id: str
    max_session_minutes: int = 45
    max_daily_minutes: int = 120
    difficulty_level: str = "adaptive"  # "easy", "medium", "hard", "adaptive"
    topics_enabled: List[str] = field(default_factory=list)
    topics_disabled: List[str] = field(default_factory=list)
    break_reminders: bool = True
    content_filtering_level: str = "high"  # "low", "medium", "high"
    emotional_support_enabled: bool = True
    gamification_enabled: bool = True
    progress_sharing: bool = True
    updated_at: datetime = field(default_factory=datetime.now)

@dataclass
class SessionOverride:
    """Parent session override/intervention"""
    override_id: str
    student_id: str
    parent_id: str
    action: SessionControl
    reason: str
    parameters: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    applied: bool = False
    session_id: Optional[str] = None

@dataclass
class ProgressInsight:
    """Student progress insights for parents"""
    student_id: str
    period_days: int
    total_sessions: int
    total_time_minutes: int
    topics_covered: List[str]
    mastery_improvements: Dict[str, float]
    challenges_identified: List[str]
    achievements: List[str]
    safety_score: float
    engagement_score: float
    recommendation: str
    generated_at: datetime = field(default_factory=datetime.now)

class ParentDashboard:
    """
    Human-in-the-Loop Parent Dashboard that provides real-time monitoring,
    control, and insights into their child's learning experience.
    """
    
    def __init__(self, safety_system: SafetySystem, 
                 memory_system: StudentMemorySystem,
                 assessment_agent: AssessmentAgent,
                 curriculum_agent: CurriculumAgent,
                 config: Dict[str, Any] = None):
        
        self.safety_system = safety_system
        self.memory_system = memory_system
        self.assessment_agent = assessment_agent
        self.curriculum_agent = curriculum_agent
        self.config = config or self._get_default_config()
        
        # Dashboard data
        self.parent_profiles: Dict[str, ParentProfile] = {}
        self.student_settings: Dict[str, StudentSettings] = {}
        self.session_overrides: Dict[str, SessionOverride] = {}
        self.active_sessions: Dict[str, Dict[str, Any]] = {}
        
        # Real-time monitoring
        self.real_time_data: Dict[str, Dict[str, Any]] = defaultdict(dict)
        self.notification_queue: List[ParentNotification] = []
        
        # Analytics cache
        self.progress_cache: Dict[str, ProgressInsight] = {}
        self.cache_expiry: Dict[str, datetime] = {}
        
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default dashboard configuration"""
        return {
            "real_time_updates": True,
            "cache_duration_minutes": 15,
            "max_notification_queue": 100,
            "session_monitoring_interval": 30,  # seconds
            "auto_pause_on_critical_alert": True,
            "parent_intervention_timeout": 300,  # 5 minutes
            "progress_report_frequency": "weekly"
        }
    
    def register_parent(self, parent_data: Dict[str, Any]) -> ParentProfile:
        """Register a new parent profile"""
        parent_profile = ParentProfile(
            parent_id=parent_data["parent_id"],
            name=parent_data["name"],
            email=parent_data["email"],
            phone=parent_data.get("phone"),
            children=parent_data.get("children", []),
            permissions=[
                DashboardPermission.VIEW_PROGRESS,
                DashboardPermission.VIEW_SAFETY_ALERTS,
                DashboardPermission.MODIFY_SETTINGS,
                DashboardPermission.PAUSE_SESSIONS
            ],
            notification_preferences={
                "safety_alerts": NotificationPreference.IMMEDIATE,
                "progress_updates": NotificationPreference.WEEKLY_SUMMARY,
                "achievements": NotificationPreference.DAILY_SUMMARY
            }
        )
        
        self.parent_profiles[parent_data["parent_id"]] = parent_profile
        
        # Initialize student settings for their children
        for student_id in parent_profile.children:
            if student_id not in self.student_settings:
                self.student_settings[student_id] = StudentSettings(student_id=student_id)
        
        self.logger.info(f"Parent profile registered: {parent_profile.parent_id}")
        return parent_profile
    
    def authenticate_parent(self, parent_id: str, credentials: Dict[str, Any]) -> bool:
        """Authenticate parent access (simplified for demo)"""
        if parent_id in self.parent_profiles:
            # In a real system, this would verify credentials properly
            self.parent_profiles[parent_id].last_login = datetime.now()
            return True
        return False
    
    def get_dashboard_data(self, parent_id: str) -> Dict[str, Any]:
        """Get comprehensive dashboard data for a parent"""
        if parent_id not in self.parent_profiles:
            raise ValueError(f"Parent {parent_id} not found")
        
        parent = self.parent_profiles[parent_id]
        dashboard_data = {
            "parent_info": {
                "name": parent.name,
                "last_login": parent.last_login.isoformat() if parent.last_login else None,
                "children_count": len(parent.children)
            },
            "children": [],
            "active_alerts": [],
            "recent_notifications": [],
            "system_status": self._get_system_status()
        }
        
        # Get data for each child
        for student_id in parent.children:
            child_data = self._get_child_dashboard_data(student_id, parent_id)
            dashboard_data["children"].append(child_data)
        
        # Get active safety alerts
        for student_id in parent.children:
            alerts = self.safety_system.get_active_alerts(student_id)
            for alert in alerts:
                dashboard_data["active_alerts"].append({
                    "student_id": student_id,
                    "alert_id": alert.alert_id,
                    "level": alert.level.value,
                    "message": alert.message,
                    "timestamp": alert.timestamp.isoformat()
                })
        
        # Get recent notifications
        for student_id in parent.children:
            notifications = self.safety_system.parent_notifications.get(student_id, [])
            recent_notifications = sorted(notifications, key=lambda x: x.timestamp, reverse=True)[:5]
            for notif in recent_notifications:
                dashboard_data["recent_notifications"].append({
                    "student_id": student_id,
                    "subject": notif.subject,
                    "message": notif.message,
                    "priority": notif.priority.value,
                    "timestamp": notif.timestamp.isoformat(),
                    "read": notif.read
                })
        
        return dashboard_data
    
    def _get_child_dashboard_data(self, student_id: str, parent_id: str) -> Dict[str, Any]:
        """Get dashboard data for a specific child"""
        # Get current session status
        session_status = self._get_session_status(student_id)
        
        # Get progress insights (cached)
        progress_insights = self._get_progress_insights(student_id)
        
        # Get student settings
        settings = self.student_settings.get(student_id, StudentSettings(student_id=student_id))
        
        # Get recent activity
        recent_activity = self._get_recent_activity(student_id)
        
        return {
            "student_id": student_id,
            "session_status": session_status,
            "progress_insights": progress_insights,
            "settings": {
                "max_session_minutes": settings.max_session_minutes,
                "max_daily_minutes": settings.max_daily_minutes,
                "difficulty_level": settings.difficulty_level,
                "break_reminders": settings.break_reminders,
                "content_filtering_level": settings.content_filtering_level
            },
            "recent_activity": recent_activity,
            "safety_score": self._calculate_child_safety_score(student_id),
            "engagement_level": self._calculate_engagement_level(student_id)
        }
    
    def _get_session_status(self, student_id: str) -> Dict[str, Any]:
        """Get current session status for a student"""
        if student_id in self.active_sessions:
            session = self.active_sessions[student_id]
            return {
                "active": True,
                "session_id": session.get("session_id"),
                "start_time": session.get("start_time", datetime.now()).isoformat(),
                "duration_minutes": session.get("duration_minutes", 0),
                "current_topic": session.get("current_topic"),
                "problems_completed": session.get("problems_completed", 0),
                "current_performance": session.get("current_performance", 0.0),
                "emotional_state": session.get("emotional_state", "neutral")
            }
        else:
            return {
                "active": False,
                "last_session": self._get_last_session_info(student_id)
            }
    
    def _get_progress_insights(self, student_id: str, force_refresh: bool = False) -> Dict[str, Any]:
        """Get progress insights with caching"""
        cache_key = f"{student_id}_progress"
        
        # Check cache
        if (not force_refresh and 
            cache_key in self.progress_cache and 
            cache_key in self.cache_expiry and 
            datetime.now() < self.cache_expiry[cache_key]):
            
            cached_insight = self.progress_cache[cache_key]
            return {
                "period_days": cached_insight.period_days,
                "total_sessions": cached_insight.total_sessions,
                "total_time_minutes": cached_insight.total_time_minutes,
                "topics_covered": cached_insight.topics_covered,
                "mastery_improvements": cached_insight.mastery_improvements,
                "challenges_identified": cached_insight.challenges_identified,
                "achievements": cached_insight.achievements,
                "safety_score": cached_insight.safety_score,
                "engagement_score": cached_insight.engagement_score,
                "recommendation": cached_insight.recommendation,
                "last_updated": cached_insight.generated_at.isoformat()
            }
        
        # Generate fresh insights
        insight = self._generate_progress_insights(student_id)
        
        # Cache the result
        self.progress_cache[cache_key] = insight
        self.cache_expiry[cache_key] = datetime.now() + timedelta(minutes=self.config["cache_duration_minutes"])
        
        return {
            "period_days": insight.period_days,
            "total_sessions": insight.total_sessions,
            "total_time_minutes": insight.total_time_minutes,
            "topics_covered": insight.topics_covered,
            "mastery_improvements": insight.mastery_improvements,
            "challenges_identified": insight.challenges_identified,
            "achievements": insight.achievements,
            "safety_score": insight.safety_score,
            "engagement_score": insight.engagement_score,
            "recommendation": insight.recommendation,
            "last_updated": insight.generated_at.isoformat()
        }
    
    def _generate_progress_insights(self, student_id: str, days: int = 7) -> ProgressInsight:
        """Generate comprehensive progress insights"""
        # Get memory data
        memories = self.memory_system.get_memories(student_id, memory_type="long_term", limit=100)
        
        # Get assessment data
        assessment_data = self.assessment_agent.get_progress_report(student_id)
        
        # Get safety report
        safety_report = self.safety_system.get_safety_report(student_id, days)
        
        # Calculate metrics
        cutoff_date = datetime.now() - timedelta(days=days)
        recent_memories = [m for m in memories if m.timestamp > cutoff_date]
        
        # Extract session information
        sessions = set()
        total_time = 0
        topics_covered = set()
        
        for memory in recent_memories:
            if memory.event_type == "session_start":
                sessions.add(memory.context.get("session_id"))
            elif memory.event_type == "problem_solved":
                topics_covered.add(memory.context.get("topic", "unknown"))
                total_time += memory.context.get("time_spent", 0)
        
        # Calculate mastery improvements
        mastery_improvements = {}
        if "topic_mastery" in assessment_data:
            for topic, current_mastery in assessment_data["topic_mastery"].items():
                # This would compare with previous mastery levels
                mastery_improvements[topic] = current_mastery  # Simplified
        
        # Identify challenges
        challenges = []
        if safety_report["total_alerts"] > 3:
            challenges.append("Frequent safety alerts - may need additional support")
        if assessment_data.get("average_performance", 1.0) < 0.6:
            challenges.append("Below average performance - consider adjusting difficulty")
        
        # Identify achievements
        achievements = []
        if assessment_data.get("average_performance", 0.0) > 0.8:
            achievements.append("Excellent performance this week!")
        if len(topics_covered) > 3:
            achievements.append(f"Explored {len(topics_covered)} different math topics")
        
        # Generate recommendation
        recommendation = self._generate_parent_recommendation(
            safety_report, assessment_data, len(sessions), total_time
        )
        
        return ProgressInsight(
            student_id=student_id,
            period_days=days,
            total_sessions=len(sessions),
            total_time_minutes=total_time,
            topics_covered=list(topics_covered),
            mastery_improvements=mastery_improvements,
            challenges_identified=challenges,
            achievements=achievements,
            safety_score=safety_report["safety_score"],
            engagement_score=self._calculate_engagement_level(student_id),
            recommendation=recommendation
        )
    
    def _generate_parent_recommendation(self, safety_report: Dict[str, Any], 
                                      assessment_data: Dict[str, Any],
                                      session_count: int, total_time: int) -> str:
        """Generate personalized recommendation for parents"""
        recommendations = []
        
        # Safety-based recommendations
        if safety_report["safety_score"] < 0.7:
            recommendations.append("Consider reviewing safety settings and providing additional supervision")
        
        # Performance-based recommendations
        avg_performance = assessment_data.get("average_performance", 0.5)
        if avg_performance > 0.9:
            recommendations.append("Your child is excelling! Consider introducing more challenging topics")
        elif avg_performance < 0.5:
            recommendations.append("Your child may benefit from additional practice or easier content")
        
        # Time-based recommendations
        if total_time > 300:  # More than 5 hours
            recommendations.append("Great engagement! Ensure regular breaks for optimal learning")
        elif total_time < 60:  # Less than 1 hour
            recommendations.append("Consider encouraging more regular practice sessions")
        
        # Session frequency
        if session_count < 3:
            recommendations.append("More frequent, shorter sessions may improve learning outcomes")
        
        if not recommendations:
            recommendations.append("Your child is making good progress! Continue current learning routine")
        
        return "; ".join(recommendations)
    
    def update_student_settings(self, parent_id: str, student_id: str, 
                              settings_update: Dict[str, Any]) -> bool:
        """Update student settings from parent dashboard"""
        # Verify parent has permission
        if not self._verify_parent_permission(parent_id, student_id, DashboardPermission.MODIFY_SETTINGS):
            return False
        
        if student_id not in self.student_settings:
            self.student_settings[student_id] = StudentSettings(student_id=student_id)
        
        settings = self.student_settings[student_id]
        
        # Update allowed settings
        if "max_session_minutes" in settings_update:
            settings.max_session_minutes = min(120, max(15, settings_update["max_session_minutes"]))
        
        if "max_daily_minutes" in settings_update:
            settings.max_daily_minutes = min(300, max(30, settings_update["max_daily_minutes"]))
        
        if "difficulty_level" in settings_update:
            if settings_update["difficulty_level"] in ["easy", "medium", "hard", "adaptive"]:
                settings.difficulty_level = settings_update["difficulty_level"]
        
        if "break_reminders" in settings_update:
            settings.break_reminders = bool(settings_update["break_reminders"])
        
        if "content_filtering_level" in settings_update:
            if settings_update["content_filtering_level"] in ["low", "medium", "high"]:
                settings.content_filtering_level = settings_update["content_filtering_level"]
        
        settings.updated_at = datetime.now()
        
        self.logger.info(f"Settings updated for student {student_id} by parent {parent_id}")
        return True
    
    def create_session_override(self, parent_id: str, student_id: str, 
                              action: SessionControl, reason: str,
                              parameters: Dict[str, Any] = None) -> str:
        """Create a session override/intervention"""
        # Verify parent has permission
        if not self._verify_parent_permission(parent_id, student_id, DashboardPermission.PAUSE_SESSIONS):
            raise PermissionError(f"Parent {parent_id} does not have permission to control sessions")
        
        override_id = f"override_{student_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        override = SessionOverride(
            override_id=override_id,
            student_id=student_id,
            parent_id=parent_id,
            action=action,
            reason=reason,
            parameters=parameters or {},
            session_id=self.active_sessions.get(student_id, {}).get("session_id")
        )
        
        self.session_overrides[override_id] = override
        
        # Apply override immediately if session is active
        if student_id in self.active_sessions:
            self._apply_session_override(override)
        
        self.logger.info(f"Session override created: {action.value} for student {student_id} by parent {parent_id}")
        return override_id
    
    def _apply_session_override(self, override: SessionOverride) -> bool:
        """Apply session override to active session"""
        student_id = override.student_id
        
        if student_id not in self.active_sessions:
            return False
        
        session = self.active_sessions[student_id]
        
        if override.action == SessionControl.PAUSE:
            session["paused"] = True
            session["pause_reason"] = override.reason
            session["paused_by_parent"] = True
        
        elif override.action == SessionControl.END:
            session["ended_by_parent"] = True
            session["end_reason"] = override.reason
            # Remove from active sessions
            del self.active_sessions[student_id]
        
        elif override.action == SessionControl.LIMIT_TIME:
            remaining_time = override.parameters.get("time_limit_minutes", 15)
            session["time_limit_override"] = remaining_time
        
        elif override.action == SessionControl.ADJUST_DIFFICULTY:
            new_difficulty = override.parameters.get("difficulty_level", "easy")
            session["difficulty_override"] = new_difficulty
        
        override.applied = True
        return True
    
    def get_real_time_updates(self, parent_id: str) -> Dict[str, Any]:
        """Get real-time updates for parent dashboard"""
        if parent_id not in self.parent_profiles:
            return {}
        
        parent = self.parent_profiles[parent_id]
        updates = {
            "timestamp": datetime.now().isoformat(),
            "active_sessions": {},
            "new_alerts": [],
            "notifications": []
        }
        
        # Get active session updates
        for student_id in parent.children:
            if student_id in self.active_sessions:
                session = self.active_sessions[student_id]
                updates["active_sessions"][student_id] = {
                    "duration_minutes": session.get("duration_minutes", 0),
                    "current_performance": session.get("current_performance", 0.0),
                    "emotional_state": session.get("emotional_state", "neutral"),
                    "problems_completed": session.get("problems_completed", 0)
                }
        
        # Get new alerts (last 5 minutes)
        cutoff_time = datetime.now() - timedelta(minutes=5)
        for student_id in parent.children:
            alerts = self.safety_system.get_active_alerts(student_id)
            new_alerts = [alert for alert in alerts if alert.timestamp > cutoff_time]
            for alert in new_alerts:
                updates["new_alerts"].append({
                    "student_id": student_id,
                    "level": alert.level.value,
                    "message": alert.message,
                    "timestamp": alert.timestamp.isoformat()
                })
        
        return updates
    
    def _verify_parent_permission(self, parent_id: str, student_id: str, 
                                 permission: DashboardPermission) -> bool:
        """Verify parent has permission for specific action"""
        if parent_id not in self.parent_profiles:
            return False
        
        parent = self.parent_profiles[parent_id]
        
        # Check if student is their child
        if student_id not in parent.children:
            return False
        
        # Check if they have the required permission
        return permission in parent.permissions
    
    def _get_system_status(self) -> Dict[str, Any]:
        """Get overall system status"""
        return {
            "online": True,
            "active_students": len(self.active_sessions),
            "total_alerts_today": len([alert for alerts in self.safety_system.alert_history.values() 
                                     for alert in alerts 
                                     if alert.timestamp.date() == datetime.now().date()]),
            "system_health": "good",
            "last_updated": datetime.now().isoformat()
        }
    
    def _get_recent_activity(self, student_id: str, hours: int = 24) -> List[Dict[str, Any]]:
        """Get recent activity for a student"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        # Get recent memories
        memories = self.memory_system.get_memories(student_id, memory_type="working", limit=20)
        recent_memories = [m for m in memories if m.timestamp > cutoff_time]
        
        activities = []
        for memory in recent_memories[-10:]:  # Last 10 activities
            activities.append({
                "type": memory.event_type,
                "description": memory.content[:100] + "..." if len(memory.content) > 100 else memory.content,
                "timestamp": memory.timestamp.isoformat(),
                "topic": memory.context.get("topic", "general")
            })
        
        return activities
    
    def _calculate_child_safety_score(self, student_id: str) -> float:
        """Calculate safety score for a child"""
        safety_report = self.safety_system.get_safety_report(student_id, days=7)
        return safety_report["safety_score"]
    
    def _calculate_engagement_level(self, student_id: str) -> float:
        """Calculate engagement level for a child"""
        # Get recent memories to assess engagement
        memories = self.memory_system.get_memories(student_id, memory_type="working", limit=50)
        
        if not memories:
            return 0.5  # Neutral engagement
        
        # Calculate based on interaction frequency and positive responses
        recent_memories = [m for m in memories if m.timestamp > datetime.now() - timedelta(days=7)]
        
        if not recent_memories:
            return 0.3  # Low engagement
        
        # Simple engagement calculation based on activity frequency
        daily_activity = len(recent_memories) / 7
        engagement_score = min(1.0, daily_activity / 10)  # Normalize to 0-1
        
        return engagement_score
    
    def _get_last_session_info(self, student_id: str) -> Optional[Dict[str, Any]]:
        """Get information about the last session"""
        memories = self.memory_system.get_memories(student_id, memory_type="long_term", limit=10)
        
        for memory in reversed(memories):
            if memory.event_type == "session_end":
                return {
                    "end_time": memory.timestamp.isoformat(),
                    "duration_minutes": memory.context.get("duration_minutes", 0),
                    "problems_completed": memory.context.get("problems_completed", 0),
                    "performance": memory.context.get("performance", 0.0)
                }
        
        return None

# Example usage and testing
if __name__ == "__main__":
    from .safety_system import SafetySystem
    from ..memory.student_memory import StudentMemorySystem
    
    # Initialize components (simplified for demo)
    safety_system = SafetySystem()
    memory_system = StudentMemorySystem()
    
    # Mock assessment and curriculum agents
    class MockAssessmentAgent:
        def get_progress_report(self, student_id):
            return {"average_performance": 0.75, "topic_mastery": {"addition": 0.8, "subtraction": 0.6}}
    
    class MockCurriculumAgent:
        pass
    
    assessment_agent = MockAssessmentAgent()
    curriculum_agent = MockCurriculumAgent()
    
    # Initialize dashboard
    dashboard = ParentDashboard(safety_system, memory_system, assessment_agent, curriculum_agent)
    
    # Register a parent
    parent_data = {
        "parent_id": "parent_123",
        "name": "Jane Smith",
        "email": "jane.smith@example.com",
        "children": ["student_456"]
    }
    
    parent_profile = dashboard.register_parent(parent_data)
    print(f"Registered parent: {parent_profile.name}")
    
    # Simulate active session
    dashboard.active_sessions["student_456"] = {
        "session_id": "session_789",
        "start_time": datetime.now() - timedelta(minutes=25),
        "duration_minutes": 25,
        "current_topic": "addition",
        "problems_completed": 8,
        "current_performance": 0.8,
        "emotional_state": "engaged"
    }
    
    # Get dashboard data
    dashboard_data = dashboard.get_dashboard_data("parent_123")
    print("\nDashboard Data:")
    print(json.dumps(dashboard_data, indent=2, default=str))
    
    # Create session override
    override_id = dashboard.create_session_override(
        parent_id="parent_123",
        student_id="student_456",
        action=SessionControl.LIMIT_TIME,
        reason="Time for dinner",
        parameters={"time_limit_minutes": 10}
    )
    print(f"\nCreated session override: {override_id}")
    
    # Get real-time updates
    updates = dashboard.get_real_time_updates("parent_123")
    print("\nReal-time Updates:")
    print(json.dumps(updates, indent=2, default=str))