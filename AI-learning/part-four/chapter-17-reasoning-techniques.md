# Chapter 17: Reasoning Techniques

## Learning Objectives

By the end of this chapter, you will be able to:
- Understand different types of reasoning in agentic systems
- Implement logical reasoning patterns for complex problem-solving
- Apply probabilistic reasoning for uncertainty handling
- Use causal reasoning for understanding cause-and-effect relationships
- Combine multiple reasoning techniques for robust decision-making
- Evaluate reasoning quality and correctness

## Overview

Reasoning is the cognitive process of drawing conclusions, making inferences, and solving problems based on available information. In agentic systems, reasoning techniques enable AI agents to:

- **Make logical deductions** from given premises
- **Handle uncertainty** and incomplete information
- **Understand causality** and predict consequences
- **Plan and strategize** for complex goals
- **Learn from experience** and adapt reasoning patterns

## Key Characteristics

### Systematic Inference
- **Structured Logic**: Following formal rules of inference
- **Evidence-Based**: Grounding conclusions in available data
- **Consistency**: Maintaining logical coherence across reasoning steps
- **Transparency**: Providing clear reasoning chains

### Uncertainty Management
- **Probabilistic Reasoning**: Handling uncertain information
- **Confidence Estimation**: Quantifying certainty in conclusions
- **Risk Assessment**: Evaluating potential outcomes
- **Robust Decision Making**: Making good decisions under uncertainty

### Adaptive Learning
- **Pattern Recognition**: Identifying recurring reasoning patterns
- **Experience Integration**: Learning from past reasoning outcomes
- **Strategy Refinement**: Improving reasoning approaches over time
- **Meta-Reasoning**: Reasoning about reasoning processes

## Core Implementation Patterns

### Pattern 1: Logical Reasoning Engine

```python
from typing import List, Dict, Set, Optional, Union, Tuple
from enum import Enum
from dataclasses import dataclass
import json
from abc import ABC, abstractmethod

class LogicalOperator(Enum):
    """Logical operators for reasoning"""
    AND = "and"
    OR = "or"
    NOT = "not"
    IMPLIES = "implies"
    IFF = "iff"  # if and only if
    EXISTS = "exists"
    FORALL = "forall"

@dataclass
class Fact:
    """Represents a logical fact"""
    predicate: str
    arguments: List[str]
    truth_value: bool = True
    confidence: float = 1.0
    
    def __str__(self) -> str:
        args_str = ", ".join(self.arguments) if self.arguments else ""
        neg = "¬" if not self.truth_value else ""
        return f"{neg}{self.predicate}({args_str})"
    
    def __hash__(self) -> int:
        return hash((self.predicate, tuple(self.arguments), self.truth_value))

@dataclass
class Rule:
    """Represents a logical rule (premise -> conclusion)"""
    rule_id: str
    premises: List[Union[Fact, 'LogicalExpression']]
    conclusion: Union[Fact, 'LogicalExpression']
    confidence: float = 1.0
    
    def __str__(self) -> str:
        premises_str = " ∧ ".join(str(p) for p in self.premises)
        return f"{premises_str} → {self.conclusion}"

@dataclass
class LogicalExpression:
    """Represents a complex logical expression"""
    operator: LogicalOperator
    operands: List[Union[Fact, 'LogicalExpression']]
    
    def __str__(self) -> str:
        if self.operator == LogicalOperator.NOT:
            return f"¬({self.operands[0]})"
        elif self.operator in [LogicalOperator.AND, LogicalOperator.OR]:
            op_symbol = " ∧ " if self.operator == LogicalOperator.AND else " ∨ "
            return f"({op_symbol.join(str(op) for op in self.operands)})"
        elif self.operator == LogicalOperator.IMPLIES:
            return f"({self.operands[0]} → {self.operands[1]})"
        else:
            return f"{self.operator.value}({', '.join(str(op) for op in self.operands)})"

class LogicalReasoningEngine:
    """Engine for logical reasoning and inference"""
    
    def __init__(self):
        self.facts: Set[Fact] = set()
        self.rules: List[Rule] = []
        self.inference_history: List[Dict[str, any]] = []
        
    def add_fact(self, fact: Fact):
        """Add a fact to the knowledge base"""
        self.facts.add(fact)
        self.inference_history.append({
            "type": "fact_added",
            "fact": str(fact),
            "timestamp": self._get_timestamp()
        })
    
    def add_rule(self, rule: Rule):
        """Add a rule to the knowledge base"""
        self.rules.append(rule)
        self.inference_history.append({
            "type": "rule_added",
            "rule": str(rule),
            "timestamp": self._get_timestamp()
        })
    
    def query(self, query_fact: Fact) -> Dict[str, any]:
        """Query the knowledge base for a fact"""
        # Direct fact lookup
        if query_fact in self.facts:
            return {
                "result": True,
                "confidence": query_fact.confidence,
                "method": "direct_lookup",
                "reasoning_chain": [str(query_fact)]
            }
        
        # Try to infer the fact using rules
        inference_result = self._forward_chaining(query_fact)
        if inference_result["result"]:
            return inference_result
        
        # Try backward chaining
        backward_result = self._backward_chaining(query_fact)
        return backward_result
    
    def _forward_chaining(self, target_fact: Fact) -> Dict[str, any]:
        """Forward chaining inference"""
        new_facts = set(self.facts)
        reasoning_chain = []
        max_iterations = 100
        iteration = 0
        
        while iteration < max_iterations:
            iteration += 1
            facts_added = False
            
            for rule in self.rules:
                if self._can_apply_rule(rule, new_facts):
                    # Check if all premises are satisfied
                    premises_satisfied = True
                    min_confidence = 1.0
                    
                    for premise in rule.premises:
                        if isinstance(premise, Fact):
                            if premise not in new_facts:
                                premises_satisfied = False
                                break
                            else:
                                # Find the actual fact to get confidence
                                for fact in new_facts:
                                    if self._facts_match(fact, premise):
                                        min_confidence = min(min_confidence, fact.confidence)
                                        break
                        else:
                            # Handle logical expressions
                            expr_result = self._evaluate_expression(premise, new_facts)
                            if not expr_result["result"]:
                                premises_satisfied = False
                                break
                            min_confidence = min(min_confidence, expr_result["confidence"])
                    
                    if premises_satisfied:
                        # Apply rule to derive conclusion
                        if isinstance(rule.conclusion, Fact):
                            new_fact = Fact(
                                predicate=rule.conclusion.predicate,
                                arguments=rule.conclusion.arguments.copy(),
                                truth_value=rule.conclusion.truth_value,
                                confidence=min_confidence * rule.confidence
                            )
                            
                            if new_fact not in new_facts:
                                new_facts.add(new_fact)
                                facts_added = True
                                reasoning_chain.append({
                                    "rule": str(rule),
                                    "derived_fact": str(new_fact),
                                    "confidence": new_fact.confidence
                                })
                                
                                # Check if we derived the target fact
                                if self._facts_match(new_fact, target_fact):
                                    return {
                                        "result": True,
                                        "confidence": new_fact.confidence,
                                        "method": "forward_chaining",
                                        "reasoning_chain": reasoning_chain,
                                        "iterations": iteration
                                    }
            
            if not facts_added:
                break
        
        return {
            "result": False,
            "confidence": 0.0,
            "method": "forward_chaining",
            "reasoning_chain": reasoning_chain,
            "iterations": iteration
        }
    
    def _backward_chaining(self, target_fact: Fact) -> Dict[str, any]:
        """Backward chaining inference"""
        return self._backward_chaining_recursive(target_fact, set(), [])
    
    def _backward_chaining_recursive(self, goal: Fact, visited: Set[str], 
                                   reasoning_chain: List[str]) -> Dict[str, any]:
        """Recursive backward chaining"""
        goal_str = str(goal)
        
        # Avoid infinite recursion
        if goal_str in visited:
            return {"result": False, "confidence": 0.0, "reason": "circular_dependency"}
        
        visited.add(goal_str)
        
        # Check if goal is already a known fact
        for fact in self.facts:
            if self._facts_match(fact, goal):
                return {
                    "result": True,
                    "confidence": fact.confidence,
                    "method": "backward_chaining",
                    "reasoning_chain": reasoning_chain + [f"Found fact: {goal_str}"]
                }
        
        # Try to prove goal using rules
        for rule in self.rules:
            if isinstance(rule.conclusion, Fact) and self._facts_match(rule.conclusion, goal):
                # Try to prove all premises
                all_premises_proven = True
                min_confidence = rule.confidence
                current_chain = reasoning_chain + [f"Trying rule: {str(rule)}"]
                
                for premise in rule.premises:
                    if isinstance(premise, Fact):
                        premise_result = self._backward_chaining_recursive(
                            premise, visited.copy(), current_chain
                        )
                        
                        if not premise_result["result"]:
                            all_premises_proven = False
                            break
                        
                        min_confidence = min(min_confidence, premise_result["confidence"])
                        current_chain.extend(premise_result.get("reasoning_chain", []))
                
                if all_premises_proven:
                    return {
                        "result": True,
                        "confidence": min_confidence,
                        "method": "backward_chaining",
                        "reasoning_chain": current_chain + [f"Proved: {goal_str}"]
                    }
        
        return {
            "result": False,
            "confidence": 0.0,
            "method": "backward_chaining",
            "reasoning_chain": reasoning_chain + [f"Cannot prove: {goal_str}"]
        }
    
    def _can_apply_rule(self, rule: Rule, facts: Set[Fact]) -> bool:
        """Check if a rule can be applied given current facts"""
        for premise in rule.premises:
            if isinstance(premise, Fact):
                if premise not in facts:
                    return False
            else:
                # Handle logical expressions
                expr_result = self._evaluate_expression(premise, facts)
                if not expr_result["result"]:
                    return False
        return True
    
    def _evaluate_expression(self, expression: LogicalExpression, 
                           facts: Set[Fact]) -> Dict[str, any]:
        """Evaluate a logical expression against current facts"""
        if expression.operator == LogicalOperator.AND:
            min_confidence = 1.0
            for operand in expression.operands:
                if isinstance(operand, Fact):
                    if operand not in facts:
                        return {"result": False, "confidence": 0.0}
                    # Find confidence
                    for fact in facts:
                        if self._facts_match(fact, operand):
                            min_confidence = min(min_confidence, fact.confidence)
                            break
                else:
                    sub_result = self._evaluate_expression(operand, facts)
                    if not sub_result["result"]:
                        return {"result": False, "confidence": 0.0}
                    min_confidence = min(min_confidence, sub_result["confidence"])
            
            return {"result": True, "confidence": min_confidence}
        
        elif expression.operator == LogicalOperator.OR:
            max_confidence = 0.0
            any_true = False
            
            for operand in expression.operands:
                if isinstance(operand, Fact):
                    if operand in facts:
                        any_true = True
                        for fact in facts:
                            if self._facts_match(fact, operand):
                                max_confidence = max(max_confidence, fact.confidence)
                                break
                else:
                    sub_result = self._evaluate_expression(operand, facts)
                    if sub_result["result"]:
                        any_true = True
                        max_confidence = max(max_confidence, sub_result["confidence"])
            
            return {"result": any_true, "confidence": max_confidence}
        
        elif expression.operator == LogicalOperator.NOT:
            operand = expression.operands[0]
            if isinstance(operand, Fact):
                # Check if the negated fact exists
                negated_fact = Fact(
                    predicate=operand.predicate,
                    arguments=operand.arguments,
                    truth_value=not operand.truth_value
                )
                if negated_fact in facts:
                    for fact in facts:
                        if self._facts_match(fact, negated_fact):
                            return {"result": True, "confidence": fact.confidence}
                return {"result": False, "confidence": 0.0}
            else:
                sub_result = self._evaluate_expression(operand, facts)
                return {
                    "result": not sub_result["result"],
                    "confidence": 1.0 - sub_result["confidence"] if sub_result["result"] else 1.0
                }
        
        return {"result": False, "confidence": 0.0}
    
    def _facts_match(self, fact1: Fact, fact2: Fact) -> bool:
        """Check if two facts match (same predicate, arguments, and truth value)"""
        return (fact1.predicate == fact2.predicate and 
                fact1.arguments == fact2.arguments and 
                fact1.truth_value == fact2.truth_value)
    
    def _get_timestamp(self) -> float:
        """Get current timestamp"""
        import time
        return time.time()
    
    def explain_reasoning(self, query_fact: Fact) -> str:
        """Provide human-readable explanation of reasoning"""
        result = self.query(query_fact)
        
        explanation = f"Query: {query_fact}\n"
        explanation += f"Result: {result['result']}\n"
        explanation += f"Confidence: {result['confidence']:.2f}\n"
        explanation += f"Method: {result['method']}\n\n"
        
        if "reasoning_chain" in result:
            explanation += "Reasoning Chain:\n"
            for i, step in enumerate(result["reasoning_chain"], 1):
                explanation += f"{i}. {step}\n"
        
        return explanation
    
    def get_knowledge_summary(self) -> Dict[str, any]:
        """Get summary of current knowledge base"""
        return {
            "total_facts": len(self.facts),
            "total_rules": len(self.rules),
            "facts": [str(fact) for fact in self.facts],
            "rules": [str(rule) for rule in self.rules],
            "inference_history_length": len(self.inference_history)
        }
```

