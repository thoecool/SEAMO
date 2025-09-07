# Chapter 13: Human-in-the-Loop

## 🎯 Learning Objectives

By the end of this chapter, you will be able to:

1. **Design Human-AI Collaboration**: Create seamless integration between human expertise and AI capabilities
2. **Implement Escalation Protocols**: Build intelligent systems that know when to involve humans
3. **Create Feedback Loops**: Design systems that learn and improve from human input
4. **Build Trust Mechanisms**: Implement transparency and explainability features for human users
5. **Optimize Human Workflows**: Design efficient interfaces and processes for human-AI interaction
6. **Handle Quality Assurance**: Implement human oversight for critical decisions and outputs

## 📖 Overview

Human-in-the-Loop (HITL) is a critical agentic pattern that combines the strengths of human intelligence with AI capabilities to create more robust, reliable, and trustworthy systems. This pattern recognizes that while AI excels at processing large amounts of data and performing routine tasks, human expertise is invaluable for complex reasoning, ethical considerations, creative problem-solving, and handling edge cases.

### Why Human-in-the-Loop Matters

- **Enhanced Accuracy**: Human oversight improves decision quality and reduces errors
- **Trust and Transparency**: Human involvement builds confidence in AI systems
- **Ethical Oversight**: Humans provide moral and ethical guidance for AI decisions
- **Domain Expertise**: Human knowledge fills gaps in AI understanding
- **Adaptability**: Humans help AI systems adapt to new situations and requirements
- **Quality Assurance**: Human validation ensures output quality and appropriateness

## 🔑 Key Characteristics

### 1. **Intelligent Escalation**
- Automatic detection of situations requiring human intervention
- Context-aware escalation based on complexity, risk, or uncertainty
- Priority-based routing to appropriate human experts

### 2. **Seamless Integration**
- Smooth handoffs between AI and human processing
- Consistent user experience across AI and human interactions
- Minimal disruption to workflow continuity

### 3. **Bidirectional Learning**
- AI systems learn from human feedback and corrections
- Humans gain insights from AI analysis and recommendations
- Continuous improvement through collaborative interaction

### 4. **Trust and Transparency**
- Clear communication of AI confidence levels and limitations
- Explainable AI outputs that humans can understand and validate
- Audit trails for human-AI collaborative decisions

### 5. **Efficient Human Utilization**
- Optimal allocation of human time and expertise
- Reduction of routine tasks through AI automation
- Focus on high-value human contributions

## 🏗️ Core Implementation Patterns

### Pattern 1: Intelligent Escalation System

