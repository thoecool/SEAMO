# Chapter 15: Inter-Agent Communication

## Learning Objectives

By the end of this chapter, you will be able to:

1. **Design Communication Protocols**: Create robust message-passing systems for multi-agent coordination
2. **Implement Distributed Coordination**: Build consensus mechanisms and distributed decision-making systems
3. **Optimize Message Flow**: Design efficient communication patterns that minimize overhead
4. **Handle Communication Failures**: Implement resilient communication with fault tolerance
5. **Scale Communication Systems**: Build communication infrastructure that scales with agent count
6. **Ensure Message Security**: Implement secure and authenticated inter-agent communication
7. **Monitor Communication Health**: Track and optimize communication performance

## Overview

Inter-agent communication is the foundation of sophisticated multi-agent systems. It enables agents to coordinate actions, share knowledge, negotiate resources, and work together toward common goals. Effective communication protocols are essential for building scalable, reliable, and efficient agentic systems.

### Core Communication Challenges

1. **Message Delivery**: Ensuring reliable message transmission
2. **Protocol Compatibility**: Maintaining communication standards across different agents
3. **Scalability**: Handling communication as the number of agents grows
4. **Fault Tolerance**: Managing communication failures and network partitions
5. **Security**: Protecting against malicious agents and message tampering
6. **Performance**: Minimizing communication overhead and latency

## Key Characteristics

### 1. Protocol Standardization
- **Message Format**: Consistent structure for all inter-agent messages
- **Communication Semantics**: Clear meaning and expected responses
- **Version Compatibility**: Support for protocol evolution
- **Error Handling**: Standardized error reporting and recovery

### 2. Reliable Delivery
- **Acknowledgment Systems**: Confirmation of message receipt
- **Retry Mechanisms**: Automatic retransmission of failed messages
- **Ordering Guarantees**: Ensuring messages arrive in correct order
- **Duplicate Detection**: Preventing message duplication

### 3. Scalable Architecture
- **Hierarchical Communication**: Structured communication patterns
- **Message Routing**: Efficient path finding for message delivery
- **Load Balancing**: Distributing communication load across infrastructure
- **Resource Management**: Controlling communication resource usage

### 4. Security and Trust
- **Authentication**: Verifying agent identities
- **Authorization**: Controlling access to communication channels
- **Encryption**: Protecting message content
- **Trust Management**: Establishing and maintaining agent trust relationships

## Core Implementation Patterns

### Pattern 1: Message-Passing Communication System

