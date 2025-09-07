# Chapter 5: Tool Use

**Pages:** 15  
**Complexity:** Intermediate to Advanced  
**Prerequisites:** Understanding of API integration and function calling

## 🎯 Learning Objectives

By the end of this chapter, you will:
- Understand tool integration patterns in agentic systems
- Implement dynamic tool selection and orchestration
- Design robust tool calling workflows
- Build systems that can discover and utilize external capabilities

## 📖 What is Tool Use?

Tool Use is an agentic design pattern that enables AI systems to extend their capabilities by integrating with external tools, APIs, and services. This pattern transforms static AI models into dynamic agents that can perform actions in the real world, access live data, and leverage specialized functionalities.

### Key Characteristics:
- **Capability Extension**: Expand beyond native AI model limitations
- **Dynamic Selection**: Choose appropriate tools based on task requirements
- **Orchestration**: Coordinate multiple tools to complete complex workflows
- **Error Handling**: Manage tool failures and fallback strategies

## 🔧 Core Implementation Patterns

### 1. Basic Tool Integration
```python
import json
from typing import Dict, List, Any, Optional
from abc import ABC, abstractmethod

class Tool(ABC):
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.usage_count = 0
        self.success_rate = 1.0
    
    @abstractmethod
    def execute(self, **kwargs) -> Dict[str, Any]:
        """Execute the tool with given parameters"""
        pass
    
    @abstractmethod
    def get_schema(self) -> Dict[str, Any]:
        """Return the tool's parameter schema"""
        pass
    
    def validate_parameters(self, parameters: Dict[str, Any]) -> bool:
        """Validate parameters against schema"""
        schema = self.get_schema()
        required_params = schema.get('required', [])
        
        # Check required parameters
        for param in required_params:
            if param not in parameters:
                return False
        
        return True

class WebSearchTool(Tool):
    def __init__(self, api_key: str):
        super().__init__(
            name="web_search",
            description="Search the web for current information"
        )
        self.api_key = api_key
    
    def execute(self, query: str, num_results: int = 5) -> Dict[str, Any]:
        try:
            # Simulate web search API call
            results = self._perform_search(query, num_results)
            self.usage_count += 1
            return {
                'success': True,
                'results': results,
                'query': query,
                'num_results': len(results)
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'query': query
            }
    
    def get_schema(self) -> Dict[str, Any]:
        return {
            'type': 'object',
            'properties': {
                'query': {
                    'type': 'string',
                    'description': 'Search query string'
                },
                'num_results': {
                    'type': 'integer',
                    'description': 'Number of results to return',
                    'default': 5,
                    'minimum': 1,
                    'maximum': 20
                }
            },
            'required': ['query']
        }
    
    def _perform_search(self, query: str, num_results: int) -> List[Dict[str, str]]:
        # Simulate search results
        return [
            {
                'title': f"Result {i+1} for {query}",
                'url': f"https://example.com/result{i+1}",
                'snippet': f"This is a sample snippet for result {i+1}"
            }
            for i in range(num_results)
        ]

class CalculatorTool(Tool):
    def __init__(self):
        super().__init__(
            name="calculator",
            description="Perform mathematical calculations"
        )
    
    def execute(self, expression: str) -> Dict[str, Any]:
        try:
            # Safe evaluation of mathematical expressions
            result = self._safe_eval(expression)
            self.usage_count += 1
            return {
                'success': True,
                'result': result,
                'expression': expression
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'expression': expression
            }
    
    def get_schema(self) -> Dict[str, Any]:
        return {
            'type': 'object',
            'properties': {
                'expression': {
                    'type': 'string',
                    'description': 'Mathematical expression to evaluate'
                }
            },
            'required': ['expression']
        }
    
    def _safe_eval(self, expression: str) -> float:
        # Implement safe mathematical evaluation
        # This is a simplified version - use a proper math parser in production
        allowed_chars = set('0123456789+-*/().= ')
        if not all(c in allowed_chars for c in expression):
            raise ValueError("Invalid characters in expression")
        
        return eval(expression)  # Note: Use ast.literal_eval or similar in production

class ToolUseAgent:
    def __init__(self):
        self.tools: Dict[str, Tool] = {}
        self.tool_usage_history = []
        self.max_tool_calls_per_task = 10
    
    def register_tool(self, tool: Tool):
        """Register a tool for use by the agent"""
        self.tools[tool.name] = tool
        print(f"Registered tool: {tool.name}")
    
    def get_available_tools(self) -> List[Dict[str, Any]]:
        """Get list of available tools with their schemas"""
        return [
            {
                'name': tool.name,
                'description': tool.description,
                'schema': tool.get_schema()
            }
            for tool in self.tools.values()
        ]
    
    def process_task_with_tools(self, task: str) -> Dict[str, Any]:
        """Process a task using available tools"""
        tool_calls = []
        current_context = {'task': task, 'results': []}
        
        for call_count in range(self.max_tool_calls_per_task):
            # Determine if tools are needed and which ones
            tool_decision = self._decide_tool_usage(current_context)
            
            if not tool_decision['use_tool']:
                break
            
            # Execute the selected tool
            tool_result = self._execute_tool(
                tool_decision['tool_name'],
                tool_decision['parameters']
            )
            
            tool_calls.append({
                'call_number': call_count + 1,
                'tool_name': tool_decision['tool_name'],
                'parameters': tool_decision['parameters'],
                'result': tool_result
            })
            
            # Update context with tool result
            current_context['results'].append(tool_result)
            
            # Check if task is complete
            if self._is_task_complete(current_context):
                break
        
        # Generate final response
        final_response = self._generate_final_response(current_context, tool_calls)
        
        return {
            'task': task,
            'tool_calls': tool_calls,
            'final_response': final_response,
            'total_tool_calls': len(tool_calls)
        }
    
    def _decide_tool_usage(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Decide whether to use a tool and which one"""
        decision_prompt = f"""
        Given the current context, decide if a tool should be used:
        
        Task: {context['task']}
        Previous results: {context['results']}
        
        Available tools:
        {json.dumps(self.get_available_tools(), indent=2)}
        
        Should a tool be used? If yes, which tool and with what parameters?
        Respond in JSON format:
        {{
            "use_tool": true/false,
            "tool_name": "tool_name" or null,
            "parameters": {{}} or null,
            "reasoning": "explanation"
        }}
        """
        
        # This would typically be an LLM call
        # For demonstration, we'll use a simple heuristic
        task_lower = context['task'].lower()
        
        if 'search' in task_lower or 'find' in task_lower:
            return {
                'use_tool': True,
                'tool_name': 'web_search',
                'parameters': {'query': context['task']},
                'reasoning': 'Task requires searching for information'
            }
        elif any(op in task_lower for op in ['calculate', 'compute', '+', '-', '*', '/']):
            # Extract mathematical expression (simplified)
            return {
                'use_tool': True,
                'tool_name': 'calculator',
                'parameters': {'expression': '2+2'},  # Simplified
                'reasoning': 'Task requires mathematical calculation'
            }
        else:
            return {
                'use_tool': False,
                'tool_name': None,
                'parameters': None,
                'reasoning': 'No tool needed for this task'
            }
    
    def _execute_tool(self, tool_name: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a specific tool with given parameters"""
        if tool_name not in self.tools:
            return {
                'success': False,
                'error': f'Tool {tool_name} not found'
            }
        
        tool = self.tools[tool_name]
        
        # Validate parameters
        if not tool.validate_parameters(parameters):
            return {
                'success': False,
                'error': 'Invalid parameters for tool'
            }
        
        # Execute tool
        result = tool.execute(**parameters)
        
        # Record usage
        self.tool_usage_history.append({
            'tool_name': tool_name,
            'parameters': parameters,
            'result': result,
            'timestamp': time.time()
        })
        
        return result
    
    def _is_task_complete(self, context: Dict[str, Any]) -> bool:
        """Determine if the task is complete"""
        # Simple heuristic - in practice, this would be more sophisticated
        return len(context['results']) > 0 and context['results'][-1].get('success', False)
    
    def _generate_final_response(self, context: Dict[str, Any], tool_calls: List[Dict[str, Any]]) -> str:
        """Generate final response based on context and tool results"""
        if not tool_calls:
            return "Task completed without using tools."
        
        successful_calls = [call for call in tool_calls if call['result'].get('success')]
        
        if successful_calls:
            return f"Task completed using {len(successful_calls)} tool call(s). Results obtained successfully."
        else:
            return "Task attempted but tool calls were unsuccessful."
```