### Pattern 2: Probabilistic Reasoning System

```python
import numpy as np
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from collections import defaultdict
import math

@dataclass
class ProbabilisticFact:
    """Represents a fact with probability"""
    predicate: str
    arguments: List[str]
    probability: float
    evidence: List[str] = None
    
    def __post_init__(self):
        if self.evidence is None:
            self.evidence = []
        # Ensure probability is valid
        self.probability = max(0.0, min(1.0, self.probability))
    
    def __str__(self) -> str:
        args_str = ", ".join(self.arguments) if self.arguments else ""
        return f"P({self.predicate}({args_str})) = {self.probability:.3f}"

@dataclass
class ConditionalProbability:
    """Represents conditional probability P(A|B)"""
    event_a: str  # Consequent
    event_b: str  # Antecedent
    probability: float
    
    def __str__(self) -> str:
        return f"P({self.event_a}|{self.event_b}) = {self.probability:.3f}"

class BayesianNetwork:
    """Bayesian network for probabilistic reasoning"""
    
    def __init__(self):
        self.nodes: Dict[str, Dict[str, any]] = {}
        self.edges: Dict[str, List[str]] = defaultdict(list)  # parent -> children
        self.conditional_probabilities: Dict[str, Dict[Tuple, float]] = defaultdict(dict)
        self.evidence: Dict[str, bool] = {}
        
    def add_node(self, node_name: str, prior_probability: float = 0.5):
        """Add a node to the Bayesian network"""
        self.nodes[node_name] = {
            "prior_probability": prior_probability,
            "parents": [],
            "children": []
        }
    
    def add_edge(self, parent: str, child: str):
        """Add a directed edge (dependency) between nodes"""
        if parent not in self.nodes or child not in self.nodes:
            raise ValueError("Both parent and child nodes must exist")
        
        self.edges[parent].append(child)
        self.nodes[child]["parents"].append(parent)
        self.nodes[parent]["children"].append(child)
    
    def set_conditional_probability(self, child: str, parent_values: Tuple[bool, ...], 
                                  probability: float):
        """Set conditional probability P(child=True | parents=parent_values)"""
        if child not in self.nodes:
            raise ValueError(f"Node {child} does not exist")
        
        self.conditional_probabilities[child][parent_values] = probability
    
    def set_evidence(self, node: str, value: bool):
        """Set evidence for a node"""
        if node not in self.nodes:
            raise ValueError(f"Node {node} does not exist")
        
        self.evidence[node] = value
    
    def clear_evidence(self):
        """Clear all evidence"""
        self.evidence.clear()
    
    def query_probability(self, query_node: str, query_value: bool = True) -> float:
        """Query probability of a node given current evidence"""
        if query_node in self.evidence:
            return 1.0 if self.evidence[query_node] == query_value else 0.0
        
        # Use variable elimination for exact inference
        return self._variable_elimination(query_node, query_value)
    
    def _variable_elimination(self, query_node: str, query_value: bool) -> float:
        """Perform variable elimination for exact inference"""
        # Simplified variable elimination - for complex networks, 
        # use specialized libraries like pgmpy
        
        # Get all nodes except query node
        elimination_order = [node for node in self.nodes.keys() 
                           if node != query_node and node not in self.evidence]
        
        # Create initial factors
        factors = self._create_initial_factors()
        
        # Eliminate variables one by one
        for var in elimination_order:
            factors = self._eliminate_variable(var, factors)
        
        # Compute final probability
        return self._compute_final_probability(query_node, query_value, factors)
    
    def _create_initial_factors(self) -> List[Dict[str, any]]:
        """Create initial factors for variable elimination"""
        factors = []
        
        for node in self.nodes:
            if node in self.evidence:
                # Evidence factor
                factor = {
                    "variables": [node],
                    "values": {(self.evidence[node],): 1.0, (not self.evidence[node],): 0.0}
                }
            else:
                # CPT factor
                parents = self.nodes[node]["parents"]
                variables = parents + [node]
                values = {}
                
                # Generate all combinations of parent values
                if not parents:
                    # Root node - use prior probability
                    prior = self.nodes[node]["prior_probability"]
                    values[(True,)] = prior
                    values[(False,)] = 1.0 - prior
                else:
                    for parent_combo in self._generate_combinations(len(parents)):
                        # Get conditional probability
                        cond_prob = self.conditional_probabilities[node].get(
                            parent_combo, 0.5
                        )
                        
                        values[parent_combo + (True,)] = cond_prob
                        values[parent_combo + (False,)] = 1.0 - cond_prob
                
                factor = {"variables": variables, "values": values}
            
            factors.append(factor)
        
        return factors
    
    def _eliminate_variable(self, var: str, factors: List[Dict[str, any]]) -> List[Dict[str, any]]:
        """Eliminate a variable from factors"""
        # Find factors containing the variable
        relevant_factors = [f for f in factors if var in f["variables"]]
        other_factors = [f for f in factors if var not in f["variables"]]
        
        if not relevant_factors:
            return factors
        
        # Multiply relevant factors
        combined_factor = self._multiply_factors(relevant_factors)
        
        # Sum out the variable
        marginalized_factor = self._marginalize_factor(combined_factor, var)
        
        return other_factors + [marginalized_factor]
    
    def _multiply_factors(self, factors: List[Dict[str, any]]) -> Dict[str, any]:
        """Multiply multiple factors"""
        if not factors:
            return {"variables": [], "values": {}}
        
        if len(factors) == 1:
            return factors[0]
        
        # Start with first factor
        result = factors[0].copy()
        
        # Multiply with remaining factors
        for factor in factors[1:]:
            result = self._multiply_two_factors(result, factor)
        
        return result
    
    def _multiply_two_factors(self, factor1: Dict[str, any], 
                            factor2: Dict[str, any]) -> Dict[str, any]:
        """Multiply two factors"""
        # Combine variables
        vars1 = factor1["variables"]
        vars2 = factor2["variables"]
        combined_vars = list(dict.fromkeys(vars1 + vars2))  # Remove duplicates, preserve order
        
        # Create new factor
        new_values = {}
        
        # Generate all combinations for combined variables
        for combo in self._generate_combinations(len(combined_vars)):
            # Extract values for each original factor
            val1_combo = tuple(combo[combined_vars.index(var)] for var in vars1)
            val2_combo = tuple(combo[combined_vars.index(var)] for var in vars2)
            
            val1 = factor1["values"].get(val1_combo, 0.0)
            val2 = factor2["values"].get(val2_combo, 0.0)
            
            new_values[combo] = val1 * val2
        
        return {"variables": combined_vars, "values": new_values}
    
    def _marginalize_factor(self, factor: Dict[str, any], var: str) -> Dict[str, any]:
        """Marginalize (sum out) a variable from a factor"""
        variables = factor["variables"]
        if var not in variables:
            return factor
        
        var_index = variables.index(var)
        new_variables = [v for v in variables if v != var]
        new_values = defaultdict(float)
        
        for combo, value in factor["values"].items():
            # Remove the marginalized variable from the combination
            new_combo = tuple(combo[i] for i in range(len(combo)) if i != var_index)
            new_values[new_combo] += value
        
        return {"variables": new_variables, "values": dict(new_values)}
    
    def _compute_final_probability(self, query_node: str, query_value: bool, 
                                 factors: List[Dict[str, any]]) -> float:
        """Compute final probability from remaining factors"""
        # Find factor containing query node
        query_factor = None
        for factor in factors:
            if query_node in factor["variables"]:
                query_factor = factor
                break
        
        if not query_factor:
            return 0.5  # Default probability
        
        # Sum all probabilities to normalize
        total_prob = sum(query_factor["values"].values())
        
        if total_prob == 0:
            return 0.0
        
        # Find probability for query value
        query_index = query_factor["variables"].index(query_node)
        query_prob = 0.0
        
        for combo, prob in query_factor["values"].items():
            if combo[query_index] == query_value:
                query_prob += prob
        
        return query_prob / total_prob if total_prob > 0 else 0.0
    
    def _generate_combinations(self, num_vars: int) -> List[Tuple[bool, ...]]:
        """Generate all boolean combinations for given number of variables"""
        if num_vars == 0:
            return [()]
        
        combinations = []
        for i in range(2 ** num_vars):
            combo = tuple(bool(i & (1 << j)) for j in range(num_vars))
            combinations.append(combo)
        
        return combinations
    
    def get_network_info(self) -> Dict[str, any]:
        """Get information about the network structure"""
        return {
            "nodes": list(self.nodes.keys()),
            "edges": dict(self.edges),
            "evidence": self.evidence.copy(),
            "total_nodes": len(self.nodes),
            "total_edges": sum(len(children) for children in self.edges.values())
        }

class ProbabilisticReasoningEngine:
    """Engine for probabilistic reasoning"""
    
    def __init__(self):
        self.bayesian_network = BayesianNetwork()
        self.probabilistic_facts: List[ProbabilisticFact] = []
        self.reasoning_history: List[Dict[str, any]] = []
        
    def add_probabilistic_fact(self, fact: ProbabilisticFact):
        """Add a probabilistic fact"""
        self.probabilistic_facts.append(fact)
        
        # Add to Bayesian network if not exists
        fact_name = f"{fact.predicate}_{hash(tuple(fact.arguments)) % 1000}"
        if fact_name not in self.bayesian_network.nodes:
            self.bayesian_network.add_node(fact_name, fact.probability)
        
        self.reasoning_history.append({
            "type": "probabilistic_fact_added",
            "fact": str(fact),
            "timestamp": self._get_timestamp()
        })
    
    def add_conditional_dependency(self, cause: str, effect: str, 
                                 probability_given_cause: float,
                                 probability_given_no_cause: float = None):
        """Add conditional dependency between events"""
        if probability_given_no_cause is None:
            probability_given_no_cause = 0.1  # Default low probability
        
        # Add nodes if they don't exist
        if cause not in self.bayesian_network.nodes:
            self.bayesian_network.add_node(cause)
        if effect not in self.bayesian_network.nodes:
            self.bayesian_network.add_node(effect)
        
        # Add edge
        self.bayesian_network.add_edge(cause, effect)
        
        # Set conditional probabilities
        self.bayesian_network.set_conditional_probability(effect, (True,), probability_given_cause)
        self.bayesian_network.set_conditional_probability(effect, (False,), probability_given_no_cause)
        
        self.reasoning_history.append({
            "type": "conditional_dependency_added",
            "cause": cause,
            "effect": effect,
            "probability_given_cause": probability_given_cause,
            "probability_given_no_cause": probability_given_no_cause,
            "timestamp": self._get_timestamp()
        })
    
    def set_evidence(self, event: str, observed: bool):
        """Set evidence for an event"""
        self.bayesian_network.set_evidence(event, observed)
        
        self.reasoning_history.append({
            "type": "evidence_set",
            "event": event,
            "observed": observed,
            "timestamp": self._get_timestamp()
        })
    
    def query_probability(self, event: str) -> Dict[str, any]:
        """Query probability of an event given current evidence"""
        probability = self.bayesian_network.query_probability(event, True)
        
        result = {
            "event": event,
            "probability": probability,
            "confidence_interval": self._calculate_confidence_interval(probability),
            "evidence_used": self.bayesian_network.evidence.copy(),
            "reasoning_method": "bayesian_inference"
        }
        
        self.reasoning_history.append({
            "type": "probability_query",
            "query": event,
            "result": result,
            "timestamp": self._get_timestamp()
        })
        
        return result
    
    def explain_probability(self, event: str) -> str:
        """Provide explanation for probability calculation"""
        result = self.query_probability(event)
        
        explanation = f"Probability Analysis for: {event}\n"
        explanation += f"Calculated Probability: {result['probability']:.3f}\n"
        explanation += f"Confidence Interval: {result['confidence_interval']}\n\n"
        
        if result["evidence_used"]:
            explanation += "Evidence Used:\n"
            for evidence_event, value in result["evidence_used"].items():
                explanation += f"  - {evidence_event}: {value}\n"
        else:
            explanation += "No evidence provided - using prior probabilities\n"
        
        explanation += f"\nReasoning Method: {result['reasoning_method']}\n"
        
        return explanation
    
    def _calculate_confidence_interval(self, probability: float, 
                                     confidence_level: float = 0.95) -> Tuple[float, float]:
        """Calculate confidence interval for probability estimate"""
        # Simplified confidence interval calculation
        # In practice, this would depend on sample size and other factors
        z_score = 1.96 if confidence_level == 0.95 else 1.645  # 95% or 90%
        
        # Assume some uncertainty based on available evidence
        n_evidence = len(self.bayesian_network.evidence)
        if n_evidence == 0:
            margin_of_error = 0.2  # High uncertainty with no evidence
        else:
            margin_of_error = z_score * math.sqrt(probability * (1 - probability) / max(n_evidence, 1))
        
        lower_bound = max(0.0, probability - margin_of_error)
        upper_bound = min(1.0, probability + margin_of_error)
        
        return (lower_bound, upper_bound)
    
    def _get_timestamp(self) -> float:
        """Get current timestamp"""
        import time
        return time.time()
    
    def get_reasoning_summary(self) -> Dict[str, any]:
        """Get summary of probabilistic reasoning system"""
        return {
            "total_facts": len(self.probabilistic_facts),
            "network_info": self.bayesian_network.get_network_info(),
            "reasoning_history_length": len(self.reasoning_history),
            "current_evidence": self.bayesian_network.evidence.copy()
        }
```