```python
import asyncio
import json
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass, asdict
from enum import Enum
import logging

class MessageType(Enum):
    REQUEST = "request"
    RESPONSE = "response"
    NOTIFICATION = "notification"
    HEARTBEAT = "heartbeat"
    ERROR = "error"

class MessagePriority(Enum):
    LOW = 1
    NORMAL = 2
    HIGH = 3
    CRITICAL = 4

@dataclass
class Message:
    id: str
    sender_id: str
    recipient_id: str
    message_type: MessageType
    content: Dict[str, Any]
    priority: MessagePriority = MessagePriority.NORMAL
    timestamp: datetime = None
    expires_at: datetime = None
    correlation_id: Optional[str] = None
    requires_ack: bool = True
    retry_count: int = 0
    max_retries: int = 3
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()
        if self.expires_at is None:
            self.expires_at = self.timestamp + timedelta(minutes=5)
    
    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data['message_type'] = self.message_type.value
        data['priority'] = self.priority.value
        data['timestamp'] = self.timestamp.isoformat()
        data['expires_at'] = self.expires_at.isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Message':
        data['message_type'] = MessageType(data['message_type'])
        data['priority'] = MessagePriority(data['priority'])
        data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        data['expires_at'] = datetime.fromisoformat(data['expires_at'])
        return cls(**data)
    
    def is_expired(self) -> bool:
        return datetime.now() > self.expires_at
    
    def should_retry(self) -> bool:
        return self.retry_count < self.max_retries and not self.is_expired()

class MessageHandler:
    def __init__(self, agent_id: str):
        self.agent_id = agent_id
        self.handlers: Dict[MessageType, Callable] = {}
        self.logger = logging.getLogger(f"MessageHandler-{agent_id}")
    
    def register_handler(self, message_type: MessageType, handler: Callable):
        """Register a handler for a specific message type"""
        self.handlers[message_type] = handler
        self.logger.info(f"Registered handler for {message_type.value}")
    
    async def handle_message(self, message: Message) -> Optional[Message]:
        """Process an incoming message and return response if needed"""
        try:
            if message.is_expired():
                self.logger.warning(f"Received expired message {message.id}")
                return self._create_error_response(message, "Message expired")
            
            handler = self.handlers.get(message.message_type)
            if not handler:
                self.logger.warning(f"No handler for message type {message.message_type.value}")
                return self._create_error_response(message, "No handler available")
            
            self.logger.info(f"Processing message {message.id} from {message.sender_id}")
            response = await handler(message)
            
            return response
            
        except Exception as e:
            self.logger.error(f"Error handling message {message.id}: {str(e)}")
            return self._create_error_response(message, str(e))
    
    def _create_error_response(self, original_message: Message, error_msg: str) -> Message:
        """Create an error response message"""
        return Message(
            id=str(uuid.uuid4()),
            sender_id=self.agent_id,
            recipient_id=original_message.sender_id,
            message_type=MessageType.ERROR,
            content={"error": error_msg, "original_message_id": original_message.id},
            correlation_id=original_message.id,
            requires_ack=False
        )

class CommunicationManager:
    def __init__(self, agent_id: str):
        self.agent_id = agent_id
        self.message_handler = MessageHandler(agent_id)
        self.pending_messages: Dict[str, Message] = {}
        self.acknowledgments: Dict[str, bool] = {}
        self.message_queue: asyncio.Queue = asyncio.Queue()
        self.running = False
        self.logger = logging.getLogger(f"CommunicationManager-{agent_id}")
        
        # Communication statistics
        self.stats = {
            "messages_sent": 0,
            "messages_received": 0,
            "messages_failed": 0,
            "average_response_time": 0.0
        }
    
    async def start(self):
        """Start the communication manager"""
        self.running = True
        self.logger.info(f"Starting communication manager for agent {self.agent_id}")
        
        # Start background tasks
        asyncio.create_task(self._process_message_queue())
        asyncio.create_task(self._retry_failed_messages())
        asyncio.create_task(self._cleanup_expired_messages())
    
    async def stop(self):
        """Stop the communication manager"""
        self.running = False
        self.logger.info(f"Stopping communication manager for agent {self.agent_id}")
    
    async def send_message(self, message: Message) -> bool:
        """Send a message to another agent"""
        try:
            self.logger.info(f"Sending message {message.id} to {message.recipient_id}")
            
            # Add to pending messages if acknowledgment required
            if message.requires_ack:
                self.pending_messages[message.id] = message
            
            # Simulate message transmission (replace with actual network code)
            await self._transmit_message(message)
            
            self.stats["messages_sent"] += 1
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to send message {message.id}: {str(e)}")
            self.stats["messages_failed"] += 1
            return False
    
    async def receive_message(self, message_data: Dict[str, Any]):
        """Receive and queue a message for processing"""
        try:
            message = Message.from_dict(message_data)
            await self.message_queue.put(message)
            self.stats["messages_received"] += 1
            
        except Exception as e:
            self.logger.error(f"Failed to receive message: {str(e)}")
    
    async def _process_message_queue(self):
        """Process incoming messages from the queue"""
        while self.running:
            try:
                # Wait for message with timeout
                message = await asyncio.wait_for(self.message_queue.get(), timeout=1.0)
                
                # Send acknowledgment if required
                if message.requires_ack:
                    await self._send_acknowledgment(message)
                
                # Handle the message
                response = await self.message_handler.handle_message(message)
                
                # Send response if generated
                if response:
                    await self.send_message(response)
                
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                self.logger.error(f"Error processing message queue: {str(e)}")
    
    async def _send_acknowledgment(self, message: Message):
        """Send acknowledgment for received message"""
        ack_message = Message(
            id=str(uuid.uuid4()),
            sender_id=self.agent_id,
            recipient_id=message.sender_id,
            message_type=MessageType.RESPONSE,
            content={"ack": True, "message_id": message.id},
            correlation_id=message.id,
            requires_ack=False
        )
        
        await self._transmit_message(ack_message)
    
    async def _retry_failed_messages(self):
        """Retry failed messages that haven't been acknowledged"""
        while self.running:
            try:
                await asyncio.sleep(5)  # Check every 5 seconds
                
                messages_to_retry = []
                for msg_id, message in self.pending_messages.items():
                    if msg_id not in self.acknowledgments and message.should_retry():
                        messages_to_retry.append(message)
                
                for message in messages_to_retry:
                    message.retry_count += 1
                    self.logger.info(f"Retrying message {message.id} (attempt {message.retry_count})")
                    await self._transmit_message(message)
                
            except Exception as e:
                self.logger.error(f"Error in retry mechanism: {str(e)}")
    
    async def _cleanup_expired_messages(self):
        """Clean up expired messages from pending queue"""
        while self.running:
            try:
                await asyncio.sleep(60)  # Cleanup every minute
                
                expired_messages = [
                    msg_id for msg_id, message in self.pending_messages.items()
                    if message.is_expired()
                ]
                
                for msg_id in expired_messages:
                    del self.pending_messages[msg_id]
                    self.logger.info(f"Cleaned up expired message {msg_id}")
                
            except Exception as e:
                self.logger.error(f"Error in cleanup mechanism: {str(e)}")
    
    async def _transmit_message(self, message: Message):
        """Simulate message transmission (replace with actual network implementation)"""
        # This would be replaced with actual network transmission code
        # For example: HTTP requests, WebSocket messages, message queue publishing, etc.
        self.logger.debug(f"Transmitting message {message.id} to {message.recipient_id}")
        
        # Simulate network delay
        await asyncio.sleep(0.1)
    
    def register_message_handler(self, message_type: MessageType, handler: Callable):
        """Register a handler for a specific message type"""
        self.message_handler.register_handler(message_type, handler)
    
    def get_communication_stats(self) -> Dict[str, Any]:
        """Get communication statistics"""
        return {
            **self.stats,
            "pending_messages": len(self.pending_messages),
            "queue_size": self.message_queue.qsize()
        }
```

### Pattern 2: Distributed Consensus System

