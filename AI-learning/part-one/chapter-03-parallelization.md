# Chapter 3: Parallelization

**Pages:** 15  
**Complexity:** Intermediate  
**Prerequisites:** Understanding of asynchronous programming and concurrency concepts

## 🎯 Learning Objectives

By the end of this chapter, you will:
- Understand parallelization patterns in agentic systems
- Implement concurrent task execution for improved performance
- Master synchronization and coordination techniques
- Design scalable parallel processing architectures

## 📖 What is Parallelization?

Parallelization is an agentic design pattern that enables concurrent execution of independent tasks, dramatically improving system throughput and reducing overall processing time. Instead of waiting for each task to complete sequentially, parallel systems can process multiple tasks simultaneously.

### Key Characteristics:
- **Concurrent Execution**: Multiple tasks run simultaneously
- **Resource Optimization**: Better utilization of available computing resources
- **Scalable Performance**: Performance scales with available parallelism
- **Independent Tasks**: Tasks can execute without dependencies

## 🔧 Core Implementation Patterns

### 1. Basic Async Parallelization
```python
import asyncio
import aiohttp
from typing import List, Any

class AsyncParallelProcessor:
    def __init__(self, max_concurrent_tasks=10):
        self.semaphore = asyncio.Semaphore(max_concurrent_tasks)
    
    async def process_task(self, task_data):
        async with self.semaphore:
            # Simulate task processing
            await asyncio.sleep(1)  # Replace with actual processing
            return f"Processed: {task_data}"
    
    async def process_batch(self, tasks: List[Any]):
        # Create coroutines for all tasks
        coroutines = [self.process_task(task) for task in tasks]
        
        # Execute all tasks concurrently
        results = await asyncio.gather(*coroutines, return_exceptions=True)
        
        # Separate successful results from exceptions
        successful_results = []
        errors = []
        
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                errors.append((i, result))
            else:
                successful_results.append(result)
        
        return successful_results, errors

# Usage example
async def main():
    processor = AsyncParallelProcessor(max_concurrent_tasks=5)
    tasks = [f"task_{i}" for i in range(20)]
    
    results, errors = await processor.process_batch(tasks)
    print(f"Completed {len(results)} tasks with {len(errors)} errors")
```

### 2. Thread-Based Parallelization
```python
import threading
import queue
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

class ThreadParallelProcessor:
    def __init__(self, max_workers=4):
        self.max_workers = max_workers
        self.results_queue = queue.Queue()
        self.error_queue = queue.Queue()
    
    def process_task(self, task_data):
        try:
            # Simulate processing
            time.sleep(1)
            result = f"Processed: {task_data}"
            self.results_queue.put(result)
            return result
        except Exception as e:
            self.error_queue.put((task_data, e))
            raise
    
    def process_batch_threaded(self, tasks):
        results = []
        errors = []
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all tasks
            future_to_task = {executor.submit(self.process_task, task): task 
                             for task in tasks}
            
            # Collect results as they complete
            for future in as_completed(future_to_task):
                task = future_to_task[future]
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    errors.append((task, e))
        
        return results, errors
```

### 3. Process-Based Parallelization
```python
import multiprocessing as mp
from multiprocessing import Pool, Manager
import time

def worker_function(task_data):
    """Function to be executed in parallel processes"""
    try:
        # CPU-intensive task simulation
        result = sum(i * i for i in range(task_data * 1000))
        return f"Task {task_data}: {result}"
    except Exception as e:
        return f"Error in task {task_data}: {str(e)}"

class ProcessParallelProcessor:
    def __init__(self, num_processes=None):
        self.num_processes = num_processes or mp.cpu_count()
    
    def process_batch_multiprocess(self, tasks):
        with Pool(processes=self.num_processes) as pool:
            # Map tasks to processes
            results = pool.map(worker_function, tasks)
            return results
    
    def process_batch_async_multiprocess(self, tasks):
        with Pool(processes=self.num_processes) as pool:
            # Submit tasks asynchronously
            async_results = [pool.apply_async(worker_function, (task,)) 
                           for task in tasks]
            
            # Collect results
            results = []
            for async_result in async_results:
                try:
                    result = async_result.get(timeout=30)
                    results.append(result)
                except Exception as e:
                    results.append(f"Error: {str(e)}")
            
            return results
```