```python
import asyncio
import logging
from enum import Enum
from typing import Dict, List, Optional, Callable, Any, Union
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import json
import uuid

class EscalationTrigger(Enum):
    LOW_CONFIDENCE = "low_confidence"
    HIGH_RISK = "high_risk"
    COMPLEX_CASE = "complex_case"
    ERROR_DETECTED = "error_detected"
    POLICY_VIOLATION = "policy_violation"
    USER_REQUEST = "user_request"
    QUALITY_THRESHOLD = "quality_threshold"

class EscalationPriority(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    URGENT = 4
    CRITICAL = 5

class HumanExpertise(Enum):
    GENERAL = "general"
    TECHNICAL = "technical"
    DOMAIN_SPECIFIC = "domain_specific"
    CREATIVE = "creative"
    ETHICAL = "ethical"
    LEGAL = "legal"
    MEDICAL = "medical"

@dataclass
class EscalationContext:
    escalation_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = field(default_factory=datetime.now)
    trigger: EscalationTrigger = EscalationTrigger.LOW_CONFIDENCE
    priority: EscalationPriority = EscalationPriority.MEDIUM
    required_expertise: List[HumanExpertise] = field(default_factory=list)
    ai_analysis: Dict[str, Any] = field(default_factory=dict)
    user_context: Dict[str, Any] = field(default_factory=dict)
    confidence_score: float = 0.0
    risk_assessment: Dict[str, float] = field(default_factory=dict)
    suggested_actions: List[str] = field(default_factory=list)
    deadline: Optional[datetime] = None
    escalated_to: Optional[str] = None
    resolution: Optional[Dict[str, Any]] = None
    feedback: Optional[Dict[str, Any]] = None

@dataclass
class HumanExpert:
    expert_id: str
    name: str
    expertise_areas: List[HumanExpertise]
    availability_status: str = "available"  # available, busy, offline
    current_workload: int = 0
    max_concurrent_cases: int = 5
    average_response_time: timedelta = field(default_factory=lambda: timedelta(minutes=30))
    quality_rating: float = 5.0
    specializations: List[str] = field(default_factory=list)
    
    def can_handle_case(self, context: EscalationContext) -> bool:
        """Check if expert can handle the escalated case"""
        if self.availability_status != "available":
            return False
        
        if self.current_workload >= self.max_concurrent_cases:
            return False
        
        # Check expertise match
        required_expertise = set(context.required_expertise)
        expert_expertise = set(self.expertise_areas)
        
        return bool(required_expertise.intersection(expert_expertise))
    
    def get_priority_score(self, context: EscalationContext) -> float:
        """Calculate priority score for case assignment"""
        base_score = self.quality_rating
        
        # Adjust for workload
        workload_factor = 1.0 - (self.current_workload / self.max_concurrent_cases)
        
        # Adjust for expertise match
        required_expertise = set(context.required_expertise)
        expert_expertise = set(self.expertise_areas)
        expertise_match = len(required_expertise.intersection(expert_expertise)) / len(required_expertise) if required_expertise else 1.0
        
        return base_score * workload_factor * expertise_match

class EscalationDecisionEngine:
    def __init__(self):
        self.escalation_rules: Dict[str, Callable[[Dict[str, Any]], bool]] = {}
        self.confidence_threshold = 0.7
        self.risk_threshold = 0.8
        self.complexity_threshold = 0.6
        
    def register_escalation_rule(self, name: str, rule_func: Callable[[Dict[str, Any]], bool]):
        """Register a custom escalation rule"""
        self.escalation_rules[name] = rule_func
    
    def should_escalate(self, ai_output: Dict[str, Any], context: Dict[str, Any]) -> tuple[bool, EscalationTrigger, EscalationPriority]:
        """Determine if case should be escalated to human"""
        confidence = ai_output.get("confidence", 1.0)
        risk_score = context.get("risk_score", 0.0)
        complexity_score = context.get("complexity_score", 0.0)
        
        # Check confidence threshold
        if confidence < self.confidence_threshold:
            priority = EscalationPriority.HIGH if confidence < 0.5 else EscalationPriority.MEDIUM
            return True, EscalationTrigger.LOW_CONFIDENCE, priority
        
        # Check risk threshold
        if risk_score > self.risk_threshold:
            priority = EscalationPriority.CRITICAL if risk_score > 0.9 else EscalationPriority.HIGH
            return True, EscalationTrigger.HIGH_RISK, priority
        
        # Check complexity threshold
        if complexity_score > self.complexity_threshold:
            return True, EscalationTrigger.COMPLEX_CASE, EscalationPriority.MEDIUM
        
        # Check custom rules
        for rule_name, rule_func in self.escalation_rules.items():
            try:
                if rule_func({**ai_output, **context}):
                    return True, EscalationTrigger.POLICY_VIOLATION, EscalationPriority.HIGH
            except Exception as e:
                logging.error(f"Error in escalation rule {rule_name}: {e}")
        
        return False, None, None
    
    def determine_required_expertise(self, context: Dict[str, Any], trigger: EscalationTrigger) -> List[HumanExpertise]:
        """Determine what type of human expertise is needed"""
        expertise_needed = []
        
        domain = context.get("domain", "general")
        case_type = context.get("case_type", "general")
        
        # Map domains to expertise
        domain_mapping = {
            "medical": [HumanExpertise.MEDICAL],
            "legal": [HumanExpertise.LEGAL],
            "technical": [HumanExpertise.TECHNICAL],
            "creative": [HumanExpertise.CREATIVE],
            "ethical": [HumanExpertise.ETHICAL]
        }
        
        if domain in domain_mapping:
            expertise_needed.extend(domain_mapping[domain])
        
        # Add trigger-specific expertise
        if trigger == EscalationTrigger.HIGH_RISK:
            expertise_needed.append(HumanExpertise.DOMAIN_SPECIFIC)
        elif trigger == EscalationTrigger.POLICY_VIOLATION:
            expertise_needed.append(HumanExpertise.ETHICAL)
        elif trigger == EscalationTrigger.COMPLEX_CASE:
            expertise_needed.append(HumanExpertise.DOMAIN_SPECIFIC)
        
        return expertise_needed or [HumanExpertise.GENERAL]

class HumanInTheLoopSystem:
    def __init__(self):
        self.decision_engine = EscalationDecisionEngine()
        self.human_experts: Dict[str, HumanExpert] = {}
        self.active_escalations: Dict[str, EscalationContext] = {}
        self.escalation_history: List[EscalationContext] = []
        self.feedback_handlers: List[Callable] = []
        self.notification_handlers: List[Callable] = []
        
    def register_human_expert(self, expert: HumanExpert):
        """Register a human expert in the system"""
        self.human_experts[expert.expert_id] = expert
        logging.info(f"Registered human expert: {expert.name} ({expert.expert_id})")
    
    def add_feedback_handler(self, handler: Callable):
        """Add handler for processing human feedback"""
        self.feedback_handlers.append(handler)
    
    def add_notification_handler(self, handler: Callable):
        """Add handler for sending notifications to humans"""
        self.notification_handlers.append(handler)
    
    async def process_with_human_oversight(self, 
                                         ai_processor: Callable,
                                         input_data: Dict[str, Any],
                                         context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process input with AI and escalate to human if needed"""
        context = context or {}
        
        try:
            # Get AI processing result
            ai_result = await ai_processor(input_data)
            
            # Check if escalation is needed
            should_escalate, trigger, priority = self.decision_engine.should_escalate(ai_result, context)
            
            if should_escalate:
                # Create escalation context
                escalation_context = EscalationContext(
                    trigger=trigger,
                    priority=priority,
                    required_expertise=self.decision_engine.determine_required_expertise(context, trigger),
                    ai_analysis=ai_result,
                    user_context=context,
                    confidence_score=ai_result.get("confidence", 0.0),
                    risk_assessment=context.get("risk_assessment", {}),
                    suggested_actions=ai_result.get("suggested_actions", [])
                )
                
                # Escalate to human
                human_result = await self._escalate_to_human(escalation_context, input_data)
                
                return {
                    "result": human_result,
                    "processed_by": "human",
                    "escalation_id": escalation_context.escalation_id,
                    "ai_analysis": ai_result,
                    "escalation_reason": trigger.value
                }
            else:
                return {
                    "result": ai_result,
                    "processed_by": "ai",
                    "confidence": ai_result.get("confidence", 1.0)
                }
                
        except Exception as e:
            logging.error(f"Error in human-in-the-loop processing: {e}")
            # Escalate error cases to human
            error_context = EscalationContext(
                trigger=EscalationTrigger.ERROR_DETECTED,
                priority=EscalationPriority.HIGH,
                required_expertise=[HumanExpertise.TECHNICAL],
                ai_analysis={"error": str(e)},
                user_context=context
            )
            
            human_result = await self._escalate_to_human(error_context, input_data)
            return {
                "result": human_result,
                "processed_by": "human",
                "escalation_id": error_context.escalation_id,
                "escalation_reason": "error_detected"
            }
    
    async def _escalate_to_human(self, context: EscalationContext, original_input: Dict[str, Any]) -> Dict[str, Any]:
        """Escalate case to appropriate human expert"""
        # Find best available expert
        best_expert = self._find_best_expert(context)
        
        if not best_expert:
            # No expert available, handle gracefully
            logging.warning(f"No expert available for escalation {context.escalation_id}")
            return {
                "status": "escalation_failed",
                "reason": "no_expert_available",
                "ai_fallback": context.ai_analysis
            }
        
        # Assign case to expert
        context.escalated_to = best_expert.expert_id
        best_expert.current_workload += 1
        self.active_escalations[context.escalation_id] = context
        
        # Notify expert
        await self._notify_expert(best_expert, context, original_input)
        
        # Wait for human response (in real implementation, this would be event-driven)
        human_response = await self._wait_for_human_response(context)
        
        # Process human feedback
        await self._process_human_feedback(context, human_response)
        
        # Clean up
        best_expert.current_workload -= 1
        self.active_escalations.pop(context.escalation_id, None)
        self.escalation_history.append(context)
        
        return human_response
    
    def _find_best_expert(self, context: EscalationContext) -> Optional[HumanExpert]:
        """Find the best available expert for the case"""
        available_experts = [
            expert for expert in self.human_experts.values()
            if expert.can_handle_case(context)
        ]
        
        if not available_experts:
            return None
        
        # Sort by priority score (highest first)
        available_experts.sort(
            key=lambda expert: expert.get_priority_score(context),
            reverse=True
        )
        
        return available_experts[0]
    
    async def _notify_expert(self, expert: HumanExpert, context: EscalationContext, original_input: Dict[str, Any]):
        """Notify expert about new escalation"""
        notification = {
            "escalation_id": context.escalation_id,
            "expert_id": expert.expert_id,
            "priority": context.priority.value,
            "trigger": context.trigger.value,
            "ai_analysis": context.ai_analysis,
            "original_input": original_input,
            "suggested_actions": context.suggested_actions,
            "deadline": context.deadline
        }
        
        for handler in self.notification_handlers:
            try:
                await handler(notification)
            except Exception as e:
                logging.error(f"Error in notification handler: {e}")
    
    async def _wait_for_human_response(self, context: EscalationContext) -> Dict[str, Any]:
        """Wait for human expert response (simplified for example)"""
        # In a real implementation, this would be event-driven
        # For demo purposes, simulate human response
        await asyncio.sleep(1)  # Simulate processing time
        
        return {
            "decision": "approved",
            "confidence": 0.95,
            "explanation": "Human expert reviewed and approved the AI recommendation",
            "modifications": [],
            "expert_id": context.escalated_to,
            "processing_time": 30  # seconds
        }
    
    async def _process_human_feedback(self, context: EscalationContext, response: Dict[str, Any]):
        """Process feedback from human expert"""
        context.resolution = response
        context.feedback = {
            "expert_confidence": response.get("confidence", 0.0),
            "ai_accuracy": self._assess_ai_accuracy(context, response),
            "processing_time": response.get("processing_time", 0),
            "expert_satisfaction": response.get("satisfaction", 5.0)
        }
        
        # Send feedback to registered handlers for learning
        for handler in self.feedback_handlers:
            try:
                await handler(context, response)
            except Exception as e:
                logging.error(f"Error in feedback handler: {e}")
    
    def _assess_ai_accuracy(self, context: EscalationContext, human_response: Dict[str, Any]) -> float:
        """Assess how accurate the AI analysis was compared to human decision"""
        # Simplified accuracy assessment
        ai_confidence = context.confidence_score
        human_confidence = human_response.get("confidence", 0.0)
        
        # If human agrees with AI (high confidence), AI was accurate
        if human_confidence > 0.8:
            return min(1.0, ai_confidence + 0.2)
        else:
            return max(0.0, ai_confidence - 0.3)
    
    def get_escalation_stats(self) -> Dict[str, Any]:
        """Get comprehensive escalation statistics"""
        total_escalations = len(self.escalation_history)
        if total_escalations == 0:
            return {"total_escalations": 0}
        
        # Calculate statistics
        trigger_counts = {}
        priority_counts = {}
        expert_workload = {}
        avg_resolution_time = 0
        
        for escalation in self.escalation_history:
            # Count triggers
            trigger = escalation.trigger.value
            trigger_counts[trigger] = trigger_counts.get(trigger, 0) + 1
            
            # Count priorities
            priority = escalation.priority.value
            priority_counts[priority] = priority_counts.get(priority, 0) + 1
            
            # Track expert workload
            if escalation.escalated_to:
                expert_workload[escalation.escalated_to] = expert_workload.get(escalation.escalated_to, 0) + 1
            
            # Calculate resolution time
            if escalation.resolution and "processing_time" in escalation.resolution:
                avg_resolution_time += escalation.resolution["processing_time"]
        
        avg_resolution_time /= total_escalations
        
        return {
            "total_escalations": total_escalations,
            "active_escalations": len(self.active_escalations),
            "trigger_distribution": trigger_counts,
            "priority_distribution": priority_counts,
            "expert_workload": expert_workload,
            "average_resolution_time_seconds": avg_resolution_time,
            "expert_utilization": {
                expert_id: expert.current_workload / expert.max_concurrent_cases
                for expert_id, expert in self.human_experts.items()
            }
        }

# Example usage and custom rules
def medical_safety_rule(data: Dict[str, Any]) -> bool:
    """Custom rule for medical safety escalation"""
    if data.get("domain") == "medical":
        risk_indicators = data.get("risk_indicators", [])
        return any(indicator in ["high_severity", "life_threatening", "drug_interaction"] 
                  for indicator in risk_indicators)
    return False

def financial_compliance_rule(data: Dict[str, Any]) -> bool:
    """Custom rule for financial compliance escalation"""
    if data.get("domain") == "financial":
        transaction_amount = data.get("transaction_amount", 0)
        return transaction_amount > 10000  # Escalate large transactions
    return False

async def example_ai_processor(input_data: Dict[str, Any]) -> Dict[str, Any]:
    """Example AI processor that might need human oversight"""
    # Simulate AI processing
    await asyncio.sleep(0.1)
    
    # Simulate varying confidence levels
    import random
    confidence = random.uniform(0.3, 0.95)
    
    return {
        "decision": "approve" if confidence > 0.6 else "uncertain",
        "confidence": confidence,
        "reasoning": "AI analysis based on historical patterns",
        "suggested_actions": ["review_documentation", "verify_identity"]
    }

async def setup_human_in_the_loop_system():
    """Setup example human-in-the-loop system"""
    hitl_system = HumanInTheLoopSystem()
    
    # Register custom escalation rules
    hitl_system.decision_engine.register_escalation_rule("medical_safety", medical_safety_rule)
    hitl_system.decision_engine.register_escalation_rule("financial_compliance", financial_compliance_rule)
    
    # Register human experts
    medical_expert = HumanExpert(
        expert_id="med_001",
        name="Dr. Sarah Johnson",
        expertise_areas=[HumanExpertise.MEDICAL, HumanExpertise.ETHICAL],
        max_concurrent_cases=3,
        quality_rating=4.8
    )
    
    technical_expert = HumanExpert(
        expert_id="tech_001",
        name="Alex Chen",
        expertise_areas=[HumanExpertise.TECHNICAL, HumanExpertise.DOMAIN_SPECIFIC],
        max_concurrent_cases=5,
        quality_rating=4.6
    )
    
    hitl_system.register_human_expert(medical_expert)
    hitl_system.register_human_expert(technical_expert)
    
    # Add notification handler
    async def email_notification_handler(notification: Dict[str, Any]):
        print(f"📧 Notification sent to expert {notification['expert_id']} for escalation {notification['escalation_id']}")
    
    hitl_system.add_notification_handler(email_notification_handler)
    
    # Add feedback handler for learning
    async def learning_feedback_handler(context: EscalationContext, response: Dict[str, Any]):
        print(f"📚 Learning from escalation {context.escalation_id}: AI accuracy = {context.feedback.get('ai_accuracy', 0):.2f}")
    
    hitl_system.add_feedback_handler(learning_feedback_handler)
    
    return hitl_system
```

### Pattern 2: Collaborative Decision Making