### Pattern 3: Causal Reasoning System

```python
from typing import Dict, List, Set, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import networkx as nx
from collections import defaultdict, deque

class CausalRelationType(Enum):
    """Types of causal relationships"""
    DIRECT_CAUSE = "direct_cause"
    INDIRECT_CAUSE = "indirect_cause"
    NECESSARY_CAUSE = "necessary_cause"
    SUFFICIENT_CAUSE = "sufficient_cause"
    CONTRIBUTING_FACTOR = "contributing_factor"
    INHIBITING_FACTOR = "inhibiting_factor"

@dataclass
class CausalRelation:
    """Represents a causal relationship between events"""
    cause: str
    effect: str
    relation_type: CausalRelationType
    strength: float  # 0.0 to 1.0
    confidence: float = 1.0
    evidence: List[str] = field(default_factory=list)
    temporal_delay: Optional[float] = None  # Time delay between cause and effect
    
    def __str__(self) -> str:
        return f"{self.cause} --[{self.relation_type.value}:{self.strength:.2f}]--> {self.effect}"

@dataclass
class CausalEvent:
    """Represents an event in causal reasoning"""
    event_id: str
    description: str
    timestamp: Optional[float] = None
    probability: float = 1.0
    observed: bool = False
    
    def __str__(self) -> str:
        status = "observed" if self.observed else "inferred"
        return f"{self.event_id}: {self.description} ({status}, p={self.probability:.2f})"

class CausalGraph:
    """Directed acyclic graph for causal relationships"""
    
    def __init__(self):
        self.graph = nx.DiGraph()
        self.events: Dict[str, CausalEvent] = {}
        self.relations: List[CausalRelation] = []
        
    def add_event(self, event: CausalEvent):
        """Add an event to the causal graph"""
        self.events[event.event_id] = event
        self.graph.add_node(event.event_id, **{
            "description": event.description,
            "timestamp": event.timestamp,
            "probability": event.probability,
            "observed": event.observed
        })
    
    def add_causal_relation(self, relation: CausalRelation):
        """Add a causal relationship"""
        # Ensure both events exist
        if relation.cause not in self.events:
            self.add_event(CausalEvent(relation.cause, relation.cause))
        if relation.effect not in self.events:
            self.add_event(CausalEvent(relation.effect, relation.effect))
        
        self.relations.append(relation)
        self.graph.add_edge(relation.cause, relation.effect, **{
            "relation_type": relation.relation_type,
            "strength": relation.strength,
            "confidence": relation.confidence,
            "temporal_delay": relation.temporal_delay
        })
    
    def get_causes(self, event: str, max_depth: int = None) -> List[Tuple[str, float]]:
        """Get all causes of an event with their causal strengths"""
        if event not in self.graph:
            return []
        
        causes = []
        visited = set()
        queue = deque([(event, 1.0, 0)])  # (node, accumulated_strength, depth)
        
        while queue:
            current_event, accumulated_strength, depth = queue.popleft()
            
            if current_event in visited:
                continue
            visited.add(current_event)
            
            if max_depth is not None and depth >= max_depth:
                continue
            
            # Get direct causes
            for cause in self.graph.predecessors(current_event):
                edge_data = self.graph[cause][current_event]
                causal_strength = edge_data["strength"] * accumulated_strength
                
                if cause != event:  # Don't include the original event
                    causes.append((cause, causal_strength))
                
                # Add to queue for further exploration
                queue.append((cause, causal_strength, depth + 1))
        
        # Sort by causal strength
        causes.sort(key=lambda x: x[1], reverse=True)
        return causes
    
    def get_effects(self, event: str, max_depth: int = None) -> List[Tuple[str, float]]:
        """Get all effects of an event with their causal strengths"""
        if event not in self.graph:
            return []
        
        effects = []
        visited = set()
        queue = deque([(event, 1.0, 0)])  # (node, accumulated_strength, depth)
        
        while queue:
            current_event, accumulated_strength, depth = queue.popleft()
            
            if current_event in visited:
                continue
            visited.add(current_event)
            
            if max_depth is not None and depth >= max_depth:
                continue
            
            # Get direct effects
            for effect in self.graph.successors(current_event):
                edge_data = self.graph[current_event][effect]
                causal_strength = edge_data["strength"] * accumulated_strength
                
                if effect != event:  # Don't include the original event
                    effects.append((effect, causal_strength))
                
                # Add to queue for further exploration
                queue.append((effect, causal_strength, depth + 1))
        
        # Sort by causal strength
        effects.sort(key=lambda x: x[1], reverse=True)
        return effects
    
    def find_causal_path(self, cause: str, effect: str) -> List[List[str]]:
        """Find all causal paths between two events"""
        if cause not in self.graph or effect not in self.graph:
            return []
        
        try:
            # Find all simple paths (no cycles)
            paths = list(nx.all_simple_paths(self.graph, cause, effect))
            return paths
        except nx.NetworkXNoPath:
            return []
    
    def calculate_causal_strength(self, cause: str, effect: str) -> float:
        """Calculate overall causal strength between two events"""
        paths = self.find_causal_path(cause, effect)
        
        if not paths:
            return 0.0
        
        # Calculate strength for each path and take maximum
        max_strength = 0.0
        
        for path in paths:
            path_strength = 1.0
            
            for i in range(len(path) - 1):
                edge_data = self.graph[path[i]][path[i + 1]]
                path_strength *= edge_data["strength"]
            
            max_strength = max(max_strength, path_strength)
        
        return max_strength
    
    def is_acyclic(self) -> bool:
        """Check if the causal graph is acyclic"""
        return nx.is_directed_acyclic_graph(self.graph)
    
    def detect_cycles(self) -> List[List[str]]:
        """Detect cycles in the causal graph"""
        try:
            cycles = list(nx.simple_cycles(self.graph))
            return cycles
        except:
            return []
    
    def get_root_causes(self) -> List[str]:
        """Get events with no incoming causal relationships"""
        return [node for node in self.graph.nodes() if self.graph.in_degree(node) == 0]
    
    def get_final_effects(self) -> List[str]:
        """Get events with no outgoing causal relationships"""
        return [node for node in self.graph.nodes() if self.graph.out_degree(node) == 0]

class CausalReasoningEngine:
    """Engine for causal reasoning and analysis"""
    
    def __init__(self):
        self.causal_graph = CausalGraph()
        self.intervention_history: List[Dict[str, any]] = []
        self.counterfactual_queries: List[Dict[str, any]] = []
        
    def add_causal_knowledge(self, cause: str, effect: str, 
                           relation_type: CausalRelationType,
                           strength: float, confidence: float = 1.0,
                           evidence: List[str] = None,
                           temporal_delay: float = None):
        """Add causal knowledge to the system"""
        if evidence is None:
            evidence = []
        
        relation = CausalRelation(
            cause=cause,
            effect=effect,
            relation_type=relation_type,
            strength=strength,
            confidence=confidence,
            evidence=evidence,
            temporal_delay=temporal_delay
        )
        
        self.causal_graph.add_causal_relation(relation)
    
    def observe_event(self, event_id: str, description: str = None, 
                     timestamp: float = None):
        """Record observation of an event"""
        if event_id in self.causal_graph.events:
            event = self.causal_graph.events[event_id]
            event.observed = True
            if timestamp is not None:
                event.timestamp = timestamp
        else:
            event = CausalEvent(
                event_id=event_id,
                description=description or event_id,
                timestamp=timestamp,
                observed=True
            )
            self.causal_graph.add_event(event)
    
    def predict_effects(self, cause_event: str) -> Dict[str, any]:
        """Predict effects of a given cause"""
        effects = self.causal_graph.get_effects(cause_event)
        
        predictions = []
        for effect, strength in effects:
            event = self.causal_graph.events.get(effect)
            prediction = {
                "effect": effect,
                "description": event.description if event else effect,
                "causal_strength": strength,
                "predicted_probability": min(1.0, strength),  # Simplified
                "causal_path": self.causal_graph.find_causal_path(cause_event, effect)
            }
            predictions.append(prediction)
        
        return {
            "cause": cause_event,
            "predicted_effects": predictions,
            "total_effects": len(predictions)
        }
    
    def diagnose_causes(self, effect_event: str) -> Dict[str, any]:
        """Diagnose possible causes of an observed effect"""
        causes = self.causal_graph.get_causes(effect_event)
        
        diagnoses = []
        for cause, strength in causes:
            event = self.causal_graph.events.get(cause)
            diagnosis = {
                "cause": cause,
                "description": event.description if event else cause,
                "causal_strength": strength,
                "likelihood": strength,  # Simplified likelihood
                "observed": event.observed if event else False,
                "causal_path": self.causal_graph.find_causal_path(cause, effect_event)
            }
            diagnoses.append(diagnosis)
        
        return {
            "effect": effect_event,
            "possible_causes": diagnoses,
            "total_causes": len(diagnoses)
        }
    
    def simulate_intervention(self, intervention_event: str, 
                           intervention_value: bool = True) -> Dict[str, any]:
        """Simulate the effects of an intervention (do-calculus)"""
        # Record intervention
        intervention = {
            "event": intervention_event,
            "value": intervention_value,
            "timestamp": self._get_timestamp()
        }
        self.intervention_history.append(intervention)
        
        # Predict effects of intervention
        effects_prediction = self.predict_effects(intervention_event)
        
        # Calculate intervention impact
        intervention_impact = []
        for effect_info in effects_prediction["predicted_effects"]:
            effect = effect_info["effect"]
            
            # Compare with baseline (no intervention)
            baseline_prob = self.causal_graph.events[effect].probability if effect in self.causal_graph.events else 0.5
            intervention_prob = effect_info["predicted_probability"]
            
            impact = {
                "effect": effect,
                "baseline_probability": baseline_prob,
                "intervention_probability": intervention_prob,
                "probability_change": intervention_prob - baseline_prob,
                "causal_strength": effect_info["causal_strength"]
            }
            intervention_impact.append(impact)
        
        return {
            "intervention": intervention,
            "predicted_impact": intervention_impact,
            "total_affected_events": len(intervention_impact)
        }
    
    def counterfactual_query(self, query: str, actual_events: Dict[str, bool], 
                           counterfactual_events: Dict[str, bool]) -> Dict[str, any]:
        """Answer counterfactual questions ("What if...?")"""
        query_record = {
            "query": query,
            "actual_events": actual_events,
            "counterfactual_events": counterfactual_events,
            "timestamp": self._get_timestamp()
        }
        self.counterfactual_queries.append(query_record)
        
        # Simplified counterfactual reasoning
        # In practice, this would involve more sophisticated causal inference
        
        analysis = {
            "query": query,
            "actual_scenario": actual_events,
            "counterfactual_scenario": counterfactual_events,
            "differences": [],
            "causal_explanation": []
        }
        
        # Identify differences between scenarios
        all_events = set(actual_events.keys()) | set(counterfactual_events.keys())
        
        for event in all_events:
            actual_value = actual_events.get(event, False)
            counterfactual_value = counterfactual_events.get(event, False)
            
            if actual_value != counterfactual_value:
                difference = {
                    "event": event,
                    "actual_value": actual_value,
                    "counterfactual_value": counterfactual_value,
                    "change_type": "would_occur" if counterfactual_value else "would_not_occur"
                }
                analysis["differences"].append(difference)
                
                # Find causal explanations for the difference
                if counterfactual_value and not actual_value:
                    # Event would occur in counterfactual
                    causes = self.causal_graph.get_causes(event)
                    for cause, strength in causes[:3]:  # Top 3 causes
                        if cause in counterfactual_events and counterfactual_events[cause]:
                            analysis["causal_explanation"].append(
                                f"{event} would occur because {cause} is present (strength: {strength:.2f})"
                            )
        
        return analysis
    
    def explain_causal_chain(self, cause: str, effect: str) -> str:
        """Provide human-readable explanation of causal chain"""
        paths = self.causal_graph.find_causal_path(cause, effect)
        
        if not paths:
            return f"No causal relationship found between {cause} and {effect}"
        
        explanation = f"Causal Analysis: {cause} → {effect}\n\n"
        
        for i, path in enumerate(paths, 1):
            explanation += f"Causal Path {i}:\n"
            
            total_strength = 1.0
            for j in range(len(path) - 1):
                current = path[j]
                next_event = path[j + 1]
                
                edge_data = self.causal_graph.graph[current][next_event]
                strength = edge_data["strength"]
                relation_type = edge_data["relation_type"].value
                
                total_strength *= strength
                
                explanation += f"  {current} --[{relation_type}: {strength:.2f}]--> {next_event}\n"
            
            explanation += f"  Overall Path Strength: {total_strength:.3f}\n\n"
        
        # Overall causal strength
        overall_strength = self.causal_graph.calculate_causal_strength(cause, effect)
        explanation += f"Overall Causal Strength: {overall_strength:.3f}\n"
        
        return explanation
    
    def validate_causal_model(self) -> Dict[str, any]:
        """Validate the causal model for consistency"""
        validation_results = {
            "is_acyclic": self.causal_graph.is_acyclic(),
            "cycles_detected": self.causal_graph.detect_cycles(),
            "root_causes": self.causal_graph.get_root_causes(),
            "final_effects": self.causal_graph.get_final_effects(),
            "total_events": len(self.causal_graph.events),
            "total_relations": len(self.causal_graph.relations),
            "validation_issues": []
        }
        
        # Check for validation issues
        if not validation_results["is_acyclic"]:
            validation_results["validation_issues"].append(
                "Causal graph contains cycles - this violates causal assumptions"
            )
        
        if not validation_results["root_causes"]:
            validation_results["validation_issues"].append(
                "No root causes found - all events have causal predecessors"
            )
        
        if not validation_results["final_effects"]:
            validation_results["validation_issues"].append(
                "No final effects found - all events have causal successors"
            )
        
        return validation_results
    
    def _get_timestamp(self) -> float:
        """Get current timestamp"""
        import time
        return time.time()
    
    def get_causal_summary(self) -> Dict[str, any]:
        """Get summary of causal reasoning system"""
        return {
            "total_events": len(self.causal_graph.events),
            "total_relations": len(self.causal_graph.relations),
            "observed_events": sum(1 for event in self.causal_graph.events.values() if event.observed),
            "interventions_performed": len(self.intervention_history),
            "counterfactual_queries": len(self.counterfactual_queries),
            "model_validation": self.validate_causal_model()
        }
```

