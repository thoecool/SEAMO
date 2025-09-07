# Chapter 14: Knowledge Retrieval (RAG)

## 🎯 Learning Objectives

By the end of this chapter, you will be able to:

1. **Understand RAG Architecture**: Comprehend the components and flow of Retrieval-Augmented Generation systems
2. **Implement Vector Databases**: Set up and optimize vector storage for semantic search
3. **Design Retrieval Strategies**: Create sophisticated retrieval mechanisms for different use cases
4. **Build RAG Pipelines**: Construct end-to-end RAG systems with proper preprocessing and post-processing
5. **Optimize Performance**: Tune RAG systems for accuracy, relevance, and speed
6. **Handle Multi-Modal RAG**: Extend RAG to work with text, images, and other data types
7. **Implement Advanced Techniques**: Apply techniques like re-ranking, query expansion, and hybrid search

## 📖 Overview

Retrieval-Augmented Generation (RAG) is a powerful pattern that combines the parametric knowledge of large language models with external knowledge sources through retrieval mechanisms. This approach enables AI systems to access up-to-date, domain-specific, or private information that wasn't included in their training data.

RAG systems work by:
1. **Indexing**: Converting documents into searchable vector representations
2. **Retrieval**: Finding relevant information based on user queries
3. **Augmentation**: Combining retrieved context with the original query
4. **Generation**: Producing responses using both parametric and retrieved knowledge

## 🔑 Key Characteristics

### 1. **Dynamic Knowledge Access**
- Access to real-time information
- Integration of private or proprietary data
- Ability to update knowledge without retraining
- Support for domain-specific expertise

### 2. **Semantic Understanding**
- Vector-based similarity matching
- Context-aware retrieval
- Multi-lingual knowledge access
- Conceptual rather than keyword-based search

### 3. **Scalable Architecture**
- Efficient indexing of large document collections
- Fast retrieval mechanisms
- Distributed storage and processing
- Incremental knowledge updates

### 4. **Quality Control**
- Source attribution and transparency
- Relevance scoring and filtering
- Fact verification mechanisms
- Bias detection and mitigation

## 🏗️ Core Implementation Patterns

### Pattern 1: Basic RAG System

