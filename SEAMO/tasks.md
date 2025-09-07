
### **Project Blueprint: Agentic AI Math Tutor for SEAMO**

#### **Phase 1: Foundation & Curriculum Design (The "Mission")**

* **Task 1: Define the Core Mission & Success Metrics**
    * **Objective:** To establish a clear, measurable definition of success that will guide the entire project and the agent's goal-seeking behavior.
    * **Context:** This is the foundational first step. Without a precise goal, the agent cannot be effectively designed or evaluated. This task precedes all technical development.
    * **Environment:** Project management document (e.g., Google Docs, Notion). nghbgbgggggg
    * 
    * **Key Activities:**
        1.  Formalize the project's mission statement (e.g., "Create an engaging AI tutor to prepare a 6-year-old for the SEAMO Grade 1/2 exam, fostering a positive attitude towards math.").
        2.  Define specific, measurable, achievable, relevant, and time-bound (SMART) KPIs. Examples:
            * *Child Performance:* "Achieve 90% accuracy on practice tests for the 'Number Patterns' topic within 3 weeks of starting the module."
            * *Agent Performance:* "Reduce the need for re-explanations on a single concept to an average of 1 per session."
    * **Expected Output:** A **Project Charter Document** outlining the mission, scope, KPIs, and target completion date.
    * **Relevant Agentic Pattern:** **Goal Setting and Monitoring**. This charter is the master goal the agent system will continuously monitor its performance against.