### 4. Hybrid Parallelization Strategy
```python
class HybridParallelProcessor:
    def __init__(self, io_workers=10, cpu_workers=None):
        self.io_workers = io_workers
        self.cpu_workers = cpu_workers or mp.cpu_count()
        self.io_executor = ThreadPoolExecutor(max_workers=io_workers)
        self.cpu_executor = ProcessPoolExecutor(max_workers=cpu_workers)
    
    async def process_mixed_workload(self, io_tasks, cpu_tasks):
        # Process I/O-bound tasks with threads
        io_futures = [self.io_executor.submit(self.io_task, task) 
                     for task in io_tasks]
        
        # Process CPU-bound tasks with processes
        cpu_futures = [self.cpu_executor.submit(self.cpu_task, task) 
                      for task in cpu_tasks]
        
        # Wait for all tasks to complete
        io_results = [future.result() for future in io_futures]
        cpu_results = [future.result() for future in cpu_futures]
        
        return io_results, cpu_results
    
    def io_task(self, task_data):
        # I/O-bound task (network requests, file operations)
        time.sleep(0.1)  # Simulate I/O wait
        return f"IO result: {task_data}"
    
    def cpu_task(self, task_data):
        # CPU-bound task (computations, data processing)
        result = sum(i * i for i in range(task_data * 100))
        return f"CPU result: {result}"
```

## 🎯 Practical Use Cases

### 1. Parallel Web Scraping
```python
import aiohttp
import asyncio
from typing import List, Dict

class ParallelWebScraper:
    def __init__(self, max_concurrent_requests=10):
        self.semaphore = asyncio.Semaphore(max_concurrent_requests)
        self.session = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.session.close()
    
    async def scrape_url(self, url: str) -> Dict:
        async with self.semaphore:
            try:
                async with self.session.get(url, timeout=10) as response:
                    content = await response.text()
                    return {
                        'url': url,
                        'status': response.status,
                        'content_length': len(content),
                        'title': self.extract_title(content)
                    }
            except Exception as e:
                return {
                    'url': url,
                    'error': str(e),
                    'status': 'failed'
                }
    
    async def scrape_multiple_urls(self, urls: List[str]):
        tasks = [self.scrape_url(url) for url in urls]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        return results
    
    def extract_title(self, html_content: str) -> str:
        # Simple title extraction (use BeautifulSoup for production)
        import re
        match = re.search(r'<title>(.*?)</title>', html_content, re.IGNORECASE)
        return match.group(1) if match else "No title found"

# Usage
async def scrape_websites():
    urls = [
        'https://example.com',
        'https://httpbin.org/delay/1',
        'https://httpbin.org/delay/2',
        # Add more URLs
    ]
    
    async with ParallelWebScraper(max_concurrent_requests=5) as scraper:
        results = await scraper.scrape_multiple_urls(urls)
        return results
```

### 2. Parallel Data Processing Pipeline
```python
class ParallelDataPipeline:
    def __init__(self, num_workers=4):
        self.num_workers = num_workers
        self.processing_queue = queue.Queue()
        self.results_queue = queue.Queue()
        self.workers = []
    
    def start_workers(self):
        for i in range(self.num_workers):
            worker = threading.Thread(target=self.worker_loop, args=(i,))
            worker.daemon = True
            worker.start()
            self.workers.append(worker)
    
    def worker_loop(self, worker_id):
        while True:
            try:
                task = self.processing_queue.get(timeout=1)
                if task is None:  # Shutdown signal
                    break
                
                # Process the task
                result = self.process_data_item(task, worker_id)
                self.results_queue.put(result)
                
                self.processing_queue.task_done()
            except queue.Empty:
                continue
            except Exception as e:
                self.results_queue.put({'error': str(e), 'task': task})
                self.processing_queue.task_done()
    
    def process_data_item(self, data_item, worker_id):
        # Simulate data processing
        processed_data = {
            'original': data_item,
            'processed_by': worker_id,
            'result': data_item * 2,  # Simple transformation
            'timestamp': time.time()
        }
        time.sleep(0.1)  # Simulate processing time
        return processed_data
    
    def process_batch(self, data_items):
        # Start workers
        self.start_workers()
        
        # Add tasks to queue
        for item in data_items:
            self.processing_queue.put(item)
        
        # Wait for all tasks to complete
        self.processing_queue.join()
        
        # Collect results
        results = []
        while not self.results_queue.empty():
            results.append(self.results_queue.get())
        
        # Shutdown workers
        for _ in self.workers:
            self.processing_queue.put(None)
        
        for worker in self.workers:
            worker.join()
        
        return results
```