```python
import asyncio
import random
from typing import Dict, List, Set, Optional, Any
from dataclasses import dataclass
from enum import Enum
import time

class ConsensusState(Enum):
    FOLLOWER = "follower"
    CANDIDATE = "candidate"
    LEADER = "leader"

class VoteType(Enum):
    REQUEST_VOTE = "request_vote"
    VOTE_RESPONSE = "vote_response"
    APPEND_ENTRIES = "append_entries"
    APPEND_RESPONSE = "append_response"

@dataclass
class LogEntry:
    term: int
    index: int
    command: str
    data: Dict[str, Any]
    timestamp: float

@dataclass
class VoteRequest:
    term: int
    candidate_id: str
    last_log_index: int
    last_log_term: int

@dataclass
class VoteResponse:
    term: int
    vote_granted: bool
    voter_id: str

@dataclass
class AppendEntriesRequest:
    term: int
    leader_id: str
    prev_log_index: int
    prev_log_term: int
    entries: List[LogEntry]
    leader_commit: int

@dataclass
class AppendEntriesResponse:
    term: int
    success: bool
    follower_id: str
    match_index: int

class RaftConsensusAgent:
    def __init__(self, agent_id: str, peer_ids: List[str]):
        self.agent_id = agent_id
        self.peer_ids = peer_ids
        self.all_agents = [agent_id] + peer_ids
        
        # Persistent state
        self.current_term = 0
        self.voted_for: Optional[str] = None
        self.log: List[LogEntry] = []
        
        # Volatile state
        self.commit_index = 0
        self.last_applied = 0
        
        # Leader state
        self.next_index: Dict[str, int] = {}
        self.match_index: Dict[str, int] = {}
        
        # Election state
        self.state = ConsensusState.FOLLOWER
        self.leader_id: Optional[str] = None
        self.votes_received: Set[str] = set()
        
        # Timing
        self.last_heartbeat = time.time()
        self.election_timeout = self._random_election_timeout()
        self.heartbeat_interval = 0.1  # 100ms
        
        # Communication
        self.message_handlers = {
            VoteType.REQUEST_VOTE: self._handle_vote_request,
            VoteType.VOTE_RESPONSE: self._handle_vote_response,
            VoteType.APPEND_ENTRIES: self._handle_append_entries,
            VoteType.APPEND_RESPONSE: self._handle_append_response
        }
        
        self.running = False
        self.logger = logging.getLogger(f"RaftAgent-{agent_id}")
    
    def _random_election_timeout(self) -> float:
        """Generate random election timeout between 150-300ms"""
        return random.uniform(0.15, 0.3)
    
    async def start(self):
        """Start the Raft consensus algorithm"""
        self.running = True
        self.logger.info(f"Starting Raft consensus for agent {self.agent_id}")
        
        # Start main consensus loop
        asyncio.create_task(self._consensus_loop())
    
    async def stop(self):
        """Stop the consensus algorithm"""
        self.running = False
        self.logger.info(f"Stopping Raft consensus for agent {self.agent_id}")
    
    async def _consensus_loop(self):
        """Main consensus algorithm loop"""
        while self.running:
            try:
                if self.state == ConsensusState.LEADER:
                    await self._leader_behavior()
                elif self.state == ConsensusState.CANDIDATE:
                    await self._candidate_behavior()
                else:  # FOLLOWER
                    await self._follower_behavior()
                
                await asyncio.sleep(0.01)  # Small delay to prevent busy waiting
                
            except Exception as e:
                self.logger.error(f"Error in consensus loop: {str(e)}")
    
    async def _follower_behavior(self):
        """Behavior when in follower state"""
        current_time = time.time()
        
        # Check for election timeout
        if current_time - self.last_heartbeat > self.election_timeout:
            self.logger.info(f"Election timeout, becoming candidate")
            await self._become_candidate()
    
    async def _candidate_behavior(self):
        """Behavior when in candidate state"""
        # Start election
        await self._start_election()
        
        # Wait for election result or timeout
        election_start = time.time()
        while (self.state == ConsensusState.CANDIDATE and 
               time.time() - election_start < self.election_timeout):
            
            # Check if we have majority votes
            if len(self.votes_received) > len(self.all_agents) // 2:
                await self._become_leader()
                break
            
            await asyncio.sleep(0.01)
        
        # Election timeout, start new election
        if self.state == ConsensusState.CANDIDATE:
            self.election_timeout = self._random_election_timeout()
    
    async def _leader_behavior(self):
        """Behavior when in leader state"""
        # Send heartbeats to all followers
        await self._send_heartbeats()
        await asyncio.sleep(self.heartbeat_interval)
    
    async def _become_candidate(self):
        """Transition to candidate state and start election"""
        self.state = ConsensusState.CANDIDATE
        self.current_term += 1
        self.voted_for = self.agent_id
        self.votes_received = {self.agent_id}  # Vote for self
        self.election_timeout = self._random_election_timeout()
        
        self.logger.info(f"Became candidate for term {self.current_term}")
    
    async def _start_election(self):
        """Start election by requesting votes from peers"""
        last_log_index = len(self.log) - 1 if self.log else -1
        last_log_term = self.log[-1].term if self.log else 0
        
        vote_request = VoteRequest(
            term=self.current_term,
            candidate_id=self.agent_id,
            last_log_index=last_log_index,
            last_log_term=last_log_term
        )
        
        # Send vote requests to all peers
        for peer_id in self.peer_ids:
            await self._send_message(peer_id, VoteType.REQUEST_VOTE, vote_request)
    
    async def _become_leader(self):
        """Transition to leader state"""
        self.state = ConsensusState.LEADER
        self.leader_id = self.agent_id
        
        # Initialize leader state
        next_index = len(self.log)
        for peer_id in self.peer_ids:
            self.next_index[peer_id] = next_index
            self.match_index[peer_id] = 0
        
        self.logger.info(f"Became leader for term {self.current_term}")
        
        # Send initial heartbeats
        await self._send_heartbeats()
    
    async def _send_heartbeats(self):
        """Send heartbeat messages to all followers"""
        for peer_id in self.peer_ids:
            prev_log_index = self.next_index[peer_id] - 1
            prev_log_term = (self.log[prev_log_index].term 
                           if prev_log_index >= 0 and prev_log_index < len(self.log) 
                           else 0)
            
            append_request = AppendEntriesRequest(
                term=self.current_term,
                leader_id=self.agent_id,
                prev_log_index=prev_log_index,
                prev_log_term=prev_log_term,
                entries=[],  # Empty for heartbeat
                leader_commit=self.commit_index
            )
            
            await self._send_message(peer_id, VoteType.APPEND_ENTRIES, append_request)
    
    async def _handle_vote_request(self, request: VoteRequest, sender_id: str) -> VoteResponse:
        """Handle incoming vote request"""
        vote_granted = False
        
        # Update term if necessary
        if request.term > self.current_term:
            self.current_term = request.term
            self.voted_for = None
            self.state = ConsensusState.FOLLOWER
        
        # Grant vote if conditions are met
        if (request.term == self.current_term and 
            (self.voted_for is None or self.voted_for == request.candidate_id)):
            
            # Check log up-to-date condition
            last_log_index = len(self.log) - 1 if self.log else -1
            last_log_term = self.log[-1].term if self.log else 0
            
            log_ok = (request.last_log_term > last_log_term or 
                     (request.last_log_term == last_log_term and 
                      request.last_log_index >= last_log_index))
            
            if log_ok:
                vote_granted = True
                self.voted_for = request.candidate_id
                self.last_heartbeat = time.time()  # Reset election timeout
        
        response = VoteResponse(
            term=self.current_term,
            vote_granted=vote_granted,
            voter_id=self.agent_id
        )
        
        self.logger.info(f"Vote request from {sender_id}: granted={vote_granted}")
        return response
    
    async def _handle_vote_response(self, response: VoteResponse, sender_id: str):
        """Handle incoming vote response"""
        if self.state != ConsensusState.CANDIDATE:
            return
        
        # Update term if necessary
        if response.term > self.current_term:
            self.current_term = response.term
            self.state = ConsensusState.FOLLOWER
            self.voted_for = None
            return
        
        # Count vote if granted
        if response.vote_granted and response.term == self.current_term:
            self.votes_received.add(sender_id)
            self.logger.info(f"Received vote from {sender_id} ({len(self.votes_received)}/{len(self.all_agents)})")
    
    async def _handle_append_entries(self, request: AppendEntriesRequest, sender_id: str) -> AppendEntriesResponse:
        """Handle incoming append entries request"""
        success = False
        
        # Update term if necessary
        if request.term > self.current_term:
            self.current_term = request.term
            self.voted_for = None
        
        if request.term == self.current_term:
            self.state = ConsensusState.FOLLOWER
            self.leader_id = request.leader_id
            self.last_heartbeat = time.time()
            
            # Check log consistency
            if (request.prev_log_index == -1 or 
                (request.prev_log_index < len(self.log) and 
                 self.log[request.prev_log_index].term == request.prev_log_term)):
                
                success = True
                
                # Append new entries
                if request.entries:
                    # Remove conflicting entries
                    self.log = self.log[:request.prev_log_index + 1]
                    self.log.extend(request.entries)
                
                # Update commit index
                if request.leader_commit > self.commit_index:
                    self.commit_index = min(request.leader_commit, len(self.log) - 1)
        
        response = AppendEntriesResponse(
            term=self.current_term,
            success=success,
            follower_id=self.agent_id,
            match_index=len(self.log) - 1 if success else 0
        )
        
        return response
    
    async def _handle_append_response(self, response: AppendEntriesResponse, sender_id: str):
        """Handle incoming append entries response"""
        if self.state != ConsensusState.LEADER:
            return
        
        # Update term if necessary
        if response.term > self.current_term:
            self.current_term = response.term
            self.state = ConsensusState.FOLLOWER
            self.voted_for = None
            return
        
        if response.success:
            self.match_index[sender_id] = response.match_index
            self.next_index[sender_id] = response.match_index + 1
        else:
            # Decrement next_index and retry
            self.next_index[sender_id] = max(0, self.next_index[sender_id] - 1)
    
    async def _send_message(self, recipient_id: str, message_type: VoteType, content: Any):
        """Send message to another agent (implement with actual communication)"""
        # This would be implemented with actual network communication
        self.logger.debug(f"Sending {message_type.value} to {recipient_id}")
    
    async def propose_command(self, command: str, data: Dict[str, Any]) -> bool:
        """Propose a new command to the cluster (only leaders can propose)"""
        if self.state != ConsensusState.LEADER:
            return False
        
        # Create new log entry
        entry = LogEntry(
            term=self.current_term,
            index=len(self.log),
            command=command,
            data=data,
            timestamp=time.time()
        )
        
        self.log.append(entry)
        self.logger.info(f"Proposed command: {command}")
        
        # Replicate to followers (simplified)
        await self._replicate_log_entries()
        
        return True
    
    async def _replicate_log_entries(self):
        """Replicate log entries to followers"""
        for peer_id in self.peer_ids:
            # Send entries starting from next_index
            start_index = self.next_index[peer_id]
            entries = self.log[start_index:] if start_index < len(self.log) else []
            
            prev_log_index = start_index - 1
            prev_log_term = (self.log[prev_log_index].term 
                           if prev_log_index >= 0 and prev_log_index < len(self.log) 
                           else 0)
            
            append_request = AppendEntriesRequest(
                term=self.current_term,
                leader_id=self.agent_id,
                prev_log_index=prev_log_index,
                prev_log_term=prev_log_term,
                entries=entries,
                leader_commit=self.commit_index
            )
            
            await self._send_message(peer_id, VoteType.APPEND_ENTRIES, append_request)
    
    def get_consensus_state(self) -> Dict[str, Any]:
        """Get current consensus state information"""
        return {
            "agent_id": self.agent_id,
            "state": self.state.value,
            "current_term": self.current_term,
            "leader_id": self.leader_id,
            "log_length": len(self.log),
            "commit_index": self.commit_index,
            "votes_received": len(self.votes_received) if self.state == ConsensusState.CANDIDATE else 0
        }
```

