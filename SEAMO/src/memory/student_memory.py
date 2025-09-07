from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
from datetime import datetime, timedelta
import json
import sqlite3
import logging
from pathlib import Path
import numpy as np
from collections import defaultdict, deque

class MemoryType(Enum):
    SHORT_TERM = "short_term"  # Current session
    WORKING = "working"        # Recent sessions (1-2 weeks)
    LONG_TERM = "long_term"    # Historical data (months/years)
    EPISODIC = "episodic"      # Specific learning episodes
    SEMANTIC = "semantic"      # Conceptual understanding

class LearningEvent(Enum):
    PROBLEM_SOLVED = "problem_solved"
    MISTAKE_MADE = "mistake_made"
    CONCEPT_LEARNED = "concept_learned"
    SKILL_MASTERED = "skill_mastered"
    DIFFICULTY_ENCOUNTERED = "difficulty_encountered"
    BREAKTHROUGH_MOMENT = "breakthrough_moment"
    ENGAGEMENT_PEAK = "engagement_peak"
    FRUSTRATION_POINT = "frustration_point"

@dataclass
class MemoryRecord:
    student_id: str
    timestamp: datetime
    memory_type: MemoryType
    event_type: LearningEvent
    topic: str
    subtopic: Optional[str]
    content: Dict[str, Any]
    emotional_state: str
    performance_metrics: Dict[str, float]
    context: Dict[str, Any]
    importance_score: float
    decay_factor: float = 1.0
    last_accessed: Optional[datetime] = None
    access_count: int = 0

@dataclass
class LearningPattern:
    pattern_id: str
    student_id: str
    pattern_type: str
    description: str
    frequency: int
    confidence: float
    first_observed: datetime
    last_observed: datetime
    contexts: List[str]
    triggers: List[str]
    outcomes: Dict[str, Any]
    interventions: List[str]

@dataclass
class AdaptationRule:
    rule_id: str
    condition: str
    action: str
    parameters: Dict[str, Any]
    success_rate: float
    usage_count: int
    created_date: datetime
    last_used: datetime
    effectiveness_score: float