### 3. Parallel LLM Processing
```python
class ParallelLLMProcessor:
    def __init__(self, model_endpoints, max_concurrent=5):
        self.model_endpoints = model_endpoints
        self.semaphore = asyncio.Semaphore(max_concurrent)
        self.current_endpoint_index = 0
    
    def get_next_endpoint(self):
        """Round-robin endpoint selection"""
        endpoint = self.model_endpoints[self.current_endpoint_index]
        self.current_endpoint_index = (self.current_endpoint_index + 1) % len(self.model_endpoints)
        return endpoint
    
    async def process_prompt(self, prompt, context=None):
        async with self.semaphore:
            endpoint = self.get_next_endpoint()
            
            try:
                # Simulate LLM API call
                async with aiohttp.ClientSession() as session:
                    payload = {
                        'prompt': prompt,
                        'context': context,
                        'max_tokens': 150
                    }
                    
                    async with session.post(endpoint, json=payload) as response:
                        result = await response.json()
                        return {
                            'prompt': prompt,
                            'response': result.get('text', ''),
                            'endpoint': endpoint,
                            'status': 'success'
                        }
            except Exception as e:
                return {
                    'prompt': prompt,
                    'error': str(e),
                    'endpoint': endpoint,
                    'status': 'failed'
                }
    
    async def process_multiple_prompts(self, prompts):
        tasks = [self.process_prompt(prompt) for prompt in prompts]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        return results
    
    async def process_with_retry(self, prompt, max_retries=3):
        for attempt in range(max_retries):
            result = await self.process_prompt(prompt)
            
            if result['status'] == 'success':
                return result
            
            # Wait before retry
            await asyncio.sleep(2 ** attempt)
        
        return {'prompt': prompt, 'status': 'failed_all_retries'}
```

## ⚡ Advanced Parallelization Techniques

### 1. Dynamic Load Balancing
```python
class DynamicLoadBalancer:
    def __init__(self, workers):
        self.workers = workers
        self.worker_loads = {worker: 0 for worker in workers}
        self.worker_performance = {worker: [] for worker in workers}
        self.lock = threading.Lock()
    
    def get_best_worker(self):
        with self.lock:
            # Choose worker with lowest current load
            best_worker = min(self.worker_loads, key=self.worker_loads.get)
            self.worker_loads[best_worker] += 1
            return best_worker
    
    def release_worker(self, worker, processing_time):
        with self.lock:
            self.worker_loads[worker] -= 1
            self.worker_performance[worker].append(processing_time)
            
            # Keep only recent performance data
            if len(self.worker_performance[worker]) > 100:
                self.worker_performance[worker] = self.worker_performance[worker][-50:]
    
    def get_worker_stats(self):
        with self.lock:
            stats = {}
            for worker in self.workers:
                perf_data = self.worker_performance[worker]
                stats[worker] = {
                    'current_load': self.worker_loads[worker],
                    'avg_processing_time': sum(perf_data) / len(perf_data) if perf_data else 0,
                    'total_tasks': len(perf_data)
                }
            return stats
```

### 2. Adaptive Parallelization
```python
class AdaptiveParallelProcessor:
    def __init__(self, initial_workers=4, min_workers=2, max_workers=16):
        self.current_workers = initial_workers
        self.min_workers = min_workers
        self.max_workers = max_workers
        self.performance_history = []
        self.adaptation_threshold = 10
    
    def process_batch_adaptive(self, tasks):
        start_time = time.time()
        
        # Process with current worker count
        with ThreadPoolExecutor(max_workers=self.current_workers) as executor:
            results = list(executor.map(self.process_task, tasks))
        
        processing_time = time.time() - start_time
        throughput = len(tasks) / processing_time
        
        # Record performance
        self.performance_history.append({
            'workers': self.current_workers,
            'tasks': len(tasks),
            'time': processing_time,
            'throughput': throughput
        })
        
        # Adapt worker count if we have enough data
        if len(self.performance_history) >= self.adaptation_threshold:
            self.adapt_worker_count()
        
        return results
    
    def adapt_worker_count(self):
        recent_performance = self.performance_history[-self.adaptation_threshold:]
        avg_throughput = sum(p['throughput'] for p in recent_performance) / len(recent_performance)
        
        # Simple adaptation strategy
        if avg_throughput < self.get_target_throughput():
            if self.current_workers < self.max_workers:
                self.current_workers += 1
        else:
            if self.current_workers > self.min_workers:
                self.current_workers -= 1
    
    def get_target_throughput(self):
        # Define target throughput based on system capabilities
        return 10.0  # tasks per second
```

