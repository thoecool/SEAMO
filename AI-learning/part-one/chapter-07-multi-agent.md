# Chapter 7: Multi-Agent

**Pages:** 16  
**Complexity:** Advanced  
**Prerequisites:** Understanding of agent communication, coordination, and distributed systems

## 🎯 Learning Objectives

By the end of this chapter, you will:
- Understand multi-agent system architectures and coordination patterns
- Implement agent communication protocols and message passing
- Design collaborative problem-solving systems with multiple agents
- Build systems that can handle agent coordination, negotiation, and conflict resolution

## 📖 What is Multi-Agent?

Multi-Agent is an agentic design pattern that involves multiple autonomous agents working together to solve complex problems that are beyond the capability of a single agent. It encompasses coordination, communication, collaboration, and sometimes competition between agents.

### Key Characteristics:
- **Distributed Problem Solving**: Breaking problems across multiple agents
- **Agent Communication**: Structured message passing between agents
- **Coordination Mechanisms**: Ensuring agents work together effectively
- **Emergent Behavior**: System-level behavior emerging from agent interactions

## 🔧 Core Implementation Patterns

### 1. Basic Multi-Agent Framework
```python
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum
import asyncio
import json
import time
import uuid
from abc import ABC, abstractmethod

class MessageType(Enum):
    REQUEST = "request"
    RESPONSE = "response"
    INFORM = "inform"
    QUERY = "query"
    PROPOSE = "propose"
    ACCEPT = "accept"
    REJECT = "reject"
    CONFIRM = "confirm"
    CANCEL = "cancel"

@dataclass
class Message:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    sender_id: str = ""
    receiver_id: str = ""
    message_type: MessageType = MessageType.INFORM
    content: Dict[str, Any] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)
    reply_to: Optional[str] = None
    conversation_id: Optional[str] = None
    priority: int = 1
    expires_at: Optional[float] = None
    
    def is_expired(self) -> bool:
        """Check if message has expired"""
        return self.expires_at is not None and time.time() > self.expires_at
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert message to dictionary for serialization"""
        return {
            'id': self.id,
            'sender_id': self.sender_id,
            'receiver_id': self.receiver_id,
            'message_type': self.message_type.value,
            'content': self.content,
            'timestamp': self.timestamp,
            'reply_to': self.reply_to,
            'conversation_id': self.conversation_id,
            'priority': self.priority,
            'expires_at': self.expires_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Message':
        """Create message from dictionary"""
        return cls(
            id=data['id'],
            sender_id=data['sender_id'],
            receiver_id=data['receiver_id'],
            message_type=MessageType(data['message_type']),
            content=data['content'],
            timestamp=data['timestamp'],
            reply_to=data.get('reply_to'),
            conversation_id=data.get('conversation_id'),
            priority=data.get('priority', 1),
            expires_at=data.get('expires_at')
        )

class MessageBus:
    """Central message bus for agent communication"""
    
    def __init__(self):
        self.agents: Dict[str, 'Agent'] = {}
        self.message_queue: List[Message] = []
        self.message_history: List[Message] = []
        self.running = False
        self.delivery_delay = 0.01  # Simulate network delay
    
    def register_agent(self, agent: 'Agent'):
        """Register an agent with the message bus"""
        self.agents[agent.agent_id] = agent
        agent.set_message_bus(self)
    
    def unregister_agent(self, agent_id: str):
        """Unregister an agent from the message bus"""
        if agent_id in self.agents:
            del self.agents[agent_id]
    
    async def send_message(self, message: Message) -> bool:
        """Send a message to the target agent"""
        if message.is_expired():
            return False
        
        if message.receiver_id not in self.agents:
            return False
        
        # Add to message history
        self.message_history.append(message)
        
        # Simulate network delay
        await asyncio.sleep(self.delivery_delay)
        
        # Deliver message to target agent
        target_agent = self.agents[message.receiver_id]
        await target_agent.receive_message(message)
        
        return True
    
    async def broadcast_message(self, message: Message, exclude_sender: bool = True) -> int:
        """Broadcast a message to all agents"""
        delivered_count = 0
        
        for agent_id, agent in self.agents.items():
            if exclude_sender and agent_id == message.sender_id:
                continue
            
            # Create a copy of the message for each recipient
            broadcast_message = Message(
                id=str(uuid.uuid4()),
                sender_id=message.sender_id,
                receiver_id=agent_id,
                message_type=message.message_type,
                content=message.content.copy(),
                timestamp=message.timestamp,
                reply_to=message.reply_to,
                conversation_id=message.conversation_id,
                priority=message.priority,
                expires_at=message.expires_at
            )
            
            if await self.send_message(broadcast_message):
                delivered_count += 1
        
        return delivered_count
    
    def get_message_history(self, agent_id: Optional[str] = None, 
                          conversation_id: Optional[str] = None) -> List[Message]:
        """Get message history with optional filtering"""
        filtered_messages = self.message_history
        
        if agent_id:
            filtered_messages = [
                msg for msg in filtered_messages 
                if msg.sender_id == agent_id or msg.receiver_id == agent_id
            ]
        
        if conversation_id:
            filtered_messages = [
                msg for msg in filtered_messages 
                if msg.conversation_id == conversation_id
            ]
        
        return filtered_messages

class Agent(ABC):
    """Base class for all agents in the multi-agent system"""
    
    def __init__(self, agent_id: str, name: str = ""):
        self.agent_id = agent_id
        self.name = name or agent_id
        self.message_bus: Optional[MessageBus] = None
        self.inbox: List[Message] = []
        self.capabilities: List[str] = []
        self.status = "idle"
        self.current_tasks: List[Dict[str, Any]] = []
        self.performance_metrics = {
            'messages_sent': 0,
            'messages_received': 0,
            'tasks_completed': 0,
            'collaborations': 0
        }
    
    def set_message_bus(self, message_bus: MessageBus):
        """Set the message bus for communication"""
        self.message_bus = message_bus
    
    async def send_message(self, message: Message) -> bool:
        """Send a message through the message bus"""
        if not self.message_bus:
            return False
        
        message.sender_id = self.agent_id
        self.performance_metrics['messages_sent'] += 1
        
        return await self.message_bus.send_message(message)
    
    async def broadcast_message(self, message: Message) -> int:
        """Broadcast a message to all agents"""
        if not self.message_bus:
            return 0
        
        message.sender_id = self.agent_id
        self.performance_metrics['messages_sent'] += 1
        
        return await self.message_bus.broadcast_message(message)
    
    async def receive_message(self, message: Message):
        """Receive a message from another agent"""
        self.inbox.append(message)
        self.performance_metrics['messages_received'] += 1
        await self.process_message(message)
    
    @abstractmethod
    async def process_message(self, message: Message):
        """Process an incoming message - must be implemented by subclasses"""
        pass
    
    @abstractmethod
    async def execute_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a task - must be implemented by subclasses"""
        pass
    
    def add_capability(self, capability: str):
        """Add a capability to this agent"""
        if capability not in self.capabilities:
            self.capabilities.append(capability)
    
    def has_capability(self, capability: str) -> bool:
        """Check if agent has a specific capability"""
        return capability in self.capabilities
    
    def get_status(self) -> Dict[str, Any]:
        """Get current agent status"""
        return {
            'agent_id': self.agent_id,
            'name': self.name,
            'status': self.status,
            'capabilities': self.capabilities,
            'current_tasks': len(self.current_tasks),
            'inbox_size': len(self.inbox),
            'performance_metrics': self.performance_metrics
        }

# Specialized Agent Types
class TaskAgent(Agent):
    """Agent specialized for task execution"""
    
    def __init__(self, agent_id: str, name: str = "", specialization: str = ""):
        super().__init__(agent_id, name)
        self.specialization = specialization
        self.task_queue: List[Dict[str, Any]] = []
        self.max_concurrent_tasks = 3
    
    async def process_message(self, message: Message):
        """Process incoming messages"""
        if message.message_type == MessageType.REQUEST:
            await self._handle_task_request(message)
        elif message.message_type == MessageType.QUERY:
            await self._handle_capability_query(message)
        elif message.message_type == MessageType.CANCEL:
            await self._handle_task_cancellation(message)
    
    async def _handle_task_request(self, message: Message):
        """Handle task execution requests"""
        task_data = message.content.get('task', {})
        required_capability = task_data.get('required_capability')
        
        if required_capability and not self.has_capability(required_capability):
            # Send rejection
            response = Message(
                receiver_id=message.sender_id,
                message_type=MessageType.REJECT,
                content={
                    'reason': f'Missing required capability: {required_capability}',
                    'available_capabilities': self.capabilities
                },
                reply_to=message.id,
                conversation_id=message.conversation_id
            )
            await self.send_message(response)
            return
        
        if len(self.current_tasks) >= self.max_concurrent_tasks:
            # Send rejection due to capacity
            response = Message(
                receiver_id=message.sender_id,
                message_type=MessageType.REJECT,
                content={
                    'reason': 'Agent at maximum capacity',
                    'current_load': len(self.current_tasks),
                    'max_capacity': self.max_concurrent_tasks
                },
                reply_to=message.id,
                conversation_id=message.conversation_id
            )
            await self.send_message(response)
            return
        
        # Accept the task
        task_id = str(uuid.uuid4())
        task = {
            'id': task_id,
            'data': task_data,
            'requester': message.sender_id,
            'message_id': message.id,
            'conversation_id': message.conversation_id,
            'start_time': time.time()
        }
        
        self.current_tasks.append(task)
        
        # Send acceptance
        response = Message(
            receiver_id=message.sender_id,
            message_type=MessageType.ACCEPT,
            content={
                'task_id': task_id,
                'estimated_completion_time': task_data.get('estimated_duration', 5.0)
            },
            reply_to=message.id,
            conversation_id=message.conversation_id
        )
        await self.send_message(response)
        
        # Execute the task
        asyncio.create_task(self._execute_task_async(task))
    
    async def _handle_capability_query(self, message: Message):
        """Handle capability queries from other agents"""
        response = Message(
            receiver_id=message.sender_id,
            message_type=MessageType.RESPONSE,
            content={
                'capabilities': self.capabilities,
                'specialization': self.specialization,
                'current_load': len(self.current_tasks),
                'max_capacity': self.max_concurrent_tasks,
                'availability': len(self.current_tasks) < self.max_concurrent_tasks
            },
            reply_to=message.id,
            conversation_id=message.conversation_id
        )
        await self.send_message(response)
    
    async def _handle_task_cancellation(self, message: Message):
        """Handle task cancellation requests"""
        task_id = message.content.get('task_id')
        
        # Find and remove the task
        for i, task in enumerate(self.current_tasks):
            if task['id'] == task_id and task['requester'] == message.sender_id:
                self.current_tasks.pop(i)
                
                # Send confirmation
                response = Message(
                    receiver_id=message.sender_id,
                    message_type=MessageType.CONFIRM,
                    content={'task_id': task_id, 'status': 'cancelled'},
                    reply_to=message.id,
                    conversation_id=message.conversation_id
                )
                await self.send_message(response)
                return
        
        # Task not found
        response = Message(
            receiver_id=message.sender_id,
            message_type=MessageType.REJECT,
            content={'reason': f'Task {task_id} not found or not owned by requester'},
            reply_to=message.id,
            conversation_id=message.conversation_id
        )
        await self.send_message(response)
    
    async def _execute_task_async(self, task: Dict[str, Any]):
        """Execute a task asynchronously"""
        try:
            self.status = "working"
            result = await self.execute_task(task['data'])
            
            # Send completion notification
            completion_message = Message(
                receiver_id=task['requester'],
                message_type=MessageType.INFORM,
                content={
                    'task_id': task['id'],
                    'status': 'completed',
                    'result': result,
                    'execution_time': time.time() - task['start_time']
                },
                conversation_id=task['conversation_id']
            )
            await self.send_message(completion_message)
            
            self.performance_metrics['tasks_completed'] += 1
            
        except Exception as e:
            # Send error notification
            error_message = Message(
                receiver_id=task['requester'],
                message_type=MessageType.INFORM,
                content={
                    'task_id': task['id'],
                    'status': 'failed',
                    'error': str(e),
                    'execution_time': time.time() - task['start_time']
                },
                conversation_id=task['conversation_id']
            )
            await self.send_message(error_message)
        
        finally:
            # Remove task from current tasks
            self.current_tasks = [t for t in self.current_tasks if t['id'] != task['id']]
            self.status = "idle" if not self.current_tasks else "working"
    
    async def execute_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a specific task - can be overridden by subclasses"""
        # Simulate task execution
        execution_time = task.get('duration', 2.0)
        await asyncio.sleep(execution_time)
        
        return {
            'success': True,
            'result': f'Task completed by {self.name}',
            'execution_time': execution_time
        }

class CoordinatorAgent(Agent):
    """Agent specialized for coordinating other agents"""
    
    def __init__(self, agent_id: str, name: str = ""):
        super().__init__(agent_id, name)
        self.managed_agents: List[str] = []
        self.active_workflows: Dict[str, Dict[str, Any]] = {}
        self.agent_capabilities: Dict[str, List[str]] = {}
    
    async def process_message(self, message: Message):
        """Process incoming messages"""
        if message.message_type == MessageType.REQUEST:
            await self._handle_workflow_request(message)
        elif message.message_type == MessageType.RESPONSE:
            await self._handle_agent_response(message)
        elif message.message_type == MessageType.INFORM:
            await self._handle_status_update(message)
    
    async def _handle_workflow_request(self, message: Message):
        """Handle workflow execution requests"""
        workflow_data = message.content.get('workflow', {})
        workflow_id = str(uuid.uuid4())
        
        # Create workflow tracking
        self.active_workflows[workflow_id] = {
            'id': workflow_id,
            'requester': message.sender_id,
            'workflow_data': workflow_data,
            'tasks': workflow_data.get('tasks', []),
            'status': 'planning',
            'start_time': time.time(),
            'assigned_agents': {},
            'completed_tasks': [],
            'failed_tasks': []
        }
        
        # Start workflow execution
        asyncio.create_task(self._execute_workflow(workflow_id))
        
        # Send acknowledgment
        response = Message(
            receiver_id=message.sender_id,
            message_type=MessageType.ACCEPT,
            content={
                'workflow_id': workflow_id,
                'status': 'accepted',
                'estimated_tasks': len(workflow_data.get('tasks', []))
            },
            reply_to=message.id,
            conversation_id=message.conversation_id
        )
        await self.send_message(response)
    
    async def _execute_workflow(self, workflow_id: str):
        """Execute a workflow by coordinating multiple agents"""
        workflow = self.active_workflows[workflow_id]
        workflow['status'] = 'executing'
        
        try:
            # Discover available agents
            await self._discover_agents()
            
            # Assign tasks to agents
            for task in workflow['tasks']:
                suitable_agent = await self._find_suitable_agent(task)
                
                if suitable_agent:
                    # Assign task to agent
                    task_message = Message(
                        receiver_id=suitable_agent,
                        message_type=MessageType.REQUEST,
                        content={'task': task},
                        conversation_id=workflow_id
                    )
                    
                    await self.send_message(task_message)
                    workflow['assigned_agents'][task['id']] = suitable_agent
                else:
                    # No suitable agent found
                    workflow['failed_tasks'].append({
                        'task': task,
                        'reason': 'No suitable agent available'
                    })
            
            # Wait for task completions (simplified)
            # In a real implementation, this would be more sophisticated
            await asyncio.sleep(10)  # Wait for tasks to complete
            
            # Check workflow completion
            if len(workflow['completed_tasks']) == len(workflow['tasks']):
                workflow['status'] = 'completed'
            else:
                workflow['status'] = 'partially_completed'
            
            # Notify requester
            completion_message = Message(
                receiver_id=workflow['requester'],
                message_type=MessageType.INFORM,
                content={
                    'workflow_id': workflow_id,
                    'status': workflow['status'],
                    'completed_tasks': len(workflow['completed_tasks']),
                    'failed_tasks': len(workflow['failed_tasks']),
                    'execution_time': time.time() - workflow['start_time']
                }
            )
            await self.send_message(completion_message)
            
        except Exception as e:
            workflow['status'] = 'failed'
            workflow['error'] = str(e)
            
            # Notify requester of failure
            error_message = Message(
                receiver_id=workflow['requester'],
                message_type=MessageType.INFORM,
                content={
                    'workflow_id': workflow_id,
                    'status': 'failed',
                    'error': str(e)
                }
            )
            await self.send_message(error_message)
    
    async def _discover_agents(self):
        """Discover available agents and their capabilities"""
        if not self.message_bus:
            return
        
        # Query all agents for their capabilities
        discovery_message = Message(
            receiver_id="",  # Will be set during broadcast
            message_type=MessageType.QUERY,
            content={'query_type': 'capabilities'}
        )
        
        await self.broadcast_message(discovery_message)
        
        # Wait for responses (simplified)
        await asyncio.sleep(1)
    
    async def _find_suitable_agent(self, task: Dict[str, Any]) -> Optional[str]:
        """Find the most suitable agent for a task"""
        required_capability = task.get('required_capability')
        
        if not required_capability:
            # Return any available agent
            if self.message_bus:
                for agent_id in self.message_bus.agents.keys():
                    if agent_id != self.agent_id:
                        return agent_id
        
        # Find agent with required capability
        for agent_id, capabilities in self.agent_capabilities.items():
            if required_capability in capabilities:
                return agent_id
        
        return None
    
    async def _handle_agent_response(self, message: Message):
        """Handle responses from other agents"""
        if message.content.get('capabilities'):
            # Update agent capabilities
            self.agent_capabilities[message.sender_id] = message.content['capabilities']
    
    async def _handle_status_update(self, message: Message):
        """Handle status updates from agents"""
        task_id = message.content.get('task_id')
        status = message.content.get('status')
        
        if task_id and status:
            # Find the workflow this task belongs to
            for workflow_id, workflow in self.active_workflows.items():
                if task_id in workflow['assigned_agents']:
                    if status == 'completed':
                        workflow['completed_tasks'].append({
                            'task_id': task_id,
                            'result': message.content.get('result'),
                            'execution_time': message.content.get('execution_time')
                        })
                    elif status == 'failed':
                        workflow['failed_tasks'].append({
                            'task_id': task_id,
                            'error': message.content.get('error')
                        })
                    break
    
    async def execute_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Coordinators don't execute tasks directly"""
        return {'success': False, 'reason': 'Coordinators delegate tasks to other agents'}
```