## Practical Use Cases

### Use Case 1: Medical Diagnosis System

```python
class MedicalDiagnosisSystem:
    """Medical diagnosis using multiple reasoning techniques"""
    
    def __init__(self):
        self.logical_engine = LogicalReasoningEngine()
        self.probabilistic_engine = ProbabilisticReasoningEngine()
        self.causal_engine = CausalReasoningEngine()
        self._setup_medical_knowledge()
    
    def _setup_medical_knowledge(self):
        """Setup medical knowledge base"""
        # Logical rules
        self.logical_engine.add_fact(Fact("symptom", ["fever"], True, 0.9))
        self.logical_engine.add_fact(Fact("symptom", ["cough"], True, 0.8))
        
        # Rule: fever AND cough -> respiratory_infection
        fever_fact = Fact("symptom", ["fever"], True)
        cough_fact = Fact("symptom", ["cough"], True)
        infection_fact = Fact("condition", ["respiratory_infection"], True)
        
        rule = Rule(
            rule_id="respiratory_rule_1",
            premises=[fever_fact, cough_fact],
            conclusion=infection_fact,
            confidence=0.85
        )
        self.logical_engine.add_rule(rule)
        
        # Probabilistic relationships
        self.probabilistic_engine.add_conditional_dependency(
            "respiratory_infection", "fever", 0.8, 0.1
        )
        self.probabilistic_engine.add_conditional_dependency(
            "respiratory_infection", "cough", 0.9, 0.2
        )
        
        # Causal relationships
        self.causal_engine.add_causal_knowledge(
            "viral_exposure", "respiratory_infection",
            CausalRelationType.DIRECT_CAUSE, 0.7
        )
        self.causal_engine.add_causal_knowledge(
            "respiratory_infection", "fever",
            CausalRelationType.DIRECT_CAUSE, 0.8
        )
        self.causal_engine.add_causal_knowledge(
            "respiratory_infection", "cough",
            CausalRelationType.DIRECT_CAUSE, 0.9
        )
    
    def diagnose_patient(self, symptoms: List[str], 
                        patient_history: Dict[str, any] = None) -> Dict[str, any]:
        """Diagnose patient using multiple reasoning approaches"""
        diagnosis_results = {
            "symptoms": symptoms,
            "logical_diagnosis": {},
            "probabilistic_diagnosis": {},
            "causal_analysis": {},
            "integrated_diagnosis": {}
        }
        
        # Add symptoms as facts
        for symptom in symptoms:
            self.logical_engine.add_fact(Fact("symptom", [symptom], True, 0.9))
            self.probabilistic_engine.set_evidence(symptom, True)
            self.causal_engine.observe_event(symptom, f"Patient exhibits {symptom}")
        
        # Logical reasoning
        condition_query = Fact("condition", ["respiratory_infection"], True)
        logical_result = self.logical_engine.query(condition_query)
        diagnosis_results["logical_diagnosis"] = {
            "condition": "respiratory_infection",
            "result": logical_result["result"],
            "confidence": logical_result["confidence"],
            "reasoning_chain": logical_result.get("reasoning_chain", [])
        }
        
        # Probabilistic reasoning
        prob_result = self.probabilistic_engine.query_probability("respiratory_infection")
        diagnosis_results["probabilistic_diagnosis"] = prob_result
        
        # Causal analysis
        causal_diagnosis = self.causal_engine.diagnose_causes("respiratory_infection")
        diagnosis_results["causal_analysis"] = causal_diagnosis
        
        # Integrated diagnosis
        logical_confidence = logical_result["confidence"] if logical_result["result"] else 0.0
        probabilistic_confidence = prob_result["probability"]
        
        # Weighted combination
        integrated_confidence = (
            0.4 * logical_confidence + 
            0.6 * probabilistic_confidence
        )
        
        diagnosis_results["integrated_diagnosis"] = {
            "condition": "respiratory_infection",
            "confidence": integrated_confidence,
            "recommendation": self._generate_recommendation(integrated_confidence),
            "reasoning_summary": self._generate_reasoning_summary(diagnosis_results)
        }
        
        return diagnosis_results
    
    def _generate_recommendation(self, confidence: float) -> str:
        """Generate treatment recommendation based on confidence"""
        if confidence >= 0.8:
            return "High confidence diagnosis - recommend immediate treatment"
        elif confidence >= 0.6:
            return "Moderate confidence - recommend additional tests"
        elif confidence >= 0.4:
            return "Low confidence - recommend comprehensive examination"
        else:
            return "Insufficient evidence - recommend further investigation"
    
    def _generate_reasoning_summary(self, results: Dict[str, any]) -> str:
        """Generate human-readable reasoning summary"""
        summary = "Diagnostic Reasoning Summary:\n\n"
        
        # Logical reasoning summary
        logical = results["logical_diagnosis"]
        summary += f"Logical Analysis: {logical['result']} (confidence: {logical['confidence']:.2f})\n"
        
        # Probabilistic reasoning summary
        prob = results["probabilistic_diagnosis"]
        summary += f"Probabilistic Analysis: {prob['probability']:.2f} probability\n"
        
        # Causal analysis summary
        causal = results["causal_analysis"]
        if causal["possible_causes"]:
            summary += f"Causal Analysis: {len(causal['possible_causes'])} potential causes identified\n"
        
        # Final recommendation
        integrated = results["integrated_diagnosis"]
        summary += f"\nFinal Assessment: {integrated['confidence']:.2f} confidence\n"
        summary += f"Recommendation: {integrated['recommendation']}"
        
        return summary
```

### Use Case 2: Automated Planning System