```python
import asyncio
import logging
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss
import json
import hashlib
from pathlib import Path

@dataclass
class Document:
    """Represents a document in the knowledge base"""
    id: str
    content: str
    metadata: Dict[str, Any]
    embedding: Optional[np.ndarray] = None
    created_at: datetime = None
    updated_at: datetime = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.updated_at is None:
            self.updated_at = self.created_at

@dataclass
class RetrievalResult:
    """Represents a retrieval result"""
    document: Document
    score: float
    relevance_score: Optional[float] = None
    explanation: Optional[str] = None

@dataclass
class RAGResponse:
    """Represents a RAG system response"""
    query: str
    answer: str
    retrieved_documents: List[RetrievalResult]
    confidence: float
    sources: List[str]
    processing_time: float
    metadata: Dict[str, Any]

class VectorStore:
    """Vector storage and retrieval system using FAISS"""
    
    def __init__(self, embedding_model_name: str = "all-MiniLM-L6-v2", dimension: int = 384):
        self.embedding_model = SentenceTransformer(embedding_model_name)
        self.dimension = dimension
        self.index = faiss.IndexFlatIP(dimension)  # Inner product for cosine similarity
        self.documents: Dict[str, Document] = {}
        self.id_to_index: Dict[str, int] = {}
        self.index_to_id: Dict[int, str] = {}
        self.next_index = 0
        
    def add_document(self, document: Document) -> bool:
        """Add a document to the vector store"""
        try:
            # Generate embedding if not provided
            if document.embedding is None:
                document.embedding = self._generate_embedding(document.content)
            
            # Normalize embedding for cosine similarity
            embedding = document.embedding / np.linalg.norm(document.embedding)
            
            # Add to FAISS index
            self.index.add(embedding.reshape(1, -1))
            
            # Update mappings
            self.documents[document.id] = document
            self.id_to_index[document.id] = self.next_index
            self.index_to_id[self.next_index] = document.id
            self.next_index += 1
            
            return True
            
        except Exception as e:
            logging.error(f"Error adding document {document.id}: {e}")
            return False
    
    def add_documents(self, documents: List[Document]) -> int:
        """Add multiple documents to the vector store"""
        success_count = 0
        for document in documents:
            if self.add_document(document):
                success_count += 1
        return success_count
    
    def search(self, query: str, k: int = 5, min_score: float = 0.0) -> List[RetrievalResult]:
        """Search for similar documents"""
        if self.index.ntotal == 0:
            return []
        
        try:
            # Generate query embedding
            query_embedding = self._generate_embedding(query)
            query_embedding = query_embedding / np.linalg.norm(query_embedding)
            
            # Search in FAISS index
            scores, indices = self.index.search(query_embedding.reshape(1, -1), k)
            
            results = []
            for score, idx in zip(scores[0], indices[0]):
                if idx == -1 or score < min_score:  # -1 indicates no more results
                    continue
                    
                doc_id = self.index_to_id[idx]
                document = self.documents[doc_id]
                
                results.append(RetrievalResult(
                    document=document,
                    score=float(score),
                    relevance_score=float(score)  # For basic RAG, score is relevance
                ))
            
            return results
            
        except Exception as e:
            logging.error(f"Error searching documents: {e}")
            return []
    
    def update_document(self, document: Document) -> bool:
        """Update an existing document"""
        if document.id not in self.documents:
            return self.add_document(document)
        
        try:
            # Remove old document
            old_index = self.id_to_index[document.id]
            
            # Generate new embedding
            if document.embedding is None:
                document.embedding = self._generate_embedding(document.content)
            
            # Update document
            document.updated_at = datetime.now()
            self.documents[document.id] = document
            
            # For simplicity, rebuild index (in production, use more efficient updates)
            self._rebuild_index()
            
            return True
            
        except Exception as e:
            logging.error(f"Error updating document {document.id}: {e}")
            return False
    
    def remove_document(self, document_id: str) -> bool:
        """Remove a document from the vector store"""
        if document_id not in self.documents:
            return False
        
        try:
            del self.documents[document_id]
            del self.id_to_index[document_id]
            
            # Rebuild index without the removed document
            self._rebuild_index()
            
            return True
            
        except Exception as e:
            logging.error(f"Error removing document {document_id}: {e}")
            return False
    
    def _generate_embedding(self, text: str) -> np.ndarray:
        """Generate embedding for text"""
        return self.embedding_model.encode(text, convert_to_numpy=True)
    
    def _rebuild_index(self):
        """Rebuild the FAISS index"""
        self.index = faiss.IndexFlatIP(self.dimension)
        self.id_to_index.clear()
        self.index_to_id.clear()
        self.next_index = 0
        
        for doc_id, document in self.documents.items():
            if document.embedding is not None:
                embedding = document.embedding / np.linalg.norm(document.embedding)
                self.index.add(embedding.reshape(1, -1))
                
                self.id_to_index[doc_id] = self.next_index
                self.index_to_id[self.next_index] = doc_id
                self.next_index += 1
    
    def save(self, filepath: str):
        """Save the vector store to disk"""
        try:
            # Save FAISS index
            faiss.write_index(self.index, f"{filepath}.faiss")
            
            # Save documents and metadata
            data = {
                "documents": {
                    doc_id: {
                        "id": doc.id,
                        "content": doc.content,
                        "metadata": doc.metadata,
                        "embedding": doc.embedding.tolist() if doc.embedding is not None else None,
                        "created_at": doc.created_at.isoformat(),
                        "updated_at": doc.updated_at.isoformat()
                    }
                    for doc_id, doc in self.documents.items()
                },
                "id_to_index": self.id_to_index,
                "index_to_id": {str(k): v for k, v in self.index_to_id.items()},
                "next_index": self.next_index,
                "dimension": self.dimension
            }
            
            with open(f"{filepath}.json", 'w') as f:
                json.dump(data, f, indent=2)
                
        except Exception as e:
            logging.error(f"Error saving vector store: {e}")
    
    def load(self, filepath: str) -> bool:
        """Load the vector store from disk"""
        try:
            # Load FAISS index
            self.index = faiss.read_index(f"{filepath}.faiss")
            
            # Load documents and metadata
            with open(f"{filepath}.json", 'r') as f:
                data = json.load(f)
            
            # Restore documents
            self.documents = {}
            for doc_id, doc_data in data["documents"].items():
                embedding = np.array(doc_data["embedding"]) if doc_data["embedding"] else None
                document = Document(
                    id=doc_data["id"],
                    content=doc_data["content"],
                    metadata=doc_data["metadata"],
                    embedding=embedding,
                    created_at=datetime.fromisoformat(doc_data["created_at"]),
                    updated_at=datetime.fromisoformat(doc_data["updated_at"])
                )
                self.documents[doc_id] = document
            
            # Restore mappings
            self.id_to_index = data["id_to_index"]
            self.index_to_id = {int(k): v for k, v in data["index_to_id"].items()}
            self.next_index = data["next_index"]
            self.dimension = data["dimension"]
            
            return True
            
        except Exception as e:
            logging.error(f"Error loading vector store: {e}")
            return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about the vector store"""
        return {
            "total_documents": len(self.documents),
            "index_size": self.index.ntotal,
            "dimension": self.dimension,
            "memory_usage_mb": self.index.ntotal * self.dimension * 4 / (1024 * 1024),  # Approximate
            "oldest_document": min((doc.created_at for doc in self.documents.values()), default=None),
            "newest_document": max((doc.updated_at for doc in self.documents.values()), default=None)
        }

class BasicRAGSystem:
    """Basic Retrieval-Augmented Generation system"""
    
    def __init__(self, vector_store: VectorStore, llm_client=None):
        self.vector_store = vector_store
        self.llm_client = llm_client  # Placeholder for LLM client
        self.query_history: List[Dict[str, Any]] = []
        
        # Configuration
        self.config = {
            "max_retrieved_docs": 5,
            "min_relevance_score": 0.3,
            "max_context_length": 4000,
            "include_sources": True,
            "enable_query_expansion": False
        }
    
    async def query(self, question: str, context: Optional[Dict[str, Any]] = None) -> RAGResponse:
        """Process a query using RAG"""
        start_time = datetime.now()
        
        try:
            # Step 1: Retrieve relevant documents
            retrieved_docs = self._retrieve_documents(question, context)
            
            # Step 2: Prepare context for generation
            augmented_context = self._prepare_context(question, retrieved_docs)
            
            # Step 3: Generate response
            answer = await self._generate_response(question, augmented_context)
            
            # Step 4: Calculate confidence and extract sources
            confidence = self._calculate_confidence(retrieved_docs, answer)
            sources = self._extract_sources(retrieved_docs)
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            response = RAGResponse(
                query=question,
                answer=answer,
                retrieved_documents=retrieved_docs,
                confidence=confidence,
                sources=sources,
                processing_time=processing_time,
                metadata={
                    "num_retrieved": len(retrieved_docs),
                    "context_length": len(augmented_context),
                    "timestamp": datetime.now().isoformat()
                }
            )
            
            # Store query history
            self.query_history.append({
                "query": question,
                "response": response,
                "timestamp": datetime.now()
            })
            
            return response
            
        except Exception as e:
            logging.error(f"Error processing query '{question}': {e}")
            return RAGResponse(
                query=question,
                answer=f"I apologize, but I encountered an error while processing your question: {str(e)}",
                retrieved_documents=[],
                confidence=0.0,
                sources=[],
                processing_time=(datetime.now() - start_time).total_seconds(),
                metadata={"error": str(e)}
            )
    
    def _retrieve_documents(self, query: str, context: Optional[Dict[str, Any]] = None) -> List[RetrievalResult]:
        """Retrieve relevant documents for the query"""
        # Basic retrieval
        results = self.vector_store.search(
            query, 
            k=self.config["max_retrieved_docs"],
            min_score=self.config["min_relevance_score"]
        )
        
        # Apply context-based filtering if provided
        if context:
            results = self._apply_context_filtering(results, context)
        
        return results
    
    def _apply_context_filtering(self, results: List[RetrievalResult], context: Dict[str, Any]) -> List[RetrievalResult]:
        """Apply context-based filtering to retrieval results"""
        filtered_results = []
        
        for result in results:
            # Check if document matches context constraints
            doc_metadata = result.document.metadata
            
            # Example filters
            if "domain" in context and "domain" in doc_metadata:
                if doc_metadata["domain"] != context["domain"]:
                    continue
            
            if "date_range" in context:
                doc_date = result.document.created_at
                start_date = context["date_range"].get("start")
                end_date = context["date_range"].get("end")
                
                if start_date and doc_date < start_date:
                    continue
                if end_date and doc_date > end_date:
                    continue
            
            filtered_results.append(result)
        
        return filtered_results
    
    def _prepare_context(self, query: str, retrieved_docs: List[RetrievalResult]) -> str:
        """Prepare context for generation from retrieved documents"""
        if not retrieved_docs:
            return ""
        
        context_parts = []
        current_length = 0
        max_length = self.config["max_context_length"]
        
        for i, result in enumerate(retrieved_docs):
            doc_content = result.document.content
            doc_header = f"\n--- Source {i+1} (Relevance: {result.score:.2f}) ---\n"
            
            # Check if adding this document would exceed max length
            addition_length = len(doc_header) + len(doc_content)
            if current_length + addition_length > max_length:
                # Truncate the document to fit
                remaining_space = max_length - current_length - len(doc_header)
                if remaining_space > 100:  # Only add if we have reasonable space
                    doc_content = doc_content[:remaining_space] + "..."
                    context_parts.append(doc_header + doc_content)
                break
            
            context_parts.append(doc_header + doc_content)
            current_length += addition_length
        
        return "\n".join(context_parts)
    
    async def _generate_response(self, query: str, context: str) -> str:
        """Generate response using LLM with retrieved context"""
        if not self.llm_client:
            # Fallback response when no LLM is available
            if context:
                return f"Based on the retrieved information:\n\n{context[:500]}...\n\nThis appears to be relevant to your question: '{query}'"
            else:
                return "I couldn't find relevant information to answer your question."
        
        # Prepare prompt for LLM
        prompt = self._create_generation_prompt(query, context)
        
        try:
            # Call LLM (placeholder - replace with actual LLM client)
            response = await self.llm_client.generate(prompt)
            return response
        except Exception as e:
            logging.error(f"Error generating response: {e}")
            return f"I found relevant information but encountered an error generating the response: {str(e)}"
    
    def _create_generation_prompt(self, query: str, context: str) -> str:
        """Create prompt for LLM generation"""
        if not context:
            return f"""Please answer the following question based on your knowledge:

Question: {query}

Answer:"""
        
        return f"""Please answer the following question based on the provided context. If the context doesn't contain enough information to answer the question, please say so.

Context:
{context}

Question: {query}

Answer:"""
    
    def _calculate_confidence(self, retrieved_docs: List[RetrievalResult], answer: str) -> float:
        """Calculate confidence score for the response"""
        if not retrieved_docs:
            return 0.1
        
        # Base confidence on retrieval scores
        avg_retrieval_score = sum(doc.score for doc in retrieved_docs) / len(retrieved_docs)
        
        # Adjust based on number of retrieved documents
        doc_count_factor = min(len(retrieved_docs) / 3, 1.0)  # Optimal around 3 docs
        
        # Adjust based on answer length (very short answers might be less confident)
        answer_length_factor = min(len(answer) / 100, 1.0) if len(answer) < 100 else 1.0
        
        confidence = avg_retrieval_score * doc_count_factor * answer_length_factor
        return min(confidence, 1.0)
    
    def _extract_sources(self, retrieved_docs: List[RetrievalResult]) -> List[str]:
        """Extract source information from retrieved documents"""
        sources = []
        for doc in retrieved_docs:
            metadata = doc.document.metadata
            
            # Try to create meaningful source citations
            if "title" in metadata and "author" in metadata:
                source = f"{metadata['title']} by {metadata['author']}"
            elif "title" in metadata:
                source = metadata["title"]
            elif "filename" in metadata:
                source = metadata["filename"]
            elif "url" in metadata:
                source = metadata["url"]
            else:
                source = f"Document {doc.document.id}"
            
            sources.append(source)
        
        return sources
    
    def add_document(self, content: str, metadata: Dict[str, Any] = None) -> str:
        """Add a document to the knowledge base"""
        if metadata is None:
            metadata = {}
        
        # Generate document ID
        doc_id = hashlib.md5(content.encode()).hexdigest()[:12]
        
        document = Document(
            id=doc_id,
            content=content,
            metadata=metadata
        )
        
        success = self.vector_store.add_document(document)
        return doc_id if success else None
    
    def add_documents_from_texts(self, texts: List[str], metadatas: List[Dict[str, Any]] = None) -> List[str]:
        """Add multiple documents from text list"""
        if metadatas is None:
            metadatas = [{}] * len(texts)
        
        doc_ids = []
        for text, metadata in zip(texts, metadatas):
            doc_id = self.add_document(text, metadata)
            if doc_id:
                doc_ids.append(doc_id)
        
        return doc_ids
    
    def get_query_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent query history"""
        return self.query_history[-limit:] if self.query_history else []
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Get system statistics"""
        vector_stats = self.vector_store.get_stats()
        
        return {
            "vector_store": vector_stats,
            "total_queries": len(self.query_history),
            "recent_queries": len([q for q in self.query_history if q["timestamp"] > datetime.now() - timedelta(hours=24)]),
            "config": self.config
        }

# Example usage
async def setup_basic_rag_system():
    """Setup example basic RAG system"""
    # Initialize vector store
    vector_store = VectorStore()
    
    # Create RAG system
    rag_system = BasicRAGSystem(vector_store)
    
    # Add some sample documents
    sample_docs = [
        {
            "content": "Python is a high-level programming language known for its simplicity and readability. It was created by Guido van Rossum and first released in 1991.",
            "metadata": {"topic": "programming", "language": "python", "type": "definition"}
        },
        {
            "content": "Machine learning is a subset of artificial intelligence that enables computers to learn and improve from experience without being explicitly programmed.",
            "metadata": {"topic": "ai", "type": "definition"}
        },
        {
            "content": "The RAG pattern combines retrieval mechanisms with generation models to provide more accurate and contextual responses by accessing external knowledge sources.",
            "metadata": {"topic": "ai", "pattern": "rag", "type": "explanation"}
        }
    ]
    
    for doc in sample_docs:
        rag_system.add_document(doc["content"], doc["metadata"])
    
    return rag_system
```

### Pattern 2: Advanced RAG with Re-ranking