### 2. Dynamic Tool Discovery and Selection
```python
class ToolRegistry:
    def __init__(self):
        self.tools: Dict[str, Tool] = {}
        self.tool_categories: Dict[str, List[str]] = {}
        self.tool_performance: Dict[str, Dict[str, float]] = {}
    
    def register_tool(self, tool: Tool, category: str = 'general'):
        """Register a tool with category information"""
        self.tools[tool.name] = tool
        
        if category not in self.tool_categories:
            self.tool_categories[category] = []
        self.tool_categories[category].append(tool.name)
        
        # Initialize performance tracking
        self.tool_performance[tool.name] = {
            'success_rate': 1.0,
            'avg_execution_time': 0.0,
            'usage_count': 0
        }
    
    def discover_tools_for_task(self, task_description: str, task_type: str = None) -> List[str]:
        """Discover relevant tools for a given task"""
        relevant_tools = []
        
        # Category-based discovery
        if task_type and task_type in self.tool_categories:
            relevant_tools.extend(self.tool_categories[task_type])
        
        # Semantic matching (simplified)
        task_keywords = self._extract_keywords(task_description)
        for tool_name, tool in self.tools.items():
            tool_keywords = self._extract_keywords(tool.description)
            if self._calculate_similarity(task_keywords, tool_keywords) > 0.3:
                if tool_name not in relevant_tools:
                    relevant_tools.append(tool_name)
        
        # Rank by performance and relevance
        return self._rank_tools_by_performance(relevant_tools)
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract keywords from text (simplified)"""
        import re
        words = re.findall(r'\b\w+\b', text.lower())
        # Filter out common words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'}
        return [word for word in words if word not in stop_words]
    
    def _calculate_similarity(self, keywords1: List[str], keywords2: List[str]) -> float:
        """Calculate similarity between keyword sets"""
        if not keywords1 or not keywords2:
            return 0.0
        
        intersection = set(keywords1) & set(keywords2)
        union = set(keywords1) | set(keywords2)
        
        return len(intersection) / len(union) if union else 0.0
    
    def _rank_tools_by_performance(self, tool_names: List[str]) -> List[str]:
        """Rank tools by performance metrics"""
        def performance_score(tool_name: str) -> float:
            perf = self.tool_performance.get(tool_name, {})
            success_rate = perf.get('success_rate', 0.5)
            usage_count = perf.get('usage_count', 0)
            
            # Combine success rate with usage count (experience)
            experience_factor = min(usage_count / 10, 1.0)  # Cap at 10 uses
            return success_rate * 0.7 + experience_factor * 0.3
        
        return sorted(tool_names, key=performance_score, reverse=True)
    
    def update_tool_performance(self, tool_name: str, success: bool, execution_time: float):
        """Update performance metrics for a tool"""
        if tool_name not in self.tool_performance:
            return
        
        perf = self.tool_performance[tool_name]
        
        # Update success rate (exponential moving average)
        alpha = 0.1
        current_success = 1.0 if success else 0.0
        perf['success_rate'] = (1 - alpha) * perf['success_rate'] + alpha * current_success
        
        # Update average execution time
        perf['usage_count'] += 1
        perf['avg_execution_time'] = (
            (perf['avg_execution_time'] * (perf['usage_count'] - 1) + execution_time) / 
            perf['usage_count']
        )

class SmartToolUseAgent:
    def __init__(self, tool_registry: ToolRegistry):
        self.tool_registry = tool_registry
        self.execution_history = []
        self.learning_enabled = True
    
    def process_task_intelligently(self, task: str, task_type: str = None) -> Dict[str, Any]:
        """Process task with intelligent tool selection"""
        # Discover relevant tools
        relevant_tools = self.tool_registry.discover_tools_for_task(task, task_type)
        
        if not relevant_tools:
            return {
                'task': task,
                'result': 'No suitable tools found for this task',
                'tools_used': []
            }
        
        # Execute with the best available tools
        execution_plan = self._create_execution_plan(task, relevant_tools)
        results = self._execute_plan(execution_plan)
        
        # Learn from execution
        if self.learning_enabled:
            self._learn_from_execution(task, execution_plan, results)
        
        return {
            'task': task,
            'execution_plan': execution_plan,
            'results': results,
            'tools_used': [step['tool_name'] for step in execution_plan]
        }
    
    def _create_execution_plan(self, task: str, available_tools: List[str]) -> List[Dict[str, Any]]:
        """Create an execution plan using available tools"""
        # Simplified planning - in practice, this would be more sophisticated
        plan = []
        
        # For demonstration, use the first available tool
        if available_tools:
            tool_name = available_tools[0]
            tool = self.tool_registry.tools[tool_name]
            
            # Generate parameters based on task (simplified)
            parameters = self._generate_parameters_for_task(task, tool)
            
            plan.append({
                'step': 1,
                'tool_name': tool_name,
                'parameters': parameters,
                'expected_outcome': 'Task completion'
            })
        
        return plan
    
    def _generate_parameters_for_task(self, task: str, tool: Tool) -> Dict[str, Any]:
        """Generate appropriate parameters for a tool based on the task"""
        schema = tool.get_schema()
        parameters = {}
        
        # Simple parameter generation based on schema
        for param_name, param_info in schema.get('properties', {}).items():
            if param_name in schema.get('required', []):
                if param_info['type'] == 'string':
                    parameters[param_name] = task  # Use task as default string parameter
                elif param_info['type'] == 'integer':
                    parameters[param_name] = param_info.get('default', 1)
        
        return parameters
    
    def _execute_plan(self, execution_plan: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Execute the planned steps"""
        results = []
        
        for step in execution_plan:
            start_time = time.time()
            
            tool_name = step['tool_name']
            parameters = step['parameters']
            
            # Execute the tool
            tool = self.tool_registry.tools[tool_name]
            result = tool.execute(**parameters)
            
            execution_time = time.time() - start_time
            
            # Update performance metrics
            self.tool_registry.update_tool_performance(
                tool_name, 
                result.get('success', False), 
                execution_time
            )
            
            results.append({
                'step': step['step'],
                'tool_name': tool_name,
                'parameters': parameters,
                'result': result,
                'execution_time': execution_time
            })
        
        return results
    
    def _learn_from_execution(self, task: str, plan: List[Dict[str, Any]], results: List[Dict[str, Any]]):
        """Learn from execution outcomes to improve future performance"""
        execution_record = {
            'task': task,
            'plan': plan,
            'results': results,
            'success': all(r['result'].get('success', False) for r in results),
            'timestamp': time.time()
        }
        
        self.execution_history.append(execution_record)
        
        # Analyze patterns for future improvement
        self._analyze_execution_patterns()
    
    def _analyze_execution_patterns(self):
        """Analyze execution history to identify patterns"""
        if len(self.execution_history) < 5:
            return  # Need more data
        
        # Analyze success patterns by tool combination
        # This is where machine learning could be applied
        recent_executions = self.execution_history[-10:]
        
        # Simple pattern analysis
        tool_success_rates = {}
        for execution in recent_executions:
            for result in execution['results']:
                tool_name = result['tool_name']
                success = result['result'].get('success', False)
                
                if tool_name not in tool_success_rates:
                    tool_success_rates[tool_name] = []
                tool_success_rates[tool_name].append(success)
        
        # Update tool preferences based on recent performance
        for tool_name, successes in tool_success_rates.items():
            recent_success_rate = sum(successes) / len(successes)
            # This could influence future tool selection
```