```python
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum
import asyncio
import json
from datetime import datetime

class DecisionType(Enum):
    BINARY = "binary"  # Yes/No decisions
    MULTIPLE_CHOICE = "multiple_choice"  # Select from options
    RANKING = "ranking"  # Rank options by preference
    OPEN_ENDED = "open_ended"  # Free-form response
    CONSENSUS = "consensus"  # Require agreement from multiple humans

class VotingMethod(Enum):
    MAJORITY = "majority"
    UNANIMOUS = "unanimous"
    WEIGHTED = "weighted"
    EXPERT_OVERRIDE = "expert_override"

@dataclass
class DecisionOption:
    option_id: str
    title: str
    description: str
    ai_confidence: float = 0.0
    ai_reasoning: str = ""
    pros: List[str] = field(default_factory=list)
    cons: List[str] = field(default_factory=list)
    risk_level: str = "medium"
    estimated_impact: Dict[str, float] = field(default_factory=dict)

@dataclass
class HumanVote:
    voter_id: str
    voter_name: str
    expertise_weight: float = 1.0
    vote: Any = None  # Can be option_id, ranking, or custom response
    confidence: float = 0.0
    reasoning: str = ""
    timestamp: datetime = field(default_factory=datetime.now)
    time_spent_seconds: int = 0

@dataclass
class CollaborativeDecision:
    decision_id: str
    title: str
    description: str
    decision_type: DecisionType
    options: List[DecisionOption] = field(default_factory=list)
    ai_recommendation: Optional[str] = None
    ai_confidence: float = 0.0
    ai_reasoning: str = ""
    required_voters: List[str] = field(default_factory=list)
    voting_method: VotingMethod = VotingMethod.MAJORITY
    deadline: Optional[datetime] = None
    votes: List[HumanVote] = field(default_factory=list)
    final_decision: Optional[Any] = None
    decision_confidence: float = 0.0
    consensus_reached: bool = False
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None

class CollaborativeDecisionSystem:
    def __init__(self):
        self.active_decisions: Dict[str, CollaborativeDecision] = {}
        self.completed_decisions: List[CollaborativeDecision] = []
        self.human_experts: Dict[str, HumanExpert] = {}
        self.decision_templates: Dict[str, Dict[str, Any]] = {}
        self.notification_handlers: List[Callable] = []
        
    def register_decision_template(self, template_name: str, template: Dict[str, Any]):
        """Register a reusable decision template"""
        self.decision_templates[template_name] = template
    
    async def create_collaborative_decision(self, 
                                          title: str,
                                          description: str,
                                          decision_type: DecisionType,
                                          options: List[DecisionOption],
                                          required_expertise: List[HumanExpertise],
                                          ai_recommendation: Optional[str] = None,
                                          ai_confidence: float = 0.0,
                                          voting_method: VotingMethod = VotingMethod.MAJORITY,
                                          deadline: Optional[datetime] = None) -> str:
        """Create a new collaborative decision"""
        
        decision_id = f"decision_{datetime.now().timestamp()}"
        
        # Find appropriate human experts
        suitable_experts = self._find_suitable_experts(required_expertise)
        
        decision = CollaborativeDecision(
            decision_id=decision_id,
            title=title,
            description=description,
            decision_type=decision_type,
            options=options,
            ai_recommendation=ai_recommendation,
            ai_confidence=ai_confidence,
            required_voters=[expert.expert_id for expert in suitable_experts],
            voting_method=voting_method,
            deadline=deadline
        )
        
        self.active_decisions[decision_id] = decision
        
        # Notify experts
        await self._notify_experts_about_decision(decision, suitable_experts)
        
        return decision_id
    
    def _find_suitable_experts(self, required_expertise: List[HumanExpertise]) -> List[HumanExpert]:
        """Find experts with required expertise"""
        suitable_experts = []
        
        for expert in self.human_experts.values():
            if expert.availability_status == "available":
                expert_expertise = set(expert.expertise_areas)
                required_expertise_set = set(required_expertise)
                
                if expert_expertise.intersection(required_expertise_set):
                    suitable_experts.append(expert)
        
        # Sort by quality rating and availability
        suitable_experts.sort(key=lambda e: (e.quality_rating, -e.current_workload), reverse=True)
        
        return suitable_experts[:5]  # Limit to top 5 experts
    
    async def _notify_experts_about_decision(self, decision: CollaborativeDecision, experts: List[HumanExpert]):
        """Notify experts about new decision requiring their input"""
        notification = {
            "type": "collaborative_decision",
            "decision_id": decision.decision_id,
            "title": decision.title,
            "description": decision.description,
            "decision_type": decision.decision_type.value,
            "options": [{
                "id": opt.option_id,
                "title": opt.title,
                "description": opt.description,
                "ai_confidence": opt.ai_confidence
            } for opt in decision.options],
            "ai_recommendation": decision.ai_recommendation,
            "ai_confidence": decision.ai_confidence,
            "deadline": decision.deadline,
            "experts": [expert.expert_id for expert in experts]
        }
        
        for handler in self.notification_handlers:
            try:
                await handler(notification)
            except Exception as e:
                logging.error(f"Error in notification handler: {e}")
    
    async def submit_vote(self, decision_id: str, voter_id: str, vote: Any, 
                         confidence: float = 0.0, reasoning: str = "", 
                         time_spent_seconds: int = 0) -> bool:
        """Submit a vote for a collaborative decision"""
        if decision_id not in self.active_decisions:
            return False
        
        decision = self.active_decisions[decision_id]
        
        # Check if voter is authorized
        if voter_id not in decision.required_voters:
            return False
        
        # Check if voter already voted (allow updates)
        existing_vote_index = None
        for i, existing_vote in enumerate(decision.votes):
            if existing_vote.voter_id == voter_id:
                existing_vote_index = i
                break
        
        # Get voter information
        voter = self.human_experts.get(voter_id)
        voter_name = voter.name if voter else voter_id
        expertise_weight = voter.quality_rating / 5.0 if voter else 1.0
        
        # Create vote
        human_vote = HumanVote(
            voter_id=voter_id,
            voter_name=voter_name,
            expertise_weight=expertise_weight,
            vote=vote,
            confidence=confidence,
            reasoning=reasoning,
            time_spent_seconds=time_spent_seconds
        )
        
        # Add or update vote
        if existing_vote_index is not None:
            decision.votes[existing_vote_index] = human_vote
        else:
            decision.votes.append(human_vote)
        
        # Check if decision is complete
        await self._check_decision_completion(decision)
        
        return True
    
    async def _check_decision_completion(self, decision: CollaborativeDecision):
        """Check if decision has enough votes and can be finalized"""
        total_required_votes = len(decision.required_voters)
        current_votes = len(decision.votes)
        
        # Check if we have enough votes based on voting method
        if decision.voting_method == VotingMethod.UNANIMOUS:
            if current_votes < total_required_votes:
                return  # Need all votes
        elif decision.voting_method == VotingMethod.MAJORITY:
            if current_votes < (total_required_votes // 2 + 1):
                return  # Need majority
        
        # Calculate final decision
        final_decision = self._calculate_final_decision(decision)
        
        if final_decision:
            decision.final_decision = final_decision["decision"]
            decision.decision_confidence = final_decision["confidence"]
            decision.consensus_reached = final_decision["consensus"]
            decision.completed_at = datetime.now()
            
            # Move to completed decisions
            self.completed_decisions.append(decision)
            del self.active_decisions[decision.decision_id]
            
            # Notify about completion
            await self._notify_decision_completion(decision)
    
    def _calculate_final_decision(self, decision: CollaborativeDecision) -> Optional[Dict[str, Any]]:
        """Calculate the final decision based on votes and voting method"""
        if not decision.votes:
            return None
        
        if decision.decision_type == DecisionType.BINARY:
            return self._calculate_binary_decision(decision)
        elif decision.decision_type == DecisionType.MULTIPLE_CHOICE:
            return self._calculate_multiple_choice_decision(decision)
        elif decision.decision_type == DecisionType.RANKING:
            return self._calculate_ranking_decision(decision)
        else:
            return self._calculate_consensus_decision(decision)
    
    def _calculate_binary_decision(self, decision: CollaborativeDecision) -> Dict[str, Any]:
        """Calculate binary (yes/no) decision"""
        yes_votes = []
        no_votes = []
        
        for vote in decision.votes:
            if vote.vote in [True, "yes", "approve", 1]:
                yes_votes.append(vote)
            else:
                no_votes.append(vote)
        
        if decision.voting_method == VotingMethod.WEIGHTED:
            yes_weight = sum(vote.expertise_weight * vote.confidence for vote in yes_votes)
            no_weight = sum(vote.expertise_weight * vote.confidence for vote in no_votes)
            
            final_decision = "yes" if yes_weight > no_weight else "no"
            confidence = max(yes_weight, no_weight) / (yes_weight + no_weight) if (yes_weight + no_weight) > 0 else 0.5
        else:
            final_decision = "yes" if len(yes_votes) > len(no_votes) else "no"
            confidence = max(len(yes_votes), len(no_votes)) / len(decision.votes)
        
        consensus = len(yes_votes) == len(decision.votes) or len(no_votes) == len(decision.votes)
        
        return {
            "decision": final_decision,
            "confidence": confidence,
            "consensus": consensus,
            "vote_breakdown": {"yes": len(yes_votes), "no": len(no_votes)}
        }
    
    def _calculate_multiple_choice_decision(self, decision: CollaborativeDecision) -> Dict[str, Any]:
        """Calculate multiple choice decision"""
        vote_counts = {}
        weighted_votes = {}
        
        for vote in decision.votes:
            option_id = vote.vote
            vote_counts[option_id] = vote_counts.get(option_id, 0) + 1
            
            if decision.voting_method == VotingMethod.WEIGHTED:
                weighted_votes[option_id] = weighted_votes.get(option_id, 0) + (vote.expertise_weight * vote.confidence)
        
        if decision.voting_method == VotingMethod.WEIGHTED:
            winning_option = max(weighted_votes.items(), key=lambda x: x[1])[0]
            total_weight = sum(weighted_votes.values())
            confidence = weighted_votes[winning_option] / total_weight if total_weight > 0 else 0.5
        else:
            winning_option = max(vote_counts.items(), key=lambda x: x[1])[0]
            confidence = vote_counts[winning_option] / len(decision.votes)
        
        # Check for consensus (all votes for same option)
        consensus = len(set(vote.vote for vote in decision.votes)) == 1
        
        return {
            "decision": winning_option,
            "confidence": confidence,
            "consensus": consensus,
            "vote_breakdown": vote_counts
        }
    
    def _calculate_ranking_decision(self, decision: CollaborativeDecision) -> Dict[str, Any]:
        """Calculate ranking-based decision using Borda count"""
        option_scores = {}
        num_options = len(decision.options)
        
        for vote in decision.votes:
            ranking = vote.vote  # Expected to be a list of option_ids in order of preference
            weight = vote.expertise_weight if decision.voting_method == VotingMethod.WEIGHTED else 1.0
            
            for i, option_id in enumerate(ranking):
                score = (num_options - i) * weight
                option_scores[option_id] = option_scores.get(option_id, 0) + score
        
        # Sort options by score
        sorted_options = sorted(option_scores.items(), key=lambda x: x[1], reverse=True)
        winning_option = sorted_options[0][0] if sorted_options else None
        
        total_possible_score = num_options * len(decision.votes)
        confidence = option_scores.get(winning_option, 0) / total_possible_score if total_possible_score > 0 else 0.5
        
        return {
            "decision": winning_option,
            "confidence": confidence,
            "consensus": False,  # Ranking rarely has perfect consensus
            "ranking": [option_id for option_id, score in sorted_options],
            "scores": option_scores
        }
    
    def _calculate_consensus_decision(self, decision: CollaborativeDecision) -> Dict[str, Any]:
        """Calculate consensus decision for open-ended responses"""
        # For open-ended decisions, look for common themes or exact matches
        responses = [vote.vote for vote in decision.votes]
        
        # Simple consensus: check if all responses are similar
        unique_responses = set(responses)
        
        if len(unique_responses) == 1:
            # Perfect consensus
            return {
                "decision": list(unique_responses)[0],
                "confidence": 1.0,
                "consensus": True,
                "responses": responses
            }
        else:
            # No clear consensus, return most common response
            from collections import Counter
            response_counts = Counter(responses)
            most_common = response_counts.most_common(1)[0]
            
            return {
                "decision": most_common[0],
                "confidence": most_common[1] / len(responses),
                "consensus": False,
                "responses": responses,
                "response_distribution": dict(response_counts)
            }
    
    async def _notify_decision_completion(self, decision: CollaborativeDecision):
        """Notify stakeholders about completed decision"""
        notification = {
            "type": "decision_completed",
            "decision_id": decision.decision_id,
            "title": decision.title,
            "final_decision": decision.final_decision,
            "confidence": decision.decision_confidence,
            "consensus_reached": decision.consensus_reached,
            "completion_time": decision.completed_at,
            "participants": [vote.voter_id for vote in decision.votes]
        }
        
        for handler in self.notification_handlers:
            try:
                await handler(notification)
            except Exception as e:
                logging.error(f"Error in completion notification: {e}")
    
    def get_decision_analytics(self) -> Dict[str, Any]:
        """Get analytics about collaborative decisions"""
        total_decisions = len(self.completed_decisions)
        if total_decisions == 0:
            return {"total_decisions": 0}
        
        # Calculate metrics
        consensus_count = sum(1 for d in self.completed_decisions if d.consensus_reached)
        avg_confidence = sum(d.decision_confidence for d in self.completed_decisions) / total_decisions
        
        # Decision time analysis
        decision_times = []
        for decision in self.completed_decisions:
            if decision.completed_at:
                time_diff = (decision.completed_at - decision.created_at).total_seconds()
                decision_times.append(time_diff)
        
        avg_decision_time = sum(decision_times) / len(decision_times) if decision_times else 0
        
        # Participation analysis
        voter_participation = {}
        for decision in self.completed_decisions:
            for vote in decision.votes:
                voter_id = vote.voter_id
                if voter_id not in voter_participation:
                    voter_participation[voter_id] = {"decisions": 0, "avg_confidence": 0.0}
                
                voter_participation[voter_id]["decisions"] += 1
                voter_participation[voter_id]["avg_confidence"] += vote.confidence
        
        # Calculate average confidence per voter
        for voter_id, stats in voter_participation.items():
            stats["avg_confidence"] /= stats["decisions"]
        
        return {
            "total_decisions": total_decisions,
            "active_decisions": len(self.active_decisions),
            "consensus_rate": consensus_count / total_decisions,
            "average_confidence": avg_confidence,
            "average_decision_time_seconds": avg_decision_time,
            "voter_participation": voter_participation,
            "decision_type_distribution": {
                decision_type.value: sum(1 for d in self.completed_decisions if d.decision_type == decision_type)
                for decision_type in DecisionType
            }
        }
```