```python
from typing import Union
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class ReRankingRAGSystem(BasicRAGSystem):
    """Advanced RAG system with re-ranking capabilities"""
    
    def __init__(self, vector_store: VectorStore, llm_client=None):
        super().__init__(vector_store, llm_client)
        
        # Re-ranking configuration
        self.rerank_config = {
            "enable_reranking": True,
            "rerank_top_k": 10,  # Retrieve more, then re-rank
            "final_k": 5,  # Final number after re-ranking
            "rerank_method": "cross_encoder",  # or "tfidf", "bm25"
            "query_expansion": True,
            "semantic_chunking": True
        }
        
        # Initialize re-ranking components
        self.tfidf_vectorizer = TfidfVectorizer(stop_words='english', max_features=1000)
        self.cross_encoder = None  # Placeholder for cross-encoder model
        
        # Query expansion terms
        self.expansion_cache: Dict[str, List[str]] = {}
    
    def _retrieve_documents(self, query: str, context: Optional[Dict[str, Any]] = None) -> List[RetrievalResult]:
        """Enhanced retrieval with re-ranking"""
        # Step 1: Expand query if enabled
        expanded_query = self._expand_query(query) if self.rerank_config["query_expansion"] else query
        
        # Step 2: Initial retrieval (get more documents for re-ranking)
        initial_k = self.rerank_config["rerank_top_k"] if self.rerank_config["enable_reranking"] else self.config["max_retrieved_docs"]
        
        initial_results = self.vector_store.search(
            expanded_query,
            k=initial_k,
            min_score=self.config["min_relevance_score"] * 0.7  # Lower threshold for initial retrieval
        )
        
        # Step 3: Apply context filtering
        if context:
            initial_results = self._apply_context_filtering(initial_results, context)
        
        # Step 4: Re-rank if enabled
        if self.rerank_config["enable_reranking"] and len(initial_results) > 1:
            reranked_results = self._rerank_documents(query, initial_results)
            return reranked_results[:self.rerank_config["final_k"]]
        
        return initial_results[:self.config["max_retrieved_docs"]]
    
    def _expand_query(self, query: str) -> str:
        """Expand query with related terms"""
        if query in self.expansion_cache:
            expansion_terms = self.expansion_cache[query]
        else:
            expansion_terms = self._generate_expansion_terms(query)
            self.expansion_cache[query] = expansion_terms
        
        if expansion_terms:
            expanded = f"{query} {' '.join(expansion_terms)}"
            return expanded
        
        return query
    
    def _generate_expansion_terms(self, query: str) -> List[str]:
        """Generate expansion terms for query"""
        # Simple expansion based on synonyms and related terms
        expansion_map = {
            "python": ["programming", "code", "script"],
            "machine learning": ["ML", "AI", "artificial intelligence", "model"],
            "rag": ["retrieval", "generation", "augmented"],
            "database": ["storage", "data", "records"],
            "api": ["interface", "endpoint", "service"]
        }
        
        query_lower = query.lower()
        expansion_terms = []
        
        for term, expansions in expansion_map.items():
            if term in query_lower:
                expansion_terms.extend(expansions[:2])  # Limit expansions
        
        return expansion_terms
    
    def _rerank_documents(self, query: str, results: List[RetrievalResult]) -> List[RetrievalResult]:
        """Re-rank documents using advanced scoring"""
        method = self.rerank_config["rerank_method"]
        
        if method == "tfidf":
            return self._rerank_with_tfidf(query, results)
        elif method == "cross_encoder":
            return self._rerank_with_cross_encoder(query, results)
        elif method == "bm25":
            return self._rerank_with_bm25(query, results)
        else:
            return results
    
    def _rerank_with_tfidf(self, query: str, results: List[RetrievalResult]) -> List[RetrievalResult]:
        """Re-rank using TF-IDF similarity"""
        if len(results) <= 1:
            return results
        
        try:
            # Prepare documents
            documents = [result.document.content for result in results]
            all_texts = [query] + documents
            
            # Compute TF-IDF
            tfidf_matrix = self.tfidf_vectorizer.fit_transform(all_texts)
            
            # Calculate similarities
            query_vector = tfidf_matrix[0:1]
            doc_vectors = tfidf_matrix[1:]
            similarities = cosine_similarity(query_vector, doc_vectors)[0]
            
            # Update scores and sort
            for i, result in enumerate(results):
                # Combine original embedding score with TF-IDF score
                combined_score = 0.6 * result.score + 0.4 * similarities[i]
                result.relevance_score = float(combined_score)
                result.explanation = f"Combined score: embedding={result.score:.3f}, tfidf={similarities[i]:.3f}"
            
            # Sort by relevance score
            return sorted(results, key=lambda x: x.relevance_score, reverse=True)
            
        except Exception as e:
            logging.error(f"Error in TF-IDF re-ranking: {e}")
            return results
    
    def _rerank_with_cross_encoder(self, query: str, results: List[RetrievalResult]) -> List[RetrievalResult]:
        """Re-rank using cross-encoder model (placeholder)"""
        # In a real implementation, you would use a cross-encoder model like:
        # from sentence_transformers import CrossEncoder
        # cross_encoder = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')
        
        # For now, simulate cross-encoder scoring
        for result in results:
            # Simulate cross-encoder score based on content overlap
            query_words = set(query.lower().split())
            doc_words = set(result.document.content.lower().split())
            overlap_score = len(query_words.intersection(doc_words)) / len(query_words.union(doc_words))
            
            # Combine with original score
            combined_score = 0.7 * result.score + 0.3 * overlap_score
            result.relevance_score = float(combined_score)
            result.explanation = f"Cross-encoder simulation: overlap={overlap_score:.3f}"
        
        return sorted(results, key=lambda x: x.relevance_score, reverse=True)
    
    def _rerank_with_bm25(self, query: str, results: List[RetrievalResult]) -> List[RetrievalResult]:
        """Re-rank using BM25 scoring"""
        # Simplified BM25 implementation
        k1, b = 1.5, 0.75
        
        # Tokenize query and documents
        query_terms = query.lower().split()
        documents = [result.document.content.lower().split() for result in results]
        
        # Calculate average document length
        avg_doc_len = sum(len(doc) for doc in documents) / len(documents) if documents else 0
        
        # Calculate BM25 scores
        for i, result in enumerate(results):
            doc = documents[i]
            doc_len = len(doc)
            score = 0
            
            for term in query_terms:
                tf = doc.count(term)
                if tf > 0:
                    # Simplified BM25 formula
                    idf = 1.0  # Simplified, should calculate actual IDF
                    score += idf * (tf * (k1 + 1)) / (tf + k1 * (1 - b + b * doc_len / avg_doc_len))
            
            # Combine with original score
            combined_score = 0.6 * result.score + 0.4 * (score / len(query_terms))
            result.relevance_score = float(combined_score)
            result.explanation = f"BM25 score: {score:.3f}"
        
        return sorted(results, key=lambda x: x.relevance_score, reverse=True)
    
    def update_rerank_config(self, config_updates: Dict[str, Any]):
        """Update re-ranking configuration"""
        self.rerank_config.update(config_updates)
        
        # Clear cache if query expansion settings changed
        if "query_expansion" in config_updates:
            self.expansion_cache.clear()
```

### Pattern 3: Multi-Modal RAG System