### 3. Tool Orchestration and Workflow Management
```python
class ToolWorkflow:
    def __init__(self, name: str):
        self.name = name
        self.steps = []
        self.dependencies = {}
        self.parallel_groups = []
    
    def add_step(self, step_id: str, tool_name: str, parameters: Dict[str, Any], 
                 depends_on: List[str] = None):
        """Add a step to the workflow"""
        step = {
            'id': step_id,
            'tool_name': tool_name,
            'parameters': parameters,
            'depends_on': depends_on or [],
            'status': 'pending'
        }
        
        self.steps.append(step)
        self.dependencies[step_id] = depends_on or []
    
    def add_parallel_group(self, step_ids: List[str]):
        """Mark steps that can be executed in parallel"""
        self.parallel_groups.append(step_ids)
    
    def get_executable_steps(self) -> List[str]:
        """Get steps that are ready to execute"""
        executable = []
        
        for step in self.steps:
            if step['status'] != 'pending':
                continue
            
            # Check if all dependencies are completed
            dependencies_met = all(
                self._get_step_status(dep_id) == 'completed'
                for dep_id in self.dependencies[step['id']]
            )
            
            if dependencies_met:
                executable.append(step['id'])
        
        return executable
    
    def _get_step_status(self, step_id: str) -> str:
        """Get the status of a specific step"""
        for step in self.steps:
            if step['id'] == step_id:
                return step['status']
        return 'not_found'
    
    def mark_step_completed(self, step_id: str):
        """Mark a step as completed"""
        for step in self.steps:
            if step['id'] == step_id:
                step['status'] = 'completed'
                break
    
    def mark_step_failed(self, step_id: str):
        """Mark a step as failed"""
        for step in self.steps:
            if step['id'] == step_id:
                step['status'] = 'failed'
                break

class WorkflowExecutor:
    def __init__(self, tool_registry: ToolRegistry):
        self.tool_registry = tool_registry
        self.active_workflows = {}
        self.execution_results = {}
    
    def execute_workflow(self, workflow: ToolWorkflow) -> Dict[str, Any]:
        """Execute a complete workflow"""
        workflow_id = f"{workflow.name}_{int(time.time())}"
        self.active_workflows[workflow_id] = workflow
        self.execution_results[workflow_id] = {}
        
        max_iterations = 100  # Prevent infinite loops
        iteration = 0
        
        while iteration < max_iterations:
            executable_steps = workflow.get_executable_steps()
            
            if not executable_steps:
                # Check if workflow is complete
                if self._is_workflow_complete(workflow):
                    break
                else:
                    # Workflow is stuck - handle failed dependencies
                    self._handle_workflow_failure(workflow_id, workflow)
                    break
            
            # Execute steps (can be parallel)
            parallel_groups = self._group_parallel_steps(executable_steps, workflow)
            
            for group in parallel_groups:
                if len(group) == 1:
                    # Sequential execution
                    self._execute_step(workflow_id, workflow, group[0])
                else:
                    # Parallel execution
                    self._execute_steps_parallel(workflow_id, workflow, group)
            
            iteration += 1
        
        return {
            'workflow_id': workflow_id,
            'status': 'completed' if self._is_workflow_complete(workflow) else 'failed',
            'results': self.execution_results[workflow_id],
            'iterations': iteration
        }
    
    def _execute_step(self, workflow_id: str, workflow: ToolWorkflow, step_id: str):
        """Execute a single workflow step"""
        step = self._get_step_by_id(workflow, step_id)
        if not step:
            return
        
        tool_name = step['tool_name']
        parameters = step['parameters']
        
        # Resolve parameter references to previous step results
        resolved_parameters = self._resolve_parameter_references(workflow_id, parameters)
        
        # Execute the tool
        if tool_name in self.tool_registry.tools:
            tool = self.tool_registry.tools[tool_name]
            result = tool.execute(**resolved_parameters)
            
            # Store result
            self.execution_results[workflow_id][step_id] = result
            
            # Update step status
            if result.get('success', False):
                workflow.mark_step_completed(step_id)
            else:
                workflow.mark_step_failed(step_id)
        else:
            # Tool not found
            workflow.mark_step_failed(step_id)
            self.execution_results[workflow_id][step_id] = {
                'success': False,
                'error': f'Tool {tool_name} not found'
            }
    
    def _execute_steps_parallel(self, workflow_id: str, workflow: ToolWorkflow, step_ids: List[str]):
        """Execute multiple steps in parallel"""
        import concurrent.futures
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=len(step_ids)) as executor:
            futures = {
                executor.submit(self._execute_step, workflow_id, workflow, step_id): step_id
                for step_id in step_ids
            }
            
            # Wait for all to complete
            concurrent.futures.wait(futures.keys())
    
    def _resolve_parameter_references(self, workflow_id: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Resolve references to previous step results in parameters"""
        resolved = {}
        
        for key, value in parameters.items():
            if isinstance(value, str) and value.startswith('${'):
                # Parameter reference format: ${step_id.result_key}
                ref = value[2:-1]  # Remove ${ and }
                if '.' in ref:
                    step_id, result_key = ref.split('.', 1)
                    if (workflow_id in self.execution_results and 
                        step_id in self.execution_results[workflow_id]):
                        step_result = self.execution_results[workflow_id][step_id]
                        resolved[key] = step_result.get(result_key, value)
                    else:
                        resolved[key] = value  # Keep original if reference not found
                else:
                    resolved[key] = value
            else:
                resolved[key] = value
        
        return resolved
    
    def _get_step_by_id(self, workflow: ToolWorkflow, step_id: str) -> Optional[Dict[str, Any]]:
        """Get a step by its ID"""
        for step in workflow.steps:
            if step['id'] == step_id:
                return step
        return None
    
    def _is_workflow_complete(self, workflow: ToolWorkflow) -> bool:
        """Check if all workflow steps are completed"""
        return all(step['status'] in ['completed', 'skipped'] for step in workflow.steps)
    
    def _group_parallel_steps(self, executable_steps: List[str], workflow: ToolWorkflow) -> List[List[str]]:
        """Group steps that can be executed in parallel"""
        groups = []
        remaining_steps = executable_steps.copy()
        
        # Check for defined parallel groups
        for parallel_group in workflow.parallel_groups:
            group_steps = [step for step in parallel_group if step in remaining_steps]
            if len(group_steps) > 1:
                groups.append(group_steps)
                for step in group_steps:
                    remaining_steps.remove(step)
        
        # Add remaining steps as individual groups
        for step in remaining_steps:
            groups.append([step])
        
        return groups
    
    def _handle_workflow_failure(self, workflow_id: str, workflow: ToolWorkflow):
        """Handle workflow failure scenarios"""
        failed_steps = [step for step in workflow.steps if step['status'] == 'failed']
        
        for step in failed_steps:
            self.execution_results[workflow_id][step['id']] = {
                'success': False,
                'error': 'Workflow execution failed due to dependency failure'
            }
```

