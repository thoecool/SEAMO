# Chapter 2: Routing

**Pages:** 13  
**Complexity:** Beginner to Intermediate  
**Prerequisites:** Understanding of classification and decision-making concepts

## 🎯 Learning Objectives

By the end of this chapter, you will:
- Understand routing patterns and their applications in agentic systems
- Implement intelligent request classification and delegation
- Design scalable routing architectures
- Handle edge cases and fallback scenarios effectively

## 📖 What is Routing?

Routing is an agentic design pattern that intelligently directs incoming requests, queries, or tasks to the most appropriate handler, specialist, or processing pipeline. It acts as a smart dispatcher that analyzes input characteristics and makes decisions about where and how to process each request.

### Key Characteristics:
- **Intelligent Classification**: Analyzes input to determine appropriate handling
- **Dynamic Delegation**: Routes to different processors based on context
- **Scalable Architecture**: Supports multiple handlers and processing paths
- **Fallback Mechanisms**: Handles edge cases and unknown scenarios

## 🔧 Core Implementation Patterns

### 1. Rule-Based Routing
```python
class RuleBasedRouter:
    def __init__(self):
        self.rules = []
        self.handlers = {}
    
    def add_rule(self, condition, handler_name):
        self.rules.append((condition, handler_name))
    
    def add_handler(self, name, handler):
        self.handlers[name] = handler
    
    def route(self, request):
        for condition, handler_name in self.rules:
            if condition(request):
                return self.handlers[handler_name].process(request)
        
        # Fallback to default handler
        return self.handlers.get('default', self.default_handler).process(request)

# Example usage
router = RuleBasedRouter()
router.add_rule(lambda req: 'math' in req.lower(), 'math_handler')
router.add_rule(lambda req: 'weather' in req.lower(), 'weather_handler')
router.add_handler('math_handler', MathHandler())
router.add_handler('weather_handler', WeatherHandler())
```

### 2. LLM-Based Classification Routing
```python
class LLMRouter:
    def __init__(self, categories):
        self.categories = categories
        self.handlers = {}
        self.classification_prompt = self.build_classification_prompt()
    
    def build_classification_prompt(self):
        categories_str = ', '.join(self.categories)
        return f"""
        Classify the following request into one of these categories: {categories_str}
        
        Request: {{request}}
        
        Respond with only the category name.
        """
    
    def route(self, request):
        # Classify the request
        classification = self.llm_call(
            self.classification_prompt.format(request=request)
        ).strip().lower()
        
        # Route to appropriate handler
        if classification in self.handlers:
            return self.handlers[classification].process(request)
        else:
            return self.handle_unknown_category(request, classification)
    
    def handle_unknown_category(self, request, classification):
        # Fallback logic for unknown categories
        return self.handlers.get('general', self.default_handler).process(request)
```

### 3. Semantic Similarity Routing
```python
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

class SemanticRouter:
    def __init__(self, embedding_model):
        self.embedding_model = embedding_model
        self.route_embeddings = {}
        self.handlers = {}
    
    def add_route(self, route_name, example_queries, handler):
        # Create embeddings for example queries
        embeddings = [self.embedding_model.encode(query) for query in example_queries]
        self.route_embeddings[route_name] = np.mean(embeddings, axis=0)
        self.handlers[route_name] = handler
    
    def route(self, request, threshold=0.7):
        # Get embedding for the request
        request_embedding = self.embedding_model.encode(request)
        
        # Calculate similarities
        similarities = {}
        for route_name, route_embedding in self.route_embeddings.items():
            similarity = cosine_similarity(
                [request_embedding], [route_embedding]
            )[0][0]
            similarities[route_name] = similarity
        
        # Find best match
        best_route = max(similarities, key=similarities.get)
        best_similarity = similarities[best_route]
        
        if best_similarity >= threshold:
            return self.handlers[best_route].process(request)
        else:
            return self.handle_low_confidence(request, similarities)
```