```python
from PIL import Image
import base64
from io import BytesIO

@dataclass
class MultiModalDocument(Document):
    """Multi-modal document with text, images, and other media"""
    images: List[str] = None  # Base64 encoded images or file paths
    document_type: str = "text"  # "text", "image", "mixed"
    image_descriptions: List[str] = None  # Generated descriptions of images
    
    def __post_init__(self):
        super().__post_init__()
        if self.images is None:
            self.images = []
        if self.image_descriptions is None:
            self.image_descriptions = []

class MultiModalRAGSystem(ReRankingRAGSystem):
    """Multi-modal RAG system supporting text and images"""
    
    def __init__(self, vector_store: VectorStore, llm_client=None, vision_model=None):
        super().__init__(vector_store, llm_client)
        self.vision_model = vision_model  # Placeholder for vision model
        
        # Multi-modal configuration
        self.multimodal_config = {
            "enable_image_search": True,
            "generate_image_descriptions": True,
            "image_weight": 0.3,  # Weight for image similarity in scoring
            "max_images_per_response": 3,
            "supported_formats": ["jpg", "jpeg", "png", "gif", "webp"]
        }
    
    async def add_multimodal_document(self, content: str, images: List[Union[str, Image.Image]] = None, 
                                    metadata: Dict[str, Any] = None) -> str:
        """Add a multi-modal document with text and images"""
        if metadata is None:
            metadata = {}
        
        # Process images
        processed_images = []
        image_descriptions = []
        
        if images:
            for image in images:
                # Convert image to base64 if needed
                if isinstance(image, Image.Image):
                    buffered = BytesIO()
                    image.save(buffered, format="PNG")
                    img_str = base64.b64encode(buffered.getvalue()).decode()
                    processed_images.append(img_str)
                else:
                    processed_images.append(image)  # Assume it's already base64 or file path
                
                # Generate image description if enabled
                if self.multimodal_config["generate_image_descriptions"]:
                    description = await self._generate_image_description(image)
                    image_descriptions.append(description)
                    # Add description to content for better searchability
                    content += f"\n[Image: {description}]"
        
        # Create multi-modal document
        doc_id = hashlib.md5((content + str(processed_images)).encode()).hexdigest()[:12]
        
        document = MultiModalDocument(
            id=doc_id,
            content=content,
            metadata=metadata,
            images=processed_images,
            document_type="mixed" if images else "text",
            image_descriptions=image_descriptions
        )
        
        success = self.vector_store.add_document(document)
        return doc_id if success else None
    
    async def _generate_image_description(self, image: Union[str, Image.Image]) -> str:
        """Generate description for an image using vision model"""
        if not self.vision_model:
            return "[Image content not analyzed - no vision model available]"
        
        try:
            # Placeholder for vision model call
            # In a real implementation, you would use a vision model like:
            # description = await self.vision_model.describe_image(image)
            
            # For now, return a placeholder
            return "[Image description would be generated here]"
            
        except Exception as e:
            logging.error(f"Error generating image description: {e}")
            return "[Error analyzing image content]"
    
    async def multimodal_query(self, question: str, query_image: Union[str, Image.Image] = None, 
                             context: Optional[Dict[str, Any]] = None) -> RAGResponse:
        """Process a multi-modal query with optional image input"""
        start_time = datetime.now()
        
        try:
            # Enhance query with image description if image provided
            enhanced_query = question
            if query_image and self.multimodal_config["enable_image_search"]:
                image_description = await self._generate_image_description(query_image)
                enhanced_query = f"{question}\n[Query image: {image_description}]"
            
            # Retrieve documents (including multi-modal ones)
            retrieved_docs = self._retrieve_documents(enhanced_query, context)
            
            # Filter and rank multi-modal results
            if query_image:
                retrieved_docs = await self._rank_multimodal_results(question, query_image, retrieved_docs)
            
            # Prepare context including image information
            augmented_context = self._prepare_multimodal_context(enhanced_query, retrieved_docs)
            
            # Generate response
            answer = await self._generate_multimodal_response(enhanced_query, augmented_context, retrieved_docs)
            
            # Calculate confidence and extract sources
            confidence = self._calculate_confidence(retrieved_docs, answer)
            sources = self._extract_sources(retrieved_docs)
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            response = RAGResponse(
                query=question,
                answer=answer,
                retrieved_documents=retrieved_docs,
                confidence=confidence,
                sources=sources,
                processing_time=processing_time,
                metadata={
                    "num_retrieved": len(retrieved_docs),
                    "context_length": len(augmented_context),
                    "has_query_image": query_image is not None,
                    "multimodal_docs": sum(1 for doc in retrieved_docs if hasattr(doc.document, 'images') and doc.document.images),
                    "timestamp": datetime.now().isoformat()
                }
            )
            
            return response
            
        except Exception as e:
            logging.error(f"Error processing multimodal query '{question}': {e}")
            return RAGResponse(
                query=question,
                answer=f"I apologize, but I encountered an error while processing your multimodal question: {str(e)}",
                retrieved_documents=[],
                confidence=0.0,
                sources=[],
                processing_time=(datetime.now() - start_time).total_seconds(),
                metadata={"error": str(e)}
            )
    
    async def _rank_multimodal_results(self, query: str, query_image: Union[str, Image.Image], 
                                     results: List[RetrievalResult]) -> List[RetrievalResult]:
        """Rank results considering both text and image similarity"""
        for result in results:
            if hasattr(result.document, 'images') and result.document.images:
                # Calculate image similarity (placeholder)
                image_similarity = await self._calculate_image_similarity(query_image, result.document.images)
                
                # Combine text and image scores
                text_weight = 1 - self.multimodal_config["image_weight"]
                image_weight = self.multimodal_config["image_weight"]
                
                combined_score = (text_weight * result.score) + (image_weight * image_similarity)
                result.relevance_score = combined_score
                result.explanation = f"Multimodal: text={result.score:.3f}, image={image_similarity:.3f}"
        
        return sorted(results, key=lambda x: getattr(x, 'relevance_score', x.score), reverse=True)
    
    async def _calculate_image_similarity(self, query_image: Union[str, Image.Image], 
                                        document_images: List[str]) -> float:
        """Calculate similarity between query image and document images"""
        # Placeholder for image similarity calculation
        # In a real implementation, you would use image embeddings
        return 0.5  # Default similarity
    
    def _prepare_multimodal_context(self, query: str, retrieved_docs: List[RetrievalResult]) -> str:
        """Prepare context including multi-modal information"""
        context_parts = []
        current_length = 0
        max_length = self.config["max_context_length"]
        image_count = 0
        max_images = self.multimodal_config["max_images_per_response"]
        
        for i, result in enumerate(retrieved_docs):
            doc = result.document
            doc_content = doc.content
            
            # Add image information if available
            if hasattr(doc, 'images') and doc.images and image_count < max_images:
                if hasattr(doc, 'image_descriptions') and doc.image_descriptions:
                    for j, desc in enumerate(doc.image_descriptions[:max_images - image_count]):
                        doc_content += f"\n[Image {j+1}: {desc}]"
                        image_count += 1
                else:
                    doc_content += f"\n[Contains {len(doc.images)} image(s)]"
            
            doc_header = f"\n--- Source {i+1} (Relevance: {getattr(result, 'relevance_score', result.score):.2f}) ---\n"
            
            # Check length constraints
            addition_length = len(doc_header) + len(doc_content)
            if current_length + addition_length > max_length:
                remaining_space = max_length - current_length - len(doc_header)
                if remaining_space > 100:
                    doc_content = doc_content[:remaining_space] + "..."
                    context_parts.append(doc_header + doc_content)
                break
            
            context_parts.append(doc_header + doc_content)
            current_length += addition_length
        
        return "\n".join(context_parts)
    
    async def _generate_multimodal_response(self, query: str, context: str, 
                                          retrieved_docs: List[RetrievalResult]) -> str:
        """Generate response considering multi-modal context"""
        # Check if any retrieved documents have images
        has_images = any(hasattr(doc.document, 'images') and doc.document.images for doc in retrieved_docs)
        
        if has_images:
            # Create enhanced prompt for multi-modal response
            prompt = f"""Please answer the following question based on the provided context, which includes both text and image information. When referencing images, mention them clearly in your response.

Context:
{context}

Question: {query}

Answer:"""
        else:
            # Use standard prompt
            prompt = self._create_generation_prompt(query, context)
        
        return await self._generate_response(query, context)
```

## 🎯 Practical Use Cases

### Use Case 1: Technical Documentation Assistant

```python
class TechnicalDocumentationRAG:
    def __init__(self):
        self.vector_store = VectorStore()
        self.rag_system = ReRankingRAGSystem(self.vector_store)
        
        # Configure for technical documentation
        self.rag_system.config.update({
            "max_retrieved_docs": 7,
            "min_relevance_score": 0.4,
            "max_context_length": 6000
        })
        
        self.rag_system.rerank_config.update({
            "enable_reranking": True,
            "rerank_method": "tfidf",
            "query_expansion": True
        })
    
    async def load_documentation(self, docs_directory: str):
        """Load technical documentation from directory"""
        import os
        from pathlib import Path
        
        for root, dirs, files in os.walk(docs_directory):
            for file in files:
                if file.endswith(('.md', '.txt', '.rst')):
                    file_path = Path(root) / file
                    
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # Extract sections for better granularity
                    sections = self._extract_sections(content, file_path.name)
                    
                    for section in sections:
                        self.rag_system.add_document(
                            section["content"],
                            {
                                "filename": file_path.name,
                                "section": section["title"],
                                "file_path": str(file_path),
                                "doc_type": "technical",
                                "language": self._detect_language(content)
                            }
                        )
    
    def _extract_sections(self, content: str, filename: str) -> List[Dict[str, str]]:
        """Extract sections from markdown/text content"""
        sections = []
        current_section = {"title": "Introduction", "content": ""}
        
        lines = content.split('\n')
        for line in lines:
            # Check for markdown headers
            if line.startswith('#'):
                # Save previous section if it has content
                if current_section["content"].strip():
                    sections.append(current_section)
                
                # Start new section
                title = line.lstrip('#').strip()
                current_section = {"title": title, "content": ""}
            else:
                current_section["content"] += line + "\n"
        
        # Add final section
        if current_section["content"].strip():
            sections.append(current_section)
        
        # If no sections found, treat entire content as one section
        if not sections:
            sections.append({"title": filename, "content": content})
        
        return sections
    
    def _detect_language(self, content: str) -> str:
        """Simple language detection for code content"""
        content_lower = content.lower()
        
        if 'def ' in content_lower and 'import ' in content_lower:
            return 'python'
        elif 'function' in content_lower and 'var ' in content_lower:
            return 'javascript'
        elif 'public class' in content_lower:
            return 'java'
        elif '#include' in content_lower:
            return 'cpp'
        else:
            return 'text'
    
    async def ask_technical_question(self, question: str, context: Dict[str, Any] = None) -> RAGResponse:
        """Ask a technical question with enhanced context"""
        # Add technical context
        tech_context = context or {}
        tech_context.update({
            "domain": "technical",
            "prefer_code_examples": True
        })
        
        response = await self.rag_system.query(question, tech_context)
        
        # Post-process for technical content
        response.answer = self._enhance_technical_response(response.answer, response.retrieved_documents)
        
        return response
    
    def _enhance_technical_response(self, answer: str, retrieved_docs: List[RetrievalResult]) -> str:
        """Enhance response with technical formatting"""
        # Add code block formatting if code is detected
        if any('```' in doc.document.content for doc in retrieved_docs):
            # Response likely contains code, ensure proper formatting
            pass  # In a real implementation, you'd format code blocks
        
        # Add references to specific documentation sections
        if retrieved_docs:
            answer += "\n\n**References:**\n"
            for i, doc in enumerate(retrieved_docs[:3]):
                metadata = doc.document.metadata
                if 'section' in metadata and 'filename' in metadata:
                    answer += f"- {metadata['filename']}: {metadata['section']}\n"
        
        return answer