### Pattern 3: Hierarchical Communication Network

```python
import asyncio
from typing import Dict, List, Set, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum
import networkx as nx
import json

class NodeType(Enum):
    COORDINATOR = "coordinator"
    SUPERVISOR = "supervisor"
    WORKER = "worker"

class RoutingStrategy(Enum):
    DIRECT = "direct"
    HIERARCHICAL = "hierarchical"
    BROADCAST = "broadcast"
    MULTICAST = "multicast"

@dataclass
class NetworkNode:
    node_id: str
    node_type: NodeType
    parent_id: Optional[str] = None
    children_ids: Set[str] = None
    capabilities: Set[str] = None
    load: float = 0.0
    max_load: float = 100.0
    
    def __post_init__(self):
        if self.children_ids is None:
            self.children_ids = set()
        if self.capabilities is None:
            self.capabilities = set()
    
    def can_handle_load(self, additional_load: float) -> bool:
        return self.load + additional_load <= self.max_load
    
    def add_load(self, load: float):
        self.load = min(self.load + load, self.max_load)
    
    def remove_load(self, load: float):
        self.load = max(self.load - load, 0.0)

class HierarchicalCommunicationNetwork:
    def __init__(self):
        self.nodes: Dict[str, NetworkNode] = {}
        self.graph = nx.DiGraph()
        self.routing_table: Dict[Tuple[str, str], List[str]] = {}
        self.message_handlers: Dict[str, Callable] = {}
        self.logger = logging.getLogger("HierarchicalNetwork")
    
    def add_node(self, node: NetworkNode):
        """Add a node to the network"""
        self.nodes[node.node_id] = node
        self.graph.add_node(node.node_id, **{
            "type": node.node_type.value,
            "load": node.load,
            "capabilities": node.capabilities
        })
        
        # Add edges based on hierarchy
        if node.parent_id:
            self.graph.add_edge(node.parent_id, node.node_id)
            self.nodes[node.parent_id].children_ids.add(node.node_id)
        
        self._update_routing_table()
        self.logger.info(f"Added node {node.node_id} of type {node.node_type.value}")
    
    def remove_node(self, node_id: str):
        """Remove a node from the network"""
        if node_id not in self.nodes:
            return
        
        node = self.nodes[node_id]
        
        # Remove from parent's children
        if node.parent_id and node.parent_id in self.nodes:
            self.nodes[node.parent_id].children_ids.discard(node_id)
        
        # Reassign children to parent or remove them
        for child_id in node.children_ids:
            if child_id in self.nodes:
                if node.parent_id:
                    self.nodes[child_id].parent_id = node.parent_id
                    self.nodes[node.parent_id].children_ids.add(child_id)
                else:
                    self.nodes[child_id].parent_id = None
        
        # Remove from graph and nodes
        self.graph.remove_node(node_id)
        del self.nodes[node_id]
        
        self._update_routing_table()
        self.logger.info(f"Removed node {node_id}")
    
    def _update_routing_table(self):
        """Update routing table with shortest paths"""
        self.routing_table.clear()
        
        # Calculate shortest paths for all node pairs
        try:
            paths = dict(nx.all_pairs_shortest_path(self.graph.to_undirected()))
            
            for source in paths:
                for target in paths[source]:
                    if source != target:
                        path = paths[source][target]
                        self.routing_table[(source, target)] = path
        
        except nx.NetworkXError as e:
            self.logger.error(f"Error updating routing table: {str(e)}")
    
    def find_route(self, source_id: str, target_id: str, strategy: RoutingStrategy = RoutingStrategy.HIERARCHICAL) -> List[str]:
        """Find route between two nodes based on strategy"""
        if strategy == RoutingStrategy.DIRECT:
            return [source_id, target_id] if source_id != target_id else [source_id]
        
        elif strategy == RoutingStrategy.HIERARCHICAL:
            # Use routing table for hierarchical routing
            route_key = (source_id, target_id)
            return self.routing_table.get(route_key, [source_id])
        
        else:
            # Default to shortest path
            try:
                return nx.shortest_path(self.graph.to_undirected(), source_id, target_id)
            except nx.NetworkXNoPath:
                return [source_id]
    
    def find_nodes_by_capability(self, capability: str) -> List[str]:
        """Find all nodes with a specific capability"""
        return [
            node_id for node_id, node in self.nodes.items()
            if capability in node.capabilities
        ]
    
    def find_least_loaded_node(self, capability: str = None) -> Optional[str]:
        """Find the node with the least load, optionally with specific capability"""
        candidates = self.nodes.items()
        
        if capability:
            candidates = [
                (node_id, node) for node_id, node in candidates
                if capability in node.capabilities
            ]
        
        if not candidates:
            return None
        
        return min(candidates, key=lambda x: x[1].load)[0]
    
    async def route_message(self, message: Message, strategy: RoutingStrategy = RoutingStrategy.HIERARCHICAL) -> bool:
        """Route a message through the network"""
        try:
            route = self.find_route(message.sender_id, message.recipient_id, strategy)
            
            if len(route) < 2:
                self.logger.warning(f"No route found from {message.sender_id} to {message.recipient_id}")
                return False
            
            # Route message through intermediate nodes
            for i in range(len(route) - 1):
                current_node = route[i]
                next_node = route[i + 1]
                
                # Update message routing information
                message.content["route"] = route
                message.content["current_hop"] = i
                message.content["next_hop"] = next_node
                
                # Forward message to next hop
                await self._forward_message(current_node, next_node, message)
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error routing message {message.id}: {str(e)}")
            return False
    
    async def broadcast_message(self, message: Message, node_type: Optional[NodeType] = None) -> int:
        """Broadcast message to all nodes or nodes of specific type"""
        recipients = [
            node_id for node_id, node in self.nodes.items()
            if node_type is None or node.node_type == node_type
        ]
        
        successful_sends = 0
        for recipient_id in recipients:
            if recipient_id != message.sender_id:
                message.recipient_id = recipient_id
                if await self.route_message(message):
                    successful_sends += 1
        
        self.logger.info(f"Broadcast message {message.id} to {successful_sends}/{len(recipients)} nodes")
        return successful_sends
    
    async def _forward_message(self, from_node: str, to_node: str, message: Message):
        """Forward message between nodes (implement with actual communication)"""
        # This would be implemented with actual network communication
        self.logger.debug(f"Forwarding message {message.id} from {from_node} to {to_node}")
        
        # Update load on forwarding node
        if from_node in self.nodes:
            self.nodes[from_node].add_load(0.1)  # Small load for forwarding
    
    def get_network_topology(self) -> Dict[str, Any]:
        """Get network topology information"""
        return {
            "nodes": {
                node_id: {
                    "type": node.node_type.value,
                    "parent": node.parent_id,
                    "children": list(node.children_ids),
                    "load": node.load,
                    "capabilities": list(node.capabilities)
                }
                for node_id, node in self.nodes.items()
            },
            "edges": list(self.graph.edges()),
            "total_nodes": len(self.nodes),
            "average_load": sum(node.load for node in self.nodes.values()) / len(self.nodes) if self.nodes else 0
        }
```

