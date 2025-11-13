# RAG AI Assistant Technical Documentation

## System Architecture

The RAG AI Assistant is built on a sophisticated LangGraph workflow that orchestrates multiple AI components to provide intelligent conversational responses. The system follows a modular architecture with clear separation of concerns.

### High-Level Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Web Client    │    │   API Server    │    │   LangGraph     │
│                 │◄──►│   (Flask)       │◄──►│   Workflow      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │                       │
                                ▼                       ▼
                       ┌─────────────────┐    ┌─────────────────┐
                       │   Milvus API    │    │   Ollama LLM    │
                       │   (Vector DB)   │    │   (Local)       │
                       └─────────────────┘    └─────────────────┘
                                │                       │
                                ▼                       ▼
                       ┌─────────────────┐    ┌─────────────────┐
                       │   Tavily API    │    │   SQLite        │
                       │   (Web Search)  │    │   (Sessions)    │
                       └─────────────────┘    └─────────────────┘
```

## Core Components

### 1. API Interface (`api_interface.py`)

**Purpose**: Flask-based REST API server that handles HTTP requests and manages streaming responses.

**Key Features**:
- Streaming chat interface with Server-Sent Events (SSE)
- Model management and switching
- Health check endpoints
- Session management with SQLite checkpointing

**Main Endpoints**:
- `POST /chat/stream`: Main streaming chat interface
- `GET /health`: Health check
- `POST /activate_model`: Model switching

**Implementation Details**:
```python
# Streaming response generation
def generate_stream():
    q = queue.Queue()
    
    async def async_worker():
        async with AsyncSqliteSaver.from_conn_string("checkpoints.db") as checkpointer:
            builder = create_assistant_workflow()
            app_workflow = builder.compile(checkpointer=checkpointer)
            async for event in app_workflow.astream(inputs, config={"configurable": {"thread_id": session_id}}, stream_mode=["custom"]):
                chunk_data = {
                    "chunk": event[1]['chunk'],
                    "status": "streaming",
                    "timestamp": datetime.now().isoformat(),
                }
                q.put(f"data: {json.dumps(chunk_data, ensure_ascii=False)}\n\n".encode('utf-8'))
```

### 2. AI Assistant Workflow (`ai_assistant_final.py`)

**Purpose**: Core LangGraph workflow that orchestrates the entire conversation flow.

**Workflow Nodes**:

#### Guardrail Check Node
```python
async def guardrail_check(state: AssistantState) -> AssistantState:
    """Content safety classification"""
    # Classifies queries as: normal, homework_request, harmful
    # Uses LLM to determine content safety
```

#### Query Rewrite Node
```python
async def query_rewrite(state: AssistantState) -> AssistantState:
    """Intelligent query reformulation"""
    # Rewrites user queries for better retrieval
    # Considers conversation history for context
```

#### Query Classification Node
```python
async def classify_query(state: AssistantState) -> AssistantState:
    """Determines retrieval strategy"""
    # Classifies as: no_retrieval, need_rag, need_web_search
    # Routes to appropriate processing path
```

#### Document Retrieval Node
```python
async def retrieve_documents(state: AssistantState) -> AssistantState:
    """Milvus API integration"""
    # Queries vector database for relevant documents
    # Supports personal and public knowledge bases
```

#### Web Search Node
```python
async def search_external(state: AssistantState) -> AssistantState:
    """Tavily search integration"""
    # Performs web search for real-time information
    # Fallback when RAG results are insufficient
```

#### Response Generation Node
```python
async def generate_response(state: AssistantState) -> AssistantState:
    """LLM-powered response generation"""
    # Generates streaming responses with context
    # Integrates retrieved documents and search results
```

### 3. Milvus API Client (`milvus_api_client.py`)

**Purpose**: Client for interacting with the Milvus vector database service.

**Key Features**:
- HTTP-based API client for Milvus service
- Configurable parameters for retrieval
- Error handling and retry logic
- Health check functionality

**API Integration**:
```python
def query(self, question: str, user_id: str, personal_k: int = 5, 
          public_k: int = 5, final_k: int = 5, threshold: float = 0.5):
    """Query Milvus database with parameters"""
    request_data = {
        "question": question,
        "user_id": user_id,
        "personal_k": personal_k,
        "public_k": public_k,
        "final_k": final_k,
        "threshold": threshold
    }
```

### 4. Configuration Management (`milvus_config.py`)

**Purpose**: Centralized configuration management for the system.

**Configuration Options**:
- Milvus API settings (URL, timeout, endpoints)
- Default retrieval parameters
- Environment variable support

**Implementation**:
```python
class MilvusConfig:
    MILVUS_API_BASE_URL: str = os.getenv("MILVUS_API_BASE_URL", "http://localhost:9090")
    MILVUS_API_TIMEOUT: int = int(os.getenv("MILVUS_API_TIMEOUT", "30"))
    DEFAULT_PERSONAL_K: int = int(os.getenv("DEFAULT_PERSONAL_K", "5"))
    DEFAULT_PUBLIC_K: int = int(os.getenv("DEFAULT_PUBLIC_K", "5"))
    DEFAULT_FINAL_K: int = int(os.getenv("DEFAULT_FINAL_K", "10"))
