
# Repo Rules

This repo is copied from the last Capstone team’s work.  
You are free to **edit, extend, or refactor** the code in any way as needed.

## Guidelines

- **Keep code clean**: follow a consistent style, add comments for tricky parts.  
- **Commit clearly**: write short but descriptive commit messages.  
- **Don’t break things**: test your changes before pushing.  
- **Update docs**: if you change setup steps or major features, update the README.  
- **Work together**: use branches if needed, but PRs are optional. Just keep changes visible to the team.

---
# Virtual Tutor System

This project is an intelligent digital human mentor system that combines digital human technology, speech synthesis, speech recognition, large language models, and knowledge retrieval functionalities. By integrating multiple advanced technological components, the system achieves real-time conversation, question answering, and learning guidance capabilities.

## Project Structure

The project consists of the following main modules:

- **Frontend Interface** (`frontend/`): React-based user interaction interface
- **Backend Service** (`backend/`): Flask backend service for user authentication, session management, etc.
- **Lip-Sync Module** (`lip-sync/`): Implements real-time digital human audio-video synchronized conversations
- **Text-to-Speech Module** (`tts/`): Service for converting text to speech
- **Large Language Model** (`llm/`): Intelligent dialogue system based on LangGraph and Ollama
- **Knowledge Retrieval System** (`rag/`): Vector database-based knowledge retrieval system

## Core Features

### 1. Real-time Interactive Digital Human

- **Multiple Avatar Models**: Support for MuseTalk-based digital human models with customizable appearances
- **Concurrent Multi-User Support**: Avatar Manager handles multiple simultaneous users with isolated avatar instances
- **Auto-Start Mechanism**: Automatically launches avatar instances when users connect via WebRTC
- **WebRTC Real-time Streaming**: Low-latency video/audio streaming with ICE candidate gathering
- **Multi-Worker Safe Architecture**: Redis-based state synchronization across Gunicorn workers
- **Dynamic Port Allocation**: Automatic port assignment starting from base port 8615
- **Voice Cloning & TTS Integration**: Support for multiple TTS engines (Edge-TTS, Tacotron, SoVITS, CosyVoice)
- **Streaming TTS Forwarding**: Real-time text-to-speech with incremental sentence delivery (5-word batches)
- **Action Choreography**: Custom idle animations when avatar is not speaking
- **Session Management**: WebRTC session tracking with Redis persistence

### 2. Intelligent Dialogue System

- **Streaming Chat Interface**: Server-Sent Events (SSE) for real-time word-by-word text display
- **Intelligent Query Classification**: Automatically determines whether queries need RAG retrieval, web search, or direct answers
- **Multi-Source Retrieval**: Integration with Milvus vector database for personal and public knowledge bases
- **External Web Search**: Uses Tavily Search API for real-time information
- **Content Safety**: Built-in content filtering mechanisms to filter inappropriate content
- **Low-Latency Response**: Optimized workflow with ~0.8s Time-To-First-Token (TTFT)
- **Session Persistence**: SQLite-based conversation history with user/assistant message tracking
- **Model Management**: Dynamic switching between different Ollama models
- **Parallel TTS Integration**: Simultaneous frontend streaming and avatar TTS forwarding

### 3. Backend Service Architecture

- **Multi-Worker Gunicorn**: 4 sync workers with Redis-based state sharing
- **JWT Authentication**: Secure user authentication with role-based access control (student/teacher/admin)
- **RESTful API Design**: Clean endpoint structure with Blueprint organization
- **File Upload Management**: Support for audio, image, and document uploads with type validation
- **Avatar Session Management**: Redis Hash-based user-to-avatar port mapping
- **Health Check Endpoints**: Service status monitoring for LLM, RAG, and avatar components
- **CORS Support**: Cross-origin resource sharing for frontend integration
- **Async-Safe Operations**: Thread locks and Redis atomicity for concurrent requests

### 4. Frontend User Interface

- **Modern React Architecture**: React 19.1.0 with functional components and hooks
- **Real-time WebRTC Integration**: In-browser video avatar display with connection management
- **Tab Lock Mechanism**: Prevents multi-tab conflicts when connecting to avatar instances
- **Streaming Chat Display**: Word-by-word message rendering with typing indicators
- **Avatar Selection**: Dynamic avatar model picker with preview images
- **Session History**: Conversation list with timestamps and favorites
- **File Upload Interface**: Drag-and-drop support for documents with progress tracking
- **Responsive Design**: Mobile-friendly layout with adaptive breakpoints
- **Auto-reconnect Logic**: Handles network interruptions with graceful fallback