## 🎯 Practical Use Cases

### 1. Research Assistant with Multiple Tools
```python
class ResearchAssistant:
    def __init__(self):
        self.tool_registry = ToolRegistry()
        self.workflow_executor = WorkflowExecutor(self.tool_registry)
        
        # Register research tools
        self._setup_research_tools()
    
    def _setup_research_tools(self):
        """Setup tools for research tasks"""
        # Web search tool
        web_search = WebSearchTool(api_key="demo_key")
        self.tool_registry.register_tool(web_search, 'information')
        
        # Academic paper search tool
        paper_search = AcademicPaperSearchTool()
        self.tool_registry.register_tool(paper_search, 'academic')
        
        # Data analysis tool
        data_analyzer = DataAnalysisTool()
        self.tool_registry.register_tool(data_analyzer, 'analysis')
        
        # Citation formatter
        citation_formatter = CitationFormatterTool()
        self.tool_registry.register_tool(citation_formatter, 'formatting')
    
    def conduct_research(self, research_topic: str, depth: str = 'standard') -> Dict[str, Any]:
        """Conduct comprehensive research on a topic"""
        # Create research workflow
        workflow = ToolWorkflow(f"research_{research_topic.replace(' ', '_')}")
        
        # Step 1: Initial web search
        workflow.add_step(
            'initial_search',
            'web_search',
            {'query': research_topic, 'num_results': 10}
        )
        
        # Step 2: Academic paper search
        workflow.add_step(
            'academic_search',
            'academic_paper_search',
            {'query': research_topic, 'max_papers': 5}
        )
        
        # Step 3: Analyze gathered data (depends on both searches)
        workflow.add_step(
            'data_analysis',
            'data_analyzer',
            {
                'web_results': '${initial_search.results}',
                'academic_results': '${academic_search.papers}'
            },
            depends_on=['initial_search', 'academic_search']
        )
        
        # Step 4: Format citations
        workflow.add_step(
            'format_citations',
            'citation_formatter',
            {
                'papers': '${academic_search.papers}',
                'style': 'APA'
            },
            depends_on=['academic_search']
        )
        
        # Mark parallel execution for independent searches
        workflow.add_parallel_group(['initial_search', 'academic_search'])
        
        # Execute the research workflow
        result = self.workflow_executor.execute_workflow(workflow)
        
        return {
            'research_topic': research_topic,
            'workflow_result': result,
            'summary': self._generate_research_summary(result)
        }
    
    def _generate_research_summary(self, workflow_result: Dict[str, Any]) -> str:
        """Generate a summary of research findings"""
        if workflow_result['status'] != 'completed':
            return "Research workflow did not complete successfully."
        
        results = workflow_result['results']
        
        summary_parts = []
        
        if 'initial_search' in results and results['initial_search'].get('success'):
            num_web_results = len(results['initial_search'].get('results', []))
            summary_parts.append(f"Found {num_web_results} web sources")
        
        if 'academic_search' in results and results['academic_search'].get('success'):
            num_papers = len(results['academic_search'].get('papers', []))
            summary_parts.append(f"Found {num_papers} academic papers")
        
        if 'data_analysis' in results and results['data_analysis'].get('success'):
            summary_parts.append("Completed data analysis")
        
        if 'format_citations' in results and results['format_citations'].get('success'):
            summary_parts.append("Formatted citations")
        
        return "Research completed: " + ", ".join(summary_parts)

# Additional tool implementations for the research assistant
class AcademicPaperSearchTool(Tool):
    def __init__(self):
        super().__init__(
            name="academic_paper_search",
            description="Search for academic papers and publications"
        )
    
    def execute(self, query: str, max_papers: int = 5) -> Dict[str, Any]:
        # Simulate academic paper search
        papers = [
            {
                'title': f"Academic Paper {i+1} on {query}",
                'authors': [f"Author {i+1}A", f"Author {i+1}B"],
                'journal': f"Journal of {query} Studies",
                'year': 2020 + i,
                'doi': f"10.1000/journal.{i+1}"
            }
            for i in range(max_papers)
        ]
        
        return {
            'success': True,
            'papers': papers,
            'query': query
        }
    
    def get_schema(self) -> Dict[str, Any]:
        return {
            'type': 'object',
            'properties': {
                'query': {
                    'type': 'string',
                    'description': 'Academic search query'
                },
                'max_papers': {
                    'type': 'integer',
                    'description': 'Maximum number of papers to return',
                    'default': 5
                }
            },
            'required': ['query']
        }

class DataAnalysisTool(Tool):
    def __init__(self):
        super().__init__(
            name="data_analyzer",
            description="Analyze and synthesize research data"
        )
    
    def execute(self, web_results: List[Dict], academic_results: List[Dict]) -> Dict[str, Any]:
        # Simulate data analysis
        analysis = {
            'total_sources': len(web_results) + len(academic_results),
            'web_sources': len(web_results),
            'academic_sources': len(academic_results),
            'key_themes': ['Theme 1', 'Theme 2', 'Theme 3'],
            'confidence_score': 0.85
        }
        
        return {
            'success': True,
            'analysis': analysis
        }
    
    def get_schema(self) -> Dict[str, Any]:
        return {
            'type': 'object',
            'properties': {
                'web_results': {
                    'type': 'array',
                    'description': 'Web search results to analyze'
                },
                'academic_results': {
                    'type': 'array',
                    'description': 'Academic search results to analyze'
                }
            },
            'required': ['web_results', 'academic_results']
        }

class CitationFormatterTool(Tool):
    def __init__(self):
        super().__init__(
            name="citation_formatter",
            description="Format academic citations in various styles"
        )
    
    def execute(self, papers: List[Dict], style: str = 'APA') -> Dict[str, Any]:
        # Simulate citation formatting
        formatted_citations = []
        
        for paper in papers:
            if style.upper() == 'APA':
                authors = ', '.join(paper.get('authors', []))
                citation = f"{authors} ({paper.get('year')}). {paper.get('title')}. {paper.get('journal')}."
            else:
                citation = f"Citation for {paper.get('title')} in {style} style"
            
            formatted_citations.append(citation)
        
        return {
            'success': True,
            'citations': formatted_citations,
            'style': style
        }
    
    def get_schema(self) -> Dict[str, Any]:
        return {
            'type': 'object',
            'properties': {
                'papers': {
                    'type': 'array',
                    'description': 'Papers to format citations for'
                },
                'style': {
                    'type': 'string',
                    'description': 'Citation style (APA, MLA, Chicago, etc.)',
                    'default': 'APA'
                }
            },
            'required': ['papers']
        }
```