### Pattern 3: Continuous Learning from Human Feedback

```python
from typing import Dict, List, Any, Optional, Callable, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import json
import numpy as np
from collections import defaultdict

class FeedbackType(Enum):
    CORRECTION = "correction"  # Human corrects AI output
    VALIDATION = "validation"  # Human validates AI output
    ENHANCEMENT = "enhancement"  # Human improves AI output
    PREFERENCE = "preference"  # Human expresses preference
    RATING = "rating"  # Human rates AI output
    EXPLANATION = "explanation"  # Human explains reasoning

class LearningObjective(Enum):
    ACCURACY = "accuracy"
    RELEVANCE = "relevance"
    SAFETY = "safety"
    EFFICIENCY = "efficiency"
    USER_SATISFACTION = "user_satisfaction"
    DOMAIN_ADAPTATION = "domain_adaptation"

@dataclass
class HumanFeedback:
    feedback_id: str
    timestamp: datetime = field(default_factory=datetime.now)
    feedback_type: FeedbackType = FeedbackType.VALIDATION
    human_id: str = ""
    ai_output: Dict[str, Any] = field(default_factory=dict)
    human_correction: Optional[Dict[str, Any]] = None
    rating: Optional[float] = None  # 1-5 scale
    explanation: str = ""
    context: Dict[str, Any] = field(default_factory=dict)
    confidence: float = 1.0
    time_spent_seconds: int = 0
    learning_objectives: List[LearningObjective] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)

@dataclass
class LearningPattern:
    pattern_id: str
    pattern_type: str
    conditions: Dict[str, Any]
    human_preferences: Dict[str, Any]
    confidence: float = 0.0
    sample_count: int = 0
    last_updated: datetime = field(default_factory=datetime.now)
    effectiveness_score: float = 0.0

class ContinuousLearningSystem:
    def __init__(self):
        self.feedback_history: List[HumanFeedback] = []
        self.learning_patterns: Dict[str, LearningPattern] = {}
        self.human_preferences: Dict[str, Dict[str, Any]] = {}  # Per-human preferences
        self.global_preferences: Dict[str, Any] = {}
        self.learning_objectives_weights: Dict[LearningObjective, float] = {
            LearningObjective.ACCURACY: 0.3,
            LearningObjective.RELEVANCE: 0.2,
            LearningObjective.SAFETY: 0.25,
            LearningObjective.EFFICIENCY: 0.1,
            LearningObjective.USER_SATISFACTION: 0.15
        }
        self.adaptation_callbacks: List[Callable] = []
        self.learning_rate = 0.1
        
    def add_adaptation_callback(self, callback: Callable):
        """Add callback for when learning patterns are updated"""
        self.adaptation_callbacks.append(callback)
    
    async def process_human_feedback(self, feedback: HumanFeedback):
        """Process new human feedback and update learning patterns"""
        # Store feedback
        self.feedback_history.append(feedback)
        
        # Update human-specific preferences
        await self._update_human_preferences(feedback)
        
        # Update global patterns
        await self._update_learning_patterns(feedback)
        
        # Update global preferences
        await self._update_global_preferences(feedback)
        
        # Trigger adaptation callbacks
        await self._trigger_adaptation_callbacks(feedback)
        
        # Clean old feedback if necessary
        await self._cleanup_old_feedback()
    
    async def _update_human_preferences(self, feedback: HumanFeedback):
        """Update preferences specific to individual humans"""
        human_id = feedback.human_id
        
        if human_id not in self.human_preferences:
            self.human_preferences[human_id] = {
                "communication_style": {},
                "content_preferences": {},
                "quality_standards": {},
                "domain_expertise": {},
                "feedback_patterns": {}
            }
        
        prefs = self.human_preferences[human_id]
        
        # Update communication style preferences
        if feedback.feedback_type == FeedbackType.CORRECTION:
            self._update_communication_style(prefs, feedback)
        
        # Update content preferences
        if feedback.feedback_type in [FeedbackType.PREFERENCE, FeedbackType.RATING]:
            self._update_content_preferences(prefs, feedback)
        
        # Update quality standards
        if feedback.rating is not None:
            self._update_quality_standards(prefs, feedback)
        
        # Update domain expertise assessment
        self._update_domain_expertise(prefs, feedback)
    
    def _update_communication_style(self, prefs: Dict[str, Any], feedback: HumanFeedback):
        """Update communication style preferences based on corrections"""
        ai_output = feedback.ai_output
        correction = feedback.human_correction
        
        if not correction:
            return
        
        style_prefs = prefs["communication_style"]
        
        # Analyze tone differences
        ai_tone = ai_output.get("tone", "neutral")
        preferred_tone = correction.get("tone", ai_tone)
        
        if ai_tone != preferred_tone:
            style_prefs["preferred_tone"] = preferred_tone
        
        # Analyze length preferences
        ai_length = len(str(ai_output.get("content", "")))
        corrected_length = len(str(correction.get("content", "")))
        
        if abs(ai_length - corrected_length) > 50:  # Significant difference
            style_prefs["preferred_length"] = "longer" if corrected_length > ai_length else "shorter"
        
        # Analyze formality preferences
        ai_formality = ai_output.get("formality", "medium")
        preferred_formality = correction.get("formality", ai_formality)
        
        if ai_formality != preferred_formality:
            style_prefs["preferred_formality"] = preferred_formality
    
    def _update_content_preferences(self, prefs: Dict[str, Any], feedback: HumanFeedback):
        """Update content preferences based on ratings and preferences"""
        content_prefs = prefs["content_preferences"]
        
        # Extract content features from AI output
        ai_output = feedback.ai_output
        content_features = {
            "includes_examples": "examples" in str(ai_output).lower(),
            "includes_data": "data" in str(ai_output).lower() or "statistics" in str(ai_output).lower(),
            "includes_references": "reference" in str(ai_output).lower() or "source" in str(ai_output).lower(),
            "technical_depth": len([word for word in str(ai_output).split() if len(word) > 8]) / max(len(str(ai_output).split()), 1)
        }
        
        # Update preferences based on rating
        if feedback.rating is not None:
            for feature, present in content_features.items():
                if feature not in content_prefs:
                    content_prefs[feature] = {"positive_feedback": 0, "negative_feedback": 0}
                
                if feedback.rating >= 4.0 and present:
                    content_prefs[feature]["positive_feedback"] += 1
                elif feedback.rating <= 2.0 and present:
                    content_prefs[feature]["negative_feedback"] += 1
    
    def _update_quality_standards(self, prefs: Dict[str, Any], feedback: HumanFeedback):
        """Update quality standards based on ratings"""
        quality_standards = prefs["quality_standards"]
        
        # Track rating patterns by context
        context_type = feedback.context.get("type", "general")
        
        if context_type not in quality_standards:
            quality_standards[context_type] = {
                "ratings": [],
                "average_rating": 0.0,
                "rating_count": 0
            }
        
        standards = quality_standards[context_type]
        standards["ratings"].append(feedback.rating)
        standards["rating_count"] += 1
        standards["average_rating"] = sum(standards["ratings"]) / len(standards["ratings"])
        
        # Keep only recent ratings (last 50)
        if len(standards["ratings"]) > 50:
            standards["ratings"] = standards["ratings"][-50:]
    
    def _update_domain_expertise(self, prefs: Dict[str, Any], feedback: HumanFeedback):
        """Update assessment of human's domain expertise"""
        domain_expertise = prefs["domain_expertise"]
        
        domain = feedback.context.get("domain", "general")
        
        if domain not in domain_expertise:
            domain_expertise[domain] = {
                "expertise_score": 0.5,  # Start neutral
                "feedback_count": 0,
                "correction_accuracy": 0.0
            }
        
        expertise = domain_expertise[domain]
        expertise["feedback_count"] += 1
        
        # Assess expertise based on feedback quality
        if feedback.feedback_type == FeedbackType.CORRECTION and feedback.explanation:
            # High-quality corrections with explanations indicate expertise
            expertise_indicator = min(len(feedback.explanation) / 100, 1.0)  # Normalize explanation length
            expertise["expertise_score"] += self.learning_rate * (expertise_indicator - expertise["expertise_score"])
        
        if feedback.confidence > 0.8:
            # High confidence indicates expertise
            expertise["expertise_score"] += self.learning_rate * (feedback.confidence - expertise["expertise_score"])
    
    async def _update_learning_patterns(self, feedback: HumanFeedback):
        """Update global learning patterns"""
        # Extract pattern from feedback
        pattern_key = self._extract_pattern_key(feedback)
        
        if pattern_key not in self.learning_patterns:
            self.learning_patterns[pattern_key] = LearningPattern(
                pattern_id=pattern_key,
                pattern_type=feedback.feedback_type.value,
                conditions=self._extract_conditions(feedback),
                human_preferences=self._extract_preferences(feedback)
            )
        
        pattern = self.learning_patterns[pattern_key]
        pattern.sample_count += 1
        pattern.last_updated = datetime.now()
        
        # Update pattern confidence based on consistency
        if feedback.rating is not None:
            # Use exponential moving average
            new_effectiveness = feedback.rating / 5.0  # Normalize to 0-1
            pattern.effectiveness_score += self.learning_rate * (new_effectiveness - pattern.effectiveness_score)
            pattern.confidence = min(pattern.confidence + 0.1, 1.0)
        
        # Update preferences within the pattern
        self._merge_preferences(pattern.human_preferences, self._extract_preferences(feedback))
    
    def _extract_pattern_key(self, feedback: HumanFeedback) -> str:
        """Extract a key that identifies similar patterns"""
        context = feedback.context
        key_components = [
            context.get("domain", "general"),
            context.get("task_type", "general"),
            feedback.feedback_type.value
        ]
        
        # Add AI output characteristics
        ai_output = feedback.ai_output
        if "confidence" in ai_output:
            confidence_bucket = "high" if ai_output["confidence"] > 0.8 else "medium" if ai_output["confidence"] > 0.5 else "low"
            key_components.append(f"confidence_{confidence_bucket}")
        
        return "_".join(key_components)
    
    def _extract_conditions(self, feedback: HumanFeedback) -> Dict[str, Any]:
        """Extract conditions that led to this feedback"""
        return {
            "ai_confidence": feedback.ai_output.get("confidence", 0.0),
            "context_complexity": feedback.context.get("complexity", "medium"),
            "domain": feedback.context.get("domain", "general"),
            "task_type": feedback.context.get("task_type", "general"),
            "user_expertise": self._estimate_user_expertise(feedback.human_id, feedback.context.get("domain", "general"))
        }
    
    def _extract_preferences(self, feedback: HumanFeedback) -> Dict[str, Any]:
        """Extract preferences from feedback"""
        preferences = {}
        
        if feedback.rating is not None:
            preferences["quality_rating"] = feedback.rating
        
        if feedback.human_correction:
            correction = feedback.human_correction
            preferences.update({
                "preferred_tone": correction.get("tone"),
                "preferred_length": "longer" if len(str(correction)) > len(str(feedback.ai_output)) else "shorter",
                "preferred_detail_level": correction.get("detail_level")
            })
        
        if feedback.explanation:
            # Extract preferences from explanation text
            explanation_lower = feedback.explanation.lower()
            if "more detail" in explanation_lower or "elaborate" in explanation_lower:
                preferences["detail_preference"] = "more"
            elif "too verbose" in explanation_lower or "shorter" in explanation_lower:
                preferences["detail_preference"] = "less"
        
        return {k: v for k, v in preferences.items() if v is not None}
    
    def _estimate_user_expertise(self, human_id: str, domain: str) -> float:
        """Estimate user expertise in a domain"""
        if human_id in self.human_preferences:
            domain_expertise = self.human_preferences[human_id].get("domain_expertise", {})
            if domain in domain_expertise:
                return domain_expertise[domain]["expertise_score"]
        return 0.5  # Default neutral expertise
    
    def _merge_preferences(self, existing_prefs: Dict[str, Any], new_prefs: Dict[str, Any]):
        """Merge new preferences into existing preferences"""
        for key, value in new_prefs.items():
            if key in existing_prefs:
                # Use exponential moving average for numeric values
                if isinstance(value, (int, float)) and isinstance(existing_prefs[key], (int, float)):
                    existing_prefs[key] += self.learning_rate * (value - existing_prefs[key])
                else:
                    # For non-numeric values, keep the most recent
                    existing_prefs[key] = value
            else:
                existing_prefs[key] = value
    
    async def _update_global_preferences(self, feedback: HumanFeedback):
        """Update global preferences across all users"""
        # Aggregate preferences from individual humans
        domain = feedback.context.get("domain", "general")
        
        if domain not in self.global_preferences:
            self.global_preferences[domain] = {
                "communication_style": {},
                "content_preferences": {},
                "quality_thresholds": {}
            }
        
        domain_prefs = self.global_preferences[domain]
        
        # Update based on consistent patterns across users
        if feedback.rating is not None and feedback.rating >= 4.0:
            # High-rated outputs contribute to global preferences
            ai_features = self._extract_ai_features(feedback.ai_output)
            
            for feature, value in ai_features.items():
                if feature not in domain_prefs["content_preferences"]:
                    domain_prefs["content_preferences"][feature] = {"positive_count": 0, "total_count": 0}
                
                domain_prefs["content_preferences"][feature]["total_count"] += 1
                if value:  # Feature is present
                    domain_prefs["content_preferences"][feature]["positive_count"] += 1
    
    def _extract_ai_features(self, ai_output: Dict[str, Any]) -> Dict[str, bool]:
        """Extract boolean features from AI output"""
        output_str = str(ai_output)
        return {
            "includes_examples": "example" in output_str.lower(),
            "includes_data": "data" in output_str.lower() or "statistic" in output_str.lower(),
            "formal_tone": ai_output.get("tone") == "formal",
            "detailed_explanation": len(output_str) > 500,
            "structured_format": "1." in output_str or "•" in output_str or "-" in output_str
        }
    
    async def _trigger_adaptation_callbacks(self, feedback: HumanFeedback):
        """Trigger callbacks when learning patterns are updated"""
        for callback in self.adaptation_callbacks:
            try:
                await callback(feedback, self.learning_patterns, self.human_preferences)
            except Exception as e:
                logging.error(f"Error in adaptation callback: {e}")
    
    async def _cleanup_old_feedback(self, max_age_days: int = 90):
        """Clean up old feedback to prevent memory bloat"""
        cutoff_date = datetime.now() - timedelta(days=max_age_days)
        
        # Keep only recent feedback
        self.feedback_history = [
            feedback for feedback in self.feedback_history
            if feedback.timestamp > cutoff_date
        ]
    
    def get_personalized_recommendations(self, human_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Get personalized recommendations for AI output based on learned preferences"""
        recommendations = {
            "communication_style": {},
            "content_preferences": {},
            "quality_expectations": {}
        }
        
        # Get human-specific preferences
        if human_id in self.human_preferences:
            human_prefs = self.human_preferences[human_id]
            
            # Communication style recommendations
            comm_style = human_prefs.get("communication_style", {})
            recommendations["communication_style"] = {
                "preferred_tone": comm_style.get("preferred_tone", "neutral"),
                "preferred_length": comm_style.get("preferred_length", "medium"),
                "preferred_formality": comm_style.get("preferred_formality", "medium")
            }
            
            # Content preferences
            content_prefs = human_prefs.get("content_preferences", {})
            for feature, feedback_data in content_prefs.items():
                positive = feedback_data.get("positive_feedback", 0)
                negative = feedback_data.get("negative_feedback", 0)
                total = positive + negative
                
                if total > 0:
                    preference_score = positive / total
                    recommendations["content_preferences"][feature] = preference_score > 0.6
            
            # Quality expectations
            domain = context.get("domain", "general")
            quality_standards = human_prefs.get("quality_standards", {})
            if domain in quality_standards:
                recommendations["quality_expectations"] = {
                    "expected_rating": quality_standards[domain]["average_rating"],
                    "rating_consistency": len(set(quality_standards[domain]["ratings"][-10:])) / 10 if len(quality_standards[domain]["ratings"]) >= 10 else 0.5
                }
        
        # Merge with global preferences for the domain
        domain = context.get("domain", "general")
        if domain in self.global_preferences:
            global_prefs = self.global_preferences[domain]
            
            # Add global content preferences where personal preferences are missing
            global_content = global_prefs.get("content_preferences", {})
            for feature, data in global_content.items():
                if feature not in recommendations["content_preferences"]:
                    total_count = data.get("total_count", 0)
                    positive_count = data.get("positive_count", 0)
                    if total_count > 5:  # Only use if we have enough data
                        recommendations["content_preferences"][feature] = positive_count / total_count > 0.6
        
        return recommendations
    
    def get_learning_insights(self) -> Dict[str, Any]:
        """Get insights about the learning process"""
        total_feedback = len(self.feedback_history)
        if total_feedback == 0:
            return {"total_feedback": 0}
        
        # Feedback type distribution
        feedback_types = {}
        rating_distribution = {}
        domain_feedback = {}
        
        for feedback in self.feedback_history:
            # Feedback types
            feedback_type = feedback.feedback_type.value
            feedback_types[feedback_type] = feedback_types.get(feedback_type, 0) + 1
            
            # Rating distribution
            if feedback.rating is not None:
                rating_bucket = f"{int(feedback.rating)}-{int(feedback.rating)+1}"
                rating_distribution[rating_bucket] = rating_distribution.get(rating_bucket, 0) + 1
            
            # Domain feedback
            domain = feedback.context.get("domain", "general")
            domain_feedback[domain] = domain_feedback.get(domain, 0) + 1
        
        # Learning pattern effectiveness
        pattern_effectiveness = {}
        for pattern_id, pattern in self.learning_patterns.items():
            pattern_effectiveness[pattern_id] = {
                "effectiveness_score": pattern.effectiveness_score,
                "confidence": pattern.confidence,
                "sample_count": pattern.sample_count
            }
        
        # Human expertise assessment
        human_expertise_summary = {}
        for human_id, prefs in self.human_preferences.items():
            domain_expertise = prefs.get("domain_expertise", {})
            avg_expertise = sum(data["expertise_score"] for data in domain_expertise.values()) / len(domain_expertise) if domain_expertise else 0.5
            human_expertise_summary[human_id] = {
                "average_expertise": avg_expertise,
                "domains": list(domain_expertise.keys()),
                "total_feedback": sum(data["feedback_count"] for data in domain_expertise.values())
            }
        
        return {
            "total_feedback": total_feedback,
            "feedback_type_distribution": feedback_types,
            "rating_distribution": rating_distribution,
            "domain_feedback_distribution": domain_feedback,
            "learning_patterns_count": len(self.learning_patterns),
            "pattern_effectiveness": pattern_effectiveness,
            "human_expertise_summary": human_expertise_summary,
            "active_humans": len(self.human_preferences)
        }

# Example usage
async def setup_continuous_learning_system():
    """Setup example continuous learning system"""
    learning_system = ContinuousLearningSystem()
    
    # Add adaptation callback
    async def model_adaptation_callback(feedback: HumanFeedback, patterns: Dict, preferences: Dict):
        print(f"🧠 Learning from feedback: {feedback.feedback_type.value} - Rating: {feedback.rating}")
        
        # In a real system, this would update model parameters or prompts
        if feedback.rating is not None and feedback.rating < 3.0:
            print(f"⚠️  Low rating detected. Analyzing patterns for improvement...")
    
    learning_system.add_adaptation_callback(model_adaptation_callback)
    
    return learning_system
```