## Practical Use Cases

### Use Case 1: Distributed Task Processing System

```python
class DistributedTaskProcessor:
    def __init__(self, agent_id: str):
        self.agent_id = agent_id
        self.communication_manager = CommunicationManager(agent_id)
        self.network = HierarchicalCommunicationNetwork()
        self.task_queue = asyncio.Queue()
        self.active_tasks: Dict[str, Dict[str, Any]] = {}
        
        # Register message handlers
        self.communication_manager.register_message_handler(
            MessageType.REQUEST, self._handle_task_request
        )
        self.communication_manager.register_message_handler(
            MessageType.RESPONSE, self._handle_task_response
        )
    
    async def _handle_task_request(self, message: Message) -> Optional[Message]:
        """Handle incoming task requests"""
        task_data = message.content.get("task")
        if not task_data:
            return None
        
        # Check if we can handle this task
        if self._can_handle_task(task_data):
            # Process task locally
            result = await self._process_task(task_data)
            
            return Message(
                id=str(uuid.uuid4()),
                sender_id=self.agent_id,
                recipient_id=message.sender_id,
                message_type=MessageType.RESPONSE,
                content={"result": result, "task_id": task_data["id"]},
                correlation_id=message.id
            )
        else:
            # Forward to capable agent
            capable_agent = self.network.find_least_loaded_node(
                capability=task_data.get("required_capability")
            )
            
            if capable_agent:
                message.recipient_id = capable_agent
                await self.communication_manager.send_message(message)
        
        return None
    
    async def _handle_task_response(self, message: Message) -> Optional[Message]:
        """Handle task completion responses"""
        task_id = message.content.get("task_id")
        result = message.content.get("result")
        
        if task_id in self.active_tasks:
            # Update task status
            self.active_tasks[task_id]["status"] = "completed"
            self.active_tasks[task_id]["result"] = result
            
            # Notify original requester if we're forwarding
            original_requester = self.active_tasks[task_id].get("original_requester")
            if original_requester and original_requester != self.agent_id:
                response = Message(
                    id=str(uuid.uuid4()),
                    sender_id=self.agent_id,
                    recipient_id=original_requester,
                    message_type=MessageType.RESPONSE,
                    content={"result": result, "task_id": task_id}
                )
                await self.communication_manager.send_message(response)
        
        return None
    
    def _can_handle_task(self, task_data: Dict[str, Any]) -> bool:
        """Check if this agent can handle the task"""
        required_capability = task_data.get("required_capability")
        if required_capability:
            node = self.network.nodes.get(self.agent_id)
            return node and required_capability in node.capabilities
        return True
    
    async def _process_task(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process a task locally"""
        # Simulate task processing
        await asyncio.sleep(random.uniform(0.1, 1.0))
        
        return {
            "processed_by": self.agent_id,
            "result": f"Task {task_data['id']} completed",
            "processing_time": time.time()
        }
```