class StudentMemorySystem:
    """
    Comprehensive memory system for storing and retrieving student learning data,
    patterns, and adaptations for the SEAMO AI Math Tutor.
    """
    
    def __init__(self, db_path: str = None, config: Dict[str, Any] = None):
        self.db_path = db_path or "data/student_memory.db"
        self.config = config or self._get_default_config()
        
        # Memory stores
        self.short_term_memory: Dict[str, deque] = defaultdict(lambda: deque(maxlen=50))
        self.working_memory: Dict[str, List[MemoryRecord]] = defaultdict(list)
        self.learning_patterns: Dict[str, List[LearningPattern]] = defaultdict(list)
        self.adaptation_rules: Dict[str, List[AdaptationRule]] = defaultdict(list)
        
        # Memory management
        self.memory_weights = {
            MemoryType.SHORT_TERM: 1.0,
            MemoryType.WORKING: 0.8,
            MemoryType.LONG_TERM: 0.6,
            MemoryType.EPISODIC: 0.9,
            MemoryType.SEMANTIC: 0.7
        }
        
        # Initialize database
        self._initialize_database()
        
        # Load recent data into working memory
        self._load_working_memory()
        
        self.logger = logging.getLogger(__name__)
        self.logger.info("Student Memory System initialized")
    
    def _get_default_config(self) -> Dict[str, Any]:
        """
        Get default configuration for memory system.
        """
        return {
            "short_term_capacity": 50,
            "working_memory_days": 14,
            "pattern_detection_threshold": 3,
            "importance_decay_rate": 0.95,
            "consolidation_interval": 3600,  # 1 hour
            "pattern_analysis_interval": 86400,  # 24 hours
            "memory_cleanup_interval": 604800,  # 7 days
            "max_adaptation_rules": 100
        }
    
    def _initialize_database(self):
        """
        Initialize SQLite database for persistent storage.
        """
        # Ensure directory exists
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        
        # Create tables
        self._create_tables()
    
    def _create_tables(self):
        """
        Create database tables for memory storage.
        """
        cursor = self.conn.cursor()
        
        # Memory records table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS memory_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                memory_type TEXT NOT NULL,
                event_type TEXT NOT NULL,
                topic TEXT NOT NULL,
                subtopic TEXT,
                content TEXT NOT NULL,
                emotional_state TEXT,
                performance_metrics TEXT,
                context TEXT,
                importance_score REAL,
                decay_factor REAL DEFAULT 1.0,
                last_accessed TEXT,
                access_count INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Learning patterns table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS learning_patterns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pattern_id TEXT UNIQUE NOT NULL,
                student_id TEXT NOT NULL,
                pattern_type TEXT NOT NULL,
                description TEXT,
                frequency INTEGER DEFAULT 1,
                confidence REAL,
                first_observed TEXT,
                last_observed TEXT,
                contexts TEXT,
                triggers TEXT,
                outcomes TEXT,
                interventions TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Adaptation rules table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS adaptation_rules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                rule_id TEXT UNIQUE NOT NULL,
                condition_text TEXT NOT NULL,
                action_text TEXT NOT NULL,
                parameters TEXT,
                success_rate REAL DEFAULT 0.0,
                usage_count INTEGER DEFAULT 0,
                created_date TEXT,
                last_used TEXT,
                effectiveness_score REAL DEFAULT 0.0
            )
        """)
        
        # Student profiles table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS student_profiles (
                student_id TEXT PRIMARY KEY,
                profile_data TEXT NOT NULL,
                learning_preferences TEXT,
                performance_history TEXT,
                adaptation_history TEXT,
                last_updated TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create indexes for better performance
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_memory_student_time ON memory_records(student_id, timestamp)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_patterns_student ON learning_patterns(student_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_rules_condition ON adaptation_rules(condition_text)")
        
        self.conn.commit()
    
    def _load_working_memory(self):
        """
        Load recent memory records into working memory for faster access.
        """
        cutoff_date = datetime.now() - timedelta(days=self.config["working_memory_days"])
        
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM memory_records 
            WHERE timestamp > ? 
            ORDER BY timestamp DESC
        """, (cutoff_date.isoformat(),))
        
        for row in cursor.fetchall():
            record = self._row_to_memory_record(row)
            self.working_memory[record.student_id].append(record)
    
    def _row_to_memory_record(self, row) -> MemoryRecord:
        """
        Convert database row to MemoryRecord object.
        """
        return MemoryRecord(
            student_id=row['student_id'],
            timestamp=datetime.fromisoformat(row['timestamp']),
            memory_type=MemoryType(row['memory_type']),
            event_type=LearningEvent(row['event_type']),
            topic=row['topic'],
            subtopic=row['subtopic'],
            content=json.loads(row['content']),
            emotional_state=row['emotional_state'],
            performance_metrics=json.loads(row['performance_metrics']) if row['performance_metrics'] else {},
            context=json.loads(row['context']) if row['context'] else {},
            importance_score=row['importance_score'],
            decay_factor=row['decay_factor'],
            last_accessed=datetime.fromisoformat(row['last_accessed']) if row['last_accessed'] else None,
            access_count=row['access_count']
        )
    
    def store_memory(self, student_id: str, event_type: LearningEvent, topic: str, 
                    content: Dict[str, Any], emotional_state: str = "neutral",
                    performance_metrics: Dict[str, float] = None, 
                    context: Dict[str, Any] = None,
                    memory_type: MemoryType = MemoryType.SHORT_TERM) -> str:
        """
        Store a new memory record for a student.
        """
        # Calculate importance score
        importance_score = self._calculate_importance_score(
            event_type, performance_metrics or {}, emotional_state
        )
        
        # Create memory record
        record = MemoryRecord(
            student_id=student_id,
            timestamp=datetime.now(),
            memory_type=memory_type,
            event_type=event_type,
            topic=topic,
            subtopic=content.get("subtopic"),
            content=content,
            emotional_state=emotional_state,
            performance_metrics=performance_metrics or {},
            context=context or {},
            importance_score=importance_score
        )
        
        # Store in appropriate memory
        if memory_type == MemoryType.SHORT_TERM:
            self.short_term_memory[student_id].append(record)
        else:
            self.working_memory[student_id].append(record)
        
        # Store in database
        record_id = self._store_record_to_db(record)
        
        # Trigger pattern detection if enough records
        if len(self.short_term_memory[student_id]) >= self.config["pattern_detection_threshold"]:
            self._detect_patterns(student_id)
        
        self.logger.debug(f"Stored memory record for student {student_id}: {event_type.value}")
        return record_id
    
    def _calculate_importance_score(self, event_type: LearningEvent, 
                                  performance_metrics: Dict[str, float], 
                                  emotional_state: str) -> float:
        """
        Calculate importance score for a memory record.
        """
        base_scores = {
            LearningEvent.BREAKTHROUGH_MOMENT: 1.0,
            LearningEvent.SKILL_MASTERED: 0.9,
            LearningEvent.CONCEPT_LEARNED: 0.8,
            LearningEvent.PROBLEM_SOLVED: 0.6,
            LearningEvent.DIFFICULTY_ENCOUNTERED: 0.7,
            LearningEvent.FRUSTRATION_POINT: 0.8,
            LearningEvent.ENGAGEMENT_PEAK: 0.7,
            LearningEvent.MISTAKE_MADE: 0.5
        }
        
        score = base_scores.get(event_type, 0.5)
        
        # Adjust based on performance
        if performance_metrics:
            accuracy = performance_metrics.get("accuracy", 0.5)
            speed = performance_metrics.get("speed_factor", 1.0)
            score *= (0.7 + 0.3 * accuracy) * min(1.2, speed)
        
        # Adjust based on emotional state
        emotional_multipliers = {
            "excited": 1.2,
            "confident": 1.1,
            "engaged": 1.1,
            "neutral": 1.0,
            "confused": 1.1,  # Important for intervention
            "frustrated": 1.2,  # Very important for intervention
            "discouraged": 1.3  # Critical for intervention
        }
        
        score *= emotional_multipliers.get(emotional_state, 1.0)
        
        return min(1.0, score)
    
    def _store_record_to_db(self, record: MemoryRecord) -> str:
        """
        Store memory record to database.
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO memory_records (
                student_id, timestamp, memory_type, event_type, topic, subtopic,
                content, emotional_state, performance_metrics, context, 
                importance_score, decay_factor
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            record.student_id,
            record.timestamp.isoformat(),
            record.memory_type.value,
            record.event_type.value,
            record.topic,
            record.subtopic,
            json.dumps(record.content),
            record.emotional_state,
            json.dumps(record.performance_metrics),
            json.dumps(record.context),
            record.importance_score,
            record.decay_factor
        ))
        
        self.conn.commit()
        return str(cursor.lastrowid)
    
    def retrieve_memories(self, student_id: str, query: Dict[str, Any] = None, 
                         limit: int = 10, memory_types: List[MemoryType] = None) -> List[MemoryRecord]:
        """
        Retrieve memories for a student based on query criteria.
        """
        memories = []
        
        # Search short-term memory
        if not memory_types or MemoryType.SHORT_TERM in memory_types:
            memories.extend(list(self.short_term_memory[student_id]))
        
        # Search working memory
        if not memory_types or any(mt in [MemoryType.WORKING, MemoryType.EPISODIC] for mt in memory_types):
            memories.extend(self.working_memory[student_id])
        
        # Search long-term memory (database)
        if not memory_types or MemoryType.LONG_TERM in memory_types:
            db_memories = self._search_database_memories(student_id, query)
            memories.extend(db_memories)
        
        # Filter based on query
        if query:
            memories = self._filter_memories(memories, query)
        
        # Sort by relevance and importance
        memories = self._rank_memories(memories, query)
        
        # Update access information
        for memory in memories[:limit]:
            self._update_memory_access(memory)
        
        return memories[:limit]
    
    def _search_database_memories(self, student_id: str, query: Dict[str, Any] = None) -> List[MemoryRecord]:
        """
        Search database for relevant memories.
        """
        cursor = self.conn.cursor()
        
        sql = "SELECT * FROM memory_records WHERE student_id = ?"
        params = [student_id]
        
        if query:
            if "topic" in query:
                sql += " AND topic = ?"
                params.append(query["topic"])
            
            if "event_type" in query:
                sql += " AND event_type = ?"
                params.append(query["event_type"])
            
            if "date_range" in query:
                start_date, end_date = query["date_range"]
                sql += " AND timestamp BETWEEN ? AND ?"
                params.extend([start_date.isoformat(), end_date.isoformat()])
        
        sql += " ORDER BY importance_score DESC, timestamp DESC LIMIT 50"
        
        cursor.execute(sql, params)
        return [self._row_to_memory_record(row) for row in cursor.fetchall()]
    
    def _filter_memories(self, memories: List[MemoryRecord], query: Dict[str, Any]) -> List[MemoryRecord]:
        """
        Filter memories based on query criteria.
        """
        filtered = memories
        
        if "topic" in query:
            filtered = [m for m in filtered if m.topic == query["topic"]]
        
        if "event_type" in query:
            filtered = [m for m in filtered if m.event_type.value == query["event_type"]]
        
        if "emotional_state" in query:
            filtered = [m for m in filtered if m.emotional_state == query["emotional_state"]]
        
        if "min_importance" in query:
            filtered = [m for m in filtered if m.importance_score >= query["min_importance"]]
        
        return filtered
    
    def _rank_memories(self, memories: List[MemoryRecord], query: Dict[str, Any] = None) -> List[MemoryRecord]:
        """
        Rank memories by relevance and importance.
        """
        def calculate_relevance_score(memory: MemoryRecord) -> float:
            score = memory.importance_score
            
            # Recency bonus
            days_old = (datetime.now() - memory.timestamp).days
            recency_factor = max(0.1, 1.0 - (days_old / 30))  # Decay over 30 days
            score *= (0.7 + 0.3 * recency_factor)
            
            # Access frequency bonus
            access_bonus = min(0.2, memory.access_count * 0.02)
            score += access_bonus
            
            # Memory type weight
            score *= self.memory_weights.get(memory.memory_type, 0.5)
            
            # Query relevance (if provided)
            if query:
                relevance_bonus = 0
                if "topic" in query and memory.topic == query["topic"]:
                    relevance_bonus += 0.2
                if "event_type" in query and memory.event_type.value == query["event_type"]:
                    relevance_bonus += 0.2
                score += relevance_bonus
            
            return score
        
        return sorted(memories, key=calculate_relevance_score, reverse=True)
    
    def _update_memory_access(self, memory: MemoryRecord):
        """
        Update memory access information.
        """
        memory.last_accessed = datetime.now()
        memory.access_count += 1
        
        # Update in database if it's a persistent record
        if memory.memory_type in [MemoryType.LONG_TERM, MemoryType.WORKING]:
            cursor = self.conn.cursor()
            cursor.execute("""
                UPDATE memory_records 
                SET last_accessed = ?, access_count = ?
                WHERE student_id = ? AND timestamp = ?
            """, (
                memory.last_accessed.isoformat(),
                memory.access_count,
                memory.student_id,
                memory.timestamp.isoformat()
            ))
            self.conn.commit()
    
    def _detect_patterns(self, student_id: str):
        """
        Detect learning patterns from recent memories.
        """
        recent_memories = list(self.short_term_memory[student_id]) + \
                        self.working_memory[student_id][-20:]  # Last 20 working memories
        
        # Pattern detection algorithms
        patterns = []
        
        # 1. Mistake patterns
        mistake_patterns = self._detect_mistake_patterns(student_id, recent_memories)
        patterns.extend(mistake_patterns)
        
        # 2. Learning speed patterns
        speed_patterns = self._detect_speed_patterns(student_id, recent_memories)
        patterns.extend(speed_patterns)
        
        # 3. Emotional patterns
        emotional_patterns = self._detect_emotional_patterns(student_id, recent_memories)
        patterns.extend(emotional_patterns)
        
        # 4. Topic difficulty patterns
        difficulty_patterns = self._detect_difficulty_patterns(student_id, recent_memories)
        patterns.extend(difficulty_patterns)
        
        # Store new patterns
        for pattern in patterns:
            self._store_learning_pattern(pattern)
    
    def _detect_mistake_patterns(self, student_id: str, memories: List[MemoryRecord]) -> List[LearningPattern]:
        """
        Detect patterns in student mistakes.
        """
        patterns = []
        
        # Group mistakes by topic
        mistake_groups = defaultdict(list)
        for memory in memories:
            if memory.event_type == LearningEvent.MISTAKE_MADE:
                mistake_groups[memory.topic].append(memory)
        
        # Analyze each topic
        for topic, mistakes in mistake_groups.items():
            if len(mistakes) >= 3:  # Need at least 3 instances
                # Analyze mistake types
                mistake_types = [m.content.get("mistake_type") for m in mistakes]
                most_common = max(set(mistake_types), key=mistake_types.count)
                
                if mistake_types.count(most_common) >= 2:
                    pattern = LearningPattern(
                        pattern_id=f"{student_id}_{topic}_mistake_{most_common}",
                        student_id=student_id,
                        pattern_type="recurring_mistake",
                        description=f"Recurring {most_common} mistakes in {topic}",
                        frequency=mistake_types.count(most_common),
                        confidence=min(0.9, mistake_types.count(most_common) / len(mistakes)),
                        first_observed=min(m.timestamp for m in mistakes),
                        last_observed=max(m.timestamp for m in mistakes),
                        contexts=[topic],
                        triggers=["problem_type", "difficulty_level"],
                        outcomes={"mistake_type": most_common, "success_rate": 0.3},
                        interventions=["targeted_practice", "concept_review"]
                    )
                    patterns.append(pattern)
        
        return patterns
    
    def _detect_speed_patterns(self, student_id: str, memories: List[MemoryRecord]) -> List[LearningPattern]:
        """
        Detect patterns in learning speed.
        """
        patterns = []
        
        # Analyze response times by topic
        topic_times = defaultdict(list)
        for memory in memories:
            if "response_time" in memory.performance_metrics:
                topic_times[memory.topic].append(memory.performance_metrics["response_time"])
        
        for topic, times in topic_times.items():
            if len(times) >= 5:
                avg_time = np.mean(times)
                std_time = np.std(times)
                
                # Detect consistently slow responses
                if avg_time > 60 and std_time < 20:  # Consistently slow
                    pattern = LearningPattern(
                        pattern_id=f"{student_id}_{topic}_slow_response",
                        student_id=student_id,
                        pattern_type="slow_processing",
                        description=f"Consistently slow responses in {topic}",
                        frequency=len(times),
                        confidence=0.8,
                        first_observed=datetime.now() - timedelta(days=7),
                        last_observed=datetime.now(),
                        contexts=[topic],
                        triggers=["problem_complexity", "topic_difficulty"],
                        outcomes={"avg_response_time": avg_time},
                        interventions=["break_down_problems", "provide_scaffolding"]
                    )
                    patterns.append(pattern)
        
        return patterns
    
    def _detect_emotional_patterns(self, student_id: str, memories: List[MemoryRecord]) -> List[LearningPattern]:
        """
        Detect emotional patterns during learning.
        """
        patterns = []
        
        # Analyze emotional states
        emotions = [m.emotional_state for m in memories if m.emotional_state]
        
        if len(emotions) >= 5:
            # Count emotional states
            emotion_counts = defaultdict(int)
            for emotion in emotions:
                emotion_counts[emotion] += 1
            
            # Detect predominant negative emotions
            negative_emotions = ["frustrated", "confused", "discouraged"]
            negative_count = sum(emotion_counts[e] for e in negative_emotions)
            
            if negative_count / len(emotions) > 0.4:  # More than 40% negative
                pattern = LearningPattern(
                    pattern_id=f"{student_id}_negative_emotional_pattern",
                    student_id=student_id,
                    pattern_type="emotional_difficulty",
                    description="Frequent negative emotional states during learning",
                    frequency=negative_count,
                    confidence=0.7,
                    first_observed=datetime.now() - timedelta(days=7),
                    last_observed=datetime.now(),
                    contexts=["learning_session"],
                    triggers=["difficulty_level", "mistake_frequency"],
                    outcomes={"negative_emotion_rate": negative_count / len(emotions)},
                    interventions=["emotional_support", "difficulty_adjustment", "break_time"]
                )
                patterns.append(pattern)
        
        return patterns
    
    def _detect_difficulty_patterns(self, student_id: str, memories: List[MemoryRecord]) -> List[LearningPattern]:
        """
        Detect patterns related to topic difficulty.
        """
        patterns = []
        
        # Analyze success rates by topic
        topic_success = defaultdict(list)
        for memory in memories:
            if memory.event_type in [LearningEvent.PROBLEM_SOLVED, LearningEvent.MISTAKE_MADE]:
                success = memory.event_type == LearningEvent.PROBLEM_SOLVED
                topic_success[memory.topic].append(success)
        
        for topic, successes in topic_success.items():
            if len(successes) >= 5:
                success_rate = sum(successes) / len(successes)
                
                # Detect consistently difficult topics
                if success_rate < 0.4:
                    pattern = LearningPattern(
                        pattern_id=f"{student_id}_{topic}_difficulty",
                        student_id=student_id,
                        pattern_type="topic_difficulty",
                        description=f"Consistent difficulty with {topic}",
                        frequency=len(successes),
                        confidence=0.8,
                        first_observed=datetime.now() - timedelta(days=7),
                        last_observed=datetime.now(),
                        contexts=[topic],
                        triggers=["topic_complexity", "prerequisite_gaps"],
                        outcomes={"success_rate": success_rate},
                        interventions=["prerequisite_review", "scaffolded_practice", "alternative_approach"]
                    )
                    patterns.append(pattern)
        
        return patterns
    
    def _store_learning_pattern(self, pattern: LearningPattern):
        """
        Store a learning pattern in the database.
        """
        cursor = self.conn.cursor()
        
        # Check if pattern already exists
        cursor.execute("SELECT id FROM learning_patterns WHERE pattern_id = ?", (pattern.pattern_id,))
        existing = cursor.fetchone()
        
        if existing:
            # Update existing pattern
            cursor.execute("""
                UPDATE learning_patterns SET
                    frequency = ?, confidence = ?, last_observed = ?,
                    outcomes = ?, interventions = ?
                WHERE pattern_id = ?
            """, (
                pattern.frequency,
                pattern.confidence,
                pattern.last_observed.isoformat(),
                json.dumps(pattern.outcomes),
                json.dumps(pattern.interventions),
                pattern.pattern_id
            ))
        else:
            # Insert new pattern
            cursor.execute("""
                INSERT INTO learning_patterns (
                    pattern_id, student_id, pattern_type, description, frequency,
                    confidence, first_observed, last_observed, contexts, triggers,
                    outcomes, interventions
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                pattern.pattern_id,
                pattern.student_id,
                pattern.pattern_type,
                pattern.description,
                pattern.frequency,
                pattern.confidence,
                pattern.first_observed.isoformat(),
                pattern.last_observed.isoformat(),
                json.dumps(pattern.contexts),
                json.dumps(pattern.triggers),
                json.dumps(pattern.outcomes),
                json.dumps(pattern.interventions)
            ))
        
        self.conn.commit()
        
        # Store in memory for quick access
        self.learning_patterns[pattern.student_id].append(pattern)
    
    def get_learning_patterns(self, student_id: str, pattern_type: str = None) -> List[LearningPattern]:
        """
        Get learning patterns for a student.
        """
        # Check memory first
        patterns = self.learning_patterns.get(student_id, [])
        
        # Load from database if not in memory
        if not patterns:
            cursor = self.conn.cursor()
            sql = "SELECT * FROM learning_patterns WHERE student_id = ?"
            params = [student_id]
            
            if pattern_type:
                sql += " AND pattern_type = ?"
                params.append(pattern_type)
            
            cursor.execute(sql, params)
            patterns = [self._row_to_learning_pattern(row) for row in cursor.fetchall()]
            self.learning_patterns[student_id] = patterns
        
        # Filter by type if specified
        if pattern_type:
            patterns = [p for p in patterns if p.pattern_type == pattern_type]
        
        return patterns
    
    def _row_to_learning_pattern(self, row) -> LearningPattern:
        """
        Convert database row to LearningPattern object.
        """
        return LearningPattern(
            pattern_id=row['pattern_id'],
            student_id=row['student_id'],
            pattern_type=row['pattern_type'],
            description=row['description'],
            frequency=row['frequency'],
            confidence=row['confidence'],
            first_observed=datetime.fromisoformat(row['first_observed']),
            last_observed=datetime.fromisoformat(row['last_observed']),
            contexts=json.loads(row['contexts']),
            triggers=json.loads(row['triggers']),
            outcomes=json.loads(row['outcomes']),
            interventions=json.loads(row['interventions'])
        )
    
    def create_adaptation_rule(self, condition: str, action: str, parameters: Dict[str, Any]) -> str:
        """
        Create a new adaptation rule based on observed patterns.
        """
        rule_id = f"rule_{len(self.adaptation_rules)}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        rule = AdaptationRule(
            rule_id=rule_id,
            condition=condition,
            action=action,
            parameters=parameters,
            success_rate=0.0,
            usage_count=0,
            created_date=datetime.now(),
            last_used=datetime.now(),
            effectiveness_score=0.0
        )
        
        # Store in database
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO adaptation_rules (
                rule_id, condition_text, action_text, parameters,
                success_rate, usage_count, created_date, last_used, effectiveness_score
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            rule.rule_id,
            rule.condition,
            rule.action,
            json.dumps(rule.parameters),
            rule.success_rate,
            rule.usage_count,
            rule.created_date.isoformat(),
            rule.last_used.isoformat(),
            rule.effectiveness_score
        ))
        
        self.conn.commit()
        
        # Store in memory
        self.adaptation_rules["global"].append(rule)
        
        self.logger.info(f"Created adaptation rule: {rule_id}")
        return rule_id
    
    def get_applicable_adaptations(self, student_id: str, context: Dict[str, Any]) -> List[AdaptationRule]:
        """
        Get adaptation rules applicable to current student context.
        """
        applicable_rules = []
        
        # Get student patterns
        patterns = self.get_learning_patterns(student_id)
        
        # Get all adaptation rules
        all_rules = self.adaptation_rules.get("global", [])
        
        # Load from database if not in memory
        if not all_rules:
            cursor = self.conn.cursor()
            cursor.execute("SELECT * FROM adaptation_rules ORDER BY effectiveness_score DESC")
            all_rules = [self._row_to_adaptation_rule(row) for row in cursor.fetchall()]
            self.adaptation_rules["global"] = all_rules
        
        # Check each rule against current context
        for rule in all_rules:
            if self._evaluate_rule_condition(rule.condition, context, patterns):
                applicable_rules.append(rule)
        
        # Sort by effectiveness
        applicable_rules.sort(key=lambda r: r.effectiveness_score, reverse=True)
        
        return applicable_rules[:5]  # Return top 5 applicable rules
    
    def _row_to_adaptation_rule(self, row) -> AdaptationRule:
        """
        Convert database row to AdaptationRule object.
        """
        return AdaptationRule(
            rule_id=row['rule_id'],
            condition=row['condition_text'],
            action=row['action_text'],
            parameters=json.loads(row['parameters']),
            success_rate=row['success_rate'],
            usage_count=row['usage_count'],
            created_date=datetime.fromisoformat(row['created_date']),
            last_used=datetime.fromisoformat(row['last_used']),
            effectiveness_score=row['effectiveness_score']
        )
    
    def _evaluate_rule_condition(self, condition: str, context: Dict[str, Any], 
                               patterns: List[LearningPattern]) -> bool:
        """
        Evaluate if a rule condition is met given current context and patterns.
        """
        # Simple rule evaluation (could be enhanced with a proper rule engine)
        
        # Pattern-based conditions
        if "recurring_mistake" in condition:
            return any(p.pattern_type == "recurring_mistake" for p in patterns)
        
        if "slow_processing" in condition:
            return any(p.pattern_type == "slow_processing" for p in patterns)
        
        if "emotional_difficulty" in condition:
            return any(p.pattern_type == "emotional_difficulty" for p in patterns)
        
        if "topic_difficulty" in condition:
            return any(p.pattern_type == "topic_difficulty" for p in patterns)
        
        # Context-based conditions
        if "low_accuracy" in condition:
            return context.get("accuracy", 1.0) < 0.5
        
        if "high_frustration" in condition:
            return context.get("emotional_state") in ["frustrated", "discouraged"]
        
        if "excessive_hints" in condition:
            return context.get("hints_used", 0) > 3
        
        return False
    
    def update_adaptation_effectiveness(self, rule_id: str, success: bool):
        """
        Update the effectiveness of an adaptation rule based on outcomes.
        """
        cursor = self.conn.cursor()
        
        # Get current stats
        cursor.execute(
            "SELECT success_rate, usage_count FROM adaptation_rules WHERE rule_id = ?",
            (rule_id,)
        )
        row = cursor.fetchone()
        
        if row:
            current_success_rate = row['success_rate']
            current_usage_count = row['usage_count']
            
            # Calculate new success rate
            total_successes = current_success_rate * current_usage_count
            if success:
                total_successes += 1
            
            new_usage_count = current_usage_count + 1
            new_success_rate = total_successes / new_usage_count
            
            # Calculate effectiveness score (combines success rate and usage)
            effectiveness_score = new_success_rate * min(1.0, new_usage_count / 10)
            
            # Update database
            cursor.execute("""
                UPDATE adaptation_rules SET
                    success_rate = ?, usage_count = ?, last_used = ?, effectiveness_score = ?
                WHERE rule_id = ?
            """, (
                new_success_rate,
                new_usage_count,
                datetime.now().isoformat(),
                effectiveness_score,
                rule_id
            ))
            
            self.conn.commit()
            
            self.logger.info(f"Updated rule {rule_id}: success_rate={new_success_rate:.2f}, effectiveness={effectiveness_score:.2f}")
    
    def consolidate_memories(self, student_id: str):
        """
        Consolidate short-term memories into long-term storage.
        """
        # Move important short-term memories to working memory
        short_term = list(self.short_term_memory[student_id])
        
        for memory in short_term:
            if memory.importance_score > 0.7:  # High importance threshold
                memory.memory_type = MemoryType.WORKING
                self.working_memory[student_id].append(memory)
                
                # Update in database
                cursor = self.conn.cursor()
                cursor.execute(
                    "UPDATE memory_records SET memory_type = ? WHERE student_id = ? AND timestamp = ?",
                    (MemoryType.WORKING.value, student_id, memory.timestamp.isoformat())
                )
        
        # Clear short-term memory
        self.short_term_memory[student_id].clear()
        
        # Move old working memories to long-term
        cutoff_date = datetime.now() - timedelta(days=self.config["working_memory_days"])
        
        working_memories = self.working_memory[student_id]
        long_term_candidates = [m for m in working_memories if m.timestamp < cutoff_date]
        
        for memory in long_term_candidates:
            if memory.importance_score > 0.5:  # Lower threshold for long-term
                memory.memory_type = MemoryType.LONG_TERM
                
                # Update in database
                cursor = self.conn.cursor()
                cursor.execute(
                    "UPDATE memory_records SET memory_type = ? WHERE student_id = ? AND timestamp = ?",
                    (MemoryType.LONG_TERM.value, student_id, memory.timestamp.isoformat())
                )
        
        # Remove from working memory
        self.working_memory[student_id] = [
            m for m in working_memories if m.timestamp >= cutoff_date
        ]
        
        self.conn.commit()
        
        self.logger.info(f"Consolidated memories for student {student_id}")
    
    def get_student_profile(self, student_id: str) -> Dict[str, Any]:
        """
        Get comprehensive student profile based on memory data.
        """
        # Get recent memories
        recent_memories = self.retrieve_memories(student_id, limit=50)
        
        # Get learning patterns
        patterns = self.get_learning_patterns(student_id)
        
        # Calculate performance metrics
        performance_metrics = self._calculate_performance_metrics(recent_memories)
        
        # Analyze learning preferences
        learning_preferences = self._analyze_learning_preferences(recent_memories)
        
        # Get emotional profile
        emotional_profile = self._analyze_emotional_profile(recent_memories)
        
        profile = {
            "student_id": student_id,
            "last_updated": datetime.now().isoformat(),
            "performance_metrics": performance_metrics,
            "learning_preferences": learning_preferences,
            "emotional_profile": emotional_profile,
            "learning_patterns": [asdict(p) for p in patterns],
            "memory_summary": {
                "total_memories": len(recent_memories),
                "short_term_count": len(self.short_term_memory[student_id]),
                "working_memory_count": len(self.working_memory[student_id]),
                "pattern_count": len(patterns)
            }
        }
        
        return profile
    
    def get_learning_progress(self, student_id: str) -> Dict[str, Any]:
        """
        Get learning progress data for a student.
        """
        # Get recent memories
        recent_memories = self.retrieve_memories(student_id, limit=100)
        
        # Calculate basic metrics
        performance_metrics = self._calculate_performance_metrics(recent_memories)
        
        # Get learning patterns
        patterns = self.get_learning_patterns(student_id)
        
        # Calculate topic-wise progress
        topic_progress = {}
        for topic, success_rate in performance_metrics.get("topic_success_rates", {}).items():
            topic_memories = [m for m in recent_memories if m.topic == topic]
            topic_progress[topic] = {
                "success_rate": success_rate,
                "attempts": len(topic_memories),
                "mastery_level": "proficient" if success_rate > 0.8 else "practicing" if success_rate > 0.5 else "learning",
                "recent_activity": len([m for m in topic_memories if (datetime.now() - m.timestamp).days <= 7])
            }
        
        # Calculate overall progress
        total_attempts = performance_metrics.get("total_problems_attempted", 0)
        overall_success = performance_metrics.get("overall_success_rate", 0.0)
        
        progress_data = {
            "student_id": student_id,
            "last_updated": datetime.now().isoformat(),
            "overall_metrics": {
                "total_attempts": total_attempts,
                "success_rate": overall_success,
                "average_response_time": performance_metrics.get("average_response_time", 0),
                "learning_events": performance_metrics.get("learning_events_count", 0)
            },
            "topic_progress": topic_progress,
            "learning_patterns": [{
                "type": p.pattern_type,
                "description": p.description,
                "confidence": p.confidence
            } for p in patterns[:5]],  # Top 5 patterns
            "achievements": self._calculate_achievements(recent_memories),
            "recommendations": self._generate_recommendations(recent_memories, patterns)
        }
        
        return progress_data
    
    def _calculate_achievements(self, memories: List[MemoryRecord]) -> List[Dict[str, Any]]:
        """
        Calculate achievements based on memory data.
        """
        achievements = []
        
        # Problem solving streak
        recent_problems = [m for m in memories if m.event_type in [
            LearningEvent.PROBLEM_SOLVED, LearningEvent.MISTAKE_MADE
        ]][-10:]  # Last 10 problems
        
        streak = 0
        for memory in reversed(recent_problems):
            if memory.event_type == LearningEvent.PROBLEM_SOLVED:
                streak += 1
            else:
                break
        
        if streak >= 5:
            achievements.append({
                "type": "streak",
                "title": "Problem Solving Streak",
                "description": f"Solved {streak} problems in a row!",
                "earned_date": datetime.now().isoformat()
            })
        
        # Topic mastery
        topic_performance = defaultdict(list)
        for memory in memories:
            if memory.event_type == LearningEvent.PROBLEM_SOLVED:
                topic_performance[memory.topic].append(True)
            elif memory.event_type == LearningEvent.MISTAKE_MADE:
                topic_performance[memory.topic].append(False)
        
        for topic, results in topic_performance.items():
            if len(results) >= 5 and sum(results) / len(results) >= 0.9:
                achievements.append({
                    "type": "mastery",
                    "title": f"{topic.title()} Master",
                    "description": f"Achieved 90% success rate in {topic}!",
                    "earned_date": datetime.now().isoformat()
                })
        
        return achievements
    
    def _generate_recommendations(self, memories: List[MemoryRecord], patterns: List[LearningPattern]) -> List[str]:
        """
        Generate learning recommendations based on memory data and patterns.
        """
        recommendations = []
        
        # Analyze recent performance
        recent_memories = [m for m in memories if (datetime.now() - m.timestamp).days <= 7]
        
        if not recent_memories:
            recommendations.append("Start a new learning session to continue your progress!")
            return recommendations
        
        # Check for struggling topics
        topic_performance = defaultdict(list)
        for memory in recent_memories:
            if memory.event_type in [LearningEvent.PROBLEM_SOLVED, LearningEvent.MISTAKE_MADE]:
                success = memory.event_type == LearningEvent.PROBLEM_SOLVED
                topic_performance[memory.topic].append(success)
        
        for topic, results in topic_performance.items():
            if len(results) >= 3 and sum(results) / len(results) < 0.5:
                recommendations.append(f"Consider reviewing {topic} fundamentals - practice makes perfect!")
        
        # Check patterns for recommendations
        for pattern in patterns:
            if pattern.pattern_type == "slow_processing":
                recommendations.append("Try breaking down problems into smaller steps for better understanding.")
            elif pattern.pattern_type == "frequent_mistakes":
                recommendations.append("Take your time to double-check your work before submitting answers.")
        
        # Default positive recommendation
        if not recommendations:
            recommendations.append("Great progress! Keep up the excellent work in your math journey!")
        
        return recommendations[:3]  # Limit to 3 recommendations
    
    def _calculate_performance_metrics(self, memories: List[MemoryRecord]) -> Dict[str, Any]:
        """
        Calculate performance metrics from memories.
        """
        if not memories:
            return {}
        
        # Success rate
        problem_events = [m for m in memories if m.event_type in [
            LearningEvent.PROBLEM_SOLVED, LearningEvent.MISTAKE_MADE
        ]]
        
        success_rate = 0.0
        if problem_events:
            successes = sum(1 for m in problem_events if m.event_type == LearningEvent.PROBLEM_SOLVED)
            success_rate = successes / len(problem_events)
        
        # Average response time
        response_times = [m.performance_metrics.get("response_time", 0) 
                         for m in memories if "response_time" in m.performance_metrics]
        avg_response_time = np.mean(response_times) if response_times else 0
        
        # Topic performance
        topic_performance = defaultdict(list)
        for memory in problem_events:
            success = memory.event_type == LearningEvent.PROBLEM_SOLVED
            topic_performance[memory.topic].append(success)
        
        topic_success_rates = {
            topic: sum(successes) / len(successes)
            for topic, successes in topic_performance.items()
        }
        
        return {
            "overall_success_rate": success_rate,
            "average_response_time": avg_response_time,
            "topic_success_rates": topic_success_rates,
            "total_problems_attempted": len(problem_events),
            "learning_events_count": len(memories)
        }
    
    def _analyze_learning_preferences(self, memories: List[MemoryRecord]) -> Dict[str, Any]:
        """
        Analyze learning preferences from memory data.
        """
        preferences = {
            "preferred_difficulty": "medium",
            "hint_usage_pattern": "moderate",
            "explanation_requests": "occasional",
            "optimal_session_length": 20  # minutes
        }
        
        # Analyze hint usage
        hint_usage = [m.performance_metrics.get("hints_used", 0) for m in memories]
        if hint_usage:
            avg_hints = np.mean(hint_usage)
            if avg_hints > 2:
                preferences["hint_usage_pattern"] = "high"
            elif avg_hints < 0.5:
                preferences["hint_usage_pattern"] = "low"
        
        # Analyze explanation requests
        explanation_requests = sum(1 for m in memories if "explanation" in m.content)
        if explanation_requests > len(memories) * 0.3:
            preferences["explanation_requests"] = "frequent"
        elif explanation_requests < len(memories) * 0.1:
            preferences["explanation_requests"] = "rare"
        
        return preferences
    
    def _analyze_emotional_profile(self, memories: List[MemoryRecord]) -> Dict[str, Any]:
        """
        Analyze emotional profile from memory data.
        """
        emotions = [m.emotional_state for m in memories if m.emotional_state]
        
        if not emotions:
            return {"dominant_emotion": "neutral", "emotional_stability": "stable"}
        
        # Count emotions
        emotion_counts = defaultdict(int)
        for emotion in emotions:
            emotion_counts[emotion] += 1
        
        # Find dominant emotion
        dominant_emotion = max(emotion_counts, key=emotion_counts.get)
        
        # Calculate emotional stability
        positive_emotions = ["excited", "confident", "engaged", "happy"]
        negative_emotions = ["frustrated", "confused", "discouraged", "bored"]
        
        positive_count = sum(emotion_counts[e] for e in positive_emotions)
        negative_count = sum(emotion_counts[e] for e in negative_emotions)
        
        stability = "stable"
        if negative_count > positive_count * 1.5:
            stability = "needs_support"
        elif positive_count > negative_count * 2:
            stability = "very_positive"
        
        return {
            "dominant_emotion": dominant_emotion,
            "emotional_stability": stability,
            "emotion_distribution": dict(emotion_counts),
            "positive_ratio": positive_count / len(emotions) if emotions else 0
        }
    
    def cleanup_old_memories(self, days_to_keep: int = 90):
        """
        Clean up old, low-importance memories to manage storage.
        """
        cutoff_date = datetime.now() - timedelta(days=days_to_keep)
        
        cursor = self.conn.cursor()
        
        # Delete old, low-importance memories
        cursor.execute("""
            DELETE FROM memory_records 
            WHERE timestamp < ? AND importance_score < 0.3
        """, (cutoff_date.isoformat(),))
        
        deleted_count = cursor.rowcount
        
        self.conn.commit()
        
        self.logger.info(f"Cleaned up {deleted_count} old memory records")
        
        return deleted_count
    
    def close(self):
        """
        Close the memory system and database connection.
        """
        if hasattr(self, 'conn'):
            self.conn.close()
        
        self.logger.info("Student Memory System closed")