### 2. Auction-Based Task Allocation
```python
class AuctionAgent(Agent):
    """Agent that participates in auctions for task allocation"""
    
    def __init__(self, agent_id: str, name: str = ""):
        super().__init__(agent_id, name)
        self.active_auctions: Dict[str, Dict[str, Any]] = {}
        self.bid_strategy = "cost_based"  # cost_based, capability_based, load_based
        self.base_cost_per_unit = 1.0
        self.current_load_factor = 1.0
    
    async def process_message(self, message: Message):
        """Process auction-related messages"""
        if message.message_type == MessageType.REQUEST and message.content.get('auction_type'):
            await self._handle_auction_announcement(message)
        elif message.message_type == MessageType.INFORM and message.content.get('auction_result'):
            await self._handle_auction_result(message)
    
    async def _handle_auction_announcement(self, message: Message):
        """Handle auction announcements"""
        auction_data = message.content
        auction_id = auction_data.get('auction_id')
        task_data = auction_data.get('task')
        deadline = auction_data.get('bid_deadline')
        
        if not all([auction_id, task_data, deadline]):
            return
        
        # Store auction information
        self.active_auctions[auction_id] = {
            'auction_id': auction_id,
            'auctioneer': message.sender_id,
            'task': task_data,
            'deadline': deadline,
            'conversation_id': message.conversation_id
        }
        
        # Calculate bid
        bid = await self._calculate_bid(task_data)
        
        if bid is not None:
            # Submit bid
            bid_message = Message(
                receiver_id=message.sender_id,
                message_type=MessageType.PROPOSE,
                content={
                    'auction_id': auction_id,
                    'bid_amount': bid['amount'],
                    'estimated_completion_time': bid['completion_time'],
                    'quality_score': bid['quality_score'],
                    'additional_info': bid.get('additional_info', {})
                },
                conversation_id=message.conversation_id
            )
            
            await self.send_message(bid_message)
    
    async def _calculate_bid(self, task_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Calculate bid for a task based on strategy"""
        required_capability = task_data.get('required_capability')
        
        # Check if we can handle this task
        if required_capability and not self.has_capability(required_capability):
            return None
        
        # Check current load
        if len(self.current_tasks) >= 5:  # Max capacity
            return None
        
        task_complexity = task_data.get('complexity', 1.0)
        task_duration = task_data.get('estimated_duration', 1.0)
        
        if self.bid_strategy == "cost_based":
            # Bid based on cost
            base_cost = self.base_cost_per_unit * task_duration * task_complexity
            load_multiplier = 1.0 + (len(self.current_tasks) * 0.2)
            bid_amount = base_cost * load_multiplier
            
        elif self.bid_strategy == "capability_based":
            # Bid based on capability match
            capability_match = 1.0
            if required_capability in self.capabilities:
                capability_match = 0.8  # Lower bid for better match
            
            bid_amount = self.base_cost_per_unit * task_duration * capability_match
            
        else:  # load_based
            # Bid based on current load
            load_factor = len(self.current_tasks) / 5.0  # Normalize to max capacity
            bid_amount = self.base_cost_per_unit * task_duration * (1.0 + load_factor)
        
        # Calculate quality score based on capabilities and experience
        quality_score = 0.8  # Base quality
        if required_capability in self.capabilities:
            quality_score = 0.95
        
        # Adjust for current load
        if len(self.current_tasks) == 0:
            quality_score += 0.05  # Bonus for being available
        
        return {
            'amount': round(bid_amount, 2),
            'completion_time': task_duration * (1.0 + len(self.current_tasks) * 0.1),
            'quality_score': min(quality_score, 1.0),
            'additional_info': {
                'current_load': len(self.current_tasks),
                'specialization': getattr(self, 'specialization', 'general')
            }
        }
    
    async def _handle_auction_result(self, message: Message):
        """Handle auction results"""
        auction_result = message.content.get('auction_result')
        auction_id = message.content.get('auction_id')
        
        if auction_id in self.active_auctions:
            auction = self.active_auctions[auction_id]
            
            if auction_result.get('winner') == self.agent_id:
                # We won the auction
                task_data = auction['task']
                
                # Add task to our queue
                task = {
                    'id': str(uuid.uuid4()),
                    'data': task_data,
                    'requester': auction['auctioneer'],
                    'auction_id': auction_id,
                    'start_time': time.time()
                }
                
                self.current_tasks.append(task)
                
                # Send acceptance
                acceptance_message = Message(
                    receiver_id=auction['auctioneer'],
                    message_type=MessageType.ACCEPT,
                    content={
                        'auction_id': auction_id,
                        'task_id': task['id']
                    },
                    conversation_id=auction['conversation_id']
                )
                
                await self.send_message(acceptance_message)
                
                # Execute the task
                asyncio.create_task(self._execute_auction_task(task))
            
            # Remove auction from active auctions
            del self.active_auctions[auction_id]
    
    async def _execute_auction_task(self, task: Dict[str, Any]):
        """Execute a task won through auction"""
        try:
            result = await self.execute_task(task['data'])
            
            # Send completion notification
            completion_message = Message(
                receiver_id=task['requester'],
                message_type=MessageType.INFORM,
                content={
                    'auction_id': task['auction_id'],
                    'task_id': task['id'],
                    'status': 'completed',
                    'result': result,
                    'execution_time': time.time() - task['start_time']
                }
            )
            await self.send_message(completion_message)
            
        except Exception as e:
            # Send error notification
            error_message = Message(
                receiver_id=task['requester'],
                message_type=MessageType.INFORM,
                content={
                    'auction_id': task['auction_id'],
                    'task_id': task['id'],
                    'status': 'failed',
                    'error': str(e)
                }
            )
            await self.send_message(error_message)
        
        finally:
            # Remove task from current tasks
            self.current_tasks = [t for t in self.current_tasks if t['id'] != task['id']]
    
    async def execute_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a task - can be overridden by subclasses"""
        # Simulate task execution
        execution_time = task.get('duration', 2.0)
        await asyncio.sleep(execution_time)
        
        return {
            'success': True,
            'result': f'Auction task completed by {self.name}',
            'execution_time': execution_time
        }

class AuctioneerAgent(Agent):
    """Agent that conducts auctions for task allocation"""
    
    def __init__(self, agent_id: str, name: str = ""):
        super().__init__(agent_id, name)
        self.active_auctions: Dict[str, Dict[str, Any]] = {}
        self.auction_history: List[Dict[str, Any]] = []
    
    async def conduct_auction(self, task: Dict[str, Any], 
                            bid_duration: float = 5.0) -> Dict[str, Any]:
        """Conduct an auction for task allocation"""
        auction_id = str(uuid.uuid4())
        conversation_id = str(uuid.uuid4())
        
        # Create auction record
        auction = {
            'auction_id': auction_id,
            'task': task,
            'start_time': time.time(),
            'bid_deadline': time.time() + bid_duration,
            'bids': [],
            'status': 'active',
            'conversation_id': conversation_id
        }
        
        self.active_auctions[auction_id] = auction
        
        # Announce auction
        auction_announcement = Message(
            receiver_id="",  # Will be broadcast
            message_type=MessageType.REQUEST,
            content={
                'auction_type': 'task_allocation',
                'auction_id': auction_id,
                'task': task,
                'bid_deadline': auction['bid_deadline']
            },
            conversation_id=conversation_id
        )
        
        await self.broadcast_message(auction_announcement)
        
        # Wait for bids
        await asyncio.sleep(bid_duration)
        
        # Evaluate bids and select winner
        winner = await self._evaluate_bids(auction_id)
        
        # Announce results
        result_message = Message(
            receiver_id="",  # Will be broadcast
            message_type=MessageType.INFORM,
            content={
                'auction_result': {
                    'auction_id': auction_id,
                    'winner': winner['agent_id'] if winner else None,
                    'winning_bid': winner if winner else None,
                    'total_bids': len(auction['bids'])
                },
                'auction_id': auction_id
            },
            conversation_id=conversation_id
        )
        
        await self.broadcast_message(result_message)
        
        # Move auction to history
        auction['status'] = 'completed'
        auction['winner'] = winner
        auction['end_time'] = time.time()
        self.auction_history.append(auction)
        del self.active_auctions[auction_id]
        
        return {
            'auction_id': auction_id,
            'winner': winner,
            'total_bids': len(auction['bids']),
            'duration': auction['end_time'] - auction['start_time']
        }
    
    async def process_message(self, message: Message):
        """Process bid messages"""
        if message.message_type == MessageType.PROPOSE:
            await self._handle_bid(message)
    
    async def _handle_bid(self, message: Message):
        """Handle incoming bids"""
        auction_id = message.content.get('auction_id')
        
        if auction_id not in self.active_auctions:
            return
        
        auction = self.active_auctions[auction_id]
        
        # Check if auction is still active
        if time.time() > auction['bid_deadline']:
            return
        
        # Record the bid
        bid = {
            'agent_id': message.sender_id,
            'bid_amount': message.content.get('bid_amount'),
            'estimated_completion_time': message.content.get('estimated_completion_time'),
            'quality_score': message.content.get('quality_score', 0.5),
            'additional_info': message.content.get('additional_info', {}),
            'timestamp': message.timestamp
        }
        
        auction['bids'].append(bid)
    
    async def _evaluate_bids(self, auction_id: str) -> Optional[Dict[str, Any]]:
        """Evaluate bids and select winner"""
        auction = self.active_auctions[auction_id]
        bids = auction['bids']
        
        if not bids:
            return None
        
        # Multi-criteria evaluation
        # Normalize scores
        if len(bids) == 1:
            return bids[0]
        
        # Calculate composite scores
        for bid in bids:
            # Lower cost is better (invert for scoring)
            cost_score = 1.0 / (1.0 + bid['bid_amount'])
            
            # Lower completion time is better (invert for scoring)
            time_score = 1.0 / (1.0 + bid['estimated_completion_time'])
            
            # Higher quality is better
            quality_score = bid['quality_score']
            
            # Weighted composite score
            bid['composite_score'] = (
                cost_score * 0.4 +
                time_score * 0.3 +
                quality_score * 0.3
            )
        
        # Select bid with highest composite score
        winner = max(bids, key=lambda b: b['composite_score'])
        return winner
    
    async def execute_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Auctioneers don't execute tasks directly"""
        return {'success': False, 'reason': 'Auctioneers delegate tasks through auctions'}
```

