# RAG AI Assistant API Documentation

## Overview

The RAG AI Assistant provides a sophisticated conversational AI system with streaming responses, intelligent query classification, and multi-source retrieval capabilities. The API is built with Flask and supports real-time streaming via Server-Sent Events (SSE).

## Base URL

```
http://localhost:8100
```

## Authentication

Currently, the API does not require authentication. All endpoints are publicly accessible.

## Content Types

- **Request**: `application/json`
- **Response**: `application/json` or `text/event-stream` (for streaming endpoints)

## Endpoints

### 1. Streaming Chat Interface

**Endpoint:** `POST /chat/stream`

**Description:** Main chat interface that provides streaming responses in real-time.

**Request Body:**
```json
{
  "user_id": "string",
  "session_id": "string",
  "input": "string"
}
```

**Parameters:**
- `user_id` (required): Unique identifier for the user
- `session_id` (required): Session identifier for conversation continuity
- `input` (required): User's message/query

**Response:** Server-Sent Events (SSE) stream

**Stream Format:**
```
data: {"chunk": "response text", "status": "streaming", "timestamp": "2024-01-01T00:00:00"}
data: {"chunk": "more text", "status": "streaming", "timestamp": "2024-01-01T00:00:01"}
data: {"status": "finished", "timestamp": "2024-01-01T00:00:02"}
```

**Example Request:**
```bash
curl -X POST http://localhost:8100/chat/stream \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user123",
    "session_id": "session456",
    "input": "What is the TCP/IP model?"
  }'
```

**Example Response Stream:**
```
data: {"chunk": "The TCP/IP model is a conceptual framework used to describe the functions of a networking system.", "status": "streaming", "timestamp": "2024-01-01T00:00:00"}
data: {"chunk": " It consists of four layers: Application, Transport, Internet, and Network Access.", "status": "streaming", "timestamp": "2024-01-01T00:00:01"}
data: {"status": "finished", "timestamp": "2024-01-01T00:00:02"}
```

**Error Response:**
```json
{
  "error": "Missing required field: user_id"
}
```

### 2. Health Check

**Endpoint:** `GET /health`

**Description:** Check the health status of the API server.

**Request:** No parameters required

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T00:00:00"
}
```

**Example:**
```bash
curl http://localhost:8100/health
```

### 3. Model Activation

**Endpoint:** `POST /activate_model`

**Description:** Switch between different Ollama models.

**Request Body:**
```json
{
  "model": "string"
}
```

**Parameters:**
- `model` (required): Model name to activate

**Supported Models:**
- `mistral-nemo:12b-instruct-2407-fp16` (default)
- `llama3.1:8b-instruct-q4_K_M`

**Response:**
```json
{
  "message": "Model mistral-nemo:12b-instruct-2407-fp16 has been activated, other models have been closed."
}
```

**Error Response:**
```json
{
  "error": "Please specify the model name to activate, e.g. {'model': 'mistral-nemo:12b-instruct-2407-fp16'}"
}
```

**Example:**
```bash
curl -X POST http://localhost:8100/activate_model \
  -H "Content-Type: application/json" \
  -d '{"model": "llama3.1:8b-instruct-q4_K_M"}'
```

## Milvus API Integration

The system integrates with an external Milvus vector database service for document retrieval.

### Milvus API Configuration

**Base URL:** `http://localhost:9090`
**Query Endpoint:** `/retriever`
**Health Endpoint:** `/retriever`

### Milvus Query Parameters

When the system performs RAG retrieval, it sends the following parameters to the Milvus API:

```json
{
  "question": "string",
  "user_id": "string",
  "personal_k": 3,
  "public_k": 3,
  "final_k": 4,
  "threshold": 0.3
}
```

**Parameters:**
- `question`: The search query
- `user_id`: User identifier for personal knowledge base
- `personal_k`: Number of results from personal knowledge base
- `public_k`: Number of results from public knowledge base
- `final_k`: Total number of final results
- `threshold`: Similarity threshold for results

## Workflow Process

The API follows this workflow for each chat request:

1. **Guardrail Check**: Classifies content as normal/homework_request/harmful
2. **Query Rewrite**: Reformulates the query for better retrieval
3. **Query Classification**: Determines if RAG, web search, or direct response is needed
4. **Retrieval/Search**: Fetches relevant documents or web results
5. **Response Generation**: Generates streaming response with context

## Error Handling

### HTTP Status Codes

- `200`: Success
- `400`: Bad Request (missing required fields, invalid input)
- `500`: Internal Server Error

### Error Response Format

```json
{
  "error": "Error description"
}
```

### Common Errors

1. **Missing Required Fields**
   ```json
   {
     "error": "Missing required field: user_id"
   }
   ```

2. **Connection Errors**
   ```json
   {
     "error": "Connection failed - please ensure the API server is running"
   }
   ```

3. **Model Activation Errors**
   ```json
   {
     "error": "Please specify the model name to activate"
   }
   ```

## Rate Limiting

Currently, no rate limiting is implemented. Consider implementing rate limiting for production use.

## CORS

The API includes CORS headers for cross-origin requests:
- `Access-Control-Allow-Origin: *`
- `Access-Control-Allow-Headers: Content-Type`

## Session Management

The system uses SQLite-based checkpointing for session persistence:
- Session data is stored in `checkpoints.db`
- Each session maintains conversation history
- Sessions are identified by `session_id`

## Content Safety

The system includes built-in content safety features:

### Query Classification

- **normal**: General academic queries, course information
- **homework_request**: Requests for direct answers to assignments
- **harmful**: Inappropriate or dangerous content

### Response Filtering

- Homework requests are blocked with educational responses
- Harmful content is rejected with policy reminders
- All responses are generated with academic integrity in mind

## Testing

Use the provided test script to verify API functionality:

```bash
python rag/test_simple_api.py
```

The test script includes:
- Streaming API functionality test
- Health check validation
- Error handling verification

## Web Interface

A web interface is available at `http://localhost:8100` for interactive testing and demonstration.

## Dependencies

The API requires the following external services:
- **Ollama**: Local LLM service (port 11434)
- **Milvus API**: Vector database service (port 9090)
- **Tavily API**: Web search service (external)

## Configuration

Environment variables can be used to configure the system:

```bash
export TAVILY_API_KEY="your_api_key"
export MILVUS_API_BASE_URL="http://localhost:9090"
export MILVUS_API_TIMEOUT="30"
```

## Monitoring and Logging

The API includes comprehensive logging:
- Request/response logging
- Error tracking
- Performance monitoring
- Workflow state tracking

Logs are output to stdout with INFO level by default. 