### 2. E-commerce Automation System
```python
class EcommerceAutomationSystem:
    def __init__(self):
        self.tool_registry = ToolRegistry()
        self.workflow_executor = WorkflowExecutor(self.tool_registry)
        
        # Register e-commerce tools
        self._setup_ecommerce_tools()
    
    def _setup_ecommerce_tools(self):
        """Setup tools for e-commerce automation"""
        # Inventory management
        inventory_tool = InventoryManagementTool()
        self.tool_registry.register_tool(inventory_tool, 'inventory')
        
        # Price monitoring
        price_monitor = PriceMonitoringTool()
        self.tool_registry.register_tool(price_monitor, 'pricing')
        
        # Order processing
        order_processor = OrderProcessingTool()
        self.tool_registry.register_tool(order_processor, 'orders')
        
        # Customer notification
        notification_tool = CustomerNotificationTool()
        self.tool_registry.register_tool(notification_tool, 'communication')
    
    def process_order_fulfillment(self, order_id: str) -> Dict[str, Any]:
        """Process complete order fulfillment workflow"""
        workflow = ToolWorkflow(f"order_fulfillment_{order_id}")
        
        # Step 1: Check inventory
        workflow.add_step(
            'check_inventory',
            'inventory_management',
            {'action': 'check', 'order_id': order_id}
        )
        
        # Step 2: Process payment (depends on inventory check)
        workflow.add_step(
            'process_payment',
            'order_processing',
            {'action': 'payment', 'order_id': order_id},
            depends_on=['check_inventory']
        )
        
        # Step 3: Update inventory (depends on payment)
        workflow.add_step(
            'update_inventory',
            'inventory_management',
            {'action': 'update', 'order_id': order_id},
            depends_on=['process_payment']
        )
        
        # Step 4: Send confirmation (depends on payment)
        workflow.add_step(
            'send_confirmation',
            'customer_notification',
            {
                'type': 'order_confirmation',
                'order_id': order_id,
                'customer_id': '${process_payment.customer_id}'
            },
            depends_on=['process_payment']
        )
        
        # Execute workflow
        result = self.workflow_executor.execute_workflow(workflow)
        
        return {
            'order_id': order_id,
            'fulfillment_result': result,
            'status': 'completed' if result['status'] == 'completed' else 'failed'
        }

# E-commerce tool implementations
class InventoryManagementTool(Tool):
    def __init__(self):
        super().__init__(
            name="inventory_management",
            description="Manage product inventory levels"
        )
        self.inventory = {}  # Simulated inventory database
    
    def execute(self, action: str, order_id: str, **kwargs) -> Dict[str, Any]:
        if action == 'check':
            return self._check_inventory(order_id)
        elif action == 'update':
            return self._update_inventory(order_id)
        else:
            return {'success': False, 'error': f'Unknown action: {action}'}
    
    def _check_inventory(self, order_id: str) -> Dict[str, Any]:
        # Simulate inventory check
        return {
            'success': True,
            'available': True,
            'order_id': order_id,
            'items_available': 5
        }
    
    def _update_inventory(self, order_id: str) -> Dict[str, Any]:
        # Simulate inventory update
        return {
            'success': True,
            'order_id': order_id,
            'inventory_updated': True
        }
    
    def get_schema(self) -> Dict[str, Any]:
        return {
            'type': 'object',
            'properties': {
                'action': {
                    'type': 'string',
                    'enum': ['check', 'update'],
                    'description': 'Inventory action to perform'
                },
                'order_id': {
                    'type': 'string',
                    'description': 'Order ID to process'
                }
            },
            'required': ['action', 'order_id']
        }
```