### 5. Centralized Port Configuration

- **Unified Configuration**: Single `ports_config.py` file controls all service ports
- **Auto-Generated Frontend Config**: Python script generates JavaScript config from ports_config.py
- **One-Command Port Updates**: Modify ports once, regenerate config, restart services
- **Helper Functions**: `get_backend_url()`, `get_llm_url()`, `get_avatar_manager_url()` utilities
- **Environment Variable Override**: Support for REACT_APP_API_BASE_URL custom endpoints

## Key Technical Implementations

### 1. Multi-User Avatar Isolation

**Problem**: How to serve multiple users simultaneously without avatar instance conflicts?

**Solution**: 
- Each user gets a unique avatar instance: `{avatar_name}_user_{user_id}`
- Avatar Manager assigns ports dynamically starting from 8615
- Redis Hash stores user → port mappings for multi-worker access
- Backend WebRTC proxy routes traffic based on user authentication

```python
# Example: User 1 connects to avatar "test_yongen"
instance_id = "test_yongen_user_1"
assigned_port = 8615
redis.hset('avatar:user_mappings', '1', json.dumps({
    'avatar_id': 'test_yongen',
    'port': 8615,
    'instance_id': instance_id
}))
```

### 2. Streaming Chat with Parallel TTS

**Problem**: How to display text in real-time while also feeding text to avatar TTS?

**Solution**: Server-Sent Events (SSE) with dual output streams

```python
# Backend forwards LLM chunks to frontend AND avatar
for chunk in llm_response.iter_lines():
    # 1. Send to frontend for display
    yield f"data: {chunk}\n\n"
    
    # 2. Accumulate and forward to avatar TTS every 5 words
    buffer += chunk_text
    if len(buffer.split()) >= 5:
        requests.post(f"http://localhost:{avatar_port}/human", 
                     json={"text": buffer, "sessionid": rtc_session_id})
        buffer = ""
```

**Result**: Text appears instantly on screen while avatar speaks with <1s delay

### 3. Multi-Worker State Consistency

**Problem**: Gunicorn's 4 workers have separate memory spaces - how to share avatar mappings?

**Solution**: Redis-first read pattern

```python
def get_user_port(user_id):
    # ✅ Always read from Redis first (shared across workers)
    user_info = redis.hget('avatar:user_mappings', str(user_id))
    if user_info:
        return json.loads(user_info)['port']
    
    # ❌ Don't rely on local memory (worker-specific)
    return self.user_avatar_map.get(str(user_id))
```

### 4. Auto-Start Avatar on Play

**Problem**: Users shouldn't manually start avatars before connecting

**Solution**: Frontend pre-flight check before WebRTC connection

```javascript
// Before establishing WebRTC, ensure avatar is running
const startResponse = await fetch(`${config.BACKEND_URL}/api/avatar/start`, {
    method: 'POST',
    body: new URLSearchParams({avatar_name: selectedAvatar})
});

if (startResponse.is_new_instance) {
    await sleep(2000); // Give new instance time to initialize
}

// Now safe to connect WebRTC
await startWebRTCConnection();
```

### 5. Centralized Port Configuration

**Problem**: Ports scattered across 20+ files - nightmare to change

**Solution**: Single source of truth with auto-generation

```python
# ports_config.py - edit once
BACKEND_PORT = 8203
AVATAR_BASE_PORT = 8615

# Generate frontend config automatically
$ python scripts/generate_frontend_config.py
✅ Generated frontend/src/config.js
   BACKEND_PORT: 8203
   AVATAR_BASE_PORT: 8615
```

All backend services import from `ports_config.py`, frontend reads generated config.

## Installation and Running

This project is developed in a modular fashion, with each component being independent and interacting with others through network APIs. Each module can be installed and run independently, without depending on other parts of the system. This design provides high flexibility and scalability, facilitating deployment and maintenance.

### Quick Start Guide

**Prerequisites**: 
- NVIDIA GPU with 40GB+ VRAM
- Python 3.10+, Node.js 16+, Redis, Ollama