### 4. Multi-Stage Routing
```python
class MultiStageRouter:
    def __init__(self):
        self.stages = []
    
    def add_stage(self, router, condition=None):
        self.stages.append((router, condition))
    
    def route(self, request):
        context = {'original_request': request, 'stage_results': []}
        
        for stage_router, condition in self.stages:
            if condition is None or condition(context):
                result = stage_router.route(request)
                context['stage_results'].append(result)
                
                # If this stage provides a definitive result, return it
                if hasattr(result, 'is_final') and result.is_final:
                    return result
        
        # Return the last result if no definitive answer
        return context['stage_results'][-1] if context['stage_results'] else None
```

## 🎯 Practical Use Cases

### 1. Customer Service Routing
```python
class CustomerServiceRouter:
    def __init__(self):
        self.setup_routes()
    
    def setup_routes(self):
        self.routes = {
            'billing': BillingHandler(),
            'technical': TechnicalSupportHandler(),
            'general': GeneralInquiryHandler(),
            'complaint': ComplaintHandler(),
            'sales': SalesHandler()
        }
        
        self.classification_prompt = """
        Classify this customer inquiry into one of these categories:
        - billing: Questions about payments, invoices, charges
        - technical: Technical problems, bugs, how-to questions
        - general: General information, company questions
        - complaint: Complaints, dissatisfaction, issues
        - sales: Product inquiries, purchasing, upgrades
        
        Customer inquiry: {inquiry}
        
        Category:
        """
    
    def route_inquiry(self, inquiry):
        category = self.classify_inquiry(inquiry)
        return self.routes[category].handle(inquiry)
```

### 2. Content Processing Router
```python
class ContentRouter:
    def __init__(self):
        self.processors = {
            'text': TextProcessor(),
            'image': ImageProcessor(),
            'video': VideoProcessor(),
            'audio': AudioProcessor(),
            'document': DocumentProcessor()
        }
    
    def route_content(self, content):
        content_type = self.detect_content_type(content)
        processor = self.processors.get(content_type)
        
        if processor:
            return processor.process(content)
        else:
            return self.handle_unknown_content_type(content)
    
    def detect_content_type(self, content):
        # Implementation for content type detection
        if hasattr(content, 'mime_type'):
            return self.mime_type_to_category(content.mime_type)
        elif hasattr(content, 'file_extension'):
            return self.extension_to_category(content.file_extension)
        else:
            return 'text'  # Default assumption
```

### 3. API Request Router
```python
class APIRouter:
    def __init__(self):
        self.endpoints = {}
        self.middleware = []
    
    def register_endpoint(self, pattern, handler, methods=['GET']):
        self.endpoints[pattern] = {
            'handler': handler,
            'methods': methods
        }
    
    def add_middleware(self, middleware_func):
        self.middleware.append(middleware_func)
    
    def route_request(self, request):
        # Apply middleware
        for middleware in self.middleware:
            request = middleware(request)
            if hasattr(request, 'response'):  # Middleware handled the request
                return request.response
        
        # Find matching endpoint
        for pattern, config in self.endpoints.items():
            if self.matches_pattern(request.path, pattern):
                if request.method in config['methods']:
                    return config['handler'](request)
        
        # No matching endpoint found
        return self.handle_404(request)
```

## ⚡ Advanced Routing Strategies

### 1. Load-Balanced Routing
```python
import random
from collections import defaultdict

class LoadBalancedRouter:
    def __init__(self):
        self.handlers = defaultdict(list)
        self.load_stats = defaultdict(int)
    
    def add_handler(self, category, handler, weight=1):
        for _ in range(weight):
            self.handlers[category].append(handler)
    
    def route(self, request, category):
        available_handlers = self.handlers[category]
        
        if not available_handlers:
            return self.handle_no_handlers(request, category)
        
        # Choose handler with least current load
        handler = min(available_handlers, 
                     key=lambda h: self.load_stats[id(h)])
        
        # Update load statistics
        self.load_stats[id(handler)] += 1
        
        try:
            result = handler.process(request)
            return result
        finally:
            self.load_stats[id(handler)] -= 1
```