## 🛡️ Error Handling and Resilience

### Tool Failure Management
```python
class ResilientToolExecutor:
    def __init__(self, tool_registry: ToolRegistry):
        self.tool_registry = tool_registry
        self.retry_config = {
            'max_retries': 3,
            'backoff_factor': 2,
            'timeout': 30
        }
        self.fallback_strategies = {}
    
    def execute_with_resilience(self, tool_name: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute tool with retry logic and fallback strategies"""
        last_error = None
        
        for attempt in range(self.retry_config['max_retries']):
            try:
                # Add timeout wrapper
                result = self._execute_with_timeout(tool_name, parameters)
                
                if result.get('success', False):
                    return result
                else:
                    last_error = result.get('error', 'Unknown error')
                    
            except Exception as e:
                last_error = str(e)
            
            # Wait before retry (exponential backoff)
            if attempt < self.retry_config['max_retries'] - 1:
                wait_time = self.retry_config['backoff_factor'] ** attempt
                time.sleep(wait_time)
        
        # All retries failed, try fallback strategy
        if tool_name in self.fallback_strategies:
            return self._execute_fallback(tool_name, parameters, last_error)
        
        return {
            'success': False,
            'error': f'Tool execution failed after {self.retry_config["max_retries"]} attempts: {last_error}',
            'attempts': self.retry_config['max_retries']
        }
    
    def _execute_with_timeout(self, tool_name: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute tool with timeout"""
        import signal
        
        def timeout_handler(signum, frame):
            raise TimeoutError("Tool execution timed out")
        
        # Set timeout
        signal.signal(signal.SIGALRM, timeout_handler)
        signal.alarm(self.retry_config['timeout'])
        
        try:
            tool = self.tool_registry.tools[tool_name]
            result = tool.execute(**parameters)
            return result
        finally:
            signal.alarm(0)  # Cancel timeout
    
    def register_fallback_strategy(self, primary_tool: str, fallback_tool: str, 
                                 parameter_mapping: Dict[str, str] = None):
        """Register a fallback strategy for a tool"""
        self.fallback_strategies[primary_tool] = {
            'fallback_tool': fallback_tool,
            'parameter_mapping': parameter_mapping or {}
        }
    
    def _execute_fallback(self, failed_tool: str, original_parameters: Dict[str, Any], 
                         error: str) -> Dict[str, Any]:
        """Execute fallback strategy"""
        fallback_config = self.fallback_strategies[failed_tool]
        fallback_tool = fallback_config['fallback_tool']
        parameter_mapping = fallback_config['parameter_mapping']
        
        # Map parameters for fallback tool
        fallback_parameters = {}
        for original_param, fallback_param in parameter_mapping.items():
            if original_param in original_parameters:
                fallback_parameters[fallback_param] = original_parameters[original_param]
        
        # Add unmapped parameters directly
        for param, value in original_parameters.items():
            if param not in parameter_mapping:
                fallback_parameters[param] = value
        
        # Execute fallback tool
        try:
            fallback_result = self.tool_registry.tools[fallback_tool].execute(**fallback_parameters)
            fallback_result['fallback_used'] = True
            fallback_result['original_error'] = error
            return fallback_result
        except Exception as e:
            return {
                'success': False,
                'error': f'Both primary tool ({failed_tool}) and fallback tool ({fallback_tool}) failed',
                'primary_error': error,
                'fallback_error': str(e)
            }
```