**Start All Services**:
```bash
# 1. Start Redis
redis-server &

# 2. Start LLM Service
cd llm && gunicorn --config gunicorn_config.py "api_interface_optimized:app" &

# 3. Start RAG Service  
cd rag && python app.py &

# 4. Start Avatar Manager
cd avatar-manager && python manager.py &

# 5. Start Backend
cd backend && gunicorn --config gunicorn_config.py "app:create_app()" &

# 6. Start Frontend
cd frontend && npm start
```

**Access**: Open browser to `http://localhost:3000`

**Full Instructions**: See individual module READMEs for detailed setup

### Deployment Note: Why Docker is Not Used

This project does not use Docker containerization for deployment, primarily based on the following considerations:

1. **High Hardware Resource Requirements**: The system involves local deployment of large language models (LLMs) and video generation components, requiring high GPU resources (approximately 40GB of video memory), exceeding the hardware configuration of most single GPU servers. Packaging Docker images within Docker would lead to nested Docker issues, including GPU mapping conflicts, driver compatibility problems, etc.

2. **Explicit Client Request**: The project client explicitly stated they did not want Docker deployment, mainly considering the system's future ease of development and integration, especially within the client's existing infrastructure. While Docker is convenient for packaging environments, it can restrict flexible modifications to underlying components in some research projects.

3. **Official Course Coordinator Approval**: Based on the above reasons, course coordinator Dr. Basem Suleman has officially approved the use of detailed installation and deployment documentation instead of Docker image deployment, and has explicitly stated that this method can be considered equivalent to meeting deployment requirements.

### Module Installation Instructions

For detailed installation and running steps for each module, please refer to the following README documents:

- **Backend Service**: [backend/README.md](./backend/README.md)
- **Lip-Sync Module (Avatar)**: [lip-sync/README.md](./lip-sync/README.md)
- **Avatar Manager**: [avatar-manager/README.md](./avatar-manager/README.md)
- **Text-to-Speech Module**: [tts/README.md](./tts/README.md)
- **Large Language Model**: [llm/README.md](./llm/README.md)
- **Knowledge Retrieval System**: [rag/README.md](./rag/README.md)
- **Frontend Interface**: [frontend/README.md](./frontend/README.md)

### Port Configuration Guide

All service ports are centrally managed in `ports_config.py`. To change ports:

1. **Edit `ports_config.py`**: Modify the desired port number
2. **Regenerate Frontend Config**: Run `python scripts/generate_frontend_config.py`
3. **Restart Services**: Restart affected services to apply changes

For detailed instructions, see [PORT_CONFIG_GUIDE.md](./PORT_CONFIG_GUIDE.md)

**Default Ports**:
- Frontend: 3000
- Backend: 8203  
- LLM Service: 8611
- RAG Service: 8602
- Avatar Manager: 8607
- Avatar Instances: 8615+
- TTS Services: 8604-8609
- Redis: 6379

## System Architecture

The system adopts a microservice architecture with service isolation and API-based communication:

### Service Communication Flow

```
┌─────────────┐
│   Frontend  │ (React, Port 3000)
│   (Browser) │
└──────┬──────┘
       │ HTTP/SSE/WebRTC
       ↓
┌─────────────────────────────────────────────────┐
│           Backend Service (Port 8203)            │
│  ┌──────────────────────────────────────────┐  │
│  │  Flask + Gunicorn (4 Workers)            │  │
│  │  • JWT Authentication                     │  │
│  │  • Session Management (SQLite)           │  │
│  │  • File Upload Handler                   │  │
│  │  • WebRTC Proxy                          │  │
│  │  • Avatar Session Manager (Redis)        │  │
│  └──────────────────────────────────────────┘  │
└────┬─────────┬─────────┬────────┬──────────────┘
     │         │         │        │
     │         │         │        └─────→ Redis (Port 6379)
     │         │         │                 • User sessions
     │         │         │                 • Avatar mappings
     │         │         │                 • WebRTC sessions
     │         │         │
     ↓         ↓         ↓                 
┌─────────┐ ┌───────┐ ┌──────────────────────────┐
│   LLM   │ │  RAG  │ │   Avatar Manager         │
│ Service │ │Service│ │   (Port 8607)            │
└─────────┘ └───────┘ │  • Instance lifecycle    │
                      │  • Port allocation       │
                      │  • GPU assignment        │
                      └────────┬─────────────────┘
                               │ Spawns
                               ↓
                      ┌─────────────────────┐
                      │  Avatar Instances    │
                      │  (Ports 8615+)       │
                      │  • MuseTalk models   │
                      │  • WebRTC endpoints  │
                      │  • TTS integration   │
                      └──────────┬───────────┘
                                 │
                                 ↓
                      ┌─────────────────────┐
                      │   TTS Services       │
                      │  • Edge-TTS (8604)  │
                      │  • Tacotron (8605)  │
                      │  • SoVITS (8608)    │
                      │  • CosyVoice (8609) │
                      └─────────────────────┘
```