### 2. Confidence-Based Routing
```python
class ConfidenceRouter:
    def __init__(self, confidence_threshold=0.8):
        self.classifiers = []
        self.confidence_threshold = confidence_threshold
    
    def add_classifier(self, classifier, weight=1.0):
        self.classifiers.append((classifier, weight))
    
    def route_with_confidence(self, request):
        predictions = []
        
        # Get predictions from all classifiers
        for classifier, weight in self.classifiers:
            prediction = classifier.classify(request)
            predictions.append((prediction, weight))
        
        # Calculate weighted confidence
        confidence_scores = self.calculate_confidence(predictions)
        best_category = max(confidence_scores, key=confidence_scores.get)
        confidence = confidence_scores[best_category]
        
        if confidence >= self.confidence_threshold:
            return self.handlers[best_category].process(request)
        else:
            return self.handle_low_confidence(request, confidence_scores)
```

### 3. Adaptive Routing
```python
class AdaptiveRouter:
    def __init__(self):
        self.performance_history = defaultdict(list)
        self.adaptation_threshold = 10  # Number of requests before adaptation
    
    def route_and_learn(self, request):
        # Make routing decision
        category = self.classify_request(request)
        
        # Process request and measure performance
        start_time = time.time()
        result = self.handlers[category].process(request)
        processing_time = time.time() - start_time
        
        # Record performance
        self.performance_history[category].append({
            'processing_time': processing_time,
            'success': self.evaluate_success(result),
            'timestamp': time.time()
        })
        
        # Adapt routing strategy if needed
        if len(self.performance_history[category]) % self.adaptation_threshold == 0:
            self.adapt_routing_strategy(category)
        
        return result
    
    def adapt_routing_strategy(self, category):
        recent_performance = self.performance_history[category][-self.adaptation_threshold:]
        avg_time = sum(p['processing_time'] for p in recent_performance) / len(recent_performance)
        success_rate = sum(p['success'] for p in recent_performance) / len(recent_performance)
        
        # Adjust routing parameters based on performance
        if success_rate < 0.8:
            self.adjust_classification_sensitivity(category, increase=True)
        elif avg_time > self.acceptable_processing_time:
            self.consider_load_balancing(category)
```

## 🛡️ Error Handling and Fallbacks

### 1. Graceful Degradation
```python
class RobustRouter:
    def __init__(self):
        self.primary_handlers = {}
        self.fallback_handlers = {}
        self.circuit_breakers = {}
    
    def route_with_fallback(self, request):
        category = self.classify_request(request)
        
        # Check circuit breaker
        if self.is_circuit_open(category):
            return self.use_fallback(request, category)
        
        try:
            # Try primary handler
            result = self.primary_handlers[category].process(request)
            self.record_success(category)
            return result
        except Exception as e:
            self.record_failure(category, e)
            
            # Use fallback handler
            return self.use_fallback(request, category)
    
    def use_fallback(self, request, category):
        fallback = self.fallback_handlers.get(category)
        if fallback:
            return fallback.process(request)
        else:
            return self.emergency_response(request)
```

### 2. Request Validation
```python
class ValidatingRouter:
    def __init__(self):
        self.validators = {}
        self.sanitizers = {}
    
    def add_validator(self, category, validator_func):
        self.validators[category] = validator_func
    
    def route_with_validation(self, request):
        # Pre-routing validation
        if not self.is_valid_request(request):
            return self.handle_invalid_request(request)
        
        # Classify and validate for specific category
        category = self.classify_request(request)
        
        if category in self.validators:
            if not self.validators[category](request):
                return self.handle_category_validation_failure(request, category)
        
        # Sanitize request if needed
        if category in self.sanitizers:
            request = self.sanitizers[category](request)
        
        return self.handlers[category].process(request)
```

## 📊 Performance Monitoring and Analytics

### Routing Metrics
```python
class RouterAnalytics:
    def __init__(self):
        self.metrics = {
            'total_requests': 0,
            'category_distribution': defaultdict(int),
            'processing_times': defaultdict(list),
            'error_rates': defaultdict(int),
            'confidence_scores': []
        }
    
    def record_routing_decision(self, request, category, confidence, processing_time, success):
        self.metrics['total_requests'] += 1
        self.metrics['category_distribution'][category] += 1
        self.metrics['processing_times'][category].append(processing_time)
        self.metrics['confidence_scores'].append(confidence)
        
        if not success:
            self.metrics['error_rates'][category] += 1
    
    def get_analytics_report(self):
        report = {
            'total_requests': self.metrics['total_requests'],
            'category_breakdown': dict(self.metrics['category_distribution']),
            'average_processing_times': {
                cat: sum(times) / len(times) 
                for cat, times in self.metrics['processing_times'].items()
            },
            'error_rates': {
                cat: errors / self.metrics['category_distribution'][cat]
                for cat, errors in self.metrics['error_rates'].items()
            },
            'average_confidence': sum(self.metrics['confidence_scores']) / len(self.metrics['confidence_scores'])
        }
        return report
```