```python
class AutomatedPlanningSystem:
    """Planning system using reasoning techniques"""
    
    def __init__(self):
        self.logical_engine = LogicalReasoningEngine()
        self.probabilistic_engine = ProbabilisticReasoningEngine()
        self.causal_engine = CausalReasoningEngine()
        self.planning_history: List[Dict[str, any]] = []
        
    def create_plan(self, initial_state: Dict[str, bool], 
                   goal_state: Dict[str, bool],
                   available_actions: List[Dict[str, any]]) -> Dict[str, any]:
        """Create a plan to achieve goal state from initial state"""
        plan_request = {
            "initial_state": initial_state,
            "goal_state": goal_state,
            "available_actions": available_actions,
            "timestamp": self._get_timestamp()
        }
        
        # Setup knowledge base with current state
        self._setup_planning_knowledge(initial_state, available_actions)
        
        # Generate plan using different reasoning approaches
        logical_plan = self._generate_logical_plan(initial_state, goal_state, available_actions)
        probabilistic_plan = self._generate_probabilistic_plan(initial_state, goal_state, available_actions)
        causal_plan = self._generate_causal_plan(initial_state, goal_state, available_actions)
        
        # Integrate plans
        integrated_plan = self._integrate_plans(logical_plan, probabilistic_plan, causal_plan)
        
        plan_result = {
            "request": plan_request,
            "logical_plan": logical_plan,
            "probabilistic_plan": probabilistic_plan,
            "causal_plan": causal_plan,
            "integrated_plan": integrated_plan,
            "plan_quality": self._evaluate_plan_quality(integrated_plan)
        }
        
        self.planning_history.append(plan_result)
        return plan_result
    
    def _setup_planning_knowledge(self, initial_state: Dict[str, bool], 
                                available_actions: List[Dict[str, any]]):
        """Setup knowledge base for planning"""
        # Add initial state as facts
        for state_var, value in initial_state.items():
            fact = Fact("state", [state_var], value, 1.0)
            self.logical_engine.add_fact(fact)
            self.probabilistic_engine.set_evidence(state_var, value)
            self.causal_engine.observe_event(state_var, f"Initial state: {state_var}={value}")
        
        # Add action rules
        for action in available_actions:
            self._add_action_knowledge(action)
    
    def _add_action_knowledge(self, action: Dict[str, any]):
        """Add action knowledge to reasoning engines"""
        action_name = action["name"]
        preconditions = action.get("preconditions", {})
        effects = action.get("effects", {})
        success_probability = action.get("success_probability", 1.0)
        
        # Logical rules for action effects
        premises = []
        for precond, value in preconditions.items():
            premises.append(Fact("state", [precond], value))
        
        for effect, value in effects.items():
            conclusion = Fact("state", [effect], value)
            rule = Rule(
                rule_id=f"action_{action_name}_{effect}",
                premises=premises.copy(),
                conclusion=conclusion,
                confidence=success_probability
            )
            self.logical_engine.add_rule(rule)
        
        # Probabilistic dependencies
        for effect, value in effects.items():
            self.probabilistic_engine.add_conditional_dependency(
                f"action_{action_name}", effect, 
                success_probability if value else 1.0 - success_probability
            )
        
        # Causal relationships
        for effect, value in effects.items():
            self.causal_engine.add_causal_knowledge(
                f"action_{action_name}", effect,
                CausalRelationType.DIRECT_CAUSE,
                success_probability
            )
    
    def _generate_logical_plan(self, initial_state: Dict[str, bool], 
                             goal_state: Dict[str, bool],
                             available_actions: List[Dict[str, any]]) -> Dict[str, any]:
        """Generate plan using logical reasoning"""
        plan_steps = []
        current_state = initial_state.copy()
        max_steps = 10
        
        for step in range(max_steps):
            # Check if goal is achieved
            if all(current_state.get(var, False) == value for var, value in goal_state.items()):
                break
            
            # Find applicable actions
            applicable_actions = []
            for action in available_actions:
                preconditions = action.get("preconditions", {})
                if all(current_state.get(var, False) == value for var, value in preconditions.items()):
                    applicable_actions.append(action)
            
            if not applicable_actions:
                break
            
            # Select best action (simplified heuristic)
            best_action = self._select_best_action_logical(applicable_actions, goal_state, current_state)
            plan_steps.append({
                "step": step + 1,
                "action": best_action["name"],
                "preconditions": best_action.get("preconditions", {}),
                "effects": best_action.get("effects", {})
            })
            
            # Apply action effects
            for effect, value in best_action.get("effects", {}).items():
                current_state[effect] = value
        
        goal_achieved = all(current_state.get(var, False) == value for var, value in goal_state.items())
        
        return {
            "approach": "logical_reasoning",
            "plan_steps": plan_steps,
            "goal_achieved": goal_achieved,
            "final_state": current_state,
            "plan_length": len(plan_steps)
        }
    
    def _generate_probabilistic_plan(self, initial_state: Dict[str, bool], 
                                   goal_state: Dict[str, bool],
                                   available_actions: List[Dict[str, any]]) -> Dict[str, any]:
        """Generate plan using probabilistic reasoning"""
        plan_steps = []
        success_probability = 1.0
        
        # Simplified probabilistic planning
        for goal_var, goal_value in goal_state.items():
            if initial_state.get(goal_var, False) != goal_value:
                # Find action that achieves this goal
                best_action = None
                best_prob = 0.0
                
                for action in available_actions:
                    effects = action.get("effects", {})
                    if goal_var in effects and effects[goal_var] == goal_value:
                        action_prob = action.get("success_probability", 1.0)
                        if action_prob > best_prob:
                            best_action = action
                            best_prob = action_prob
                
                if best_action:
                    plan_steps.append({
                        "action": best_action["name"],
                        "target_goal": goal_var,
                        "success_probability": best_prob
                    })
                    success_probability *= best_prob
        
        return {
            "approach": "probabilistic_reasoning",
            "plan_steps": plan_steps,
            "overall_success_probability": success_probability,
            "plan_length": len(plan_steps)
        }
    
    def _generate_causal_plan(self, initial_state: Dict[str, bool], 
                            goal_state: Dict[str, bool],
                            available_actions: List[Dict[str, any]]) -> Dict[str, any]:
        """Generate plan using causal reasoning"""
        plan_steps = []
        
        # For each goal, find causal chain
        for goal_var, goal_value in goal_state.items():
            if initial_state.get(goal_var, False) != goal_value:
                # Find actions that causally lead to goal
                causal_actions = []
                
                for action in available_actions:
                    effects = action.get("effects", {})
                    if goal_var in effects and effects[goal_var] == goal_value:
                        causal_strength = self.causal_engine.causal_graph.calculate_causal_strength(
                            f"action_{action['name']}", goal_var
                        )
                        causal_actions.append({
                            "action": action,
                            "causal_strength": causal_strength
                        })
                
                # Sort by causal strength
                causal_actions.sort(key=lambda x: x["causal_strength"], reverse=True)
                
                if causal_actions:
                    best_causal_action = causal_actions[0]
                    plan_steps.append({
                        "action": best_causal_action["action"]["name"],
                        "target_goal": goal_var,
                        "causal_strength": best_causal_action["causal_strength"]
                    })
        
        return {
            "approach": "causal_reasoning",
            "plan_steps": plan_steps,
            "plan_length": len(plan_steps)
        }
    
    def _integrate_plans(self, logical_plan: Dict[str, any], 
                        probabilistic_plan: Dict[str, any],
                        causal_plan: Dict[str, any]) -> Dict[str, any]:
        """Integrate multiple plans into a single robust plan"""
        # Combine insights from all approaches
        integrated_steps = []
        
        # Use logical plan as base structure
        base_steps = logical_plan["plan_steps"]
        
        for step in base_steps:
            integrated_step = step.copy()
            
            # Add probabilistic information
            for prob_step in probabilistic_plan["plan_steps"]:
                if prob_step["action"] == step["action"]:
                    integrated_step["success_probability"] = prob_step["success_probability"]
                    break
            
            # Add causal information
            for causal_step in causal_plan["plan_steps"]:
                if causal_step["action"] == step["action"]:
                    integrated_step["causal_strength"] = causal_step["causal_strength"]
                    break
            
            integrated_steps.append(integrated_step)
        
        # Calculate overall plan quality
        overall_success_prob = 1.0
        for step in integrated_steps:
            step_prob = step.get("success_probability", 1.0)
            overall_success_prob *= step_prob
        
        return {
            "approach": "integrated_reasoning",
            "plan_steps": integrated_steps,
            "goal_achieved": logical_plan["goal_achieved"],
            "overall_success_probability": overall_success_prob,
            "plan_length": len(integrated_steps),
            "reasoning_methods_used": ["logical", "probabilistic", "causal"]
        }
    
    def _select_best_action_logical(self, actions: List[Dict[str, any]], 
                                  goal_state: Dict[str, bool],
                                  current_state: Dict[str, bool]) -> Dict[str, any]:
        """Select best action using logical heuristics"""
        best_action = None
        best_score = -1
        
        for action in actions:
            score = 0
            effects = action.get("effects", {})
            
            # Score based on how many goals this action achieves
            for goal_var, goal_value in goal_state.items():
                if goal_var in effects and effects[goal_var] == goal_value:
                    if current_state.get(goal_var, False) != goal_value:
                        score += 1
            
            if score > best_score:
                best_score = score
                best_action = action
        
        return best_action or actions[0]
    
    def _evaluate_plan_quality(self, plan: Dict[str, any]) -> Dict[str, any]:
        """Evaluate the quality of a generated plan"""
        return {
            "plan_length": plan["plan_length"],
            "success_probability": plan.get("overall_success_probability", 1.0),
            "goal_achievement": plan.get("goal_achieved", False),
            "reasoning_completeness": len(plan.get("reasoning_methods_used", [])),
            "overall_quality": self._calculate_overall_quality(plan)
        }
    
    def _calculate_overall_quality(self, plan: Dict[str, any]) -> float:
        """Calculate overall plan quality score"""
        length_score = max(0, 1.0 - (plan["plan_length"] / 10.0))  # Prefer shorter plans
        success_score = plan.get("overall_success_probability", 1.0)
        goal_score = 1.0 if plan.get("goal_achieved", False) else 0.0
        
        return (length_score + success_score + goal_score) / 3.0
    
    def _get_timestamp(self) -> float:
        """Get current timestamp"""
        import time
        return time.time()
```

## Advanced Techniques

### Technique 1: Meta-Reasoning System