## 🎯 Practical Use Cases

### Use Case 1: Intelligent Customer Service Agent

```python
class CustomerServiceHITL:
    def __init__(self):
        self.hitl_system = HumanInTheLoopSystem()
        self.learning_system = ContinuousLearningSystem()
        self.escalation_rules = {
            "angry_customer": lambda ctx: ctx.get("sentiment_score", 0) < -0.7,
            "complex_technical": lambda ctx: ctx.get("technical_complexity", 0) > 0.8,
            "high_value_customer": lambda ctx: ctx.get("customer_tier") == "premium",
            "legal_concern": lambda ctx: any(word in ctx.get("message", "").lower() 
                                           for word in ["lawsuit", "legal", "attorney", "sue"])
        }
    
    async def handle_customer_inquiry(self, customer_message: str, customer_context: Dict[str, Any]) -> Dict[str, Any]:
        """Handle customer inquiry with human oversight"""
        
        # AI processing function
        async def ai_customer_service(message: str) -> Dict[str, Any]:
            # Simulate AI customer service processing
            sentiment_score = self._analyze_sentiment(message)
            complexity_score = self._assess_complexity(message)
            
            confidence = 0.9 if complexity_score < 0.5 and sentiment_score > -0.3 else 0.4
            
            return {
                "response": f"Thank you for contacting us. Based on your inquiry: '{message[:50]}...', here's our recommendation...",
                "confidence": confidence,
                "sentiment_score": sentiment_score,
                "complexity_score": complexity_score,
                "suggested_actions": ["send_response", "follow_up_24h"]
            }
        
        # Add custom escalation rules
        for rule_name, rule_func in self.escalation_rules.items():
            self.hitl_system.decision_engine.register_escalation_rule(rule_name, rule_func)
        
        # Process with human oversight
        context = {
            **customer_context,
            "sentiment_score": self._analyze_sentiment(customer_message),
            "technical_complexity": self._assess_complexity(customer_message),
            "domain": "customer_service"
        }
        
        result = await self.hitl_system.process_with_human_oversight(
            ai_customer_service,
            customer_message,
            context
        )
        
        return result
    
    def _analyze_sentiment(self, message: str) -> float:
        """Simple sentiment analysis (in real system, use proper NLP)"""
        negative_words = ["angry", "frustrated", "terrible", "awful", "hate", "worst"]
        positive_words = ["great", "excellent", "love", "amazing", "perfect", "wonderful"]
        
        message_lower = message.lower()
        negative_count = sum(1 for word in negative_words if word in message_lower)
        positive_count = sum(1 for word in positive_words if word in message_lower)
        
        return (positive_count - negative_count) / max(len(message.split()), 1)
    
    def _assess_complexity(self, message: str) -> float:
        """Assess technical complexity of message"""
        technical_terms = ["API", "integration", "configuration", "database", "server", "authentication"]
        complex_indicators = ["multiple", "several", "various", "different", "complex", "complicated"]
        
        message_lower = message.lower()
        technical_count = sum(1 for term in technical_terms if term.lower() in message_lower)
        complex_count = sum(1 for indicator in complex_indicators if indicator in message_lower)
        
        return min((technical_count + complex_count) / 10, 1.0)
```

