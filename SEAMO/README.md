# SEAMO AI Math Tutor

An intelligent, adaptive AI-powered mathematics tutoring system designed to provide personalized learning experiences for students while offering comprehensive monitoring and control capabilities for parents.

## 🎯 Project Overview

SEAMO (Smart Educational AI Math Optimizer) is a multi-agent AI tutoring system that combines advanced pedagogical techniques with real-time adaptation, safety guardrails, and parent oversight. The system provides:

- **Personalized Learning**: Adaptive curriculum that adjusts to individual student needs
- **Multi-Agent Architecture**: Specialized agents for tutoring, curriculum management, motivation, and assessment
- **Memory & Adaptation**: Long-term learning pattern recognition and adaptation
- **Safety First**: Comprehensive safety system with content filtering and session monitoring
- **Parent Dashboard**: Real-time monitoring and control interface for parents
- **Gamification**: Engagement through achievements, progress tracking, and motivational elements

## 🏗️ System Architecture

### Core Components

```
SEAMO/
├── src/
│   ├── agents/                 # Specialized AI agents
│   │   ├── tutor_agent.py     # Main tutoring logic
│   │   ├── curriculum_agent.py # Learning path management
│   │   ├── motivation_agent.py # Student engagement
│   │   └── assessment_agent.py # Progress evaluation
│   ├── core/                   # Core system components
│   │   ├── agent_coordinator.py # Multi-agent orchestration
│   │   ├── adaptive_engine.py  # Real-time adaptation
│   │   ├── safety_system.py    # Safety guardrails
│   │   └── parent_dashboard.py # Parent interface backend
│   ├── memory/                 # Memory and persistence
│   │   └── student_memory.py   # Long-term learning data
│   ├── tools/                  # Educational tools
│   │   ├── problem_generator.py
│   │   ├── explanation_engine.py
│   │   ├── answer_checker.py
│   │   └── hint_provider.py
│   ├── ui/                     # User interfaces
│   │   ├── parent_dashboard_app.py # Web application
│   │   └── templates/          # HTML templates
│   └── data/                   # Curriculum and knowledge base
│       ├── curriculum_data.json
│       └── learning_plan.json
├── docs/                       # Design documentation
│   ├── project-charter.md      # Mission, KPIs, success metrics
│   ├── architecture.md         # System architecture design
│   ├── agent-design.md         # Multi-agent system design
│   ├── curriculum-design.md    # Learning path and dependencies
│   └── safety-requirements.md  # Safety and HITL specifications
└── requirements.txt            # Python dependencies
```

### Multi-Agent System

1. **Tutor Agent**: Primary teaching interface, handles student interactions
2. **Curriculum Agent**: Manages learning paths, prerequisites, and content sequencing
3. **Motivation Agent**: Maintains engagement through gamification and emotional support
4. **Assessment Agent**: Evaluates progress, identifies gaps, adjusts difficulty
5. **Agent Coordinator**: Orchestrates communication between agents

### Key Features

- **Adaptive Learning Engine**: Real-time difficulty adjustment based on performance
- **Memory System**: Persistent storage of learning patterns and student profiles
- **Safety System**: Content filtering, session limits, and alert generation
- **Parent Dashboard**: Web-based monitoring and control interface
- **Real-time Updates**: WebSocket-based live updates for parents

## Development Phases

### Phase 1: Foundation & Curriculum Design
- **Task 1**: Project Charter & Success Metrics
- **Task 2**: Knowledge Base Engineering
- **Task 3**: Curriculum Plan Design

### Phase 2: Core Agent Implementation
- **Task 4**: Agent Tools Development
- **Task 5**: System Prompt Engineering
- **Task 6**: Teaching & Reflection Loop

### Phase 3: Advanced System Development
- **Task 7**: Multi-Agent System Architecture
- **Task 8**: Memory & Long-Term Adaptation
- **Task 9**: Safety Guardrails & HITL

### Phase 4: Deployment & Testing
- **Task 10**: UI Design & System Testing

## Key Agentic Patterns Implemented

1. **Goal Setting and Monitoring** - Continuous tracking against KPIs
2. **Knowledge Retrieval (RAG)** - Structured curriculum knowledge base
3. **Planning** - Adaptive learning path management
4. **Tool Use** - Specialized teaching tools and functions
5. **Reflection** - Self-correcting teaching strategies
6. **Multi-Agent Collaboration** - Specialized agent roles
7. **Learning and Adaptation** - Long-term performance optimization
8. **Guardrails/Safety** - Child-safe content and interactions
9. **Human-in-the-Loop** - Parental oversight and control
10. **Evaluation and Monitoring** - Continuous system assessment

## Getting Started

1. Review the project charter in `docs/project-charter.md`
2. Examine the system architecture in `docs/architecture.md`
3. Follow the development phases in sequential order
4. Run tests after each major milestone

## Success Metrics

- **Child Performance**: 90% accuracy on practice tests within 3 weeks per topic
- **Agent Performance**: Average of 1 re-explanation per concept per session
- **Engagement**: Sustained 15-minute learning sessions
- **Safety**: Zero inappropriate content incidents
- **Adaptation**: Measurable improvement in learning path efficiency over time

## License

This project is developed for educational purposes as part of the SEAMO preparation program.