```python
class MetaReasoningSystem:
    """System for reasoning about reasoning processes"""
    
    def __init__(self):
        self.reasoning_engines = {
            "logical": LogicalReasoningEngine(),
            "probabilistic": ProbabilisticReasoningEngine(),
            "causal": CausalReasoningEngine()
        }
        self.meta_knowledge: Dict[str, any] = {}
        self.reasoning_performance: Dict[str, List[float]] = defaultdict(list)
        self.strategy_selection_history: List[Dict[str, any]] = []
        
    def select_reasoning_strategy(self, problem_context: Dict[str, any]) -> str:
        """Select the best reasoning strategy for a given problem"""
        problem_type = problem_context.get("type", "unknown")
        uncertainty_level = problem_context.get("uncertainty", 0.5)
        time_constraint = problem_context.get("time_limit", float('inf'))
        accuracy_requirement = problem_context.get("accuracy_requirement", 0.8)
        
        strategy_scores = {}
        
        # Score logical reasoning
        logical_score = self._score_logical_reasoning(
            problem_type, uncertainty_level, time_constraint, accuracy_requirement
        )
        strategy_scores["logical"] = logical_score
        
        # Score probabilistic reasoning
        probabilistic_score = self._score_probabilistic_reasoning(
            problem_type, uncertainty_level, time_constraint, accuracy_requirement
        )
        strategy_scores["probabilistic"] = probabilistic_score
        
        # Score causal reasoning
        causal_score = self._score_causal_reasoning(
            problem_type, uncertainty_level, time_constraint, accuracy_requirement
        )
        strategy_scores["causal"] = causal_score
        
        # Select best strategy
        best_strategy = max(strategy_scores, key=strategy_scores.get)
        
        # Record selection
        selection_record = {
            "problem_context": problem_context,
            "strategy_scores": strategy_scores,
            "selected_strategy": best_strategy,
            "timestamp": self._get_timestamp()
        }
        self.strategy_selection_history.append(selection_record)
        
        return best_strategy
    
    def _score_logical_reasoning(self, problem_type: str, uncertainty: float, 
                               time_limit: float, accuracy_req: float) -> float:
        """Score logical reasoning for given problem characteristics"""
        score = 0.5  # Base score
        
        # Logical reasoning works well for:
        if problem_type in ["deduction", "rule_based", "classification"]:
            score += 0.3
        
        # Low uncertainty favors logical reasoning
        if uncertainty < 0.3:
            score += 0.2
        
        # Fast execution
        if time_limit < 1.0:  # seconds
            score += 0.1
        
        # High accuracy requirements
        if accuracy_req > 0.9:
            score += 0.1
        
        # Consider historical performance
        if "logical" in self.reasoning_performance:
            avg_performance = sum(self.reasoning_performance["logical"]) / len(self.reasoning_performance["logical"])
            score *= avg_performance
        
        return min(1.0, score)
    
    def _score_probabilistic_reasoning(self, problem_type: str, uncertainty: float, 
                                     time_limit: float, accuracy_req: float) -> float:
        """Score probabilistic reasoning for given problem characteristics"""
        score = 0.5  # Base score
        
        # Probabilistic reasoning works well for:
        if problem_type in ["prediction", "diagnosis", "risk_assessment"]:
            score += 0.3
        
        # High uncertainty favors probabilistic reasoning
        if uncertainty > 0.5:
            score += 0.3
        
        # Moderate time constraints
        if 1.0 <= time_limit <= 10.0:
            score += 0.1
        
        # Consider historical performance
        if "probabilistic" in self.reasoning_performance:
            avg_performance = sum(self.reasoning_performance["probabilistic"]) / len(self.reasoning_performance["probabilistic"])
            score *= avg_performance
        
        return min(1.0, score)
    
    def _score_causal_reasoning(self, problem_type: str, uncertainty: float, 
                              time_limit: float, accuracy_req: float) -> float:
        """Score causal reasoning for given problem characteristics"""
        score = 0.5  # Base score
        
        # Causal reasoning works well for:
        if problem_type in ["explanation", "intervention", "counterfactual", "planning"]:
            score += 0.4
        
        # Moderate uncertainty
        if 0.3 <= uncertainty <= 0.7:
            score += 0.2
        
        # Longer time limits allow for causal analysis
        if time_limit > 5.0:
            score += 0.1
        
        # Consider historical performance
        if "causal" in self.reasoning_performance:
            avg_performance = sum(self.reasoning_performance["causal"]) / len(self.reasoning_performance["causal"])
            score *= avg_performance
        
        return min(1.0, score)
    
    def reason_with_meta_strategy(self, problem: Dict[str, any]) -> Dict[str, any]:
        """Apply meta-reasoning to solve a problem"""
        # Select initial strategy
        primary_strategy = self.select_reasoning_strategy(problem["context"])
        
        # Apply primary reasoning
        primary_result = self._apply_reasoning_strategy(primary_strategy, problem)
        
        # Evaluate result quality
        result_quality = self._evaluate_reasoning_result(primary_result)
        
        # If quality is insufficient, try alternative strategies
        if result_quality["confidence"] < 0.7:
            alternative_strategies = [s for s in self.reasoning_engines.keys() if s != primary_strategy]
            alternative_results = []
            
            for strategy in alternative_strategies:
                alt_result = self._apply_reasoning_strategy(strategy, problem)
                alt_quality = self._evaluate_reasoning_result(alt_result)
                alternative_results.append({
                    "strategy": strategy,
                    "result": alt_result,
                    "quality": alt_quality
                })
            
            # Combine results if beneficial
            combined_result = self._combine_reasoning_results(
                primary_result, alternative_results
            )
            
            return {
                "primary_strategy": primary_strategy,
                "primary_result": primary_result,
                "alternative_results": alternative_results,
                "combined_result": combined_result,
                "meta_reasoning_applied": True
            }
        
        return {
            "primary_strategy": primary_strategy,
            "primary_result": primary_result,
            "meta_reasoning_applied": False
        }
    
    def _apply_reasoning_strategy(self, strategy: str, problem: Dict[str, any]) -> Dict[str, any]:
        """Apply a specific reasoning strategy to a problem"""
        engine = self.reasoning_engines[strategy]
        
        if strategy == "logical":
            # Apply logical reasoning
            query_fact = Fact(problem["query"]["predicate"], problem["query"]["arguments"])
            result = engine.query(query_fact)
            return {
                "strategy": strategy,
                "result": result["result"],
                "confidence": result["confidence"],
                "explanation": result.get("reasoning_chain", [])
            }
        
        elif strategy == "probabilistic":
            # Apply probabilistic reasoning
            result = engine.query_probability(problem["query"]["event"])
            return {
                "strategy": strategy,
                "result": result["probability"] > 0.5,
                "confidence": result["probability"],
                "explanation": [f"Probability: {result['probability']:.3f}"]
            }
        
        elif strategy == "causal":
            # Apply causal reasoning
            if problem["query"]["type"] == "prediction":
                result = engine.predict_effects(problem["query"]["cause"])
                return {
                    "strategy": strategy,
                    "result": len(result["predicted_effects"]) > 0,
                    "confidence": max([e["causal_strength"] for e in result["predicted_effects"]], default=0.0),
                    "explanation": [f"Predicted {len(result['predicted_effects'])} effects"]
                }
            else:
                result = engine.diagnose_causes(problem["query"]["effect"])
                return {
                    "strategy": strategy,
                    "result": len(result["possible_causes"]) > 0,
                    "confidence": max([c["causal_strength"] for c in result["possible_causes"]], default=0.0),
                    "explanation": [f"Found {len(result['possible_causes'])} possible causes"]
                }
        
        return {"strategy": strategy, "result": False, "confidence": 0.0, "explanation": []}
    
    def _evaluate_reasoning_result(self, result: Dict[str, any]) -> Dict[str, any]:
        """Evaluate the quality of a reasoning result"""
        confidence = result.get("confidence", 0.0)
        explanation_quality = len(result.get("explanation", [])) / 10.0  # Normalize
        
        overall_quality = (confidence + min(1.0, explanation_quality)) / 2.0
        
        return {
            "confidence": confidence,
            "explanation_quality": min(1.0, explanation_quality),
            "overall_quality": overall_quality
        }
    
    def _combine_reasoning_results(self, primary_result: Dict[str, any], 
                                 alternative_results: List[Dict[str, any]]) -> Dict[str, any]:
        """Combine multiple reasoning results"""
        all_results = [primary_result] + [r["result"] for r in alternative_results]
        
        # Weighted voting based on confidence
        total_weight = 0.0
        weighted_confidence = 0.0
        
        for result in all_results:
            weight = result["confidence"]
            total_weight += weight
            weighted_confidence += weight * result["confidence"]
        
        if total_weight > 0:
            combined_confidence = weighted_confidence / total_weight
        else:
            combined_confidence = 0.0
        
        # Majority vote for binary result
        positive_votes = sum(1 for result in all_results if result["result"])
        combined_result = positive_votes > len(all_results) / 2
        
        # Combine explanations
        combined_explanation = []
        for i, result in enumerate(all_results):
            strategy = result["strategy"] if i == 0 else alternative_results[i-1]["strategy"]
            combined_explanation.extend([
                f"[{strategy}] {exp}" for exp in result["explanation"]
            ])
        
        return {
            "strategy": "combined",
            "result": combined_result,
            "confidence": combined_confidence,
            "explanation": combined_explanation,
            "contributing_strategies": len(all_results)
        }
    
    def update_performance_metrics(self, strategy: str, performance_score: float):
        """Update performance metrics for a reasoning strategy"""
        self.reasoning_performance[strategy].append(performance_score)
        
        # Keep only recent performance data
        if len(self.reasoning_performance[strategy]) > 100:
            self.reasoning_performance[strategy] = self.reasoning_performance[strategy][-100:]
    
    def _get_timestamp(self) -> float:
        """Get current timestamp"""
        import time
        return time.time()
    
    def get_meta_reasoning_summary(self) -> Dict[str, any]:
        """Get summary of meta-reasoning system"""
        return {
            "available_strategies": list(self.reasoning_engines.keys()),
            "strategy_selections": len(self.strategy_selection_history),
            "performance_history": {
                strategy: {
                    "count": len(scores),
                    "average": sum(scores) / len(scores) if scores else 0.0,
                    "recent_average": sum(scores[-10:]) / len(scores[-10:]) if scores else 0.0
                }
                for strategy, scores in self.reasoning_performance.items()
            }
        }
```

### Technique 2: Analogical Reasoning