### Use Case 2: Medical Diagnosis Assistant

```python
class MedicalDiagnosisHITL:
    def __init__(self):
        self.hitl_system = HumanInTheLoopSystem()
        self.collaborative_system = CollaborativeDecisionSystem()
        
        # Register medical experts
        self._setup_medical_experts()
        
        # Setup medical-specific escalation rules
        self._setup_medical_escalation_rules()
    
    def _setup_medical_experts(self):
        """Setup medical experts in the system"""
        experts = [
            HumanExpert(
                expert_id="cardio_001",
                name="Dr. Emily Rodriguez",
                expertise_areas=[HumanExpertise.MEDICAL],
                specializations=["cardiology", "heart_disease"],
                max_concurrent_cases=3,
                quality_rating=4.9
            ),
            HumanExpert(
                expert_id="general_001",
                name="Dr. Michael Chen",
                expertise_areas=[HumanExpertise.MEDICAL, HumanExpertise.GENERAL],
                specializations=["general_practice", "internal_medicine"],
                max_concurrent_cases=5,
                quality_rating=4.7
            )
        ]
        
        for expert in experts:
            self.hitl_system.register_human_expert(expert)
            self.collaborative_system.human_experts[expert.expert_id] = expert
    
    def _setup_medical_escalation_rules(self):
        """Setup medical-specific escalation rules"""
        def high_risk_symptoms(data: Dict[str, Any]) -> bool:
            high_risk = ["chest pain", "difficulty breathing", "severe headache", "loss of consciousness"]
            symptoms = data.get("symptoms", [])
            return any(risk_symptom in " ".join(symptoms).lower() for risk_symptom in high_risk)
        
        def pediatric_case(data: Dict[str, Any]) -> bool:
            return data.get("patient_age", 100) < 18
        
        def multiple_conditions(data: Dict[str, Any]) -> bool:
            return len(data.get("existing_conditions", [])) > 2
        
        self.hitl_system.decision_engine.register_escalation_rule("high_risk_symptoms", high_risk_symptoms)
        self.hitl_system.decision_engine.register_escalation_rule("pediatric_case", pediatric_case)
        self.hitl_system.decision_engine.register_escalation_rule("multiple_conditions", multiple_conditions)
    
    async def process_medical_case(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process medical case with appropriate human oversight"""
        
        # AI diagnostic function
        async def ai_diagnosis(patient_info: Dict[str, Any]) -> Dict[str, Any]:
            symptoms = patient_info.get("symptoms", [])
            age = patient_info.get("age", 0)
            existing_conditions = patient_info.get("existing_conditions", [])
            
            # Simulate AI diagnosis (in real system, use medical AI model)
            risk_score = self._calculate_risk_score(symptoms, age, existing_conditions)
            confidence = 0.8 if risk_score < 0.5 else 0.3  # Lower confidence for high-risk cases
            
            return {
                "primary_diagnosis": "Based on symptoms, likely diagnosis is...",
                "confidence": confidence,
                "risk_score": risk_score,
                "recommended_tests": ["blood_work", "imaging"],
                "urgency_level": "high" if risk_score > 0.7 else "medium" if risk_score > 0.4 else "low"
            }
        
        # Prepare context for escalation decision
        context = {
            "domain": "medical",
            "patient_age": patient_data.get("age", 0),
            "symptoms": patient_data.get("symptoms", []),
            "existing_conditions": patient_data.get("existing_conditions", []),
            "risk_score": self._calculate_risk_score(
                patient_data.get("symptoms", []),
                patient_data.get("age", 0),
                patient_data.get("existing_conditions", [])
            )
        }
        
        # Process with human oversight
        result = await self.hitl_system.process_with_human_oversight(
            ai_diagnosis,
            patient_data,
            context
        )
        
        # For high-risk cases, also create collaborative decision
        if context["risk_score"] > 0.8:
            await self._create_collaborative_diagnosis(patient_data, result)
        
        return result
    
    def _calculate_risk_score(self, symptoms: List[str], age: int, existing_conditions: List[str]) -> float:
        """Calculate patient risk score"""
        risk_score = 0.0
        
        # Age factor
        if age > 65:
            risk_score += 0.2
        elif age < 2:
            risk_score += 0.3
        
        # Symptom severity
        high_risk_symptoms = ["chest pain", "difficulty breathing", "severe headache"]
        for symptom in symptoms:
            if any(risk_symptom in symptom.lower() for risk_symptom in high_risk_symptoms):
                risk_score += 0.3
        
        # Existing conditions
        risk_score += min(len(existing_conditions) * 0.1, 0.4)
        
        return min(risk_score, 1.0)
    
    async def _create_collaborative_diagnosis(self, patient_data: Dict[str, Any], ai_result: Dict[str, Any]):
        """Create collaborative decision for high-risk cases"""
        # Create diagnosis options
        options = [
            DecisionOption(
                option_id="ai_diagnosis",
                title="AI Primary Diagnosis",
                description=ai_result["result"]["primary_diagnosis"],
                ai_confidence=ai_result["result"]["confidence"]
            ),
            DecisionOption(
                option_id="alternative_diagnosis",
                title="Alternative Diagnosis",
                description="Consider alternative conditions based on symptoms",
                ai_confidence=0.0
            ),
            DecisionOption(
                option_id="additional_testing",
                title="Require Additional Testing",
                description="Order comprehensive testing before diagnosis",
                ai_confidence=0.0
            )
        ]
        
        # Create collaborative decision
        decision_id = await self.collaborative_system.create_collaborative_decision(
            title=f"High-Risk Medical Case - Patient {patient_data.get('patient_id', 'Unknown')}",
            description=f"Patient presents with: {', '.join(patient_data.get('symptoms', []))}",
            decision_type=DecisionType.MULTIPLE_CHOICE,
            options=options,
            required_expertise=[HumanExpertise.MEDICAL],
            ai_recommendation="ai_diagnosis",
            ai_confidence=ai_result["result"]["confidence"],
            voting_method=VotingMethod.EXPERT_OVERRIDE
        )
        
        return decision_id
```