### 3. Consensus and Voting Mechanisms
```python
class VotingAgent(Agent):
    """Agent that participates in voting and consensus mechanisms"""
    
    def __init__(self, agent_id: str, name: str = ""):
        super().__init__(agent_id, name)
        self.active_votes: Dict[str, Dict[str, Any]] = {}
        self.voting_history: List[Dict[str, Any]] = []
        self.reputation_score = 1.0
    
    async def process_message(self, message: Message):
        """Process voting-related messages"""
        if message.message_type == MessageType.REQUEST and message.content.get('vote_type'):
            await self._handle_vote_request(message)
        elif message.message_type == MessageType.INFORM and message.content.get('vote_result'):
            await self._handle_vote_result(message)
    
    async def _handle_vote_request(self, message: Message):
        """Handle voting requests"""
        vote_data = message.content
        vote_id = vote_data.get('vote_id')
        proposal = vote_data.get('proposal')
        deadline = vote_data.get('vote_deadline')
        
        if not all([vote_id, proposal, deadline]):
            return
        
        # Store vote information
        self.active_votes[vote_id] = {
            'vote_id': vote_id,
            'proposer': message.sender_id,
            'proposal': proposal,
            'deadline': deadline,
            'conversation_id': message.conversation_id
        }
        
        # Make voting decision
        vote_decision = await self._make_vote_decision(proposal)
        
        if vote_decision is not None:
            # Submit vote
            vote_message = Message(
                receiver_id=message.sender_id,
                message_type=MessageType.RESPONSE,
                content={
                    'vote_id': vote_id,
                    'vote': vote_decision['vote'],
                    'confidence': vote_decision['confidence'],
                    'reasoning': vote_decision.get('reasoning', ''),
                    'voter_reputation': self.reputation_score
                },
                conversation_id=message.conversation_id
            )
            
            await self.send_message(vote_message)
    
    async def _make_vote_decision(self, proposal: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Make a voting decision based on proposal"""
        proposal_type = proposal.get('type')
        
        if proposal_type == 'resource_allocation':
            return await self._vote_on_resource_allocation(proposal)
        elif proposal_type == 'policy_change':
            return await self._vote_on_policy_change(proposal)
        elif proposal_type == 'agent_admission':
            return await self._vote_on_agent_admission(proposal)
        else:
            # Default voting logic
            return {
                'vote': 'abstain',
                'confidence': 0.5,
                'reasoning': f'Unknown proposal type: {proposal_type}'
            }
    
    async def _vote_on_resource_allocation(self, proposal: Dict[str, Any]) -> Dict[str, Any]:
        """Vote on resource allocation proposals"""
        requested_resources = proposal.get('resources', {})
        requesting_agent = proposal.get('requesting_agent')
        justification = proposal.get('justification', '')
        
        # Simple voting logic based on resource availability and justification
        total_requested = sum(requested_resources.values())
        
        if total_requested > 100:  # Arbitrary threshold
            return {
                'vote': 'no',
                'confidence': 0.8,
                'reasoning': 'Requested resources exceed reasonable threshold'
            }
        
        if 'urgent' in justification.lower():
            return {
                'vote': 'yes',
                'confidence': 0.7,
                'reasoning': 'Urgent request justified'
            }
        
        return {
            'vote': 'yes',
            'confidence': 0.6,
            'reasoning': 'Resource request appears reasonable'
        }
    
    async def _vote_on_policy_change(self, proposal: Dict[str, Any]) -> Dict[str, Any]:
        """Vote on policy change proposals"""
        policy_change = proposal.get('change')
        impact_assessment = proposal.get('impact', {})
        
        # Evaluate based on potential impact
        positive_impact = impact_assessment.get('positive_effects', [])
        negative_impact = impact_assessment.get('negative_effects', [])
        
        if len(positive_impact) > len(negative_impact):
            return {
                'vote': 'yes',
                'confidence': 0.7,
                'reasoning': 'Positive effects outweigh negative effects'
            }
        elif len(negative_impact) > len(positive_impact):
            return {
                'vote': 'no',
                'confidence': 0.7,
                'reasoning': 'Negative effects outweigh positive effects'
            }
        else:
            return {
                'vote': 'abstain',
                'confidence': 0.5,
                'reasoning': 'Unclear impact assessment'
            }
    
    async def _vote_on_agent_admission(self, proposal: Dict[str, Any]) -> Dict[str, Any]:
        """Vote on new agent admission"""
        candidate_agent = proposal.get('candidate')
        capabilities = candidate_agent.get('capabilities', [])
        reputation = candidate_agent.get('reputation', 0.5)
        
        # Vote based on capabilities and reputation
        if reputation > 0.8 and len(capabilities) > 3:
            return {
                'vote': 'yes',
                'confidence': 0.9,
                'reasoning': 'High reputation and strong capabilities'
            }
        elif reputation < 0.3:
            return {
                'vote': 'no',
                'confidence': 0.8,
                'reasoning': 'Low reputation score'
            }
        else:
            return {
                'vote': 'yes',
                'confidence': 0.6,
                'reasoning': 'Acceptable candidate'
            }
    
    async def _handle_vote_result(self, message: Message):
        """Handle voting results"""
        vote_result = message.content.get('vote_result')
        vote_id = message.content.get('vote_id')
        
        if vote_id in self.active_votes:
            vote_info = self.active_votes[vote_id]
            
            # Record in history
            self.voting_history.append({
                'vote_id': vote_id,
                'proposal': vote_info['proposal'],
                'result': vote_result,
                'timestamp': time.time()
            })
            
            # Update reputation based on voting outcome
            if vote_result.get('outcome') == 'passed':
                # Increase reputation if voted with majority
                my_vote = vote_result.get('votes', {}).get(self.agent_id, {}).get('vote')
                if my_vote == 'yes':
                    self.reputation_score = min(1.0, self.reputation_score + 0.01)
            
            del self.active_votes[vote_id]
    
    async def execute_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a task"""
        # Simulate task execution
        execution_time = task.get('duration', 2.0)
        await asyncio.sleep(execution_time)
        
        return {
            'success': True,
            'result': f'Voting task completed by {self.name}',
            'execution_time': execution_time
        }

class ConsensusCoordinator(Agent):
    """Agent that coordinates consensus and voting processes"""
    
    def __init__(self, agent_id: str, name: str = ""):
        super().__init__(agent_id, name)
        self.active_consensus_processes: Dict[str, Dict[str, Any]] = {}
        self.consensus_history: List[Dict[str, Any]] = []
        self.voting_threshold = 0.6  # 60% agreement required
    
    async def initiate_consensus(self, proposal: Dict[str, Any], 
                               voting_duration: float = 10.0) -> Dict[str, Any]:
        """Initiate a consensus process"""
        vote_id = str(uuid.uuid4())
        conversation_id = str(uuid.uuid4())
        
        # Create consensus record
        consensus = {
            'vote_id': vote_id,
            'proposal': proposal,
            'start_time': time.time(),
            'vote_deadline': time.time() + voting_duration,
            'votes': {},
            'status': 'active',
            'conversation_id': conversation_id
        }
        
        self.active_consensus_processes[vote_id] = consensus
        
        # Announce vote
        vote_announcement = Message(
            receiver_id="",  # Will be broadcast
            message_type=MessageType.REQUEST,
            content={
                'vote_type': 'consensus',
                'vote_id': vote_id,
                'proposal': proposal,
                'vote_deadline': consensus['vote_deadline']
            },
            conversation_id=conversation_id
        )
        
        await self.broadcast_message(vote_announcement)
        
        # Wait for votes
        await asyncio.sleep(voting_duration)
        
        # Evaluate consensus
        result = await self._evaluate_consensus(vote_id)
        
        # Announce results
        result_message = Message(
            receiver_id="",  # Will be broadcast
            message_type=MessageType.INFORM,
            content={
                'vote_result': result,
                'vote_id': vote_id
            },
            conversation_id=conversation_id
        )
        
        await self.broadcast_message(result_message)
        
        # Move to history
        consensus['status'] = 'completed'
        consensus['result'] = result
        consensus['end_time'] = time.time()
        self.consensus_history.append(consensus)
        del self.active_consensus_processes[vote_id]
        
        return result
    
    async def process_message(self, message: Message):
        """Process vote messages"""
        if message.message_type == MessageType.RESPONSE:
            await self._handle_vote(message)
    
    async def _handle_vote(self, message: Message):
        """Handle incoming votes"""
        vote_id = message.content.get('vote_id')
        
        if vote_id not in self.active_consensus_processes:
            return
        
        consensus = self.active_consensus_processes[vote_id]
        
        # Check if voting is still active
        if time.time() > consensus['vote_deadline']:
            return
        
        # Record the vote
        vote = {
            'vote': message.content.get('vote'),
            'confidence': message.content.get('confidence', 0.5),
            'reasoning': message.content.get('reasoning', ''),
            'reputation': message.content.get('voter_reputation', 1.0),
            'timestamp': message.timestamp
        }
        
        consensus['votes'][message.sender_id] = vote
    
    async def _evaluate_consensus(self, vote_id: str) -> Dict[str, Any]:
        """Evaluate consensus based on votes"""
        consensus = self.active_consensus_processes[vote_id]
        votes = consensus['votes']
        
        if not votes:
            return {
                'outcome': 'failed',
                'reason': 'No votes received',
                'votes': votes,
                'participation_rate': 0.0
            }
        
        # Calculate weighted votes (considering reputation)
        yes_weight = 0.0
        no_weight = 0.0
        abstain_weight = 0.0
        total_weight = 0.0
        
        for agent_id, vote in votes.items():
            weight = vote['reputation'] * vote['confidence']
            total_weight += weight
            
            if vote['vote'] == 'yes':
                yes_weight += weight
            elif vote['vote'] == 'no':
                no_weight += weight
            else:  # abstain
                abstain_weight += weight
        
        # Calculate percentages
        yes_percentage = yes_weight / total_weight if total_weight > 0 else 0
        no_percentage = no_weight / total_weight if total_weight > 0 else 0
        abstain_percentage = abstain_weight / total_weight if total_weight > 0 else 0
        
        # Determine outcome
        if yes_percentage >= self.voting_threshold:
            outcome = 'passed'
        elif no_percentage >= self.voting_threshold:
            outcome = 'rejected'
        else:
            outcome = 'no_consensus'
        
        # Calculate participation rate
        total_agents = len(self.message_bus.agents) - 1 if self.message_bus else 1
        participation_rate = len(votes) / total_agents if total_agents > 0 else 0
        
        return {
            'outcome': outcome,
            'yes_percentage': yes_percentage,
            'no_percentage': no_percentage,
            'abstain_percentage': abstain_percentage,
            'participation_rate': participation_rate,
            'total_votes': len(votes),
            'votes': votes,
            'threshold_met': yes_percentage >= self.voting_threshold or no_percentage >= self.voting_threshold
        }
    
    async def execute_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Consensus coordinators manage voting processes"""
        return {'success': False, 'reason': 'Consensus coordinators manage voting, not direct task execution'}
```