### Use Case 2: Multi-Agent Coordination System

```python
class CoordinationAgent:
    def __init__(self, agent_id: str, role: str):
        self.agent_id = agent_id
        self.role = role
        self.communication_manager = CommunicationManager(agent_id)
        self.consensus_agent = RaftConsensusAgent(agent_id, [])
        self.shared_state: Dict[str, Any] = {}
        self.coordination_tasks: Dict[str, Dict[str, Any]] = {}
        
        # Register handlers
        self.communication_manager.register_message_handler(
            MessageType.REQUEST, self._handle_coordination_request
        )
        self.communication_manager.register_message_handler(
            MessageType.NOTIFICATION, self._handle_state_update
        )
    
    async def propose_coordination_task(self, task: Dict[str, Any]) -> bool:
        """Propose a coordination task to the group"""
        task_id = str(uuid.uuid4())
        task["id"] = task_id
        task["proposer"] = self.agent_id
        task["status"] = "proposed"
        
        # Use consensus to agree on the task
        success = await self.consensus_agent.propose_command(
            "coordination_task", task
        )
        
        if success:
            self.coordination_tasks[task_id] = task
            
            # Notify all agents about the new task
            notification = Message(
                id=str(uuid.uuid4()),
                sender_id=self.agent_id,
                recipient_id="broadcast",
                message_type=MessageType.NOTIFICATION,
                content={"type": "new_task", "task": task}
            )
            
            # Broadcast to all agents (implement broadcast mechanism)
            await self._broadcast_message(notification)
        
        return success
    
    async def _handle_coordination_request(self, message: Message) -> Optional[Message]:
        """Handle coordination requests from other agents"""
        request_type = message.content.get("type")
        
        if request_type == "join_task":
            task_id = message.content.get("task_id")
            if task_id in self.coordination_tasks:
                # Add agent to task participants
                task = self.coordination_tasks[task_id]
                if "participants" not in task:
                    task["participants"] = []
                
                if message.sender_id not in task["participants"]:
                    task["participants"].append(message.sender_id)
                
                return Message(
                    id=str(uuid.uuid4()),
                    sender_id=self.agent_id,
                    recipient_id=message.sender_id,
                    message_type=MessageType.RESPONSE,
                    content={"status": "joined", "task_id": task_id},
                    correlation_id=message.id
                )
        
        elif request_type == "task_status":
            task_id = message.content.get("task_id")
            task = self.coordination_tasks.get(task_id)
            
            return Message(
                id=str(uuid.uuid4()),
                sender_id=self.agent_id,
                recipient_id=message.sender_id,
                message_type=MessageType.RESPONSE,
                content={"task": task} if task else {"error": "Task not found"},
                correlation_id=message.id
            )
        
        return None
    
    async def _handle_state_update(self, message: Message):
        """Handle state updates from other agents"""
        update_type = message.content.get("type")
        
        if update_type == "new_task":
            task = message.content.get("task")
            if task and task["id"] not in self.coordination_tasks:
                self.coordination_tasks[task["id"]] = task
        
        elif update_type == "state_change":
            state_updates = message.content.get("updates", {})
            self.shared_state.update(state_updates)
    
    async def _broadcast_message(self, message: Message):
        """Broadcast message to all known agents"""
        # Implementation would depend on the specific network topology
        pass
```

## Advanced Techniques

### 1. Adaptive Message Routing

```python
class AdaptiveRouter:
    def __init__(self):
        self.route_performance: Dict[Tuple[str, str], List[float]] = {}
        self.congestion_levels: Dict[str, float] = {}
        self.learning_rate = 0.1
    
    def update_route_performance(self, route: List[str], latency: float, success: bool):
        """Update performance metrics for a route"""
        route_key = (route[0], route[-1])
        
        if route_key not in self.route_performance:
            self.route_performance[route_key] = []
        
        # Weight successful routes higher
        weighted_latency = latency if success else latency * 2
        self.route_performance[route_key].append(weighted_latency)
        
        # Keep only recent performance data
        if len(self.route_performance[route_key]) > 100:
            self.route_performance[route_key] = self.route_performance[route_key][-50:]
    
    def get_best_route(self, source: str, target: str, available_routes: List[List[str]]) -> List[str]:
        """Select the best route based on historical performance"""
        if not available_routes:
            return [source, target]
        
        best_route = available_routes[0]
        best_score = float('inf')
        
        for route in available_routes:
            score = self._calculate_route_score(route)
            if score < best_score:
                best_score = score
                best_route = route
        
        return best_route
    
    def _calculate_route_score(self, route: List[str]) -> float:
        """Calculate route score based on performance and congestion"""
        route_key = (route[0], route[-1])
        
        # Base score from historical performance
        if route_key in self.route_performance:
            avg_latency = sum(self.route_performance[route_key]) / len(self.route_performance[route_key])
        else:
            avg_latency = 1.0  # Default latency
        
        # Add congestion penalty
        congestion_penalty = sum(
            self.congestion_levels.get(node, 0.0) for node in route[1:-1]
        )
        
        return avg_latency + congestion_penalty
```