## 🔧 Advanced Techniques

### 1. **Dynamic Confidence Calibration**

```python
class ConfidenceCalibrationSystem:
    def __init__(self):
        self.calibration_data: List[Tuple[float, bool]] = []  # (predicted_confidence, actual_correctness)
        self.calibration_model = None
        
    def add_calibration_data(self, predicted_confidence: float, human_validation: bool):
        """Add data point for confidence calibration"""
        self.calibration_data.append((predicted_confidence, human_validation))
        
        # Retrain calibration model periodically
        if len(self.calibration_data) % 100 == 0:
            self._retrain_calibration_model()
    
    def _retrain_calibration_model(self):
        """Retrain confidence calibration model"""
        if len(self.calibration_data) < 50:
            return
        
        # Simple isotonic regression for calibration
        confidences = [point[0] for point in self.calibration_data[-1000:]]  # Use recent data
        correctness = [point[1] for point in self.calibration_data[-1000:]]
        
        # Group by confidence bins and calculate actual accuracy
        bins = np.linspace(0, 1, 11)  # 10 bins
        bin_accuracies = {}
        
        for i in range(len(bins) - 1):
            bin_start, bin_end = bins[i], bins[i + 1]
            bin_data = [(c, correct) for c, correct in zip(confidences, correctness) 
                       if bin_start <= c < bin_end]
            
            if bin_data:
                bin_accuracy = sum(correct for _, correct in bin_data) / len(bin_data)
                bin_accuracies[(bin_start + bin_end) / 2] = bin_accuracy
        
        self.calibration_model = bin_accuracies
    
    def calibrate_confidence(self, raw_confidence: float) -> float:
        """Calibrate AI confidence based on historical performance"""
        if not self.calibration_model:
            return raw_confidence
        
        # Find closest calibration bin
        closest_bin = min(self.calibration_model.keys(), 
                         key=lambda x: abs(x - raw_confidence))
        
        return self.calibration_model[closest_bin]
```

### 2. **Adaptive Interface Generation**

```python
class AdaptiveInterfaceGenerator:
    def __init__(self):
        self.interface_templates = {
            "simple_approval": {
                "type": "binary_choice",
                "elements": ["approve_button", "reject_button", "ai_summary"]
            },
            "detailed_review": {
                "type": "comprehensive",
                "elements": ["ai_analysis", "confidence_display", "edit_fields", "rating_scale", "comment_box"]
            },
            "expert_consultation": {
                "type": "collaborative",
                "elements": ["expert_panel", "discussion_thread", "voting_mechanism", "deadline_timer"]
            }
        }
    
    def generate_interface(self, escalation_context: EscalationContext, human_expert: HumanExpert) -> Dict[str, Any]:
        """Generate adaptive interface based on context and user"""
        # Determine interface complexity based on escalation trigger and expert expertise
        if escalation_context.trigger == EscalationTrigger.LOW_CONFIDENCE:
            if escalation_context.confidence_score > 0.6:
                template_name = "simple_approval"
            else:
                template_name = "detailed_review"
        elif escalation_context.trigger in [EscalationTrigger.HIGH_RISK, EscalationTrigger.POLICY_VIOLATION]:
            template_name = "expert_consultation"
        else:
            template_name = "detailed_review"
        
        base_template = self.interface_templates[template_name]
        
        # Customize based on expert preferences and expertise
        interface_config = {
            "template": template_name,
            "elements": base_template["elements"].copy(),
            "customizations": self._get_expert_customizations(human_expert),
            "context_data": {
                "escalation_id": escalation_context.escalation_id,
                "ai_confidence": escalation_context.confidence_score,
                "risk_level": escalation_context.priority.value,
                "suggested_actions": escalation_context.suggested_actions
            }
        }
        
        return interface_config
    
    def _get_expert_customizations(self, expert: HumanExpert) -> Dict[str, Any]:
        """Get interface customizations based on expert preferences"""
        customizations = {
            "show_technical_details": HumanExpertise.TECHNICAL in expert.expertise_areas,
            "highlight_safety_concerns": HumanExpertise.MEDICAL in expert.expertise_areas or HumanExpertise.ETHICAL in expert.expertise_areas,
            "enable_quick_actions": expert.average_response_time < timedelta(minutes=15),
            "show_confidence_intervals": expert.quality_rating > 4.5
        }
        
        return customizations
```

## 📊 Performance Monitoring and Analytics

### Comprehensive Monitoring System

```python
class HITLPerformanceMonitor:
    def __init__(self):
        self.metrics_history: List[Dict[str, Any]] = []
        self.alert_thresholds = {
            "escalation_rate": 0.3,  # Alert if >30% of cases escalate
            "human_response_time": 3600,  # Alert if avg response time >1 hour
            "ai_accuracy_drop": 0.1,  # Alert if accuracy drops by 10%
            "human_satisfaction": 3.0  # Alert if satisfaction <3.0
        }
        self.alert_handlers: List[Callable] = []
    
    def add_alert_handler(self, handler: Callable):
        """Add handler for performance alerts"""
        self.alert_handlers.append(handler)
    
    async def collect_metrics(self, hitl_system: HumanInTheLoopSystem, 
                            learning_system: ContinuousLearningSystem) -> Dict[str, Any]:
        """Collect comprehensive performance metrics"""
        timestamp = datetime.now()
        
        # Get basic escalation stats
        escalation_stats = hitl_system.get_escalation_stats()
        
        # Get learning insights
        learning_insights = learning_system.get_learning_insights()
        
        # Calculate derived metrics
        metrics = {
            "timestamp": timestamp,
            "escalation_rate": self._calculate_escalation_rate(escalation_stats),
            "average_resolution_time": escalation_stats.get("average_resolution_time_seconds", 0),
            "human_utilization": self._calculate_human_utilization(escalation_stats),
            "ai_accuracy": self._calculate_ai_accuracy(learning_insights),
            "human_satisfaction": self._calculate_human_satisfaction(learning_insights),
            "system_efficiency": self._calculate_system_efficiency(escalation_stats, learning_insights),
            "quality_trends": self._analyze_quality_trends(learning_insights)
        }
        
        # Store metrics
        self.metrics_history.append(metrics)
        
        # Check for alerts
        await self._check_alerts(metrics)
        
        return metrics
    
    def _calculate_escalation_rate(self, escalation_stats: Dict[str, Any]) -> float:
        """Calculate the rate of escalation to humans"""
        total_escalations = escalation_stats.get("total_escalations", 0)
        # In a real system, you'd track total AI processing attempts
        total_attempts = total_escalations * 3  # Assume 1 in 3 cases escalate
        
        return total_escalations / total_attempts if total_attempts > 0 else 0.0
    
    def _calculate_human_utilization(self, escalation_stats: Dict[str, Any]) -> Dict[str, float]:
        """Calculate human expert utilization rates"""
        return escalation_stats.get("expert_utilization", {})
    
    def _calculate_ai_accuracy(self, learning_insights: Dict[str, Any]) -> float:
        """Calculate AI accuracy based on human feedback"""
        rating_dist = learning_insights.get("rating_distribution", {})
        
        if not rating_dist:
            return 0.5  # Default neutral accuracy
        
        # Weight ratings (4-5 = accurate, 1-2 = inaccurate, 3 = neutral)
        total_ratings = sum(rating_dist.values())
        weighted_score = 0
        
        for rating_range, count in rating_dist.items():
            if "4" in rating_range or "5" in rating_range:
                weighted_score += count * 1.0
            elif "3" in rating_range:
                weighted_score += count * 0.5
            # 1-2 ratings contribute 0 to accuracy
        
        return weighted_score / total_ratings if total_ratings > 0 else 0.5
    
    def _calculate_human_satisfaction(self, learning_insights: Dict[str, Any]) -> float:
        """Calculate average human satisfaction from ratings"""
        rating_dist = learning_insights.get("rating_distribution", {})
        
        if not rating_dist:
            return 3.0  # Default neutral satisfaction
        
        total_ratings = sum(rating_dist.values())
        weighted_sum = 0
        
        for rating_range, count in rating_dist.items():
            # Extract numeric rating from range (e.g., "4-5" -> 4.5)
            if "-" in rating_range:
                start_rating = float(rating_range.split("-")[0])
                weighted_sum += count * (start_rating + 0.5)
        
        return weighted_sum / total_ratings if total_ratings > 0 else 3.0
    
    def _calculate_system_efficiency(self, escalation_stats: Dict[str, Any], 
                                   learning_insights: Dict[str, Any]) -> float:
        """Calculate overall system efficiency"""
        escalation_rate = self._calculate_escalation_rate(escalation_stats)
        ai_accuracy = self._calculate_ai_accuracy(learning_insights)
        avg_resolution_time = escalation_stats.get("average_resolution_time_seconds", 3600)
        
        # Efficiency = (1 - escalation_rate) * ai_accuracy * (1 / normalized_time)
        normalized_time = min(avg_resolution_time / 1800, 2.0)  # Normalize to 30 min baseline
        efficiency = (1 - escalation_rate) * ai_accuracy * (1 / normalized_time)
        
        return min(efficiency, 1.0)
    
    def _analyze_quality_trends(self, learning_insights: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze quality trends over time"""
        if len(self.metrics_history) < 2:
            return {"trend": "insufficient_data"}
        
        # Compare recent metrics with historical average
        recent_metrics = self.metrics_history[-5:]  # Last 5 measurements
        historical_metrics = self.metrics_history[:-5] if len(self.metrics_history) > 5 else []
        
        if not historical_metrics:
            return {"trend": "establishing_baseline"}
        
        recent_accuracy = sum(m["ai_accuracy"] for m in recent_metrics) / len(recent_metrics)
        historical_accuracy = sum(m["ai_accuracy"] for m in historical_metrics) / len(historical_metrics)
        
        recent_satisfaction = sum(m["human_satisfaction"] for m in recent_metrics) / len(recent_metrics)
        historical_satisfaction = sum(m["human_satisfaction"] for m in historical_metrics) / len(historical_metrics)
        
        accuracy_trend = "improving" if recent_accuracy > historical_accuracy + 0.05 else "declining" if recent_accuracy < historical_accuracy - 0.05 else "stable"
        satisfaction_trend = "improving" if recent_satisfaction > historical_satisfaction + 0.2 else "declining" if recent_satisfaction < historical_satisfaction - 0.2 else "stable"
        
        return {
            "accuracy_trend": accuracy_trend,
            "satisfaction_trend": satisfaction_trend,
            "accuracy_change": recent_accuracy - historical_accuracy,
            "satisfaction_change": recent_satisfaction - historical_satisfaction
        }
    
    async def _check_alerts(self, metrics: Dict[str, Any]):
        """Check metrics against alert thresholds"""
        alerts = []
        
        # Check escalation rate
        if metrics["escalation_rate"] > self.alert_thresholds["escalation_rate"]:
            alerts.append({
                "type": "high_escalation_rate",
                "message": f"Escalation rate ({metrics['escalation_rate']:.2%}) exceeds threshold ({self.alert_thresholds['escalation_rate']:.2%})",
                "severity": "warning"
            })
        
        # Check response time
        if metrics["average_resolution_time"] > self.alert_thresholds["human_response_time"]:
            alerts.append({
                "type": "slow_response_time",
                "message": f"Average response time ({metrics['average_resolution_time']:.0f}s) exceeds threshold ({self.alert_thresholds['human_response_time']}s)",
                "severity": "warning"
            })
        
        # Check AI accuracy
        if len(self.metrics_history) > 1:
            previous_accuracy = self.metrics_history[-2]["ai_accuracy"]
            accuracy_drop = previous_accuracy - metrics["ai_accuracy"]
            
            if accuracy_drop > self.alert_thresholds["ai_accuracy_drop"]:
                alerts.append({
                    "type": "ai_accuracy_drop",
                    "message": f"AI accuracy dropped by {accuracy_drop:.2%}",
                    "severity": "critical"
                })
        
        # Check human satisfaction
        if metrics["human_satisfaction"] < self.alert_thresholds["human_satisfaction"]:
            alerts.append({
                "type": "low_satisfaction",
                "message": f"Human satisfaction ({metrics['human_satisfaction']:.1f}) below threshold ({self.alert_thresholds['human_satisfaction']})",
                "severity": "warning"
            })
        
        # Send alerts
        for alert in alerts:
            for handler in self.alert_handlers:
                try:
                    await handler(alert)
                except Exception as e:
                    logging.error(f"Error in alert handler: {e}")
    
    def generate_performance_report(self, days: int = 30) -> Dict[str, Any]:
        """Generate comprehensive performance report"""
        cutoff_date = datetime.now() - timedelta(days=days)
        recent_metrics = [m for m in self.metrics_history if m["timestamp"] > cutoff_date]
        
        if not recent_metrics:
            return {"error": "No data available for the specified period"}
        
        # Calculate summary statistics
        avg_escalation_rate = sum(m["escalation_rate"] for m in recent_metrics) / len(recent_metrics)
        avg_resolution_time = sum(m["average_resolution_time"] for m in recent_metrics) / len(recent_metrics)
        avg_ai_accuracy = sum(m["ai_accuracy"] for m in recent_metrics) / len(recent_metrics)
        avg_satisfaction = sum(m["human_satisfaction"] for m in recent_metrics) / len(recent_metrics)
        avg_efficiency = sum(m["system_efficiency"] for m in recent_metrics) / len(recent_metrics)
        
        # Identify trends
        first_half = recent_metrics[:len(recent_metrics)//2]
        second_half = recent_metrics[len(recent_metrics)//2:]
        
        trends = {}
        if first_half and second_half:
            for metric in ["escalation_rate", "ai_accuracy", "human_satisfaction", "system_efficiency"]:
                first_avg = sum(m[metric] for m in first_half) / len(first_half)
                second_avg = sum(m[metric] for m in second_half) / len(second_half)
                change = second_avg - first_avg
                trends[metric] = {
                    "change": change,
                    "direction": "improving" if change > 0.01 else "declining" if change < -0.01 else "stable"
                }
        
        return {
            "period": f"Last {days} days",
            "data_points": len(recent_metrics),
            "summary": {
                "average_escalation_rate": avg_escalation_rate,
                "average_resolution_time_seconds": avg_resolution_time,
                "average_ai_accuracy": avg_ai_accuracy,
                "average_human_satisfaction": avg_satisfaction,
                "average_system_efficiency": avg_efficiency
            },
            "trends": trends,
            "recommendations": self._generate_recommendations(avg_escalation_rate, avg_ai_accuracy, avg_satisfaction, avg_efficiency)
        }
    
    def _generate_recommendations(self, escalation_rate: float, ai_accuracy: float, 
                                satisfaction: float, efficiency: float) -> List[str]:
        """Generate recommendations based on performance metrics"""
        recommendations = []
        
        if escalation_rate > 0.4:
            recommendations.append("Consider improving AI model training or adjusting escalation thresholds")
        
        if ai_accuracy < 0.6:
            recommendations.append("Focus on collecting more human feedback to improve AI accuracy")
        
        if satisfaction < 3.5:
            recommendations.append("Review human interface design and workflow efficiency")
        
        if efficiency < 0.5:
            recommendations.append("Optimize the balance between AI automation and human oversight")
        
        if not recommendations:
            recommendations.append("System performance is within acceptable ranges. Continue monitoring.")
        
        return recommendations
```