## 🎯 Practical Use Cases

### 1. Distributed Data Processing System
```python
class DataProcessingSystem:
    def __init__(self):
        self.message_bus = MessageBus()
        self.coordinator = None
        self.workers = []
        self._setup_system()
    
    def _setup_system(self):
        """Setup the distributed data processing system"""
        # Create coordinator
        self.coordinator = CoordinatorAgent("coordinator_001", "Data Processing Coordinator")
        self.message_bus.register_agent(self.coordinator)
        
        # Create specialized worker agents
        worker_configs = [
            {"id": "worker_001", "name": "CSV Processor", "specialization": "csv_processing"},
            {"id": "worker_002", "name": "JSON Processor", "specialization": "json_processing"},
            {"id": "worker_003", "name": "Data Validator", "specialization": "data_validation"},
            {"id": "worker_004", "name": "Data Transformer", "specialization": "data_transformation"}
        ]
        
        for config in worker_configs:
            worker = DataProcessingAgent(
                config["id"], 
                config["name"], 
                config["specialization"]
            )
            self.workers.append(worker)
            self.message_bus.register_agent(worker)
    
    async def process_dataset(self, dataset_info: Dict[str, Any]) -> Dict[str, Any]:
        """Process a dataset using the multi-agent system"""
        # Define processing workflow
        workflow = {
            'name': 'dataset_processing',
            'tasks': [
                {
                    'id': 'load_data',
                    'type': 'data_loading',
                    'required_capability': f"{dataset_info['format']}_processing",
                    'input': dataset_info['source'],
                    'estimated_duration': 3.0
                },
                {
                    'id': 'validate_data',
                    'type': 'data_validation',
                    'required_capability': 'data_validation',
                    'depends_on': ['load_data'],
                    'estimated_duration': 2.0
                },
                {
                    'id': 'transform_data',
                    'type': 'data_transformation',
                    'required_capability': 'data_transformation',
                    'depends_on': ['validate_data'],
                    'transformation_rules': dataset_info.get('transformations', []),
                    'estimated_duration': 4.0
                }
            ]
        }
        
        # Send workflow to coordinator
        workflow_message = Message(
            receiver_id="coordinator_001",
            message_type=MessageType.REQUEST,
            content={'workflow': workflow}
        )
        
        # Execute workflow
        result = await self.coordinator.send_message(workflow_message)
        
        return {
            'success': True,
            'workflow_submitted': True,
            'estimated_completion': sum(task.get('estimated_duration', 0) for task in workflow['tasks'])
        }

class DataProcessingAgent(TaskAgent):
    """Specialized agent for data processing tasks"""
    
    def __init__(self, agent_id: str, name: str, specialization: str):
        super().__init__(agent_id, name, specialization)
        
        # Add capabilities based on specialization
        if specialization == "csv_processing":
            self.add_capability("csv_processing")
            self.add_capability("data_loading")
        elif specialization == "json_processing":
            self.add_capability("json_processing")
            self.add_capability("data_loading")
        elif specialization == "data_validation":
            self.add_capability("data_validation")
        elif specialization == "data_transformation":
            self.add_capability("data_transformation")
    
    async def execute_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute data processing tasks"""
        task_type = task.get('type')
        
        if task_type == 'data_loading':
            return await self._load_data(task)
        elif task_type == 'data_validation':
            return await self._validate_data(task)
        elif task_type == 'data_transformation':
            return await self._transform_data(task)
        else:
            return await super().execute_task(task)
    
    async def _load_data(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Load data from source"""
        source = task.get('input')
        
        # Simulate data loading
        await asyncio.sleep(2.0)
        
        return {
            'success': True,
            'result': f'Data loaded from {source}',
            'records_loaded': 1000,
            'data_format': 'processed'
        }
    
    async def _validate_data(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Validate data quality"""
        # Simulate data validation
        await asyncio.sleep(1.5)
        
        return {
            'success': True,
            'result': 'Data validation completed',
            'validation_errors': 0,
            'quality_score': 0.95
        }
    
    async def _transform_data(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Transform data according to rules"""
        transformation_rules = task.get('transformation_rules', [])
        
        # Simulate data transformation
        await asyncio.sleep(3.0)
        
        return {
            'success': True,
            'result': 'Data transformation completed',
            'transformations_applied': len(transformation_rules),
            'output_format': 'transformed_data'
        }
```