### Key Architecture Features

1. **Multi-Worker Backend**: 4 Gunicorn workers with Redis for state synchronization
2. **WebRTC Proxy Pattern**: Backend routes WebRTC traffic to user-specific avatar ports
3. **Avatar Instance Pooling**: Avatar Manager maintains pool of avatar instances per user
4. **Streaming Architecture**: SSE for chat responses, incremental TTS forwarding
5. **Redis-Based Coordination**: Centralized state store for multi-worker environments
6. **Port Management**: Centralized `ports_config.py` for all service endpoints

## Project Documentation

Detailed project documentation is located in the `doc/` folder, including the following important documents:

- **User Manual**: Provides complete system usage guidelines, including operation methods for each functional module, interface explanations, and FAQs
- **Technical Documentation**: Details the technical implementation specifics, architecture design, data flow, and algorithm explanations for each module
- **API Documentation**: Provides detailed explanations of all available system APIs, including interface definitions, parameter descriptions, return values, and example usage
- **Test Documentation**: Contains comprehensive test cases, test methods, and result analyses for all available system APIs, ensuring stability and interoperability of system modules
- **System Integration Test Documentation**: Detailed records of functional testing processes and results after system integration, including cross-module interaction tests, end-to-end user scenario tests, performance and load tests, and edge case handling tests, ensuring the entire system works properly in an integrated environment

These documents provide comprehensive reference materials for users with different needs, whether they are regular users, developers, or system administrators.

## Hardware Requirements and Project Completeness

Complete deployment of this project requires an NVIDIA GPU with 48GB or more video memory, primarily due to the high computational demands of large language models and digital human generation modules. If you cannot provide hardware that meets these requirements, you can evaluate the project's completeness and functionality through the following methods:

1. **Reference Test Documentation**: The test documentation in the `doc/` directory provides detailed records of testing processes, results, and performance data for all functional modules
2. **Watch Demo Recordings**: Project presentation recordings demonstrate the complete operation process and actual performance of various functions
3. **Modular Deployment**: Based on your hardware conditions, you can selectively deploy certain low-resource modules for testing

We provide comprehensive documentation and test results to ensure that even with limited hardware conditions, you can fully understand and evaluate the system's functionality and performance.

## Contributors

- UNSW CSE COMP9900 Project Group
- Team: H16CBREAD

## Team Members

| Student ID | Name | Email | Role |
| --- | --- | --- | --- |
| Z5501890 | Yuntao Xu | z5501890@ad.unsw.edu.au | Scrum Master |
| Z5462945 | Chengxin Li | z5462945@ad.unsw.edu.au | Product Owner |
| Z5526892 | Xinghua Wu | z5526892@ad.unsw.edu.au | Team Member |
| Z5510221 | Xiao Liu | z5510221@ad.unsw.edu.au | Team Member |
| Z5472591 | Bowen Lu | z5472591@ad.unsw.edu.au | Team Member |
| Z5473495 | Jialu Yu | z5473495@ad.unsw.edu.au | Team Member |

## References

### Text-to-Speech (TTS) Module References
- **CosyVoice**: [https://github.com/FunAudioLLM/CosyVoice](https://github.com/FunAudioLLM/CosyVoice)
- **SoVITS**: [https://github.com/RVC-Boss/GPT-SoVITS](https://github.com/RVC-Boss/GPT)
- **Tacotron2**: [https://pytorch.org/hub/nvidia_deeplearningexamples_tacotron2/](https://pytorch.org/hub/nvidia_deeplearningexamples_tacotron2/)
- **Edge-TTS**: [https://github.com/rany2/edge-tts](https://github.com/rany2/edge-tts)

### Lip-Sync Module References
- **MuseTalk**: [https://github.com/TMElyralab/MuseTalk](https://github.com/TMElyralab/MuseTalk)
- **LiveTalking**: [https://github.com/lipku/LiveTalking](https://github.com/lipku/LiveTalking)