### 3. Pipeline Parallelization
```python
class PipelineParallelProcessor:
    def __init__(self, stages, buffer_size=10):
        self.stages = stages
        self.queues = [queue.Queue(maxsize=buffer_size) for _ in range(len(stages))]
        self.workers = []
        self.running = False
    
    def start_pipeline(self):
        self.running = True
        
        # Start worker for each stage
        for i, stage in enumerate(self.stages):
            input_queue = self.queues[i]
            output_queue = self.queues[i + 1] if i < len(self.stages) - 1 else None
            
            worker = threading.Thread(
                target=self.stage_worker,
                args=(stage, input_queue, output_queue, i)
            )
            worker.daemon = True
            worker.start()
            self.workers.append(worker)
    
    def stage_worker(self, stage_func, input_queue, output_queue, stage_id):
        while self.running:
            try:
                item = input_queue.get(timeout=1)
                if item is None:  # Shutdown signal
                    break
                
                # Process item through this stage
                result = stage_func(item)
                
                # Pass to next stage or collect final result
                if output_queue:
                    output_queue.put(result)
                else:
                    # Final stage - store result
                    self.final_results.append(result)
                
                input_queue.task_done()
            except queue.Empty:
                continue
            except Exception as e:
                print(f"Error in stage {stage_id}: {e}")
                input_queue.task_done()
    
    def process_items(self, items):
        self.final_results = []
        self.start_pipeline()
        
        # Feed items into the first stage
        for item in items:
            self.queues[0].put(item)
        
        # Wait for processing to complete
        self.queues[0].join()
        
        # Shutdown pipeline
        self.running = False
        for queue in self.queues:
            queue.put(None)
        
        for worker in self.workers:
            worker.join()
        
        return self.final_results
```

## 🛡️ Error Handling and Resilience

### 1. Fault-Tolerant Parallel Processing
```python
class FaultTolerantProcessor:
    def __init__(self, max_retries=3, timeout=30):
        self.max_retries = max_retries
        self.timeout = timeout
        self.failed_tasks = []
    
    async def process_with_fault_tolerance(self, tasks):
        successful_results = []
        failed_tasks = []
        
        # Process tasks with retry logic
        for task in tasks:
            result = await self.process_task_with_retry(task)
            
            if result['status'] == 'success':
                successful_results.append(result)
            else:
                failed_tasks.append(result)
        
        return successful_results, failed_tasks
    
    async def process_task_with_retry(self, task):
        for attempt in range(self.max_retries):
            try:
                result = await asyncio.wait_for(
                    self.process_single_task(task),
                    timeout=self.timeout
                )
                return {'task': task, 'result': result, 'status': 'success'}
            
            except asyncio.TimeoutError:
                if attempt == self.max_retries - 1:
                    return {'task': task, 'error': 'timeout', 'status': 'failed'}
                await asyncio.sleep(2 ** attempt)
            
            except Exception as e:
                if attempt == self.max_retries - 1:
                    return {'task': task, 'error': str(e), 'status': 'failed'}
                await asyncio.sleep(2 ** attempt)
    
    async def process_single_task(self, task):
        # Simulate task processing
        await asyncio.sleep(1)
        return f"Processed: {task}"
```