### 2. Smart City Traffic Management
```python
class TrafficManagementSystem:
    def __init__(self):
        self.message_bus = MessageBus()
        self.traffic_coordinator = None
        self.intersection_agents = []
        self.emergency_agents = []
        self._setup_system()
    
    def _setup_system(self):
        """Setup the traffic management system"""
        # Create traffic coordinator
        self.traffic_coordinator = TrafficCoordinator("traffic_coord_001", "City Traffic Coordinator")
        self.message_bus.register_agent(self.traffic_coordinator)
        
        # Create intersection agents
        intersections = [
            {"id": "intersection_001", "location": "Main St & 1st Ave", "priority": "high"},
            {"id": "intersection_002", "location": "Main St & 2nd Ave", "priority": "medium"},
            {"id": "intersection_003", "location": "Oak St & 1st Ave", "priority": "medium"},
            {"id": "intersection_004", "location": "Oak St & 2nd Ave", "priority": "low"}
        ]
        
        for intersection in intersections:
            agent = IntersectionAgent(
                intersection["id"],
                f"Intersection {intersection['location']}",
                intersection["location"],
                intersection["priority"]
            )
            self.intersection_agents.append(agent)
            self.message_bus.register_agent(agent)
        
        # Create emergency response agents
        emergency_agents = [
            {"id": "emergency_001", "type": "ambulance"},
            {"id": "emergency_002", "type": "fire_truck"},
            {"id": "emergency_003", "type": "police"}
        ]
        
        for emergency in emergency_agents:
            agent = EmergencyVehicleAgent(
                emergency["id"],
                f"Emergency {emergency['type'].title()}",
                emergency["type"]
            )
            self.emergency_agents.append(agent)
            self.message_bus.register_agent(agent)
    
    async def handle_emergency_route(self, emergency_info: Dict[str, Any]) -> Dict[str, Any]:
        """Handle emergency vehicle routing"""
        # Send emergency request to coordinator
        emergency_message = Message(
            receiver_id="traffic_coord_001",
            message_type=MessageType.REQUEST,
            content={
                'emergency_type': 'route_clearance',
                'vehicle_type': emergency_info['vehicle_type'],
                'route': emergency_info['route'],
                'priority': 'critical',
                'estimated_arrival': emergency_info.get('eta', 300)
            }
        )
        
        result = await self.traffic_coordinator.send_message(emergency_message)
        return {'success': True, 'emergency_handled': True}

class TrafficCoordinator(CoordinatorAgent):
    """Specialized coordinator for traffic management"""
    
    def __init__(self, agent_id: str, name: str):
        super().__init__(agent_id, name)
        self.traffic_patterns = {}
        self.emergency_routes = []
        self.optimization_strategy = "flow_optimization"
    
    async def process_message(self, message: Message):
        """Process traffic-related messages"""
        if message.content.get('emergency_type') == 'route_clearance':
            await self._handle_emergency_routing(message)
        elif message.content.get('traffic_update'):
            await self._handle_traffic_update(message)
        else:
            await super().process_message(message)
    
    async def _handle_emergency_routing(self, message: Message):
        """Handle emergency vehicle routing requests"""
        emergency_data = message.content
        route = emergency_data.get('route', [])
        vehicle_type = emergency_data.get('vehicle_type')
        
        # Create emergency workflow
        workflow = {
            'name': 'emergency_route_clearance',
            'priority': 'critical',
            'tasks': []
        }
        
        # Create tasks for each intersection on the route
        for intersection_id in route:
            task = {
                'id': f'clear_{intersection_id}',
                'type': 'emergency_clearance',
                'target_intersection': intersection_id,
                'vehicle_type': vehicle_type,
                'duration': 30,  # 30 seconds clearance
                'estimated_duration': 1.0
            }
            workflow['tasks'].append(task)
        
        # Execute emergency workflow
        await self._execute_emergency_workflow(workflow)
        
        # Send confirmation
        response = Message(
            receiver_id=message.sender_id,
            message_type=MessageType.ACCEPT,
            content={
                'emergency_id': str(uuid.uuid4()),
                'route_cleared': True,
                'affected_intersections': len(route)
            },
            reply_to=message.id
        )
        await self.send_message(response)
    
    async def _execute_emergency_workflow(self, workflow: Dict[str, Any]):
        """Execute emergency workflow with high priority"""
        for task in workflow['tasks']:
            intersection_id = task['target_intersection']
            
            # Send emergency clearance request to intersection
            clearance_message = Message(
                receiver_id=intersection_id,
                message_type=MessageType.REQUEST,
                content={
                    'action': 'emergency_clearance',
                    'vehicle_type': task['vehicle_type'],
                    'clearance_duration': task['duration']
                },
                priority=10  # Highest priority
            )
            
            await self.send_message(clearance_message)
    
    async def _handle_traffic_update(self, message: Message):
        """Handle traffic flow updates from intersections"""
        traffic_data = message.content.get('traffic_update')
        intersection_id = message.sender_id
        
        # Update traffic patterns
        self.traffic_patterns[intersection_id] = {
            'timestamp': time.time(),
            'flow_rate': traffic_data.get('flow_rate', 0),
            'congestion_level': traffic_data.get('congestion_level', 'low'),
            'queue_length': traffic_data.get('queue_length', 0)
        }
        
        # Analyze if optimization is needed
        if traffic_data.get('congestion_level') == 'high':
            await self._optimize_traffic_flow(intersection_id)
    
    async def _optimize_traffic_flow(self, intersection_id: str):
        """Optimize traffic flow for congested intersection"""
        optimization_message = Message(
            receiver_id=intersection_id,
            message_type=MessageType.REQUEST,
            content={
                'action': 'optimize_timing',
                'strategy': self.optimization_strategy,
                'priority_direction': 'auto_detect'
            }
        )
        
        await self.send_message(optimization_message)

class IntersectionAgent(TaskAgent):
    """Agent managing a single traffic intersection"""
    
    def __init__(self, agent_id: str, name: str, location: str, priority: str):
        super().__init__(agent_id, name, "traffic_management")
        self.location = location
        self.priority = priority
        self.current_phase = "north_south"
        self.phase_duration = 30  # seconds
        self.emergency_mode = False
        self.traffic_sensors = {
            'north': {'flow_rate': 0, 'queue_length': 0},
            'south': {'flow_rate': 0, 'queue_length': 0},
            'east': {'flow_rate': 0, 'queue_length': 0},
            'west': {'flow_rate': 0, 'queue_length': 0}
        }
        
        # Add traffic management capabilities
        self.add_capability("traffic_control")
        self.add_capability("emergency_response")
        self.add_capability("flow_optimization")
    
    async def process_message(self, message: Message):
        """Process intersection-specific messages"""
        action = message.content.get('action')
        
        if action == 'emergency_clearance':
            await self._handle_emergency_clearance(message)
        elif action == 'optimize_timing':
            await self._handle_timing_optimization(message)
        elif action == 'status_request':
            await self._handle_status_request(message)
        else:
            await super().process_message(message)
    
    async def _handle_emergency_clearance(self, message: Message):
        """Handle emergency vehicle clearance"""
        vehicle_type = message.content.get('vehicle_type')
        clearance_duration = message.content.get('clearance_duration', 30)
        
        # Enter emergency mode
        self.emergency_mode = True
        self.status = "emergency_clearance"
        
        # Clear the intersection (simulate)
        await asyncio.sleep(1.0)  # Time to change signals
        
        # Send confirmation
        response = Message(
            receiver_id=message.sender_id,
            message_type=MessageType.CONFIRM,
            content={
                'intersection_id': self.agent_id,
                'clearance_status': 'active',
                'vehicle_type': vehicle_type,
                'duration': clearance_duration
            },
            reply_to=message.id
        )
        await self.send_message(response)
        
        # Wait for emergency vehicle to pass
        await asyncio.sleep(clearance_duration)
        
        # Exit emergency mode
        self.emergency_mode = False
        self.status = "normal_operation"
        
        # Send completion notification
        completion_message = Message(
            receiver_id=message.sender_id,
            message_type=MessageType.INFORM,
            content={
                'intersection_id': self.agent_id,
                'clearance_status': 'completed',
                'vehicle_type': vehicle_type
            }
        )
        await self.send_message(completion_message)
    
    async def _handle_timing_optimization(self, message: Message):
        """Handle traffic timing optimization requests"""
        strategy = message.content.get('strategy', 'flow_optimization')
        
        # Analyze current traffic patterns
        congestion_analysis = self._analyze_congestion()
        
        # Optimize timing based on analysis
        if congestion_analysis['primary_direction']:
            # Extend green time for congested direction
            new_timing = self._calculate_optimal_timing(congestion_analysis)
            
            # Apply new timing
            self.phase_duration = new_timing['phase_duration']
            
            # Send confirmation
            response = Message(
                receiver_id=message.sender_id,
                message_type=MessageType.CONFIRM,
                content={
                    'intersection_id': self.agent_id,
                    'optimization_applied': True,
                    'new_timing': new_timing,
                    'expected_improvement': congestion_analysis['expected_improvement']
                },
                reply_to=message.id
            )
            await self.send_message(response)
    
    def _analyze_congestion(self) -> Dict[str, Any]:
        """Analyze current traffic congestion"""
        # Simulate traffic analysis
        directions = ['north', 'south', 'east', 'west']
        congestion_scores = {}
        
        for direction in directions:
            sensor_data = self.traffic_sensors[direction]
            # Simple congestion calculation
            congestion_score = sensor_data['queue_length'] * 0.7 + sensor_data['flow_rate'] * 0.3
            congestion_scores[direction] = congestion_score
        
        # Find most congested direction
        primary_direction = max(congestion_scores, key=congestion_scores.get)
        max_congestion = congestion_scores[primary_direction]
        
        return {
            'primary_direction': primary_direction if max_congestion > 5 else None,
            'congestion_scores': congestion_scores,
            'max_congestion': max_congestion,
            'expected_improvement': min(0.3, max_congestion * 0.1)
        }
    
    def _calculate_optimal_timing(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate optimal signal timing"""
        base_duration = 30
        congestion_factor = analysis['max_congestion'] / 10.0
        
        # Extend phase duration for congested direction
        optimal_duration = base_duration + (congestion_factor * 15)
        optimal_duration = min(optimal_duration, 60)  # Max 60 seconds
        
        return {
            'phase_duration': optimal_duration,
            'priority_direction': analysis['primary_direction'],
            'adjustment_factor': congestion_factor
        }
    
    async def execute_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute intersection management tasks"""
        task_type = task.get('type')
        
        if task_type == 'emergency_clearance':
            return await self._execute_emergency_clearance(task)
        elif task_type == 'timing_optimization':
            return await self._execute_timing_optimization(task)
        else:
            return await super().execute_task(task)
    
    async def _execute_emergency_clearance(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute emergency clearance task"""
        # Simulate emergency clearance
        await asyncio.sleep(2.0)
        
        return {
            'success': True,
            'result': f'Emergency clearance completed at {self.location}',
            'clearance_time': 2.0
        }
    
    async def _execute_timing_optimization(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute timing optimization task"""
        # Simulate timing optimization
        await asyncio.sleep(1.0)
        
        return {
            'success': True,
            'result': f'Timing optimized at {self.location}',
            'optimization_time': 1.0
        }

class EmergencyVehicleAgent(Agent):
    """Agent representing emergency vehicles"""
    
    def __init__(self, agent_id: str, name: str, vehicle_type: str):
        super().__init__(agent_id, name)
        self.vehicle_type = vehicle_type
        self.current_route = []
        self.destination = None
        self.emergency_active = False
        
        # Add emergency vehicle capabilities
        self.add_capability("emergency_response")
        self.add_capability("route_planning")
    
    async def request_route_clearance(self, route: List[str], destination: str) -> Dict[str, Any]:
        """Request route clearance from traffic coordinator"""
        self.current_route = route
        self.destination = destination
        self.emergency_active = True
        
        # Send route clearance request
        clearance_request = Message(
            receiver_id="traffic_coord_001",
            message_type=MessageType.REQUEST,
            content={
                'emergency_type': 'route_clearance',
                'vehicle_type': self.vehicle_type,
                'route': route,
                'destination': destination,
                'priority': 'critical',
                'estimated_arrival': len(route) * 60  # 1 minute per intersection
            }
        )
        
        result = await self.send_message(clearance_request)
        return {'success': True, 'route_clearance_requested': True}
    
    async def process_message(self, message: Message):
        """Process emergency vehicle messages"""
        if message.message_type == MessageType.ACCEPT:
            await self._handle_clearance_confirmation(message)
        elif message.message_type == MessageType.INFORM:
            await self._handle_route_update(message)
    
    async def _handle_clearance_confirmation(self, message: Message):
        """Handle route clearance confirmation"""
        emergency_id = message.content.get('emergency_id')
        route_cleared = message.content.get('route_cleared', False)
        
        if route_cleared:
            self.status = "route_cleared"
            # Begin emergency response
            asyncio.create_task(self._execute_emergency_response())
    
    async def _execute_emergency_response(self):
        """Execute emergency response along cleared route"""
        for intersection in self.current_route:
            # Simulate travel time to intersection
            await asyncio.sleep(1.0)
            
            # Send arrival notification
            arrival_message = Message(
                receiver_id=intersection,
                message_type=MessageType.INFORM,
                content={
                    'vehicle_type': self.vehicle_type,
                    'status': 'approaching',
                    'eta': 30  # 30 seconds
                }
            )
            await self.send_message(arrival_message)
            
            # Pass through intersection
            await asyncio.sleep(0.5)
        
        # Arrival at destination
        self.emergency_active = False
        self.status = "arrived"
        self.current_route = []
    
    async def execute_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute emergency vehicle tasks"""
        # Emergency vehicles primarily handle route clearance
        return {
            'success': True,
            'result': f'Emergency vehicle {self.vehicle_type} task completed',
            'execution_time': 1.0
        }
```

