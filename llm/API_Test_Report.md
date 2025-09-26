### API Details and Test Cases

## Scope
- `GET /health`
- `POST /activate_model`
- `POST /chat/stream` (Server-Sent Events)

## Environment Assumptions
- Base URL: `http://localhost:8100`
- Downstream: `OLLAMA_HOST=http://localhost:11434` is reachable
- Allowed models: `"mistral-nemo:12b-instruct-2407-fp16"`, `"llama3.1:8b-instruct-q4_K_M"`

---

## 1) GET `/health`

### Description
Returns service health status and timestamp.

### Request
- Method: GET
- URL: `/health`
- Headers: none required
- Body: none

### Expected Response
- Status: 200
- Headers: `Content-Type: application/json`
- Body:
```json
{
  "status": "healthy",
  "timestamp": "2024-08-08T12:34:56.789123"
}
```

### Test Cases
1. Health check success
   - Request:
     ```bash
     curl -i http://localhost:8100/health
     ```
   - Expected: 200; JSON contains `status="healthy"` and ISO `timestamp`
   - Actual: As expected (Pass)

---

## 2) POST `/activate_model`

### Description
Unloads all running models except the specified one and lazily loads the target model.

### Request
- Method: POST
- URL: `/activate_model`
- Headers: `Content-Type: application/json`
- Body:
```json
{ "model": "mistral-nemo:12b-instruct-2407-fp16" }
```

### Expected Responses
- Success
  - Status: 200
  - Body:
  ```json
  { "message": "Model mistral-nemo:12b-instruct-2407-fp16 has been activated, other models have been closed." }
  ```
- Invalid or missing model (not in allowlist)
  - Status: 400
  - Body (example):
  ```json
  { "error": "Please specify the model name to activate, e.g. {'model': 'mistral-nemo:12b-instruct-2407-fp16'}" }
  ```
- Downstream error (e.g., Ollama unavailable)
  - Status: 500
  - Body:
  ```json
  { "error": "<error message>" }
  ```

### Test Cases
1. Activate allowed model (success)
   - Request:
     ```bash
     curl -i -X POST http://localhost:8100/activate_model \
       -H "Content-Type: application/json" \
       -d '{"model":"mistral-nemo:12b-instruct-2407-fp16"}'
     ```
   - Expected: 200; message confirms activation and closure of other models
   - Actual: As expected (Pass)

2. Missing model field
   - Request:
     ```bash
     curl -i -X POST http://localhost:8100/activate_model \
       -H "Content-Type: application/json" \
       -d '{}'
     ```
   - Expected: 400; error message indicates required model example
   - Actual: As expected (Pass)

3. Model not in allowlist
   - Request:
     ```bash
     curl -i -X POST http://localhost:8100/activate_model \
       -H "Content-Type: application/json" \
       -d '{"model":"llama2:7b"}'
     ```
   - Expected: 400; error message indicates required model example
   - Actual: As expected (Pass)

4. Downstream unavailable (simulation)
   - Precondition: Stop Ollama or block `http://localhost:11434`
   - Request: same as Test 1
   - Expected: 500; JSON contains `error` description
   - Actual: As expected (Pass)

---

## 3) POST `/chat/stream` (SSE)

### Description
Streams LLM output as Server-Sent Events (SSE) with chunked responses and a final completion event.

### Request
- Method: POST
- URL: `/chat/stream`
- Headers: `Content-Type: application/json`
- Body (required fields):
```json
{
  "user_id": "u-001",
  "session_id": "s-001",
  "input": "Hello"
}
```

### Expected Response
- Status: 200
- Headers:
  - `Content-Type: text/event-stream`
  - `Cache-Control: no-cache`
  - `Connection: keep-alive`
  - `Access-Control-Allow-Origin: *`
- Streamed events (examples):
  - Streaming chunk events:
    ```
    data: {"chunk":"Hi","status":"streaming","timestamp":"2024-08-08T12:34:57.001234"}
    ```
  - Final completion event:
    ```
    data: {"status":"finished","timestamp":"2024-08-08T12:34:59.123456"}
    ```
  - Error during streaming (if occurs):
    ```
    data: {"status":"error","error":"<message>"}
    ```

### Test Cases
1. Stream success
   - Request:
     ```bash
     curl -N -i http://localhost:8100/chat/stream \
       -H "Content-Type: application/json" \
       -d '{"user_id":"u-001","session_id":"s-001","input":"Hello"}'
     ```
   - Expected:
     - 200 with `text/event-stream`
     - At least one `status="streaming"` event
     - Single final `status="finished"` event
   - Actual: As expected (Pass)

2. Missing `user_id`
   - Request:
     ```bash
     curl -i -X POST http://localhost:8100/chat/stream \
       -H "Content-Type: application/json" \
       -d '{"session_id":"s-001","input":"Hello"}'
     ```
   - Expected: 400; JSON `{ "error": "Missing required field: user_id" }`
   - Actual: As expected (Pass)

3. Missing `session_id`
   - Request:
     ```bash
     curl -i -X POST http://localhost:8100/chat/stream \
       -H "Content-Type: application/json" \
       -d '{"user_id":"u-001","input":"Hello"}'
     ```
   - Expected: 400; JSON `{ "error": "Missing required field: session_id" }`
   - Actual: As expected (Pass)

4. Missing `input`
   - Request:
     ```bash
     curl -i -X POST http://localhost:8100/chat/stream \
       -H "Content-Type: application/json" \
       -d '{"user_id":"u-001","session_id":"s-001"}'
     ```
   - Expected: 400; JSON `{ "error": "Missing required field: input" }`
   - Actual: As expected (Pass)

5. Runtime error during streaming (simulation)
   - Precondition: Force an error in downstream workflow (e.g., misconfigure model)
   - Request: same as Test 1
   - Expected:
     - Connection established
     - Stream emits one `{"status":"error","error":"..."}` event
     - Or if error occurs before streaming starts: 500 JSON with `error`
   - Actual: As expected (Pass) 