```python
class AnalogicalReasoningSystem:
    """System for reasoning by analogy"""
    
    def __init__(self):
        self.analogies: List[Dict[str, any]] = []
        self.similarity_cache: Dict[Tuple[str, str], float] = {}
        self.reasoning_history: List[Dict[str, any]] = []
        
    def add_analogy(self, source_domain: Dict[str, any], 
                   target_domain: Dict[str, any],
                   mapping: Dict[str, str],
                   similarity_score: float):
        """Add an analogy to the knowledge base"""
        analogy = {
            "id": f"analogy_{len(self.analogies)}",
            "source_domain": source_domain,
            "target_domain": target_domain,
            "mapping": mapping,
            "similarity_score": similarity_score,
            "usage_count": 0,
            "success_rate": 0.0
        }
        self.analogies.append(analogy)
    
    def find_analogies(self, query_domain: Dict[str, any], 
                      min_similarity: float = 0.5) -> List[Dict[str, any]]:
        """Find analogies relevant to a query domain"""
        relevant_analogies = []
        
        for analogy in self.analogies:
            # Calculate similarity to source domain
            source_similarity = self._calculate_domain_similarity(
                query_domain, analogy["source_domain"]
            )
            
            # Calculate similarity to target domain
            target_similarity = self._calculate_domain_similarity(
                query_domain, analogy["target_domain"]
            )
            
            # Use the higher similarity
            max_similarity = max(source_similarity, target_similarity)
            
            if max_similarity >= min_similarity:
                relevant_analogies.append({
                    "analogy": analogy,
                    "similarity": max_similarity,
                    "is_source_similar": source_similarity > target_similarity
                })
        
        # Sort by similarity
        relevant_analogies.sort(key=lambda x: x["similarity"], reverse=True)
        return relevant_analogies
    
    def reason_by_analogy(self, problem: Dict[str, any]) -> Dict[str, any]:
        """Solve a problem using analogical reasoning"""
        problem_domain = problem["domain"]
        query = problem["query"]
        
        # Find relevant analogies
        relevant_analogies = self.find_analogies(problem_domain)
        
        if not relevant_analogies:
            return {
                "success": False,
                "reason": "No relevant analogies found",
                "analogies_considered": 0
            }
        
        # Apply analogical reasoning
        reasoning_results = []
        
        for analogy_info in relevant_analogies[:3]:  # Use top 3 analogies
            analogy = analogy_info["analogy"]
            similarity = analogy_info["similarity"]
            
            # Map the query using the analogy
            mapped_result = self._apply_analogical_mapping(
                query, analogy, analogy_info["is_source_similar"]
            )
            
            reasoning_results.append({
                "analogy_id": analogy["id"],
                "similarity": similarity,
                "mapped_result": mapped_result,
                "confidence": similarity * analogy["similarity_score"]
            })
            
            # Update usage statistics
            analogy["usage_count"] += 1
        
        # Combine results
        combined_result = self._combine_analogical_results(reasoning_results)
        
        # Record reasoning process
        reasoning_record = {
            "problem": problem,
            "analogies_used": len(reasoning_results),
            "result": combined_result,
            "timestamp": self._get_timestamp()
        }
        self.reasoning_history.append(reasoning_record)
        
        return {
            "success": True,
            "result": combined_result,
            "analogies_used": reasoning_results,
            "confidence": combined_result.get("confidence", 0.0)
        }
    
    def _calculate_domain_similarity(self, domain1: Dict[str, any], 
                                   domain2: Dict[str, any]) -> float:
        """Calculate similarity between two domains"""
        # Create cache key
        key1 = str(sorted(domain1.items()))
        key2 = str(sorted(domain2.items()))
        cache_key = (key1, key2) if key1 < key2 else (key2, key1)
        
        if cache_key in self.similarity_cache:
            return self.similarity_cache[cache_key]
        
        # Calculate structural similarity
        structural_similarity = self._calculate_structural_similarity(domain1, domain2)
        
        # Calculate semantic similarity
        semantic_similarity = self._calculate_semantic_similarity(domain1, domain2)
        
        # Calculate relational similarity
        relational_similarity = self._calculate_relational_similarity(domain1, domain2)
        
        # Weighted combination
        overall_similarity = (
            0.3 * structural_similarity +
            0.4 * semantic_similarity +
            0.3 * relational_similarity
        )
        
        # Cache result
        self.similarity_cache[cache_key] = overall_similarity
        
        return overall_similarity
    
    def _calculate_structural_similarity(self, domain1: Dict[str, any], 
                                       domain2: Dict[str, any]) -> float:
        """Calculate structural similarity between domains"""
        # Compare entities
        entities1 = set(domain1.get("entities", []))
        entities2 = set(domain2.get("entities", []))
        
        if not entities1 and not entities2:
            entity_similarity = 1.0
        elif not entities1 or not entities2:
            entity_similarity = 0.0
        else:
            entity_intersection = len(entities1 & entities2)
            entity_union = len(entities1 | entities2)
            entity_similarity = entity_intersection / entity_union if entity_union > 0 else 0.0
        
        # Compare relations
        relations1 = set(domain1.get("relations", []))
        relations2 = set(domain2.get("relations", []))
        
        if not relations1 and not relations2:
            relation_similarity = 1.0
        elif not relations1 or not relations2:
            relation_similarity = 0.0
        else:
            relation_intersection = len(relations1 & relations2)
            relation_union = len(relations1 | relations2)
            relation_similarity = relation_intersection / relation_union if relation_union > 0 else 0.0
        
        return (entity_similarity + relation_similarity) / 2.0
    
    def _calculate_semantic_similarity(self, domain1: Dict[str, any], 
                                     domain2: Dict[str, any]) -> float:
        """Calculate semantic similarity between domains"""
        # Simplified semantic similarity based on keywords
        keywords1 = set(domain1.get("keywords", []))
        keywords2 = set(domain2.get("keywords", []))
        
        if not keywords1 and not keywords2:
            return 1.0
        elif not keywords1 or not keywords2:
            return 0.0
        
        intersection = len(keywords1 & keywords2)
        union = len(keywords1 | keywords2)
        
        return intersection / union if union > 0 else 0.0
    
    def _calculate_relational_similarity(self, domain1: Dict[str, any], 
                                       domain2: Dict[str, any]) -> float:
        """Calculate relational similarity between domains"""
        # Compare relationship patterns
        patterns1 = domain1.get("patterns", [])
        patterns2 = domain2.get("patterns", [])
        
        if not patterns1 and not patterns2:
            return 1.0
        elif not patterns1 or not patterns2:
            return 0.0
        
        # Simple pattern matching
        matching_patterns = 0
        for pattern1 in patterns1:
            for pattern2 in patterns2:
                if self._patterns_match(pattern1, pattern2):
                    matching_patterns += 1
                    break
        
        max_patterns = max(len(patterns1), len(patterns2))
        return matching_patterns / max_patterns if max_patterns > 0 else 0.0
    
    def _patterns_match(self, pattern1: str, pattern2: str) -> bool:
        """Check if two patterns match"""
        # Simplified pattern matching
        return pattern1.lower() == pattern2.lower()
    
    def _apply_analogical_mapping(self, query: Dict[str, any], 
                                analogy: Dict[str, any],
                                use_source: bool) -> Dict[str, any]:
        """Apply analogical mapping to solve a query"""
        mapping = analogy["mapping"]
        
        if use_source:
            # Map from query domain to target domain
            source_domain = analogy["source_domain"]
            target_domain = analogy["target_domain"]
        else:
            # Map from query domain to source domain
            source_domain = analogy["target_domain"]
            target_domain = analogy["source_domain"]
            # Reverse mapping
            mapping = {v: k for k, v in mapping.items()}
        
        # Apply mapping to query
        mapped_query = {}
        for key, value in query.items():
            if key in mapping:
                mapped_query[mapping[key]] = value
            else:
                mapped_query[key] = value
        
        # Generate solution based on target domain knowledge
        solution = self._generate_analogical_solution(
            mapped_query, target_domain, analogy
        )
        
        return {
            "mapped_query": mapped_query,
            "solution": solution,
            "mapping_used": mapping,
            "target_domain": target_domain["name"] if "name" in target_domain else "unknown"
        }
    
    def _generate_analogical_solution(self, mapped_query: Dict[str, any], 
                                    target_domain: Dict[str, any],
                                    analogy: Dict[str, any]) -> Dict[str, any]:
        """Generate solution based on analogical reasoning"""
        # Simplified solution generation
        solution_type = mapped_query.get("type", "unknown")
        
        if solution_type == "prediction":
            return {
                "type": "prediction",
                "predicted_outcome": target_domain.get("typical_outcome", "unknown"),
                "confidence": analogy["similarity_score"] * 0.8
            }
        elif solution_type == "explanation":
            return {
                "type": "explanation",
                "explanation": target_domain.get("typical_explanation", "No explanation available"),
                "confidence": analogy["similarity_score"] * 0.7
            }
        else:
            return {
                "type": "general",
                "result": "Analogical reasoning applied",
                "confidence": analogy["similarity_score"] * 0.6
            }
    
    def _combine_analogical_results(self, results: List[Dict[str, any]]) -> Dict[str, any]:
        """Combine results from multiple analogies"""
        if not results:
            return {"confidence": 0.0, "result": "No results to combine"}
        
        # Weighted combination based on confidence
        total_weight = sum(r["confidence"] for r in results)
        
        if total_weight == 0:
            return {"confidence": 0.0, "result": "All results have zero confidence"}
        
        # Find most confident result
        best_result = max(results, key=lambda r: r["confidence"])
        
        # Calculate combined confidence
        combined_confidence = total_weight / len(results)
        
        return {
            "primary_result": best_result["mapped_result"]["solution"],
            "confidence": combined_confidence,
            "analogies_contributing": len(results),
            "best_analogy": best_result["analogy_id"]
        }
    
    def _get_timestamp(self) -> float:
        """Get current timestamp"""
        import time
        return time.time()
    
    def get_analogical_reasoning_summary(self) -> Dict[str, any]:
        """Get summary of analogical reasoning system"""
        return {
            "total_analogies": len(self.analogies),
            "reasoning_sessions": len(self.reasoning_history),
            "cache_size": len(self.similarity_cache),
            "most_used_analogies": sorted(
                [(a["id"], a["usage_count"]) for a in self.analogies],
                key=lambda x: x[1], reverse=True
            )[:5]
        }
```

## Best Practices

### Knowledge Representation
- **Structured Knowledge**: Use consistent data structures for facts, rules, and relationships
- **Semantic Clarity**: Ensure predicates and arguments have clear, unambiguous meanings
- **Modular Design**: Organize knowledge into domain-specific modules for better maintainability
- **Version Control**: Track changes to knowledge bases and reasoning rules

### Reasoning Performance
- **Caching**: Cache frequently used inference results to improve performance
- **Pruning**: Remove irrelevant facts and rules to reduce search space
- **Indexing**: Use appropriate data structures for fast fact and rule lookup
- **Parallel Processing**: Leverage parallelization for independent reasoning chains

### Uncertainty Management
- **Confidence Propagation**: Properly propagate uncertainty through reasoning chains
- **Threshold Setting**: Use appropriate confidence thresholds for decision making
- **Sensitivity Analysis**: Test how changes in probabilities affect conclusions
- **Multiple Evidence**: Combine evidence from multiple sources when possible

### Integration and Scalability
- **API Design**: Provide clean interfaces for reasoning engine integration
- **Resource Management**: Monitor memory and CPU usage during reasoning
- **Incremental Updates**: Support incremental knowledge base updates
- **Distributed Reasoning**: Design for distributed reasoning across multiple nodes

## Common Pitfalls

### Logical Reasoning Pitfalls
- **Circular Dependencies**: Rules that create infinite loops in reasoning chains
- **Inconsistent Knowledge**: Contradictory facts or rules in the knowledge base
- **Over-specification**: Too many specific rules that don't generalize well
- **Under-specification**: Missing rules that lead to incomplete reasoning

### Probabilistic Reasoning Pitfalls
- **Independence Assumptions**: Incorrectly assuming variables are independent
- **Prior Bias**: Using inappropriate prior probabilities
- **Conditional Probability Errors**: Confusing P(A|B) with P(B|A)
- **Normalization Issues**: Failing to properly normalize probability distributions

### Causal Reasoning Pitfalls
- **Correlation vs Causation**: Mistaking correlation for causal relationships
- **Confounding Variables**: Ignoring variables that affect both cause and effect
- **Temporal Ordering**: Incorrect assumptions about temporal relationships
- **Causal Direction**: Uncertainty about the direction of causal relationships

### General Pitfalls
- **Complexity Explosion**: Reasoning systems that become too complex to maintain
- **Black Box Reasoning**: Lack of explainability in reasoning processes
- **Static Knowledge**: Failing to update knowledge bases with new information
- **Single Point of Failure**: Over-reliance on a single reasoning approach

## Integration with Other Patterns

### Multi-Agent Systems
```python
class MultiAgentReasoningCoordinator:
    """Coordinate reasoning across multiple agents"""
    
    def __init__(self):
        self.agents: Dict[str, Dict[str, any]] = {}
        self.shared_knowledge: Dict[str, any] = {}
        self.reasoning_protocols: Dict[str, any] = {}
    
    def distribute_reasoning_task(self, task: Dict[str, any]) -> Dict[str, any]:
        """Distribute reasoning task across multiple agents"""
        task_type = task.get("type", "general")
        
        # Select appropriate agents based on reasoning capabilities
        suitable_agents = self._select_agents_for_task(task_type)
        
        # Distribute subtasks
        subtasks = self._decompose_reasoning_task(task, len(suitable_agents))
        
        # Collect results from agents
        agent_results = []
        for agent_id, subtask in zip(suitable_agents, subtasks):
            result = self._request_agent_reasoning(agent_id, subtask)
            agent_results.append(result)
        
        # Integrate results
        integrated_result = self._integrate_agent_results(agent_results)
        
        return integrated_result
    
    def _select_agents_for_task(self, task_type: str) -> List[str]:
        """Select agents suitable for a reasoning task"""
        suitable_agents = []
        
        for agent_id, agent_info in self.agents.items():
            capabilities = agent_info.get("reasoning_capabilities", [])
            if task_type in capabilities or "general" in capabilities:
                suitable_agents.append(agent_id)
        
        return suitable_agents
    
    def _decompose_reasoning_task(self, task: Dict[str, any], num_agents: int) -> List[Dict[str, any]]:
        """Decompose reasoning task into subtasks"""
        # Simplified task decomposition
        subtasks = []
        
        if task["type"] == "logical":
            # Distribute facts and rules across agents
            facts = task.get("facts", [])
            rules = task.get("rules", [])
            
            facts_per_agent = len(facts) // num_agents
            rules_per_agent = len(rules) // num_agents
            
            for i in range(num_agents):
                start_fact = i * facts_per_agent
                end_fact = start_fact + facts_per_agent if i < num_agents - 1 else len(facts)
                
                start_rule = i * rules_per_agent
                end_rule = start_rule + rules_per_agent if i < num_agents - 1 else len(rules)
                
                subtasks.append({
                    "type": "logical",
                    "facts": facts[start_fact:end_fact],
                    "rules": rules[start_rule:end_rule],
                    "query": task["query"]
                })
        
        return subtasks
    
    def _request_agent_reasoning(self, agent_id: str, subtask: Dict[str, any]) -> Dict[str, any]:
        """Request reasoning from a specific agent"""
        # Simplified agent communication
        agent_info = self.agents.get(agent_id, {})
        reasoning_engine = agent_info.get("reasoning_engine")
        
        if reasoning_engine:
            return reasoning_engine.process_task(subtask)
        
        return {"result": None, "confidence": 0.0}
    
    def _integrate_agent_results(self, results: List[Dict[str, any]]) -> Dict[str, any]:
        """Integrate results from multiple agents"""
        # Weighted voting based on confidence
        total_weight = sum(r.get("confidence", 0.0) for r in results)
        
        if total_weight == 0:
            return {"result": None, "confidence": 0.0}
        
        # Find consensus result
        result_counts = {}
        for result in results:
            result_value = str(result.get("result"))
            if result_value not in result_counts:
                result_counts[result_value] = 0
            result_counts[result_value] += result.get("confidence", 0.0)
        
        best_result = max(result_counts, key=result_counts.get)
        combined_confidence = result_counts[best_result] / total_weight
        
        return {
            "result": best_result,
            "confidence": combined_confidence,
            "contributing_agents": len(results)
        }
```