## 🔧 Advanced Techniques

### 1. Dynamic Agent Discovery and Registration
```python
class AgentRegistry:
    """Central registry for dynamic agent discovery"""
    
    def __init__(self):
        self.registered_agents: Dict[str, Dict[str, Any]] = {}
        self.capability_index: Dict[str, List[str]] = {}
        self.performance_metrics: Dict[str, Dict[str, float]] = {}
    
    def register_agent(self, agent_info: Dict[str, Any]) -> bool:
        """Register a new agent"""
        agent_id = agent_info.get('agent_id')
        if not agent_id:
            return False
        
        # Store agent information
        self.registered_agents[agent_id] = {
            'agent_id': agent_id,
            'name': agent_info.get('name', ''),
            'capabilities': agent_info.get('capabilities', []),
            'specialization': agent_info.get('specialization', ''),
            'status': 'active',
            'registration_time': time.time(),
            'last_heartbeat': time.time(),
            'performance_score': 1.0
        }
        
        # Update capability index
        for capability in agent_info.get('capabilities', []):
            if capability not in self.capability_index:
                self.capability_index[capability] = []
            if agent_id not in self.capability_index[capability]:
                self.capability_index[capability].append(agent_id)
        
        # Initialize performance metrics
        self.performance_metrics[agent_id] = {
            'tasks_completed': 0,
            'success_rate': 1.0,
            'average_response_time': 0.0,
            'reliability_score': 1.0
        }
        
        return True
    
    def unregister_agent(self, agent_id: str) -> bool:
        """Unregister an agent"""
        if agent_id not in self.registered_agents:
            return False
        
        # Remove from capability index
        agent_capabilities = self.registered_agents[agent_id].get('capabilities', [])
        for capability in agent_capabilities:
            if capability in self.capability_index:
                self.capability_index[capability] = [
                    aid for aid in self.capability_index[capability] if aid != agent_id
                ]
                if not self.capability_index[capability]:
                    del self.capability_index[capability]
        
        # Remove agent record
        del self.registered_agents[agent_id]
        if agent_id in self.performance_metrics:
            del self.performance_metrics[agent_id]
        
        return True
    
    def find_agents_by_capability(self, capability: str, 
                                 max_agents: int = None) -> List[Dict[str, Any]]:
        """Find agents with specific capability"""
        agent_ids = self.capability_index.get(capability, [])
        
        # Filter by active status and sort by performance
        active_agents = []
        for agent_id in agent_ids:
            if agent_id in self.registered_agents:
                agent_info = self.registered_agents[agent_id]
                if agent_info['status'] == 'active':
                    # Add performance score for sorting
                    agent_info['performance_score'] = self.performance_metrics[agent_id]['reliability_score']
                    active_agents.append(agent_info)
        
        # Sort by performance score (descending)
        active_agents.sort(key=lambda x: x['performance_score'], reverse=True)
        
        # Limit results if specified
        if max_agents:
            active_agents = active_agents[:max_agents]
        
        return active_agents
    
    def update_agent_performance(self, agent_id: str, 
                               performance_data: Dict[str, Any]):
        """Update agent performance metrics"""
        if agent_id not in self.performance_metrics:
            return
        
        metrics = self.performance_metrics[agent_id]
        
        # Update metrics
        if 'task_completed' in performance_data:
            metrics['tasks_completed'] += 1
        
        if 'success' in performance_data:
            # Update success rate using exponential moving average
            success = 1.0 if performance_data['success'] else 0.0
            alpha = 0.1  # Learning rate
            metrics['success_rate'] = (1 - alpha) * metrics['success_rate'] + alpha * success
        
        if 'response_time' in performance_data:
            # Update average response time
            response_time = performance_data['response_time']
            alpha = 0.1
            metrics['average_response_time'] = (
                (1 - alpha) * metrics['average_response_time'] + alpha * response_time
            )
        
        # Calculate overall reliability score
        metrics['reliability_score'] = (
            metrics['success_rate'] * 0.6 +
            min(1.0, 10.0 / max(1.0, metrics['average_response_time'])) * 0.4
        )
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get overall system status"""
        active_agents = sum(1 for agent in self.registered_agents.values() 
                          if agent['status'] == 'active')
        
        total_capabilities = len(self.capability_index)
        
        avg_performance = sum(
            metrics['reliability_score'] 
            for metrics in self.performance_metrics.values()
        ) / max(1, len(self.performance_metrics))
        
        return {
            'total_agents': len(self.registered_agents),
            'active_agents': active_agents,
            'total_capabilities': total_capabilities,
            'average_performance': avg_performance,
            'capability_distribution': {
                cap: len(agents) for cap, agents in self.capability_index.items()
            }
        }
```