## 📊 Performance Monitoring and Analytics

### Tool Usage Analytics
```python
class ToolAnalytics:
    def __init__(self):
        self.usage_stats = {}
        self.performance_metrics = {}
        self.error_tracking = {}
    
    def record_tool_usage(self, tool_name: str, execution_time: float, 
                         success: bool, parameters: Dict[str, Any]):
        """Record tool usage statistics"""
        if tool_name not in self.usage_stats:
            self.usage_stats[tool_name] = {
                'total_calls': 0,
                'successful_calls': 0,
                'total_execution_time': 0.0,
                'parameter_patterns': {}
            }
        
        stats = self.usage_stats[tool_name]
        stats['total_calls'] += 1
        stats['total_execution_time'] += execution_time
        
        if success:
            stats['successful_calls'] += 1
        
        # Track parameter patterns
        param_signature = self._create_parameter_signature(parameters)
        if param_signature not in stats['parameter_patterns']:
            stats['parameter_patterns'][param_signature] = 0
        stats['parameter_patterns'][param_signature] += 1
    
    def generate_analytics_report(self) -> Dict[str, Any]:
        """Generate comprehensive analytics report"""
        report = {
            'tool_performance': {},
            'usage_patterns': {},
            'recommendations': []
        }
        
        for tool_name, stats in self.usage_stats.items():
            # Calculate performance metrics
            success_rate = stats['successful_calls'] / stats['total_calls'] if stats['total_calls'] > 0 else 0
            avg_execution_time = stats['total_execution_time'] / stats['total_calls'] if stats['total_calls'] > 0 else 0
            
            report['tool_performance'][tool_name] = {
                'success_rate': success_rate,
                'average_execution_time': avg_execution_time,
                'total_usage': stats['total_calls'],
                'reliability_score': self._calculate_reliability_score(stats)
            }
            
            # Identify usage patterns
            most_common_params = max(stats['parameter_patterns'].items(), 
                                   key=lambda x: x[1]) if stats['parameter_patterns'] else None
            
            report['usage_patterns'][tool_name] = {
                'most_common_parameters': most_common_params[0] if most_common_params else None,
                'parameter_diversity': len(stats['parameter_patterns'])
            }
            
            # Generate recommendations
            if success_rate < 0.8:
                report['recommendations'].append(
                    f"Tool '{tool_name}' has low success rate ({success_rate:.2%}). Consider reviewing implementation or parameters."
                )
            
            if avg_execution_time > 10.0:
                report['recommendations'].append(
                    f"Tool '{tool_name}' has high average execution time ({avg_execution_time:.2f}s). Consider optimization."
                )
        
        return report
    
    def _create_parameter_signature(self, parameters: Dict[str, Any]) -> str:
        """Create a signature for parameter patterns"""
        # Simplified signature based on parameter keys and types
        signature_parts = []
        for key, value in sorted(parameters.items()):
            value_type = type(value).__name__
            signature_parts.append(f"{key}:{value_type}")
        return "|".join(signature_parts)
    
    def _calculate_reliability_score(self, stats: Dict[str, Any]) -> float:
        """Calculate a reliability score for the tool"""
        success_rate = stats['successful_calls'] / stats['total_calls'] if stats['total_calls'] > 0 else 0
        usage_factor = min(stats['total_calls'] / 100, 1.0)  # More usage = more reliable data
        
        return success_rate * 0.8 + usage_factor * 0.2
```