### 2. Security and Authentication

```python
import hashlib
import hmac
from cryptography.fernet import Fernet

class SecureCommunicationManager(CommunicationManager):
    def __init__(self, agent_id: str, private_key: bytes):
        super().__init__(agent_id)
        self.private_key = private_key
        self.cipher_suite = Fernet(Fernet.generate_key())
        self.trusted_agents: Set[str] = set()
        self.message_signatures: Dict[str, str] = {}
    
    def add_trusted_agent(self, agent_id: str):
        """Add an agent to the trusted list"""
        self.trusted_agents.add(agent_id)
    
    def _sign_message(self, message: Message) -> str:
        """Create HMAC signature for message"""
        message_data = json.dumps(message.to_dict(), sort_keys=True).encode()
        signature = hmac.new(self.private_key, message_data, hashlib.sha256).hexdigest()
        return signature
    
    def _verify_signature(self, message: Message, signature: str) -> bool:
        """Verify message signature"""
        expected_signature = self._sign_message(message)
        return hmac.compare_digest(signature, expected_signature)
    
    def _encrypt_content(self, content: Dict[str, Any]) -> bytes:
        """Encrypt message content"""
        content_json = json.dumps(content).encode()
        return self.cipher_suite.encrypt(content_json)
    
    def _decrypt_content(self, encrypted_content: bytes) -> Dict[str, Any]:
        """Decrypt message content"""
        decrypted_json = self.cipher_suite.decrypt(encrypted_content)
        return json.loads(decrypted_json.decode())
    
    async def send_secure_message(self, message: Message) -> bool:
        """Send a message with encryption and signature"""
        if message.recipient_id not in self.trusted_agents:
            self.logger.warning(f"Attempting to send message to untrusted agent {message.recipient_id}")
            return False
        
        # Encrypt content
        encrypted_content = self._encrypt_content(message.content)
        
        # Create signature
        signature = self._sign_message(message)
        
        # Update message with security information
        message.content = {
            "encrypted": True,
            "data": encrypted_content.decode('latin-1'),
            "signature": signature
        }
        
        return await self.send_message(message)
    
    async def receive_secure_message(self, message_data: Dict[str, Any]) -> bool:
        """Receive and verify a secure message"""
        try:
            message = Message.from_dict(message_data)
            
            # Check if sender is trusted
            if message.sender_id not in self.trusted_agents:
                self.logger.warning(f"Received message from untrusted agent {message.sender_id}")
                return False
            
            # Verify signature if present
            if "signature" in message.content:
                signature = message.content["signature"]
                if not self._verify_signature(message, signature):
                    self.logger.warning(f"Invalid signature from {message.sender_id}")
                    return False
            
            # Decrypt content if encrypted
            if message.content.get("encrypted"):
                encrypted_data = message.content["data"].encode('latin-1')
                message.content = self._decrypt_content(encrypted_data)
            
            # Process the message
            await self.receive_message(message.to_dict())
            return True
            
        except Exception as e:
             self.logger.error(f"Error processing secure message: {str(e)}")
             return False
```

## Performance Monitoring and Analytics

### Communication Performance Monitoring

```python
class CommunicationMonitor:
    def __init__(self):
        self.metrics = {
            "messages_sent": 0,
            "messages_received": 0,
            "messages_failed": 0,
            "average_latency": 0.0,
            "throughput": 0.0,
            "error_rate": 0.0
        }
        
        self.latency_history: List[float] = []
        self.throughput_history: List[float] = []
        self.error_history: List[bool] = []
        self.start_time = time.time()
    
    def record_message_sent(self, latency: float, success: bool):
        """Record metrics for a sent message"""
        self.metrics["messages_sent"] += 1
        
        if success:
            self.latency_history.append(latency)
            self._update_average_latency()
        else:
            self.metrics["messages_failed"] += 1
        
        self.error_history.append(not success)
        self._update_error_rate()
        self._update_throughput()
    
    def record_message_received(self):
        """Record metrics for a received message"""
        self.metrics["messages_received"] += 1
        self._update_throughput()
    
    def _update_average_latency(self):
        """Update average latency calculation"""
        if self.latency_history:
            # Keep only recent latency data
            if len(self.latency_history) > 1000:
                self.latency_history = self.latency_history[-500:]
            
            self.metrics["average_latency"] = sum(self.latency_history) / len(self.latency_history)
    
    def _update_error_rate(self):
        """Update error rate calculation"""
        if self.error_history:
            # Keep only recent error data
            if len(self.error_history) > 1000:
                self.error_history = self.error_history[-500:]
            
            error_count = sum(self.error_history)
            self.metrics["error_rate"] = error_count / len(self.error_history)
    
    def _update_throughput(self):
        """Update throughput calculation"""
        elapsed_time = time.time() - self.start_time
        if elapsed_time > 0:
            total_messages = self.metrics["messages_sent"] + self.metrics["messages_received"]
            self.metrics["throughput"] = total_messages / elapsed_time
    
    def get_performance_report(self) -> Dict[str, Any]:
        """Generate comprehensive performance report"""
        return {
            "current_metrics": self.metrics.copy(),
            "latency_percentiles": self._calculate_latency_percentiles(),
            "throughput_trend": self._calculate_throughput_trend(),
            "system_health": self._assess_system_health()
        }
    
    def _calculate_latency_percentiles(self) -> Dict[str, float]:
        """Calculate latency percentiles"""
        if not self.latency_history:
            return {"p50": 0.0, "p95": 0.0, "p99": 0.0}
        
        sorted_latencies = sorted(self.latency_history)
        n = len(sorted_latencies)
        
        return {
            "p50": sorted_latencies[int(n * 0.5)],
            "p95": sorted_latencies[int(n * 0.95)],
            "p99": sorted_latencies[int(n * 0.99)]
        }
    
    def _calculate_throughput_trend(self) -> str:
        """Calculate throughput trend"""
        if len(self.throughput_history) < 2:
            return "insufficient_data"
        
        recent_avg = sum(self.throughput_history[-10:]) / min(10, len(self.throughput_history))
        older_avg = sum(self.throughput_history[-20:-10]) / min(10, len(self.throughput_history) - 10)
        
        if recent_avg > older_avg * 1.1:
            return "increasing"
        elif recent_avg < older_avg * 0.9:
            return "decreasing"
        else:
            return "stable"
    
    def _assess_system_health(self) -> str:
        """Assess overall system health"""
        if self.metrics["error_rate"] > 0.1:  # More than 10% errors
            return "unhealthy"
        elif self.metrics["average_latency"] > 5.0:  # More than 5 seconds average latency
            return "degraded"
        elif self.metrics["throughput"] < 1.0:  # Less than 1 message per second
            return "low_performance"
        else:
            return "healthy"
```