### 2. Load Balancing and Resource Management
```python
class LoadBalancer:
    """Intelligent load balancer for multi-agent systems"""
    
    def __init__(self, agent_registry: AgentRegistry):
        self.agent_registry = agent_registry
        self.load_metrics: Dict[str, Dict[str, float]] = {}
        self.balancing_strategy = "weighted_round_robin"
        self.update_interval = 5.0  # seconds
    
    async def assign_task(self, task: Dict[str, Any]) -> Optional[str]:
        """Assign task to the most suitable agent"""
        required_capability = task.get('required_capability')
        if not required_capability:
            return None
        
        # Find candidate agents
        candidates = self.agent_registry.find_agents_by_capability(required_capability)
        if not candidates:
            return None
        
        # Apply load balancing strategy
        if self.balancing_strategy == "round_robin":
            selected_agent = self._round_robin_selection(candidates)
        elif self.balancing_strategy == "weighted_round_robin":
            selected_agent = self._weighted_round_robin_selection(candidates)
        elif self.balancing_strategy == "least_loaded":
            selected_agent = self._least_loaded_selection(candidates)
        else:  # performance_based
            selected_agent = self._performance_based_selection(candidates)
        
        return selected_agent['agent_id'] if selected_agent else None
    
    def _round_robin_selection(self, candidates: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Simple round-robin selection"""
        if not candidates:
            return None
        
        # Use timestamp-based rotation
        index = int(time.time()) % len(candidates)
        return candidates[index]
    
    def _weighted_round_robin_selection(self, candidates: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Weighted round-robin based on performance"""
        if not candidates:
            return None
        
        # Calculate weights based on performance scores
        total_weight = sum(agent['performance_score'] for agent in candidates)
        if total_weight == 0:
            return self._round_robin_selection(candidates)
        
        # Generate random number for weighted selection
        import random
        rand_val = random.uniform(0, total_weight)
        
        cumulative_weight = 0
        for agent in candidates:
            cumulative_weight += agent['performance_score']
            if rand_val <= cumulative_weight:
                return agent
        
        return candidates[-1]  # Fallback
    
    def _least_loaded_selection(self, candidates: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Select agent with least current load"""
        if not candidates:
            return None
        
        # Find agent with minimum load
        min_load = float('inf')
        selected_agent = None
        
        for agent in candidates:
            agent_id = agent['agent_id']
            current_load = self.load_metrics.get(agent_id, {}).get('current_load', 0)
            
            if current_load < min_load:
                min_load = current_load
                selected_agent = agent
        
        return selected_agent or candidates[0]
    
    def _performance_based_selection(self, candidates: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Select agent based on performance metrics"""
        if not candidates:
            return None
        
        # Candidates are already sorted by performance score
        return candidates[0]
    
    def update_agent_load(self, agent_id: str, load_data: Dict[str, Any]):
        """Update agent load metrics"""
        if agent_id not in self.load_metrics:
            self.load_metrics[agent_id] = {}
        
        self.load_metrics[agent_id].update({
            'current_load': load_data.get('current_tasks', 0),
            'cpu_usage': load_data.get('cpu_usage', 0.0),
            'memory_usage': load_data.get('memory_usage', 0.0),
            'response_time': load_data.get('avg_response_time', 0.0),
            'last_update': time.time()
        })
    
    def get_load_distribution(self) -> Dict[str, Any]:
        """Get current load distribution across agents"""
        if not self.load_metrics:
            return {'total_load': 0, 'agent_loads': {}}
        
        total_load = sum(
            metrics.get('current_load', 0) 
            for metrics in self.load_metrics.values()
        )
        
        agent_loads = {
            agent_id: metrics.get('current_load', 0)
            for agent_id, metrics in self.load_metrics.items()
        }
        
        return {
            'total_load': total_load,
            'agent_loads': agent_loads,
            'average_load': total_load / max(1, len(self.load_metrics)),
            'load_variance': self._calculate_load_variance(agent_loads)
        }
    
    def _calculate_load_variance(self, agent_loads: Dict[str, float]) -> float:
        """Calculate load variance across agents"""
        if not agent_loads:
            return 0.0
        
        loads = list(agent_loads.values())
        mean_load = sum(loads) / len(loads)
        variance = sum((load - mean_load) ** 2 for load in loads) / len(loads)
        
        return variance
```

## 📊 Performance Monitoring and Analytics