### Memory Management
```python
class ReasoningMemoryManager:
    """Manage memory for reasoning systems"""
    
    def __init__(self, max_memory_mb: int = 1000):
        self.max_memory_mb = max_memory_mb
        self.fact_cache: Dict[str, any] = {}
        self.rule_cache: Dict[str, any] = {}
        self.inference_cache: Dict[str, any] = {}
        self.access_times: Dict[str, float] = {}
        
    def cache_reasoning_result(self, query_key: str, result: Dict[str, any]):
        """Cache reasoning result with memory management"""
        # Check memory usage
        if self._get_memory_usage_mb() > self.max_memory_mb * 0.8:
            self._cleanup_cache()
        
        # Cache result
        self.inference_cache[query_key] = result
        self.access_times[query_key] = self._get_timestamp()
    
    def get_cached_result(self, query_key: str) -> Optional[Dict[str, any]]:
        """Retrieve cached reasoning result"""
        if query_key in self.inference_cache:
            self.access_times[query_key] = self._get_timestamp()
            return self.inference_cache[query_key]
        return None
    
    def _cleanup_cache(self):
        """Clean up cache based on LRU policy"""
        # Sort by access time
        sorted_items = sorted(self.access_times.items(), key=lambda x: x[1])
        
        # Remove oldest 25% of items
        items_to_remove = len(sorted_items) // 4
        
        for i in range(items_to_remove):
            key = sorted_items[i][0]
            self.inference_cache.pop(key, None)
            self.fact_cache.pop(key, None)
            self.rule_cache.pop(key, None)
            self.access_times.pop(key, None)
    
    def _get_memory_usage_mb(self) -> float:
        """Get current memory usage in MB"""
        import sys
        
        total_size = 0
        total_size += sys.getsizeof(self.fact_cache)
        total_size += sys.getsizeof(self.rule_cache)
        total_size += sys.getsizeof(self.inference_cache)
        total_size += sys.getsizeof(self.access_times)
        
        return total_size / (1024 * 1024)  # Convert to MB
    
    def _get_timestamp(self) -> float:
        """Get current timestamp"""
        import time
        return time.time()
```

### Exception Handling
```python
class ReasoningExceptionHandler:
    """Handle exceptions in reasoning systems"""
    
    def __init__(self):
        self.error_history: List[Dict[str, any]] = []
        self.recovery_strategies: Dict[str, callable] = {
            "circular_dependency": self._handle_circular_dependency,
            "inconsistent_knowledge": self._handle_inconsistent_knowledge,
            "insufficient_evidence": self._handle_insufficient_evidence,
            "timeout": self._handle_timeout
        }
    
    def handle_reasoning_error(self, error_type: str, context: Dict[str, any]) -> Dict[str, any]:
        """Handle reasoning error with appropriate recovery strategy"""
        error_record = {
            "error_type": error_type,
            "context": context,
            "timestamp": self._get_timestamp(),
            "recovery_attempted": False,
            "recovery_successful": False
        }
        
        try:
            if error_type in self.recovery_strategies:
                recovery_result = self.recovery_strategies[error_type](context)
                error_record["recovery_attempted"] = True
                error_record["recovery_successful"] = recovery_result.get("success", False)
                error_record["recovery_result"] = recovery_result
            else:
                error_record["recovery_result"] = {
                    "success": False,
                    "message": f"No recovery strategy for error type: {error_type}"
                }
        
        except Exception as e:
            error_record["recovery_result"] = {
                "success": False,
                "message": f"Recovery strategy failed: {str(e)}"
            }
        
        self.error_history.append(error_record)
        return error_record
    
    def _handle_circular_dependency(self, context: Dict[str, any]) -> Dict[str, any]:
        """Handle circular dependency in reasoning"""
        # Identify the circular chain
        reasoning_chain = context.get("reasoning_chain", [])
        
        # Find the cycle
        seen_rules = set()
        cycle_start = -1
        
        for i, rule in enumerate(reasoning_chain):
            if rule in seen_rules:
                cycle_start = i
                break
            seen_rules.add(rule)
        
        if cycle_start >= 0:
            # Remove the circular part
            cleaned_chain = reasoning_chain[:cycle_start]
            return {
                "success": True,
                "action": "removed_circular_dependency",
                "cleaned_chain": cleaned_chain
            }
        
        return {"success": False, "message": "Could not identify circular dependency"}
    
    def _handle_inconsistent_knowledge(self, context: Dict[str, any]) -> Dict[str, any]:
        """Handle inconsistent knowledge in reasoning"""
        conflicting_facts = context.get("conflicting_facts", [])
        
        if conflicting_facts:
            # Use confidence scores to resolve conflicts
            best_fact = max(conflicting_facts, key=lambda f: f.get("confidence", 0.0))
            
            return {
                "success": True,
                "action": "resolved_conflict_by_confidence",
                "selected_fact": best_fact
            }
        
        return {"success": False, "message": "No conflicting facts provided"}
    
    def _handle_insufficient_evidence(self, context: Dict[str, any]) -> Dict[str, any]:
        """Handle insufficient evidence for reasoning"""
        query = context.get("query")
        available_facts = context.get("available_facts", [])
        
        # Suggest additional evidence needed
        missing_evidence = self._identify_missing_evidence(query, available_facts)
        
        return {
            "success": True,
            "action": "identified_missing_evidence",
            "missing_evidence": missing_evidence,
            "recommendation": "Gather additional evidence before reasoning"
        }
    
    def _handle_timeout(self, context: Dict[str, any]) -> Dict[str, any]:
        """Handle reasoning timeout"""
        partial_result = context.get("partial_result")
        
        if partial_result:
            return {
                "success": True,
                "action": "returned_partial_result",
                "result": partial_result,
                "confidence": partial_result.get("confidence", 0.0) * 0.5  # Reduce confidence
            }
        
        return {
            "success": False,
            "message": "Timeout occurred with no partial result"
        }
    
    def _identify_missing_evidence(self, query: any, available_facts: List[any]) -> List[str]:
        """Identify missing evidence for a query"""
        # Simplified missing evidence identification
        missing = []
        
        if hasattr(query, 'arguments'):
            for arg in query.arguments:
                # Check if we have facts about this argument
                has_fact = any(arg in str(fact) for fact in available_facts)
                if not has_fact:
                    missing.append(f"Evidence about {arg}")
        
        return missing
    
    def _get_timestamp(self) -> float:
        """Get current timestamp"""
        import time
        return time.time()
```

## Success Metrics

### Reasoning Quality Metrics
- **Accuracy**: Percentage of correct reasoning conclusions
- **Precision**: Ratio of true positive conclusions to all positive conclusions
- **Recall**: Ratio of true positive conclusions to all actual positive cases
- **F1-Score**: Harmonic mean of precision and recall
- **Confidence Calibration**: How well confidence scores match actual accuracy

### Performance Metrics
- **Inference Time**: Average time to complete reasoning tasks
- **Throughput**: Number of reasoning tasks completed per unit time
- **Memory Usage**: Peak and average memory consumption during reasoning
- **Cache Hit Rate**: Percentage of queries served from cache
- **Scalability**: Performance degradation with increasing knowledge base size

### Knowledge Quality Metrics
- **Knowledge Coverage**: Percentage of domain covered by knowledge base
- **Rule Consistency**: Absence of contradictory rules
- **Fact Reliability**: Average confidence of facts in knowledge base
- **Knowledge Freshness**: How recently knowledge was updated
- **Completeness**: Ability to answer queries in the domain

### System Reliability Metrics
- **Availability**: Percentage of time reasoning system is operational
- **Error Rate**: Frequency of reasoning errors or exceptions
- **Recovery Time**: Time to recover from system failures
- **Explanation Quality**: Clarity and usefulness of reasoning explanations
- **User Satisfaction**: Feedback from users of the reasoning system

## Chapter Summary

This chapter provided a comprehensive exploration of reasoning techniques for agentic systems, covering:

### Core Concepts
- **Logical Reasoning**: Rule-based inference with forward and backward chaining
- **Probabilistic Reasoning**: Uncertainty handling using Bayesian networks
- **Causal Reasoning**: Understanding cause-and-effect relationships
- **Meta-Reasoning**: Reasoning about reasoning processes
- **Analogical Reasoning**: Problem-solving through analogies

### Advanced Techniques
- **Multi-Strategy Integration**: Combining different reasoning approaches
- **Adaptive Strategy Selection**: Choosing optimal reasoning methods
- **Performance Optimization**: Caching, indexing, and parallel processing
- **Uncertainty Propagation**: Managing confidence through reasoning chains
- **Explanation Generation**: Providing interpretable reasoning traces

### Implementation Patterns
- **Modular Architecture**: Separating reasoning engines and knowledge bases
- **Extensible Design**: Supporting new reasoning techniques and domains
- **Error Handling**: Robust exception management and recovery
- **Memory Management**: Efficient resource utilization
- **Integration Support**: APIs for system integration

### Best Practices
- **Knowledge Engineering**: Structured representation and maintenance
- **Performance Optimization**: Efficient algorithms and data structures
- **Quality Assurance**: Testing and validation of reasoning systems
- **Scalability Planning**: Designing for growth and distributed deployment
- **User Experience**: Clear explanations and intuitive interfaces

## Next Steps

1. **Practice Implementation**: Build reasoning systems for specific domains
2. **Performance Tuning**: Optimize reasoning algorithms for your use cases
3. **Knowledge Engineering**: Develop domain-specific knowledge bases
4. **Integration Planning**: Design reasoning system integration architecture
5. **Advanced Study**: Explore specialized reasoning techniques and research

## Practice Exercise

**Build a Multi-Modal Reasoning System**: Create a reasoning system that combines logical, probabilistic, and causal reasoning to solve complex problems in a domain of your choice (e.g., medical diagnosis, financial planning, or technical troubleshooting). The system should:

1. Support multiple reasoning strategies
2. Automatically select appropriate reasoning methods
3. Provide clear explanations for conclusions
4. Handle uncertainty and incomplete information
5. Learn from feedback to improve performance

This exercise will help you understand the practical challenges of implementing sophisticated reasoning systems and the benefits of combining multiple reasoning approaches.

This chapter provides a comprehensive foundation for implementing reasoning techniques in agentic systems. The patterns cover logical reasoning with forward and backward chaining, probabilistic reasoning using Bayesian networks, and causal reasoning for understanding cause-and-effect relationships. Each pattern includes practical implementations that can be extended and customized for specific use cases.