## Best Practices

### 1. Message Design
- **Use Clear Message Types**: Define specific message types for different purposes
- **Include Correlation IDs**: Enable request-response tracking
- **Set Appropriate Timeouts**: Prevent indefinite waiting
- **Implement Idempotency**: Ensure messages can be safely retried

### 2. Protocol Design
- **Version Your Protocols**: Support backward compatibility
- **Use Standard Formats**: JSON, Protocol Buffers, or MessagePack
- **Implement Heartbeats**: Detect failed connections early
- **Design for Failure**: Assume networks are unreliable

### 3. Scalability Considerations
- **Use Hierarchical Topologies**: Reduce communication overhead
- **Implement Load Balancing**: Distribute communication load
- **Cache Routing Information**: Avoid repeated path calculations
- **Monitor Resource Usage**: Track memory and CPU consumption

### 4. Security Best Practices
- **Authenticate All Agents**: Verify agent identities
- **Encrypt Sensitive Data**: Protect message content
- **Implement Access Control**: Restrict communication privileges
- **Audit Communication**: Log security-relevant events

## Common Pitfalls

### 1. Message Flooding
**Problem**: Agents sending too many messages, overwhelming the network
**Solution**: Implement rate limiting and backpressure mechanisms

### 2. Circular Dependencies
**Problem**: Agents waiting for each other, causing deadlocks
**Solution**: Use timeouts and implement cycle detection

### 3. Single Points of Failure
**Problem**: Critical communication nodes failing and breaking the network
**Solution**: Implement redundancy and failover mechanisms

### 4. Inconsistent State
**Problem**: Agents having different views of shared state
**Solution**: Use consensus algorithms and state synchronization

### 5. Poor Error Handling
**Problem**: Communication failures causing system instability
**Solution**: Implement comprehensive error handling and recovery

## Integration with Other Patterns

### Multi-Agent Systems
- **Coordination**: Enable complex multi-agent coordination
- **Task Distribution**: Support distributed task processing
- **Resource Sharing**: Facilitate resource allocation and sharing

### Memory Management
- **Distributed Memory**: Share memory across agents
- **Cache Coherence**: Maintain consistency across distributed caches
- **State Synchronization**: Keep agent states synchronized

### Exception Handling
- **Communication Failures**: Handle network and protocol errors
- **Agent Failures**: Detect and recover from agent failures
- **Graceful Degradation**: Maintain functionality during failures

### Planning
- **Distributed Planning**: Coordinate planning across multiple agents
- **Plan Sharing**: Communicate plans and updates
- **Conflict Resolution**: Resolve planning conflicts through communication

## Success Metrics

### Communication Quality
- **Message Delivery Rate**: Percentage of messages successfully delivered
- **Average Latency**: Time from message send to receipt
- **Throughput**: Messages processed per unit time
- **Error Rate**: Percentage of failed communications

### System Performance
- **Scalability**: Performance with increasing agent count
- **Resource Utilization**: CPU, memory, and network usage
- **Fault Tolerance**: Recovery time from failures
- **Load Distribution**: Even distribution of communication load

### Security Metrics
- **Authentication Success Rate**: Successful agent authentications
- **Encryption Coverage**: Percentage of encrypted communications
- **Security Incident Rate**: Number of security breaches
- **Access Control Effectiveness**: Unauthorized access attempts blocked

## Chapter Summary

Inter-agent communication is the backbone of sophisticated multi-agent systems. This chapter covered:

### Core Concepts
1. **Message-Passing Systems**: Reliable, asynchronous communication between agents
2. **Distributed Consensus**: Algorithms for achieving agreement in distributed systems
3. **Hierarchical Networks**: Scalable communication topologies for large agent populations
4. **Security Mechanisms**: Authentication, encryption, and trust management

### Advanced Techniques
1. **Adaptive Routing**: Performance-based route selection and optimization
2. **Load Balancing**: Distributing communication load across network resources
3. **Fault Tolerance**: Handling failures and maintaining system availability
4. **Performance Monitoring**: Comprehensive tracking of communication metrics

### Implementation Patterns
1. **Reliable Message Delivery**: Acknowledgments, retries, and duplicate detection
2. **Protocol Standardization**: Consistent message formats and communication semantics
3. **Network Topology Management**: Dynamic network configuration and optimization
4. **Security Integration**: End-to-end security for agent communications

### Best Practices
1. **Design for Failure**: Assume unreliable networks and implement robust error handling
2. **Monitor Performance**: Track key metrics and optimize based on data
3. **Secure by Default**: Implement security measures from the beginning
4. **Scale Gradually**: Test communication patterns at increasing scales

### Next Steps
1. **Practice Implementation**: Build a multi-agent communication system
2. **Test at Scale**: Evaluate performance with many agents
3. **Integrate Security**: Add authentication and encryption
4. **Monitor and Optimize**: Implement comprehensive monitoring
5. **Advance to Chapter 16**: Learn about Resource-Aware Optimization

### Practice Exercise

**Build a Distributed Chat System**

**Requirements:**
1. Create a multi-agent chat system with at least 5 agents
2. Implement message routing through a hierarchical network
3. Add consensus for shared state (like user presence)
4. Include security features (authentication and encryption)
5. Monitor communication performance and generate reports

**Success Criteria:**
- All agents can communicate reliably
- Messages are delivered within 1 second
- System handles agent failures gracefully
- Security features prevent unauthorized access
- Performance monitoring provides actionable insights

This exercise will help you understand the complexities of inter-agent communication and prepare you for building large-scale multi-agent systems.