### System Health Monitoring
```python
class MultiAgentMonitor:
    """Comprehensive monitoring system for multi-agent environments"""
    
    def __init__(self, message_bus: MessageBus, agent_registry: AgentRegistry):
        self.message_bus = message_bus
        self.agent_registry = agent_registry
        self.metrics_history: List[Dict[str, Any]] = []
        self.alert_thresholds = {
            'agent_failure_rate': 0.1,
            'message_loss_rate': 0.05,
            'average_response_time': 5.0,
            'system_load': 0.8
        }
        self.monitoring_active = False
    
    async def start_monitoring(self, interval: float = 10.0):
        """Start continuous system monitoring"""
        self.monitoring_active = True
        
        while self.monitoring_active:
            # Collect system metrics
            metrics = await self._collect_system_metrics()
            
            # Store metrics
            self.metrics_history.append({
                'timestamp': time.time(),
                'metrics': metrics
            })
            
            # Check for alerts
            alerts = self._check_alert_conditions(metrics)
            if alerts:
                await self._handle_alerts(alerts)
            
            # Clean old metrics (keep last 1000 entries)
            if len(self.metrics_history) > 1000:
                self.metrics_history = self.metrics_history[-1000:]
            
            await asyncio.sleep(interval)
    
    def stop_monitoring(self):
        """Stop system monitoring"""
        self.monitoring_active = False
    
    async def _collect_system_metrics(self) -> Dict[str, Any]:
        """Collect comprehensive system metrics"""
        # Agent metrics
        agent_status = self.agent_registry.get_system_status()
        
        # Message bus metrics
        message_metrics = {
            'total_messages': len(self.message_bus.message_history),
            'active_agents': len(self.message_bus.agents),
            'message_rate': self._calculate_message_rate()
        }
        
        # Performance metrics
        performance_metrics = self._calculate_performance_metrics()
        
        return {
            'agent_status': agent_status,
            'message_metrics': message_metrics,
            'performance_metrics': performance_metrics,
            'system_health': self._calculate_system_health(agent_status, performance_metrics)
        }
    
    def _calculate_message_rate(self) -> float:
        """Calculate recent message rate"""
        if len(self.message_bus.message_history) < 2:
            return 0.0
        
        # Calculate messages in last minute
        current_time = time.time()
        recent_messages = [
            msg for msg in self.message_bus.message_history
            if current_time - msg.timestamp <= 60
        ]
        
        return len(recent_messages) / 60.0  # Messages per second
    
    def _calculate_performance_metrics(self) -> Dict[str, Any]:
        """Calculate system performance metrics"""
        if not self.agent_registry.performance_metrics:
            return {'average_success_rate': 0.0, 'average_response_time': 0.0}
        
        success_rates = [
            metrics['success_rate']
            for metrics in self.agent_registry.performance_metrics.values()
        ]
        
        response_times = [
            metrics['average_response_time']
            for metrics in self.agent_registry.performance_metrics.values()
            if metrics['average_response_time'] > 0
        ]
        
        return {
            'average_success_rate': sum(success_rates) / max(1, len(success_rates)),
            'average_response_time': sum(response_times) / max(1, len(response_times)),
            'total_tasks_completed': sum(
                metrics['tasks_completed']
                for metrics in self.agent_registry.performance_metrics.values()
            )
        }
    
    def _calculate_system_health(self, agent_status: Dict[str, Any], 
                               performance_metrics: Dict[str, Any]) -> float:
        """Calculate overall system health score (0-1)"""
        # Agent availability score
        agent_availability = agent_status['active_agents'] / max(1, agent_status['total_agents'])
        
        # Performance score
        performance_score = performance_metrics.get('average_success_rate', 0.0)
        
        # Response time score (inverse relationship)
        avg_response_time = performance_metrics.get('average_response_time', 0.0)
        response_score = 1.0 / (1.0 + avg_response_time) if avg_response_time > 0 else 1.0
        
        # Weighted health score
        health_score = (
            agent_availability * 0.4 +
            performance_score * 0.4 +
            response_score * 0.2
        )
        
        return min(1.0, max(0.0, health_score))
    
    def _check_alert_conditions(self, metrics: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Check for alert conditions"""
        alerts = []
        
        # Check agent failure rate
        agent_status = metrics['agent_status']
        if agent_status['total_agents'] > 0:
            failure_rate = 1.0 - (agent_status['active_agents'] / agent_status['total_agents'])
            if failure_rate > self.alert_thresholds['agent_failure_rate']:
                alerts.append({
                    'type': 'agent_failure_rate',
                    'severity': 'high',
                    'message': f'Agent failure rate: {failure_rate:.2%}',
                    'current_value': failure_rate,
                    'threshold': self.alert_thresholds['agent_failure_rate']
                })
        
        # Check response time
        avg_response_time = metrics['performance_metrics'].get('average_response_time', 0.0)
        if avg_response_time > self.alert_thresholds['average_response_time']:
            alerts.append({
                'type': 'high_response_time',
                'severity': 'medium',
                'message': f'High average response time: {avg_response_time:.2f}s',
                'current_value': avg_response_time,
                'threshold': self.alert_thresholds['average_response_time']
            })
        
        # Check system health
        system_health = metrics['system_health']
        if system_health < 0.7:
            alerts.append({
                'type': 'low_system_health',
                'severity': 'high' if system_health < 0.5 else 'medium',
                'message': f'Low system health: {system_health:.2%}',
                'current_value': system_health,
                'threshold': 0.7
            })
        
        return alerts
    
    async def _handle_alerts(self, alerts: List[Dict[str, Any]]):
        """Handle system alerts"""
        for alert in alerts:
            # Log alert
            print(f"ALERT [{alert['severity'].upper()}]: {alert['message']}")
            
            # Take corrective action based on alert type
            if alert['type'] == 'agent_failure_rate':
                await self._handle_agent_failures()
            elif alert['type'] == 'high_response_time':
                await self._handle_performance_issues()
            elif alert['type'] == 'low_system_health':
                await self._handle_system_health_issues()
    
    async def _handle_agent_failures(self):
        """Handle agent failure situations"""
        # Attempt to restart failed agents or redistribute their tasks
        print("Initiating agent failure recovery procedures...")
    
    async def _handle_performance_issues(self):
        """Handle performance degradation"""
        # Optimize load distribution or scale resources
        print("Initiating performance optimization procedures...")
    
    async def _handle_system_health_issues(self):
        """Handle overall system health problems"""
        # Comprehensive system diagnostics and recovery
        print("Initiating system health recovery procedures...")
    
    def get_metrics_summary(self, time_range: float = 3600) -> Dict[str, Any]:
        """Get metrics summary for specified time range (seconds)"""
        current_time = time.time()
        recent_metrics = [
            entry for entry in self.metrics_history
            if current_time - entry['timestamp'] <= time_range
        ]
        
        if not recent_metrics:
            return {'error': 'No metrics available for specified time range'}
        
        # Calculate averages
        health_scores = [entry['metrics']['system_health'] for entry in recent_metrics]
        success_rates = [
            entry['metrics']['performance_metrics']['average_success_rate']
            for entry in recent_metrics
        ]
        
        return {
            'time_range_hours': time_range / 3600,
            'data_points': len(recent_metrics),
            'average_system_health': sum(health_scores) / len(health_scores),
            'average_success_rate': sum(success_rates) / len(success_rates),
            'health_trend': self._calculate_trend(health_scores),
            'latest_metrics': recent_metrics[-1]['metrics'] if recent_metrics else None
        }
    
    def _calculate_trend(self, values: List[float]) -> str:
        """Calculate trend direction for a series of values"""
        if len(values) < 2:
            return 'stable'
        
        # Simple linear trend calculation
        first_half = values[:len(values)//2]
        second_half = values[len(values)//2:]
        
        first_avg = sum(first_half) / len(first_half)
        second_avg = sum(second_half) / len(second_half)
        
        if second_avg > first_avg * 1.05:
            return 'improving'
        elif second_avg < first_avg * 0.95:
            return 'declining'
        else:
            return 'stable'
```

## 🎯 Best Practices

### 1. **Agent Design Principles**
- **Single Responsibility**: Each agent should have a clear, focused purpose
- **Loose Coupling**: Minimize dependencies between agents
- **High Cohesion**: Related functionality should be grouped within agents
- **Fault Tolerance**: Design agents to handle failures gracefully

### 2. **Communication Patterns**
- **Asynchronous Messaging**: Use non-blocking communication
- **Message Versioning**: Support backward compatibility
- **Timeout Handling**: Implement proper timeout mechanisms
- **Message Prioritization**: Support urgent vs. normal messages

### 3. **Coordination Strategies**
- **Hierarchical Coordination**: Use coordinator agents for complex workflows
- **Peer-to-Peer Coordination**: Enable direct agent-to-agent communication
- **Event-Driven Architecture**: React to system events and state changes
- **Consensus Mechanisms**: Use voting for critical decisions

### 4. **Performance Optimization**
- **Load Balancing**: Distribute work evenly across agents
- **Resource Pooling**: Share resources efficiently
- **Caching**: Cache frequently used data and results
- **Batch Processing**: Group similar tasks for efficiency

### 5. **Error Handling and Recovery**
- **Circuit Breakers**: Prevent cascade failures
- **Retry Mechanisms**: Implement exponential backoff
- **Graceful Degradation**: Maintain partial functionality during failures
- **Health Monitoring**: Continuously monitor agent health

## ⚠️ Common Pitfalls

### 1. **Over-Communication**
- **Problem**: Excessive message passing leading to network congestion
- **Solution**: Batch messages, use efficient protocols, implement message filtering

### 2. **Coordination Overhead**
- **Problem**: Too much time spent on coordination vs. actual work
- **Solution**: Optimize coordination protocols, use hierarchical structures

### 3. **Single Points of Failure**
- **Problem**: Critical agents becoming bottlenecks
- **Solution**: Implement redundancy, use backup agents, distribute critical functions

### 4. **Resource Contention**
- **Problem**: Multiple agents competing for the same resources
- **Solution**: Implement resource management, use queuing systems, apply fairness algorithms

### 5. **Scalability Issues**
- **Problem**: System performance degrades as more agents are added
- **Solution**: Design for horizontal scaling, use efficient data structures, optimize algorithms

## 🔄 Integration with Other Patterns

Multi-Agent systems work synergistically with other agentic patterns:

- **Tool Use**: Agents can share and coordinate tool usage
- **Planning**: Distributed planning across multiple agents
- **Reflection**: Collaborative reflection and learning
- **Routing**: Intelligent routing of tasks between agents
- **Parallelization**: Natural parallelization through multiple agents

## 📈 Success Metrics

### System-Level Metrics
- **Throughput**: Tasks completed per unit time
- **Latency**: Average time from task submission to completion
- **Availability**: Percentage of time system is operational
- **Scalability**: Performance under increasing load

### Agent-Level Metrics
- **Utilization**: Percentage of time agents are actively working
- **Success Rate**: Percentage of tasks completed successfully
- **Response Time**: Time to respond to messages
- **Collaboration Efficiency**: Effectiveness of inter-agent coordination

### Communication Metrics
- **Message Throughput**: Messages processed per second
- **Message Loss Rate**: Percentage of messages that fail to deliver
- **Network Utilization**: Bandwidth usage for agent communication
- **Coordination Overhead**: Time spent on coordination vs. execution

## 📚 Chapter Summary

Multi-Agent systems represent one of the most powerful and complex agentic design patterns, enabling the creation of sophisticated distributed systems that can tackle problems beyond the scope of individual agents. Key takeaways include:

- **Distributed Problem Solving**: Break complex problems into manageable parts handled by specialized agents
- **Flexible Communication**: Implement robust messaging systems with proper error handling and prioritization
- **Intelligent Coordination**: Use appropriate coordination mechanisms based on system requirements
- **Performance Monitoring**: Continuously monitor system health and performance
- **Scalable Architecture**: Design systems that can grow and adapt to changing requirements

The Multi-Agent pattern is particularly valuable for:
- Large-scale distributed systems
- Real-time coordination scenarios
- Systems requiring high availability and fault tolerance
- Applications with diverse, specialized requirements
- Scenarios where emergent behavior is beneficial

Mastering Multi-Agent systems opens up possibilities for creating truly intelligent, adaptive, and resilient AI systems that can handle complex real-world challenges through collaborative problem-solving.

---

**Next Steps**: Continue to [Part Two: Advanced Agentic Patterns](../part-two/README.md) to explore more sophisticated patterns including Memory Management, Learning and Adaptation, and Model Context Protocol.

**Practice Exercise**: Implement a simple multi-agent system for a specific domain (e.g., distributed web scraping, collaborative document processing, or smart home automation) using the patterns and techniques covered in this chapter.