```

### Use Case 2: Customer Support Knowledge Base

```python
class CustomerSupportRAG:
    def __init__(self):
        self.vector_store = VectorStore()
        self.rag_system = BasicRAGSystem(self.vector_store)
        
        # Customer support specific configuration
        self.rag_system.config.update({
            "max_retrieved_docs": 5,
            "min_relevance_score": 0.3,
            "include_sources": True
        })
        
        # FAQ and ticket categories
        self.categories = {
            "billing": ["payment", "invoice", "charge", "subscription", "refund"],
            "technical": ["error", "bug", "not working", "crash", "slow"],
            "account": ["login", "password", "profile", "settings", "access"],
            "general": ["how to", "tutorial", "guide", "help"]
        }
    
    async def add_faq_item(self, question: str, answer: str, category: str = "general"):
        """Add FAQ item to knowledge base"""
        content = f"Q: {question}\nA: {answer}"
        
        metadata = {
            "type": "faq",
            "category": category,
            "question": question,
            "priority": "high" if category in ["billing", "technical"] else "medium"
        }
        
        return self.rag_system.add_document(content, metadata)
    
    async def add_support_article(self, title: str, content: str, tags: List[str] = None):
        """Add support article to knowledge base"""
        if tags is None:
            tags = []
        
        # Auto-categorize based on content
        category = self._categorize_content(content)
        
        full_content = f"Title: {title}\n\n{content}"
        
        metadata = {
            "type": "article",
            "title": title,
            "category": category,
            "tags": tags,
            "priority": "medium"
        }
        
        return self.rag_system.add_document(full_content, metadata)
    
    def _categorize_content(self, content: str) -> str:
        """Auto-categorize content based on keywords"""
        content_lower = content.lower()
        
        category_scores = {}
        for category, keywords in self.categories.items():
            score = sum(1 for keyword in keywords if keyword in content_lower)
            category_scores[category] = score
        
        return max(category_scores, key=category_scores.get) if category_scores else "general"
    
    async def handle_customer_query(self, query: str, customer_context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Handle customer support query"""
        # Enhance query with customer context
        if customer_context:
            enhanced_query = self._enhance_query_with_context(query, customer_context)
        else:
            enhanced_query = query
        
        # Get RAG response
        response = await self.rag_system.query(enhanced_query)
        
        # Determine urgency and escalation needs
        urgency = self._assess_urgency(query, response)
        escalation_needed = self._should_escalate(response, urgency)
        
        # Format customer-friendly response
        formatted_response = self._format_customer_response(response, urgency)
        
        return {
            "response": formatted_response,
            "confidence": response.confidence,
            "urgency": urgency,
            "escalation_needed": escalation_needed,
            "category": self._categorize_content(query),
            "sources": response.sources,
            "suggested_actions": self._suggest_actions(response, urgency)
        }
    
    def _enhance_query_with_context(self, query: str, context: Dict[str, Any]) -> str:
        """Enhance query with customer context"""
        enhanced = query
        
        if "subscription_type" in context:
            enhanced += f" (subscription: {context['subscription_type']})"
        
        if "previous_issues" in context:
            enhanced += f" (previous issues: {', '.join(context['previous_issues'])})"
        
        return enhanced
    
    def _assess_urgency(self, query: str, response: RAGResponse) -> str:
        """Assess urgency of customer query"""
        urgent_keywords = ["urgent", "emergency", "critical", "down", "not working", "can't access"]
        high_keywords = ["billing", "payment", "charged", "refund", "error"]
        
        query_lower = query.lower()
        
        if any(keyword in query_lower for keyword in urgent_keywords):
            return "urgent"
        elif any(keyword in query_lower for keyword in high_keywords):
            return "high"
        elif response.confidence < 0.5:
            return "medium"  # Low confidence might need human attention
        else:
            return "low"
    
    def _should_escalate(self, response: RAGResponse, urgency: str) -> bool:
        """Determine if query should be escalated to human agent"""
        if urgency == "urgent":
            return True
        elif urgency == "high" and response.confidence < 0.6:
            return True
        elif response.confidence < 0.3:
            return True
        else:
            return False
    
    def _format_customer_response(self, response: RAGResponse, urgency: str) -> str:
        """Format response for customer"""
        formatted = response.answer
        
        # Add urgency-specific messaging
        if urgency == "urgent":
            formatted = "I understand this is urgent. " + formatted
            formatted += "\n\nIf this doesn't resolve your issue, you'll be connected to a priority support agent."
        elif response.confidence < 0.5:
            formatted += "\n\nIf this doesn't fully answer your question, I can connect you with a human agent for more personalized help."
        
        # Add sources if available
        if response.sources:
            formatted += "\n\n**Helpful Resources:**\n"
            for source in response.sources[:3]:
                formatted += f"- {source}\n"
        
        return formatted
    
    def _suggest_actions(self, response: RAGResponse, urgency: str) -> List[str]:
        """Suggest follow-up actions"""
        actions = []
        
        if urgency == "urgent":
            actions.append("escalate_to_priority_agent")
        elif response.confidence < 0.5:
            actions.append("offer_human_agent")
        
        if response.confidence > 0.7:
            actions.append("ask_for_feedback")
            actions.append("offer_related_help")
        
        actions.append("log_interaction")
        
        return actions
```

## 🔧 Advanced Techniques

### 1. **Hybrid Search (Dense + Sparse)**

```python
class HybridSearchRAG(BasicRAGSystem):
    """RAG system with hybrid dense and sparse search"""
    
    def __init__(self, vector_store: VectorStore, llm_client=None):
        super().__init__(vector_store, llm_client)
        
        # Initialize sparse search components
        from sklearn.feature_extraction.text import TfidfVectorizer
        self.tfidf_vectorizer = TfidfVectorizer(
            stop_words='english',
            max_features=10000,
            ngram_range=(1, 2)
        )
        
        # Document corpus for TF-IDF
        self.document_corpus = []
        self.corpus_updated = False
        
        # Hybrid search weights
        self.search_weights = {
            "dense": 0.7,  # Vector similarity weight
            "sparse": 0.3  # TF-IDF weight
        }
    
    def _retrieve_documents(self, query: str, context: Optional[Dict[str, Any]] = None) -> List[RetrievalResult]:
        """Hybrid retrieval combining dense and sparse search"""
        # Update TF-IDF corpus if needed
        if not self.corpus_updated:
            self._update_tfidf_corpus()
        
        # Dense retrieval (vector similarity)
        dense_results = self.vector_store.search(
            query,
            k=self.config["max_retrieved_docs"] * 2,  # Get more for fusion
            min_score=self.config["min_relevance_score"] * 0.5
        )
        
        # Sparse retrieval (TF-IDF)
        sparse_results = self._tfidf_search(query, k=self.config["max_retrieved_docs"] * 2)
        
        # Fusion of results
        fused_results = self._fuse_search_results(dense_results, sparse_results)
        
        # Apply context filtering
        if context:
            fused_results = self._apply_context_filtering(fused_results, context)
        
        return fused_results[:self.config["max_retrieved_docs"]]
    
    def _update_tfidf_corpus(self):
        """Update TF-IDF corpus with current documents"""
        self.document_corpus = [doc.content for doc in self.vector_store.documents.values()]
        
        if self.document_corpus:
            self.tfidf_vectorizer.fit(self.document_corpus)
            self.corpus_updated = True
    
    def _tfidf_search(self, query: str, k: int) -> List[RetrievalResult]:
        """Perform TF-IDF based sparse search"""
        if not self.document_corpus:
            return []
        
        try:
            # Transform query and documents
            query_vector = self.tfidf_vectorizer.transform([query])
            doc_vectors = self.tfidf_vectorizer.transform(self.document_corpus)
            
            # Calculate similarities
            similarities = cosine_similarity(query_vector, doc_vectors)[0]
            
            # Get top-k results
            top_indices = np.argsort(similarities)[::-1][:k]
            
            results = []
            doc_list = list(self.vector_store.documents.values())
            
            for idx in top_indices:
                if similarities[idx] > 0:
                    results.append(RetrievalResult(
                        document=doc_list[idx],
                        score=float(similarities[idx]),
                        relevance_score=float(similarities[idx])
                    ))
            
            return results
            
        except Exception as e:
            logging.error(f"Error in TF-IDF search: {e}")
            return []
    
    def _fuse_search_results(self, dense_results: List[RetrievalResult], 
                           sparse_results: List[RetrievalResult]) -> List[RetrievalResult]:
        """Fuse dense and sparse search results"""
        # Create document score maps
        dense_scores = {result.document.id: result.score for result in dense_results}
        sparse_scores = {result.document.id: result.score for result in sparse_results}
        
        # Get all unique documents
        all_doc_ids = set(dense_scores.keys()) | set(sparse_scores.keys())
        
        # Calculate fused scores
        fused_results = []
        for doc_id in all_doc_ids:
            dense_score = dense_scores.get(doc_id, 0.0)
            sparse_score = sparse_scores.get(doc_id, 0.0)
            
            # Weighted combination
            fused_score = (
                self.search_weights["dense"] * dense_score +
                self.search_weights["sparse"] * sparse_score
            )
            
            # Get document object
            document = self.vector_store.documents[doc_id]
            
            fused_results.append(RetrievalResult(
                document=document,
                score=fused_score,
                relevance_score=fused_score,
                explanation=f"Hybrid: dense={dense_score:.3f}, sparse={sparse_score:.3f}"
            ))
        
        # Sort by fused score
        return sorted(fused_results, key=lambda x: x.relevance_score, reverse=True)
```

### 2. **Query Expansion and Reformulation**

```python
class QueryExpansionRAG(HybridSearchRAG):
    """RAG system with advanced query expansion"""
    
    def __init__(self, vector_store: VectorStore, llm_client=None):
        super().__init__(vector_store, llm_client)
        
        # Query expansion configuration
        self.expansion_config = {
            "enable_expansion": True,
            "max_expansions": 3,
            "expansion_methods": ["synonyms", "related_terms", "llm_expansion"],
            "expansion_weight": 0.3
        }
        
        # Synonym dictionary (in practice, use WordNet or similar)
        self.synonym_dict = {
            "error": ["bug", "issue", "problem", "failure"],
            "fix": ["solve", "resolve", "repair", "correct"],
            "install": ["setup", "configure", "deploy"],
            "slow": ["sluggish", "laggy", "delayed", "unresponsive"]
        }
    
    async def query(self, question: str, context: Optional[Dict[str, Any]] = None) -> RAGResponse:
        """Enhanced query with expansion"""
        # Generate query variations
        query_variations = await self._generate_query_variations(question)
        
        # Retrieve documents for each variation
        all_results = []
        for variation in query_variations:
            results = self._retrieve_documents(variation, context)
            # Tag results with query variation
            for result in results:
                if not hasattr(result, 'query_variation'):
                    result.query_variation = variation
            all_results.extend(results)
        
        # Deduplicate and merge results
        merged_results = self._merge_query_results(all_results)
        
        # Continue with standard RAG pipeline
        augmented_context = self._prepare_context(question, merged_results)
        answer = await self._generate_response(question, augmented_context)
        
        confidence = self._calculate_confidence(merged_results, answer)
        sources = self._extract_sources(merged_results)
        
        return RAGResponse(
            query=question,
            answer=answer,
            retrieved_documents=merged_results,
            confidence=confidence,
            sources=sources,
            processing_time=0.0,  # Calculate actual time
            metadata={
                "query_variations": query_variations,
                "expansion_used": len(query_variations) > 1
            }
        )
    
    async def _generate_query_variations(self, query: str) -> List[str]:
        """Generate query variations for expansion"""
        variations = [query]  # Original query
        
        if not self.expansion_config["enable_expansion"]:
            return variations
        
        # Method 1: Synonym expansion
        if "synonyms" in self.expansion_config["expansion_methods"]:
            synonym_variation = self._expand_with_synonyms(query)
            if synonym_variation != query:
                variations.append(synonym_variation)
        
        # Method 2: Related terms
        if "related_terms" in self.expansion_config["expansion_methods"]:
            related_variation = self._expand_with_related_terms(query)
            if related_variation != query:
                variations.append(related_variation)
        
        # Method 3: LLM-based expansion
        if "llm_expansion" in self.expansion_config["expansion_methods"] and self.llm_client:
            llm_variation = await self._expand_with_llm(query)
            if llm_variation and llm_variation != query:
                variations.append(llm_variation)
        
        return variations[:self.expansion_config["max_expansions"] + 1]
    
    def _expand_with_synonyms(self, query: str) -> str:
        """Expand query with synonyms"""
        words = query.lower().split()
        expanded_words = []
        
        for word in words:
            if word in self.synonym_dict:
                # Add original word and one synonym
                synonyms = self.synonym_dict[word]
                expanded_words.append(f"{word} {synonyms[0]}")
            else:
                expanded_words.append(word)
        
        return " ".join(expanded_words)
    
    def _expand_with_related_terms(self, query: str) -> str:
        """Expand query with related terms based on domain knowledge"""
        # Domain-specific term expansion
        domain_expansions = {
            "programming": ["code", "development", "software"],
            "database": ["data", "storage", "records"],
            "network": ["connection", "internet", "connectivity"]
        }
        
        query_lower = query.lower()
        for domain, terms in domain_expansions.items():
            if any(term in query_lower for term in terms):
                return f"{query} {domain}"
        
        return query
    
    async def _expand_with_llm(self, query: str) -> str:
        """Expand query using LLM"""
        if not self.llm_client:
            return query
        
        expansion_prompt = f"""Given the following query, generate a semantically similar but differently worded version that would help find relevant information:

Original query: {query}

Expanded query:"""
        
        try:
            expanded = await self.llm_client.generate(expansion_prompt)
            return expanded.strip()
        except Exception as e:
            logging.error(f"Error in LLM query expansion: {e}")
            return query
    
    def _merge_query_results(self, all_results: List[RetrievalResult]) -> List[RetrievalResult]:
        """Merge and deduplicate results from multiple query variations"""
        # Group results by document ID
        doc_results = {}
        
        for result in all_results:
            doc_id = result.document.id
            if doc_id not in doc_results:
                doc_results[doc_id] = []
            doc_results[doc_id].append(result)
        
        # Merge results for each document
        merged_results = []
        for doc_id, results in doc_results.items():
            # Take the best score among variations
            best_result = max(results, key=lambda x: x.score)
            
            # Calculate average score across variations
            avg_score = sum(r.score for r in results) / len(results)
            
            # Create merged result
            merged_result = RetrievalResult(
                document=best_result.document,
                score=best_result.score,
                relevance_score=avg_score,
                explanation=f"Merged from {len(results)} query variations"
            )
            
            merged_results.append(merged_result)
        
        # Sort by relevance score
        return sorted(merged_results, key=lambda x: x.relevance_score, reverse=True)
```

### 3. **Contextual Chunk Retrieval**

```python
class ContextualChunkRAG(QueryExpansionRAG):
    """RAG system with contextual chunk retrieval"""
    
    def __init__(self, vector_store: VectorStore, llm_client=None):
        super().__init__(vector_store, llm_client)
        
        # Chunking configuration
        self.chunk_config = {
            "chunk_size": 500,
            "chunk_overlap": 50,
            "enable_contextual_chunking": True,
            "preserve_structure": True,
            "min_chunk_size": 100
        }
    
    def add_document_with_chunking(self, content: str, metadata: Dict[str, Any] = None) -> List[str]:
        """Add document with intelligent chunking"""
        if metadata is None:
            metadata = {}
        
        # Create chunks
        chunks = self._create_contextual_chunks(content, metadata)
        
        # Add each chunk as a separate document
        chunk_ids = []
        for i, chunk in enumerate(chunks):
            chunk_metadata = metadata.copy()
            chunk_metadata.update({
                "chunk_index": i,
                "total_chunks": len(chunks),
                "chunk_type": chunk["type"],
                "parent_doc_id": chunk.get("parent_id")
            })
            
            chunk_id = self.add_document(chunk["content"], chunk_metadata)
            if chunk_id:
                chunk_ids.append(chunk_id)
        
        return chunk_ids
    
    def _create_contextual_chunks(self, content: str, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create contextual chunks from content"""
        if not self.chunk_config["enable_contextual_chunking"]:
            return self._create_simple_chunks(content)
        
        # Detect content type
        content_type = self._detect_content_type(content, metadata)
        
        if content_type == "markdown":
            return self._chunk_markdown(content)
        elif content_type == "code":
            return self._chunk_code(content)
        elif content_type == "structured":
            return self._chunk_structured_text(content)
        else:
            return self._chunk_plain_text(content)
    
    def _detect_content_type(self, content: str, metadata: Dict[str, Any]) -> str:
        """Detect the type of content for appropriate chunking"""
        # Check metadata first
        if "content_type" in metadata:
            return metadata["content_type"]
        
        # Detect based on content patterns
        if content.count("#") > 2 and "\n" in content:
            return "markdown"
        elif any(keyword in content for keyword in ["def ", "class ", "function", "import "]):
            return "code"
        elif content.count("\n\n") > content.count("\n") * 0.1:
            return "structured"
        else:
            return "plain"
    
    def _chunk_markdown(self, content: str) -> List[Dict[str, Any]]:
        """Chunk markdown content by sections"""
        chunks = []
        current_chunk = ""
        current_header = ""
        
        lines = content.split("\n")
        for line in lines:
            if line.startswith("#"):
                # Save previous chunk
                if current_chunk.strip():
                    chunks.append({
                        "content": current_chunk.strip(),
                        "type": "markdown_section",
                        "header": current_header
                    })
                
                # Start new chunk
                current_header = line.strip()
                current_chunk = line + "\n"
            else:
                current_chunk += line + "\n"
                
                # Check chunk size
                if len(current_chunk) > self.chunk_config["chunk_size"]:
                    chunks.append({
                        "content": current_chunk.strip(),
                        "type": "markdown_section",
                        "header": current_header
                    })
                    current_chunk = ""
        
        # Add final chunk
        if current_chunk.strip():
            chunks.append({
                "content": current_chunk.strip(),
                "type": "markdown_section",
                "header": current_header
            })
        
        return chunks
```

## Advanced Techniques

### 1. **Adaptive Retrieval Strategies**

```python
class AdaptiveRetrievalRAG(ContextualChunkRAG):
    """RAG system with adaptive retrieval strategies"""
    
    def __init__(self, vector_store: VectorStore, llm_client=None):
        super().__init__(vector_store, llm_client)
        
        # Adaptive retrieval configuration
        self.adaptive_config = {
            "enable_adaptive_retrieval": True,
            "query_complexity_threshold": 0.7,
            "retrieval_strategies": {
                "simple": {"max_docs": 3, "search_depth": 1},
                "moderate": {"max_docs": 5, "search_depth": 2},
                "complex": {"max_docs": 8, "search_depth": 3}
            }
        }
        
        # Query complexity analyzer
        self.complexity_indicators = {
            "question_words": ["how", "why", "what", "when", "where", "which"],
            "complex_patterns": ["compare", "analyze", "explain", "describe", "evaluate"],
            "multi_part_indicators": ["and", "or", "also", "additionally", "furthermore"]
        }
    
    async def query(self, question: str, context: Optional[Dict[str, Any]] = None) -> RAGResponse:
        """Adaptive query processing based on complexity"""
        # Analyze query complexity
        complexity_score = self._analyze_query_complexity(question)
        retrieval_strategy = self._select_retrieval_strategy(complexity_score)
        
        # Adjust retrieval parameters
        original_max_docs = self.config["max_retrieved_docs"]
        self.config["max_retrieved_docs"] = retrieval_strategy["max_docs"]
        
        try:
            # Multi-level retrieval for complex queries
            if retrieval_strategy["search_depth"] > 1:
                response = await self._multi_level_retrieval(question, context, retrieval_strategy)
            else:
                response = await super().query(question, context)
            
            # Add complexity metadata
            response.metadata.update({
                "query_complexity": complexity_score,
                "retrieval_strategy": retrieval_strategy,
                "adaptive_retrieval_used": True
            })
            
            return response
            
        finally:
            # Restore original configuration
            self.config["max_retrieved_docs"] = original_max_docs
    
    def _analyze_query_complexity(self, query: str) -> float:
        """Analyze query complexity to determine retrieval strategy"""
        query_lower = query.lower()
        complexity_score = 0.0
        
        # Check for question words
        question_word_count = sum(1 for word in self.complexity_indicators["question_words"] 
                                if word in query_lower)
        complexity_score += question_word_count * 0.1
        
        # Check for complex patterns
        complex_pattern_count = sum(1 for pattern in self.complexity_indicators["complex_patterns"] 
                                  if pattern in query_lower)
        complexity_score += complex_pattern_count * 0.2
        
        # Check for multi-part indicators
        multi_part_count = sum(1 for indicator in self.complexity_indicators["multi_part_indicators"] 
                             if indicator in query_lower)
        complexity_score += multi_part_count * 0.15
        
        # Query length factor
        word_count = len(query.split())
        if word_count > 10:
            complexity_score += 0.2
        elif word_count > 20:
            complexity_score += 0.4
        
        return min(complexity_score, 1.0)
    
    def _select_retrieval_strategy(self, complexity_score: float) -> Dict[str, Any]:
        """Select retrieval strategy based on complexity"""
        if complexity_score < 0.3:
            return self.adaptive_config["retrieval_strategies"]["simple"]
        elif complexity_score < 0.7:
            return self.adaptive_config["retrieval_strategies"]["moderate"]
        else:
            return self.adaptive_config["retrieval_strategies"]["complex"]
    
    async def _multi_level_retrieval(self, question: str, context: Optional[Dict[str, Any]], 
                                   strategy: Dict[str, Any]) -> RAGResponse:
        """Perform multi-level retrieval for complex queries"""
        all_results = []
        
        # Level 1: Direct retrieval
        direct_results = self._retrieve_documents(question, context)
        all_results.extend(direct_results)
        
        # Level 2: Expanded retrieval if needed
        if strategy["search_depth"] >= 2 and len(direct_results) < strategy["max_docs"]:
            query_variations = await self._generate_query_variations(question)
            for variation in query_variations[1:]:  # Skip original query
                expanded_results = self._retrieve_documents(variation, context)
                all_results.extend(expanded_results)
        
        # Level 3: Contextual expansion if needed
        if strategy["search_depth"] >= 3 and len(all_results) < strategy["max_docs"]:
            contextual_results = await self._contextual_expansion_retrieval(question, all_results)
            all_results.extend(contextual_results)
        
        # Deduplicate and rank
        merged_results = self._merge_query_results(all_results)
        final_results = merged_results[:strategy["max_docs"]]
        
        # Generate response
        augmented_context = self._prepare_context(question, final_results)
        answer = await self._generate_response(question, augmented_context)
        
        confidence = self._calculate_confidence(final_results, answer)
        sources = self._extract_sources(final_results)
        
        return RAGResponse(
            query=question,
            answer=answer,
            retrieved_documents=final_results,
            confidence=confidence,
            sources=sources,
            processing_time=0.0,
            metadata={"multi_level_retrieval": True, "levels_used": strategy["search_depth"]}
        )
    
    async def _contextual_expansion_retrieval(self, original_query: str, 
                                            existing_results: List[RetrievalResult]) -> List[RetrievalResult]:
        """Perform contextual expansion based on existing results"""
        if not existing_results or not self.llm_client:
            return []
        
        # Extract key terms from existing results
        context_terms = self._extract_context_terms(existing_results)
        
        # Generate contextual queries
        contextual_queries = []
        for term in context_terms[:3]:  # Limit to top 3 terms
            contextual_query = f"{original_query} {term}"
            contextual_queries.append(contextual_query)
        
        # Retrieve documents for contextual queries
        contextual_results = []
        for query in contextual_queries:
            results = self._retrieve_documents(query)
            contextual_results.extend(results)
        
        return contextual_results
    
    def _extract_context_terms(self, results: List[RetrievalResult]) -> List[str]:
        """Extract key terms from retrieval results for contextual expansion"""
        # Simple term extraction (in practice, use more sophisticated NLP)
        all_text = " ".join([result.document.content for result in results[:3]])
        
        # Basic keyword extraction
        words = all_text.lower().split()
        word_freq = {}
        
        for word in words:
            if len(word) > 4 and word.isalpha():  # Filter short and non-alphabetic words
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # Return top frequent terms
        sorted_terms = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [term[0] for term in sorted_terms[:5]]
```

### 2. **Real-time Knowledge Updates**

```python
class RealTimeRAG(AdaptiveRetrievalRAG):
    """RAG system with real-time knowledge updates"""
    
    def __init__(self, vector_store: VectorStore, llm_client=None):
        super().__init__(vector_store, llm_client)
        
        # Real-time update configuration
        self.update_config = {
            "enable_real_time_updates": True,
            "update_frequency": 300,  # seconds
            "max_update_batch_size": 100,
            "update_sources": [],
            "change_detection_threshold": 0.1
        }
        
        # Update tracking
        self.last_update_time = time.time()
        self.pending_updates = []
        self.update_lock = asyncio.Lock()
    
    async def add_real_time_source(self, source_config: Dict[str, Any]):
        """Add a real-time update source"""
        self.update_config["update_sources"].append(source_config)
    
    async def query(self, question: str, context: Optional[Dict[str, Any]] = None) -> RAGResponse:
        """Query with real-time updates check"""
        # Check for updates before querying
        if self._should_update():
            await self._process_pending_updates()
        
        return await super().query(question, context)
    
    def _should_update(self) -> bool:
        """Check if updates should be processed"""
        if not self.update_config["enable_real_time_updates"]:
            return False
        
        time_since_update = time.time() - self.last_update_time
        return (time_since_update > self.update_config["update_frequency"] or 
                len(self.pending_updates) > self.update_config["max_update_batch_size"])
    
    async def _process_pending_updates(self):
        """Process pending knowledge updates"""
        async with self.update_lock:
            if not self.pending_updates:
                return
            
            try:
                # Process updates in batches
                batch_size = self.update_config["max_update_batch_size"]
                for i in range(0, len(self.pending_updates), batch_size):
                    batch = self.pending_updates[i:i + batch_size]
                    await self._apply_update_batch(batch)
                
                # Clear processed updates
                self.pending_updates.clear()
                self.last_update_time = time.time()
                
                logging.info(f"Processed {len(self.pending_updates)} knowledge updates")
                
            except Exception as e:
                logging.error(f"Error processing updates: {e}")
    
    async def _apply_update_batch(self, updates: List[Dict[str, Any]]):
        """Apply a batch of updates to the knowledge base"""
        for update in updates:
            try:
                if update["type"] == "add":
                    self.add_document(update["content"], update.get("metadata", {}))
                elif update["type"] == "update":
                    self._update_document(update["doc_id"], update["content"], update.get("metadata", {}))
                elif update["type"] == "delete":
                    self._delete_document(update["doc_id"])
                    
            except Exception as e:
                logging.error(f"Error applying update {update}: {e}")
    
    def queue_update(self, update: Dict[str, Any]):
        """Queue an update for processing"""
        self.pending_updates.append({
            **update,
            "timestamp": time.time()
        })
    
    def _update_document(self, doc_id: str, content: str, metadata: Dict[str, Any]):
        """Update an existing document"""
        if doc_id in self.vector_store.documents:
            # Check if content has significantly changed
            old_content = self.vector_store.documents[doc_id].content
            if self._content_changed_significantly(old_content, content):
                # Remove old document
                del self.vector_store.documents[doc_id]
                if hasattr(self.vector_store, 'embeddings') and doc_id in self.vector_store.embeddings:
                    del self.vector_store.embeddings[doc_id]
                
                # Add updated document
                self.add_document(content, metadata)
    
    def _delete_document(self, doc_id: str):
        """Delete a document from the knowledge base"""
        if doc_id in self.vector_store.documents:
            del self.vector_store.documents[doc_id]
            if hasattr(self.vector_store, 'embeddings') and doc_id in self.vector_store.embeddings:
                del self.vector_store.embeddings[doc_id]
    
    def _content_changed_significantly(self, old_content: str, new_content: str) -> bool:
        """Check if content has changed significantly"""
        # Simple similarity check (in practice, use more sophisticated methods)
        if len(old_content) == 0 or len(new_content) == 0:
            return True
        
        # Calculate simple similarity
        old_words = set(old_content.lower().split())
        new_words = set(new_content.lower().split())
        
        if len(old_words) == 0 or len(new_words) == 0:
            return True
        
        intersection = len(old_words.intersection(new_words))
        union = len(old_words.union(new_words))
        
        similarity = intersection / union if union > 0 else 0
        change_ratio = 1 - similarity
        
        return change_ratio > self.update_config["change_detection_threshold"]
```

## Performance Monitoring and Analytics

### Comprehensive Monitoring System

```python
class RAGMonitoringSystem:
    """Comprehensive monitoring system for RAG performance"""
    
    def __init__(self):
        self.metrics = {
            "query_count": 0,
            "total_response_time": 0.0,
            "retrieval_times": [],
            "generation_times": [],
            "confidence_scores": [],
            "document_hit_rates": {},
            "error_count": 0,
            "cache_hit_rate": 0.0
        }
        
        self.performance_thresholds = {
            "max_response_time": 5.0,  # seconds
            "min_confidence": 0.7,
            "max_error_rate": 0.05
        }
    
    def record_query_metrics(self, query_time: float, retrieval_time: float, 
                           generation_time: float, confidence: float, 
                           retrieved_docs: List[RetrievalResult]):
        """Record metrics for a query"""
        self.metrics["query_count"] += 1
        self.metrics["total_response_time"] += query_time
        self.metrics["retrieval_times"].append(retrieval_time)
        self.metrics["generation_times"].append(generation_time)
        self.metrics["confidence_scores"].append(confidence)
        
        # Track document usage
        for doc in retrieved_docs:
            doc_id = doc.document.id
            self.metrics["document_hit_rates"][doc_id] = \
                self.metrics["document_hit_rates"].get(doc_id, 0) + 1
    
    def record_error(self, error_type: str, error_message: str):
        """Record an error occurrence"""
        self.metrics["error_count"] += 1
        logging.error(f"RAG Error [{error_type}]: {error_message}")
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get comprehensive performance summary"""
        if self.metrics["query_count"] == 0:
            return {"status": "No queries processed yet"}
        
        avg_response_time = self.metrics["total_response_time"] / self.metrics["query_count"]
        avg_retrieval_time = np.mean(self.metrics["retrieval_times"]) if self.metrics["retrieval_times"] else 0
        avg_generation_time = np.mean(self.metrics["generation_times"]) if self.metrics["generation_times"] else 0
        avg_confidence = np.mean(self.metrics["confidence_scores"]) if self.metrics["confidence_scores"] else 0
        error_rate = self.metrics["error_count"] / self.metrics["query_count"]
        
        # Performance status
        performance_issues = []
        if avg_response_time > self.performance_thresholds["max_response_time"]:
            performance_issues.append(f"High response time: {avg_response_time:.2f}s")
        if avg_confidence < self.performance_thresholds["min_confidence"]:
            performance_issues.append(f"Low confidence: {avg_confidence:.2f}")
        if error_rate > self.performance_thresholds["max_error_rate"]:
            performance_issues.append(f"High error rate: {error_rate:.2%}")
        
        return {
            "total_queries": self.metrics["query_count"],
            "average_response_time": avg_response_time,
            "average_retrieval_time": avg_retrieval_time,
            "average_generation_time": avg_generation_time,
            "average_confidence": avg_confidence,
            "error_rate": error_rate,
            "performance_status": "Good" if not performance_issues else "Issues Detected",
            "performance_issues": performance_issues,
            "most_used_documents": sorted(
                self.metrics["document_hit_rates"].items(),
                key=lambda x: x[1],
                reverse=True
            )[:10]
        }
```

## Best Practices

### 1. **Document Preparation and Indexing**
- **Clean and preprocess documents** before indexing
- **Use appropriate chunking strategies** based on content type
- **Maintain document metadata** for better filtering and context
- **Implement incremental indexing** for large document collections
- **Regular index optimization** and cleanup

### 2. **Retrieval Optimization**
- **Tune similarity thresholds** based on your domain
- **Implement hybrid search** combining dense and sparse retrieval
- **Use query expansion** for better recall
- **Cache frequent queries** to improve performance
- **Monitor and adjust retrieval parameters** based on performance metrics

### 3. **Generation Quality**
- **Provide clear context** in prompts
- **Use appropriate temperature settings** for consistency
- **Implement response validation** and quality checks
- **Handle edge cases** gracefully
- **Maintain conversation context** for multi-turn interactions

### 4. **Performance and Scalability**
- **Implement efficient vector storage** and search
- **Use asynchronous processing** for better throughput
- **Monitor system resources** and performance metrics
- **Implement proper error handling** and recovery
- **Scale horizontally** when needed

## Common Pitfalls

### 1. **Poor Document Quality**
- **Issue**: Low-quality or irrelevant documents in the knowledge base
- **Solution**: Implement document quality scoring and filtering
- **Prevention**: Regular content audits and quality assessments

### 2. **Inadequate Chunking**
- **Issue**: Chunks that are too large, too small, or poorly segmented
- **Solution**: Use content-aware chunking strategies
- **Prevention**: Test different chunking approaches with your specific content

### 3. **Retrieval-Generation Mismatch**
- **Issue**: Retrieved documents don't align well with generation needs
- **Solution**: Optimize retrieval for generation quality, not just similarity
- **Prevention**: End-to-end evaluation of RAG pipeline performance

### 4. **Scalability Issues**
- **Issue**: System performance degrades with large knowledge bases
- **Solution**: Implement efficient indexing and search algorithms
- **Prevention**: Design for scale from the beginning

### 5. **Context Window Limitations**
- **Issue**: Too much retrieved content exceeds model context limits
- **Solution**: Implement intelligent context management and summarization
- **Prevention**: Monitor context usage and implement adaptive strategies

## Integration with Other Patterns

### Multi-Agent Systems
```python
# RAG agents can specialize in different knowledge domains
class SpecializedRAGAgent:
    def __init__(self, domain: str, rag_system: BasicRAGSystem):
        self.domain = domain
        self.rag_system = rag_system
    
    async def handle_query(self, query: str) -> Optional[RAGResponse]:
        if self._is_domain_relevant(query):
            return await self.rag_system.query(query)
        return None
```

### Memory Management
```python
# Integration with memory systems for context persistence
class MemoryAwareRAG(BasicRAGSystem):
    def __init__(self, vector_store: VectorStore, memory_system, llm_client=None):
        super().__init__(vector_store, llm_client)
        self.memory_system = memory_system
    
    async def query(self, question: str, context: Optional[Dict[str, Any]] = None) -> RAGResponse:
        # Retrieve relevant memories
        memories = await self.memory_system.retrieve_relevant_memories(question)
        
        # Enhance context with memories
        enhanced_context = {**(context or {}), "memories": memories}
        
        return await super().query(question, enhanced_context)
```

### Exception Handling
```python
# Robust error handling for RAG operations
class ResilientRAG(BasicRAGSystem):
    async def query(self, question: str, context: Optional[Dict[str, Any]] = None) -> RAGResponse:
        try:
            return await super().query(question, context)
        except Exception as e:
            # Fallback to simpler retrieval
            logging.warning(f"Primary RAG failed, using fallback: {e}")
            return await self._fallback_query(question, context)
```

## Success Metrics

### 1. **Retrieval Quality Metrics**
- **Precision@K**: Proportion of relevant documents in top-K results
- **Recall@K**: Proportion of relevant documents retrieved in top-K
- **Mean Reciprocal Rank (MRR)**: Average reciprocal rank of first relevant result
- **Normalized Discounted Cumulative Gain (NDCG)**: Ranking quality metric

### 2. **Generation Quality Metrics**
- **Answer Relevance**: How well the answer addresses the question
- **Factual Accuracy**: Correctness of information in the response
- **Completeness**: Whether the answer covers all aspects of the question
- **Coherence**: Logical flow and readability of the response

### 3. **System Performance Metrics**
- **Response Time**: End-to-end query processing time
- **Throughput**: Queries processed per second
- **Resource Utilization**: CPU, memory, and storage usage
- **Error Rate**: Percentage of failed queries

### 4. **User Experience Metrics**
- **User Satisfaction**: Subjective quality ratings
- **Task Completion Rate**: Success in helping users complete tasks
- **Engagement**: User interaction patterns and retention
- **Trust**: User confidence in system responses

## Chapter Summary

Knowledge Retrieval (RAG) represents a powerful paradigm for building AI systems that can access and utilize vast amounts of external knowledge. This chapter covered:

**Core Concepts:**
- RAG architecture and components
- Vector-based document retrieval
- Context augmentation and generation
- Multi-modal knowledge integration

**Advanced Techniques:**
- Hybrid search combining dense and sparse retrieval
- Query expansion and reformulation
- Contextual chunking strategies
- Adaptive retrieval based on query complexity
- Real-time knowledge updates

**Implementation Patterns:**
- Basic RAG system with vector storage
- Advanced RAG with re-ranking
- Multi-modal RAG for diverse content types
- Specialized RAG systems for different domains

**Best Practices:**
- Document preparation and quality management
- Retrieval optimization techniques
- Generation quality assurance
- Performance monitoring and scalability

### Next Steps

1. **Practice Implementation**: Build a RAG system for your specific domain
2. **Experiment with Techniques**: Try different retrieval and generation strategies
3. **Optimize Performance**: Tune parameters and monitor system metrics
4. **Integrate with Other Patterns**: Combine RAG with memory, planning, and multi-agent systems
5. **Advance to Part Four**: Explore inter-agent communication and advanced system architectures

### Practice Exercise

**Build a Technical Documentation RAG System**

**Requirements:**
1. Create a RAG system that can answer questions about technical documentation
2. Implement hybrid search with both vector and keyword-based retrieval
3. Add support for code snippets and structured content
4. Include confidence scoring and source attribution
5. Implement performance monitoring and quality metrics

**Success Criteria:**
- System can accurately answer technical questions
- Retrieval precision > 0.8 for relevant queries
- Average response time < 2 seconds
- Proper handling of code-related queries
- Clear source attribution for all answers

**Advanced Extensions:**
- Multi-modal support for diagrams and images
- Real-time updates from documentation sources
- Integration with existing help desk systems
- Adaptive retrieval based on user expertise level
   ```python 
    def _chunk_code(self, content: str) -> List[Dict[str, Any]]:
        """Chunk code content by functions/classes"""
        chunks = []
        current_chunk = ""
        current_function = ""
        
        lines = content.split("\n")
        for line in lines:
            # Detect function/class definitions
            if re.match(r'^(def |class |function )', line.strip()):
                # Save previous chunk
                if current_chunk.strip() and len(current_chunk) > self.chunk_config["min_chunk_size"]:
                    chunks.append({
                        "content": current_chunk.strip(),
                        "type": "code_block",
                        "function": current_function
                    })
                
                # Start new chunk
                current_function = line.strip()
                current_chunk = line + "\n"
            else:
                current_chunk += line + "\n"
        
        # Add final chunk
        if current_chunk.strip():
            chunks.append({
                "content": current_chunk.strip(),
                "type": "code_block",
                "function": current_function
            })
        
        return chunks
    
    def _chunk_structured_text(self, content: str) -> List[Dict[str, Any]]:
        """Chunk structured text by paragraphs"""
        paragraphs = content.split("\n\n")
        chunks = []
        current_chunk = ""
        
        for paragraph in paragraphs:
            if len(current_chunk + paragraph) > self.chunk_config["chunk_size"]:
                if current_chunk.strip():
                    chunks.append({
                        "content": current_chunk.strip(),
                        "type": "text_paragraph"
                    })
                current_chunk = paragraph + "\n\n"
            else:
                current_chunk += paragraph + "\n\n"
        
        # Add final chunk
        if current_chunk.strip():
            chunks.append({
                "content": current_chunk.strip(),
                "type": "text_paragraph"
            })
        
        return chunks
    
    def _chunk_plain_text(self, content: str) -> List[Dict[str, Any]]:
        """Chunk plain text with overlap"""
        chunks = []
        chunk_size = self.chunk_config["chunk_size"]
        overlap = self.chunk_config["chunk_overlap"]
        
        start = 0
        while start < len(content):
            end = start + chunk_size
            chunk_content = content[start:end]
            
            # Try to break at sentence boundary
            if end < len(content):
                last_period = chunk_content.rfind(".")
                last_newline = chunk_content.rfind("\n")
                break_point = max(last_period, last_newline)
                
                if break_point > start + chunk_size * 0.7:  # Don't break too early
                    chunk_content = content[start:start + break_point + 1]
                    end = start + break_point + 1
            
            if chunk_content.strip():
                chunks.append({
                    "content": chunk_content.strip(),
                    "type": "text_chunk",
                    "start_pos": start,
                    "end_pos": end
                })
            
            start = end - overlap
        
        return chunks
    
    def _create_simple_chunks(self, content: str) -> List[Dict[str, Any]]:
        """Create simple fixed-size chunks"""
        chunk_size = self.chunk_config["chunk_size"]
        chunks = []
        
        for i in range(0, len(content), chunk_size):
            chunk_content = content[i:i + chunk_size]
            if chunk_content.strip():
                chunks.append({
                    "content": chunk_content.strip(),
                    "type": "simple_chunk",
                    "chunk_index": i // chunk_size
                })
        
        return chunks
        ```