* **Task 2: Engineer the Knowledge Base (The Agent's "Environment")**
    * **Objective:** To create a structured, comprehensive, and machine-readable repository of all the knowledge the agent needs to teach the curriculum effectively.
    * **Context:** This task can only begin after Task 1 is complete, as the mission defines the scope of knowledge required. This forms the "external world" the agent perceives.
    * **Environment:** Python scripts for data processing, JSON files or a simple database (like SQLite) for storage.
    * **Key Activities:**
        1.  **Collect Raw Data:** Download SEAMO syllabi, past exam papers, and age-appropriate math workbooks.
        2.  **Structure and Tag Data:** Convert the raw data into a structured format (e.g., a list of JSON objects). Each object should represent a single problem or concept and must be tagged with metadata: `{ "topic": "Logic", "difficulty": 3, "question_type": "Visual Puzzle", "question_text": "...", "correct_answer": "...", "explanation_analogy": "...", "explanation_visual_cue": "..." }`.
        3.  **Chunk Explanations:** Break down long teaching paragraphs into smaller, single-idea "chunks" for easier retrieval.
    * **Expected Output:** A structured data file (e.g., `curriculum_data.json`) that acts as the agent's complete knowledge base.
    * **Relevant Agentic Pattern:** **Knowledge Retrieval (RAG)**. A high-quality, structured knowledge base is essential for the RAG pattern to function reliably.

* **Task 3: Design the Curriculum Plan**
    * **Objective:** To create a logical, scaffolded learning path that ensures concepts are taught in the correct order of dependency.
    * **Context:** This requires the structured data from Task 2 to understand all the topics that need to be organized.
    * **Environment:** Diagramming tool (like Miro or Lucidchart) for visualization, and a data file (JSON) to store the final plan.
    * **Key Activities:**
        1.  **Identify Dependencies:** Map out which topics must be mastered before others (e.g., `Addition` -> `Multiplication`).
        2.  **Visualize the Learning Graph:** Create a flowchart that shows the progression from one topic to the next.
        3.  **Codify the Plan:** Translate the visual graph into a structured format that the agent can read, like `{ "topic": "Addition", "next_topic": "Subtraction", "prerequisites": ["Number Recognition"] }`.
    * **Expected Output:** A **Visual Learning Path Diagram** and a corresponding `learning_plan.json` file.
    * **Relevant Agentic Pattern:** **Planning**. This codified plan is the high-level strategy the agent will execute.

---

#### **Phase 2: Core Agent Implementation (Level 2: Strategic Problem-Solver)**

* **Task 4: Develop Agent Tools (Function Calling)**
    * **Objective:** To equip the agent with the specific functions (tools) it needs to perform its teaching duties.
    * **Context:** This is the first major coding task. It requires the `curriculum_data.json` from Task 2 to function.
    * **Environment:** Python programming environment. Each tool is a separate Python function.
    * **Key Activities:**
        1.  Implement `problem_generator(topic, difficulty)`: A function that reads `curriculum_data.json` and returns a problem matching the criteria.
        2.  Implement `explanation_engine(topic, style)`: A function that retrieves a specific explanation chunk from the knowledge base.
        3.  Implement `answer_checker(user_answer, correct_answer)`: A simple function that returns `True` or `False`.
        4.  Implement `hint_provider(problem_id)`: A function that retrieves a pre-written hint associated with a problem.
    * **Expected Output:** A set of well-documented Python functions (`tools.py`) that the main agent can import and call.
    * **Relevant Agentic Pattern:** **Tool Use**. This directly implements the agent's ability to act upon its environment (the knowledge base).

* **Task 5: Engineer the Agent's Core Prompt**
    * **Objective:** To define the agent's personality, rules of engagement, and decision-making framework through a master prompt.
    * **Context:** This task defines the "soul" of the agent. It should be done before the main loop is coded, as the prompt will guide the agent's logic.
    * **Environment:** A text file (`system_prompt.txt`) that will be loaded into the agent's code.
    * **Key Activities:**
        1.  **Persona Definition:** Write a detailed persona. Example: "You are Professor Astro, a friendly robot who loves math. Your goal is to make learning fun and build the user's confidence."
        2.  **Instructional Logic:** Define the core logic in the prompt. Example: "If the user gets an answer wrong, first use the `hint_provider` tool. If they are still wrong, use the `explanation_engine` tool with a new style and then use the `problem_generator` tool to create an easier problem."
    * **Expected Output:** A final, comprehensive `system_prompt.txt` file.
    * **Relevant Agentic Pattern:** This is the core of **Context Engineering**, as described in the appendix of your document.

* **Task 6: Build the Teaching & Reflection Loop**
    * **Objective:** To implement the main operational cycle where the agent teaches, evaluates the outcome, and adaptively responds within a single session.
    * **Context:** This integrates the tools from Task 4 and the prompt from Task 5 into a working application.
    * **Environment:** The main Python application file (e.g., `tutor_agent.py`).
    * **Key Activities:**
        1.  Code the primary loop that orchestrates the `Thought -> Action -> Observation` cycle.
        2.  **Action:** The agent decides which tool to call based on the user's input and the system prompt's logic.
        3.  **Observation:** The agent receives the output from the tool (e.g., the child's answer is incorrect).
        4.  **Reflection:** Based on the observation, the agent's next "Thought" is to follow the self-correction logic defined in its prompt (e.g., "The user struggled. My next action is to provide a hint.").
    * **Expected Output:** A runnable Python script that can conduct a single, adaptive math lesson on a pre-defined topic.
    * **Relevant Agentic Pattern:** **Reflection**. The agent's ability to change its teaching strategy based on the child's response is a direct implementation of this pattern.

---

#### **Phase 3 & 4: Advanced System Development (Level 3 & Adaptation)**

* **Task 7: Decompose into a Multi-Agent System**
    * **Objective:** To increase sophistication and modularity by distributing responsibilities among specialized agents.
    * **Context:** This refactors the single agent from Phase 2 into a collaborative team.
    * **Environment:** Python environment, likely using a framework like LangGraph or CrewAI to manage agent states and communication.
    * **Key Activities:**
        1.  Create separate agent definitions for the `Tutor Agent`, `Curriculum Agent`, and `Motivation Agent`.
        2.  Define the communication protocol: How they pass information (e.g., the `Curriculum Agent` passes a JSON object with `{"topic": "...", "difficulty": ...}` to the `Tutor Agent`).
        3.  Implement the manager-worker hierarchy where the `Curriculum Agent` orchestrates the others.
    * **Expected Output:** A multi-agent application structure where different agents handle distinct parts of the logic.
    * **Relevant Agentic Pattern:** **Multi-Agent Collaboration**.

* **Task 8: Implement Memory and Long-Term Adaptation**
    * **Objective:** To give the system the ability to learn and adapt the entire curriculum plan over time based on the child's long-term performance.
    * **Context:** This task provides the "learning" capability to the `Curriculum Agent` designed in Task 7.
    * **Environment:** Python code for the `Curriculum Agent` and a persistent database (e.g., SQLite, Firebase).
    * **Key Activities:**
        1.  **Database Schema:** Design a simple database to log every question, the child's answer, and the date.
        2.  **Memory Tools:** Create tools for the agents to `write_to_memory` and `read_from_memory`.
        3.  **Analysis Logic:** Program a function for the `Curriculum Agent` that runs periodically (e.g., once a week). This function queries the database to calculate performance statistics for each topic.
        4.  **Adaptive Planning:** Based on the analysis, the `Curriculum Agent` will re-order the `learning_plan.json` to prioritize topics with lower scores.
    * **Expected Output:** A system where the learning path is no longer static but dynamically changes each week based on performance data.
    * **Relevant Agentic Pattern:** **Learning and Adaptation**.

* **Task 9: Implement Safety Guardrails & HITL**
    * **Objective:** To ensure the agent operates safely and to provide a mechanism for parental oversight and intervention.
    * **Context:** This is a critical non-functional requirement for an application designed for children.
    * **Environment:** Python code for middleware, separate UI for the parent dashboard.
    * **Key Activities:**
        1.  **Guardrail Implementation:** Code the input/output filtering layers and topic restrictions.
        2.  **Parent Dashboard UI:** Design a simple web interface that reads from the memory database to display progress charts.
        3.  **Intervention Controls:** Add buttons to the dashboard that allow a parent to override the agent's plan (e.g., "Practice Addition today" or "Set difficulty to easy").
    * **Expected Output:** A secure agent and a functional web dashboard for parental control.
    * **Relevant Agentic Patterns:** **Guardrails/Safety Patterns** and **Human-in-the-Loop (HITL)**.

---

#### **Phase 5: Deployment**

* **Task 10: Final UI Design and System Testing**
    * **Objective:** To create a polished, child-friendly user interface and conduct final testing.
    * **Context:** This is the final step before the application is ready for regular use.
    * **Environment:** Front-end development framework (like React or simple HTML/CSS/JS), testing frameworks (like Pytest).
    * **Key Activities:**
        1.  Develop the child-facing UI with a focus on engagement (avatars, animations, sound effects).
        2.  Conduct end-to-end testing of the full multi-agent system.
        3.  Perform User Acceptance Testing (UAT) with your child to gather feedback on usability and fun-factor.
    * **Expected Output:** A fully deployed and tested web application.
    * **Relevant Agentic Pattern:** **Evaluation and Monitoring**. This final testing phase ensures the system meets the goals defined in Task 1.