## 🎓 Best Practices

### 1. Tool Design
- **Clear Interfaces**: Define clear, consistent tool interfaces
- **Robust Error Handling**: Implement comprehensive error handling
- **Parameter Validation**: Validate all input parameters
- **Documentation**: Provide clear documentation and examples

### 2. Tool Selection
- **Capability Matching**: Match tools to task requirements
- **Performance Consideration**: Consider execution time and resource usage
- **Reliability Assessment**: Track and use reliability metrics
- **Fallback Strategies**: Implement fallback options for critical tools

### 3. Workflow Design
- **Dependency Management**: Clearly define step dependencies
- **Parallel Execution**: Utilize parallelization where possible
- **Error Recovery**: Design workflows to handle partial failures
- **Monitoring**: Implement comprehensive workflow monitoring

## 🎯 Chapter Summary

Tool Use enables agentic systems to extend their capabilities through integration with external tools and services. Key takeaways:

- **Capability Extension**: Expand AI capabilities through tool integration
- **Dynamic Selection**: Intelligently choose appropriate tools for tasks
- **Workflow Orchestration**: Coordinate multiple tools for complex workflows
- **Resilience**: Implement robust error handling and fallback strategies
- **Performance Monitoring**: Track and optimize tool usage patterns

Master tool use to build systems that can leverage the full ecosystem of available capabilities.

---

**Next Chapter**: [Chapter 6: Planning](./chapter-06-planning.md) - Learn how to implement strategic planning and goal decomposition in agentic systems.