## 🎓 Best Practices

### 1. Design Principles
- **Clear Categories**: Define distinct, non-overlapping categories
- **Fallback Strategy**: Always have a default handler for edge cases
- **Performance Monitoring**: Track routing accuracy and performance
- **Scalable Architecture**: Design for easy addition of new routes

### 2. Classification Accuracy
- **Training Data**: Use diverse, representative examples
- **Regular Updates**: Retrain classifiers with new data
- **Human Feedback**: Incorporate corrections and improvements
- **A/B Testing**: Compare different routing strategies

### 3. Error Handling
- **Graceful Degradation**: Provide reasonable fallbacks
- **Circuit Breakers**: Prevent cascade failures
- **Logging**: Comprehensive error tracking and analysis
- **Recovery Mechanisms**: Automatic retry and healing

## 🚨 Common Pitfalls and Solutions

### 1. Over-Complex Classification
**Problem**: Too many categories leading to confusion
**Solution**: Use hierarchical routing or merge similar categories

### 2. Poor Fallback Handling
**Problem**: No clear strategy for unclassifiable requests
**Solution**: Implement robust default handlers and human escalation

### 3. Performance Bottlenecks
**Problem**: Classification becomes the slowest part of the system
**Solution**: Use caching, pre-computed embeddings, and async processing

### 4. Inconsistent Routing
**Problem**: Same requests routed differently over time
**Solution**: Implement deterministic classification and version control

## 🔬 Advanced Topics

### 1. Multi-Modal Routing
```python
class MultiModalRouter:
    def __init__(self):
        self.text_classifier = TextClassifier()
        self.image_classifier = ImageClassifier()
        self.fusion_model = FusionModel()
    
    def route_multimodal(self, request):
        features = {}
        
        if request.has_text():
            features['text'] = self.text_classifier.extract_features(request.text)
        
        if request.has_images():
            features['image'] = self.image_classifier.extract_features(request.images)
        
        # Fuse features and classify
        category = self.fusion_model.classify(features)
        return self.handlers[category].process(request)
```

### 2. Contextual Routing
```python
class ContextualRouter:
    def __init__(self):
        self.context_manager = ContextManager()
        self.routing_history = []
    
    def route_with_context(self, request, user_context=None):
        # Build comprehensive context
        context = self.context_manager.build_context(
            request=request,
            user_context=user_context,
            history=self.routing_history[-10:]  # Last 10 interactions
        )
        
        # Context-aware classification
        category = self.classify_with_context(request, context)
        
        # Record for future context
        self.routing_history.append({
            'request': request,
            'category': category,
            'context': context,
            'timestamp': time.time()
        })
        
        return self.handlers[category].process(request, context)
```

## 📚 Integration with Other Patterns

Routing often works in combination with other agentic patterns:

- **Routing + Chaining**: Route to different processing chains
- **Routing + Multi-Agent**: Delegate to specialized agents
- **Routing + Tool Use**: Select appropriate tools based on request type
- **Routing + Planning**: Route to different planning strategies

## 🎯 Chapter Summary

Routing is essential for building scalable, intelligent systems that can handle diverse requests efficiently. Key takeaways:

- **Intelligent Classification**: Use appropriate methods for your use case
- **Robust Fallbacks**: Always handle edge cases gracefully
- **Performance Monitoring**: Track and optimize routing decisions
- **Adaptive Systems**: Learn and improve from routing outcomes
- **Scalable Design**: Plan for growth and new categories

Master routing to build systems that can intelligently handle diverse inputs and scale effectively.

---

**Next Chapter**: [Chapter 3: Parallelization](./chapter-03-parallelization.md) - Learn how to execute multiple tasks concurrently for improved efficiency.