## 🎯 Best Practices

### 1. **Design Principles**
- **Seamless Integration**: Make human-AI handoffs feel natural and efficient
- **Context Preservation**: Maintain full context across AI and human processing
- **Transparent Communication**: Clearly communicate AI confidence and limitations
- **Respect Human Time**: Only escalate when human expertise truly adds value
- **Continuous Learning**: Use every human interaction as a learning opportunity

### 2. **Escalation Strategy**
- **Smart Thresholds**: Set escalation thresholds based on risk, not just confidence
- **Context-Aware Rules**: Consider domain, user expertise, and situation complexity
- **Priority-Based Routing**: Route cases to the most appropriate human expert
- **Graceful Degradation**: Have fallback options when no human is available

### 3. **Human Experience**
- **Intuitive Interfaces**: Design interfaces that match human mental models
- **Relevant Information**: Provide exactly the information humans need to decide
- **Efficient Workflows**: Minimize clicks and cognitive load
- **Clear Expectations**: Set realistic expectations for response times and outcomes

### 4. **Learning and Adaptation**
- **Feedback Quality**: Encourage detailed, constructive feedback from humans
- **Pattern Recognition**: Identify and learn from recurring patterns in human corrections
- **Personalization**: Adapt to individual human preferences and expertise levels
- **Continuous Improvement**: Regularly update AI models based on human feedback

## ⚠️ Common Pitfalls

### 1. **Over-Escalation**
- **Problem**: Escalating too many cases to humans, overwhelming them
- **Solution**: Carefully tune escalation thresholds and improve AI confidence calibration

### 2. **Under-Escalation**
- **Problem**: Missing critical cases that require human oversight
- **Solution**: Implement comprehensive risk assessment and safety nets

### 3. **Poor Context Transfer**
- **Problem**: Humans lack sufficient context to make informed decisions
- **Solution**: Provide comprehensive, well-structured context information

### 4. **Feedback Loop Neglect**
- **Problem**: Not learning from human feedback effectively
- **Solution**: Implement systematic feedback collection and learning mechanisms

### 5. **Human Fatigue**
- **Problem**: Overloading human experts with too many decisions
- **Solution**: Balance workload, provide decision support tools, and rotate responsibilities

## 🔗 Integration with Other Patterns

### Multi-Agent Systems
- Use HITL for coordinating between multiple AI agents
- Human oversight for agent conflict resolution
- Collaborative decision-making across agent teams

### Memory Management
- Store human feedback and decisions in long-term memory
- Use human corrections to improve memory retrieval
- Learn human preferences for memory organization

### Exception Handling
- Escalate to humans when automated recovery fails
- Human guidance for handling novel error conditions
- Learning from human problem-solving approaches

## 📈 Success Metrics

### Effectiveness Metrics
- **Escalation Accuracy**: Percentage of escalations that truly needed human input
- **Decision Quality**: Quality of final decisions compared to AI-only decisions
- **Human Satisfaction**: Satisfaction scores from human experts
- **User Trust**: Trust levels in the overall system

### Efficiency Metrics
- **Response Time**: Average time from escalation to human response
- **Resolution Time**: Total time to resolve escalated cases
- **Human Utilization**: Optimal use of human expert time
- **Cost per Decision**: Total cost including human time

### Learning Metrics
- **AI Improvement Rate**: Rate of AI accuracy improvement from human feedback
- **Feedback Quality**: Quality and usefulness of human feedback
- **Pattern Recognition**: Success in identifying and learning from patterns
- **Adaptation Speed**: How quickly the system adapts to new domains or requirements

## 📚 Chapter Summary

Human-in-the-Loop is a critical pattern for building trustworthy, reliable, and continuously improving AI systems. By thoughtfully combining human expertise with AI capabilities, we can create systems that are more accurate, safer, and better aligned with human values and preferences.

Key takeaways from this chapter:

1. **Strategic Escalation**: Design intelligent escalation mechanisms that know when human input is truly valuable
2. **Seamless Collaboration**: Create smooth workflows that leverage the strengths of both humans and AI
3. **Continuous Learning**: Use every human interaction as an opportunity to improve the AI system
4. **Trust and Transparency**: Build systems that humans can understand, trust, and effectively collaborate with
5. **Efficiency Optimization**: Balance the benefits of human oversight with the costs and time requirements

### Next Steps

1. **Practice Implementation**: Build a simple HITL system for a domain you're familiar with
2. **Experiment with Escalation Rules**: Try different escalation triggers and thresholds
3. **Design Human Interfaces**: Create intuitive interfaces for human experts in your domain
4. **Implement Learning Loops**: Build systems that learn and adapt from human feedback
5. **Advance to Chapter 14**: Explore Knowledge Retrieval and RAG patterns

### Practice Exercise

Build a content moderation system that uses AI for initial screening but escalates problematic content to human moderators. Your system should:

**Requirements:**
1. Implement intelligent escalation based on content risk and AI confidence
2. Create different interfaces for different types of human moderators
3. Learn from human moderation decisions to improve AI accuracy
4. Track and optimize the balance between automation and human oversight

**Success Criteria:**
- Escalation rate between 5-15% of total content
- Human moderator satisfaction score above 4.0/5.0
- AI accuracy improvement of at least 10% over 100 feedback cycles
- Average human response time under 30 minutes for high-priority cases