# Example usage
if __name__ == "__main__":
    # Initialize memory system
    memory_system = StudentMemorySystem()
    
    # Store some example memories
    student_id = "test_student_123"
    
    # Store a problem solved event
    memory_system.store_memory(
        student_id=student_id,
        event_type=LearningEvent.PROBLEM_SOLVED,
        topic="counting",
        content={
            "problem_id": "count_001",
            "answer": "5",
            "correct": True,
            "subtopic": "counting_to_10"
        },
        emotional_state="confident",
        performance_metrics={
            "response_time": 25,
            "accuracy": 1.0,
            "attempts": 1
        },
        context={
            "session_id": "session_001",
            "difficulty_level": "easy"
        }
    )
    
    # Store a mistake event
    memory_system.store_memory(
        student_id=student_id,
        event_type=LearningEvent.MISTAKE_MADE,
        topic="addition",
        content={
            "problem_id": "add_001",
            "answer": "6",
            "correct_answer": "7",
            "mistake_type": "counting_error"
        },
        emotional_state="confused",
        performance_metrics={
            "response_time": 45,
            "accuracy": 0.0,
            "attempts": 2
        }
    )
    
    # Retrieve memories
    memories = memory_system.retrieve_memories(student_id, limit=10)
    print(f"Retrieved {len(memories)} memories")
    
    # Get learning patterns
    patterns = memory_system.get_learning_patterns(student_id)
    print(f"Found {len(patterns)} learning patterns")
    
    # Get student profile
    profile = memory_system.get_student_profile(student_id)
    print(f"Student profile: {profile['performance_metrics']}")
    
    # Create adaptation rule
    rule_id = memory_system.create_adaptation_rule(
        condition="recurring_mistake AND topic_difficulty",
        action="provide_scaffolded_practice",
        parameters={
            "difficulty_reduction": 0.2,
            "additional_hints": True,
            "practice_problems": 3
        }
    )
    print(f"Created adaptation rule: {rule_id}")
    
    # Get applicable adaptations
    context = {
        "accuracy": 0.3,
        "emotional_state": "frustrated",
        "topic": "addition"
    }
    adaptations = memory_system.get_applicable_adaptations(student_id, context)
    print(f"Found {len(adaptations)} applicable adaptations")
    
    # Close system
    memory_system.close()