```

## Data Flow

### 1. Request Processing Flow

```
User Input → API Server → LangGraph Workflow → Response Generation → Streaming Response
```

### 2. Detailed Workflow Steps

1. **Input Validation**: API server validates required fields
2. **State Initialization**: Creates AssistantState with user input
3. **Guardrail Check**: Content safety classification
4. **Query Rewrite**: Intelligent query reformulation
5. **Query Classification**: Determines retrieval strategy
6. **Retrieval/Search**: 
   - If RAG needed: Query Milvus API
   - If web search needed: Query Tavily API
   - If no retrieval: Skip to generation
7. **Response Generation**: LLM generates streaming response
8. **Session Persistence**: Save conversation state to SQLite

### 3. State Management

The system uses `AssistantState` TypedDict for state management:

```python
class AssistantState(TypedDict):
    user_id: str
    session_id: str
    input: str
    messages: Annotated[List[Any], operator.add]
    model: str
    safety_classification: str
    is_safe: bool
    classification: str
    retrieved_docs: List[Dict[str, Any]]
    search_results: List[Dict[str, Any]]
    reranked_results: List[Dict[str, Any]]
    final_response: str
    sources: List[str]
    rewritten_query: str
```

## External Dependencies

### 1. Ollama LLM Service

**Purpose**: Local LLM inference engine
**Models**: 
- `mistral-nemo:12b-instruct-2407-fp16` (default)
- `llama3.1:8b-instruct-q4_K_M`

**Integration**:
```python
@lru_cache(maxsize=1)
def get_llm(model:str="mistral-nemo:12b-instruct-2407-fp16"):
    return ChatOllama(
        temperature=0.4,
        disable_streaming=False,
        model=model,
        base_url="http://127.0.0.1:11434"
    )
```

### 2. Milvus Vector Database

**Purpose**: Vector similarity search for document retrieval
**API Endpoints**:
- Query: `POST /retriever`
- Health: `GET /retriever`

**Query Parameters**:
- `question`: Search query
- `user_id`: User identifier
- `personal_k`: Personal knowledge results count
- `public_k`: Public knowledge results count
- `final_k`: Total results count
- `threshold`: Similarity threshold

### 3. Tavily Search API

**Purpose**: Web search for real-time information
**Integration**:
```python
search_tool = TavilySearch(max_results=5)
```

## Security and Safety

### 1. Content Safety System

The system implements a three-tier content safety approach:

1. **Guardrail Classification**: LLM-based content classification
2. **Response Filtering**: Automatic blocking of inappropriate content
3. **Academic Integrity**: Prevention of homework cheating

### 2. Input Validation

- Required field validation
- Type checking
- Length limits
- Sanitization

### 3. Error Handling

- Comprehensive exception handling
- Graceful degradation
- Detailed error logging
- User-friendly error messages

## Performance Considerations

### 1. Streaming Responses

- Real-time response generation
- Chunked data transmission
- Connection management
- Error recovery

### 2. Caching Strategy

- LLM instance caching with `@lru_cache`
- Session state persistence
- Query result caching

### 3. Concurrency

- Async/await pattern for I/O operations
- Thread-based streaming
- Non-blocking API calls

## Monitoring and Logging

### 1. Logging Strategy

- Structured logging with timestamps
- Error tracking and stack traces
- Performance metrics
- Request/response logging

### 2. Health Monitoring

- API health checks
- External service monitoring
- Model availability checks
- Database connectivity

## Deployment Considerations

### 1. Environment Setup

- Python 3.8+ requirement
- Ollama service installation
- Milvus API service
- Environment variable configuration

### 2. Scaling Considerations

- Load balancing for API servers
- Database connection pooling
- Model serving optimization
- Caching strategies

### 3. Security Measures

- API authentication (future enhancement)
- Rate limiting (future enhancement)
- Input sanitization
- CORS configuration

## Testing Strategy

### 1. Unit Testing

- Individual component testing
- Mock external dependencies
- Error condition testing

### 2. Integration Testing

- End-to-end workflow testing
- API endpoint testing
- External service integration

### 3. Performance Testing

- Load testing
- Response time measurement
- Memory usage monitoring

## Future Enhancements

### 1. Planned Features

- Authentication and authorization
- Rate limiting
- Advanced caching

### 2. Scalability Improvements

- Microservices architecture
- Containerization
- Kubernetes deployment
- Horizontal scaling

### 3. Advanced Capabilities

- Multi-modal support
- Advanced RAG techniques
- Custom model fine-tuning
- Analytics and insights 