### 2. Circuit Breaker Pattern
```python
class CircuitBreaker:
    def __init__(self, failure_threshold=5, timeout=60):
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.failure_count = 0
        self.last_failure_time = None
        self.state = 'CLOSED'  # CLOSED, OPEN, HALF_OPEN
    
    def call(self, func, *args, **kwargs):
        if self.state == 'OPEN':
            if time.time() - self.last_failure_time > self.timeout:
                self.state = 'HALF_OPEN'
            else:
                raise Exception("Circuit breaker is OPEN")
        
        try:
            result = func(*args, **kwargs)
            self.on_success()
            return result
        except Exception as e:
            self.on_failure()
            raise e
    
    def on_success(self):
        self.failure_count = 0
        self.state = 'CLOSED'
    
    def on_failure(self):
        self.failure_count += 1
        self.last_failure_time = time.time()
        
        if self.failure_count >= self.failure_threshold:
            self.state = 'OPEN'

class ResilientParallelProcessor:
    def __init__(self):
        self.circuit_breakers = {}
    
    def get_circuit_breaker(self, service_name):
        if service_name not in self.circuit_breakers:
            self.circuit_breakers[service_name] = CircuitBreaker()
        return self.circuit_breakers[service_name]
    
    async def process_with_circuit_breaker(self, task, service_name):
        circuit_breaker = self.get_circuit_breaker(service_name)
        
        try:
            result = circuit_breaker.call(self.process_task, task)
            return result
        except Exception as e:
            return {'task': task, 'error': str(e), 'status': 'circuit_breaker_open'}
```

## 📊 Performance Monitoring and Optimization

### Parallelization Metrics
```python
class ParallelizationMetrics:
    def __init__(self):
        self.metrics = {
            'total_tasks': 0,
            'completed_tasks': 0,
            'failed_tasks': 0,
            'total_processing_time': 0,
            'parallel_efficiency': [],
            'worker_utilization': {},
            'queue_sizes': []
        }
    
    def record_batch_execution(self, tasks_count, processing_time, worker_count):
        self.metrics['total_tasks'] += tasks_count
        self.metrics['total_processing_time'] += processing_time
        
        # Calculate parallel efficiency
        theoretical_sequential_time = tasks_count * self.get_avg_task_time()
        efficiency = theoretical_sequential_time / (processing_time * worker_count)
        self.metrics['parallel_efficiency'].append(efficiency)
    
    def get_performance_report(self):
        avg_efficiency = sum(self.metrics['parallel_efficiency']) / len(self.metrics['parallel_efficiency'])
        
        return {
            'total_tasks_processed': self.metrics['total_tasks'],
            'success_rate': self.metrics['completed_tasks'] / self.metrics['total_tasks'],
            'average_parallel_efficiency': avg_efficiency,
            'total_processing_time': self.metrics['total_processing_time'],
            'throughput': self.metrics['total_tasks'] / self.metrics['total_processing_time']
        }
```

## 🎓 Best Practices

### 1. Task Design
- **Independence**: Ensure tasks can run independently
- **Granularity**: Balance task size for optimal parallelization
- **Statelessness**: Avoid shared state between parallel tasks
- **Idempotency**: Design tasks to be safely retryable

### 2. Resource Management
- **Connection Pooling**: Reuse expensive resources like database connections
- **Memory Management**: Monitor and limit memory usage per worker
- **CPU Affinity**: Consider CPU core assignment for CPU-bound tasks
- **I/O Optimization**: Use appropriate concurrency for I/O-bound tasks

### 3. Error Handling
- **Graceful Degradation**: Handle partial failures gracefully
- **Retry Strategies**: Implement exponential backoff for retries
- **Circuit Breakers**: Prevent cascade failures
- **Monitoring**: Track error rates and performance metrics

## 🚨 Common Pitfalls and Solutions

### 1. Race Conditions
**Problem**: Shared state corruption due to concurrent access
**Solution**: Use locks, atomic operations, or immutable data structures

### 2. Resource Exhaustion
**Problem**: Too many concurrent tasks overwhelming system resources
**Solution**: Implement proper rate limiting and resource pooling

### 3. Deadlocks
**Problem**: Tasks waiting indefinitely for resources
**Solution**: Use timeouts, avoid circular dependencies, implement deadlock detection

### 4. Poor Load Distribution
**Problem**: Uneven task distribution leading to idle workers
**Solution**: Implement dynamic load balancing and work stealing

## 🎯 Chapter Summary

Parallelization is crucial for building high-performance agentic systems that can handle large workloads efficiently. Key takeaways:

- **Choose the Right Approach**: Async for I/O-bound, processes for CPU-bound tasks
- **Manage Resources**: Implement proper limits and pooling
- **Handle Failures**: Build resilient systems with retry and circuit breaker patterns
- **Monitor Performance**: Track efficiency and optimize based on metrics
- **Design for Scale**: Plan for dynamic scaling and load balancing

Master parallelization to build systems that can scale efficiently and handle demanding workloads.

---

**Next Chapter**: [Chapter 4: Reflection](./chapter-04-reflection.md) - Learn how to build self-evaluating and self-improving systems.