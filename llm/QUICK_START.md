# Quick Start Guide

This guide will help you get the RAG AI Assistant up and running in minutes.

## Prerequisites

Before starting, ensure you have:

- **Python 3.8+** installed
- **Git** for cloning the repository
- **Ollama** installed and running
- **Internet connection** for downloading models and dependencies

## Step 1: Clone and Setup

```bash
# Clone the repository
git clone <repository-url>
cd capstone-project-25t2-9900-h16c-bread1

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Step 2: Install Ollama

### macOS/Linux
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

### Windows
Download from [https://ollama.ai/download](https://ollama.ai/download)

### Start Ollama
```bash
ollama serve
```

## Step 3: Download Models

```bash
# Download the default model
ollama pull mistral-nemo:12b-instruct-2407-fp16

# Download alternative model (optional)
ollama pull llama3.1:8b-instruct-q4_K_M
```

## Step 4: Set Environment Variables

```bash
# Set your Tavily API key (get one from https://tavily.com)
export TAVILY_API_KEY="your_tavily_api_key_here"

# Optional: Configure Milvus API (if different from default)
export MILVUS_API_BASE_URL="http://localhost:9090"
```

## Step 5: Start the API Server

```bash
# Start the Flask API server
python rag/api_interface.py
```

You should see output like:
```
 * Serving Flask app 'api_interface'
 * Debug mode: on
 * Running on http://0.0.0.0:8100
```

## Step 6: Test the System

### Option 1: Use the Test Script
```bash
# In a new terminal
python rag/test_simple_api.py
```

### Option 2: Use curl
```bash
curl -X POST http://localhost:8100/chat/stream \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test_user",
    "session_id": "test_session",
    "input": "What is the TCP/IP model?"
  }'
```

### Option 3: Use the Web Interface
Open your browser and go to `http://localhost:8100`

## Step 7: Verify Everything is Working

### Health Check
```bash
curl http://localhost:8100/health
```
Expected response:
```json
{"status": "healthy", "timestamp": "2024-01-01T00:00:00"}
```

### Model Activation
```bash
curl -X POST http://localhost:8100/activate_model \
  -H "Content-Type: application/json" \
  -d '{"model": "mistral-nemo:12b-instruct-2407-fp16"}'
```

## Troubleshooting

### Common Issues

#### 1. Ollama Connection Error
```
Error: Connection to Ollama failed
```
**Solution**: Ensure Ollama is running:
```bash
ollama serve
```

#### 2. Model Not Found
```
Error: Model not found
```
**Solution**: Download the required model:
```bash
ollama pull mistral-nemo:12b-instruct-2407-fp16
```

#### 3. Tavily API Error
```
Error: Tavily API key not found
```
**Solution**: Set the environment variable:
```bash
export TAVILY_API_KEY="your_api_key"
```

#### 4. Port Already in Use
```
Error: Address already in use
```
**Solution**: Change the port in `api_interface.py`:
```python
app.run(debug=True, host='0.0.0.0', port=8101)  # Change port number
```

#### 5. Milvus API Connection Error
```
Error: Milvus API connection failed
```
**Solution**: Ensure Milvus service is running or update the URL:
```bash
export MILVUS_API_BASE_URL="http://your-milvus-server:9090"
```

### Performance Tips

1. **Use SSD Storage**: For better model loading performance
2. **Adequate RAM**: At least 8GB RAM for smooth operation
3. **GPU Acceleration**: Install CUDA for faster inference (optional)
4. **Model Selection**: Use smaller models for faster responses

### Development Tips

1. **Enable Debug Mode**: Already enabled in the code
2. **Check Logs**: Monitor console output for detailed information
3. **Use Virtual Environment**: Isolate dependencies
4. **Test Incrementally**: Test each component separately

## Next Steps

Once the basic setup is working:

1. **Explore the API**: Try different types of queries
2. **Customize Configuration**: Modify settings in `milvus_config.py`
3. **Add Your Data**: Integrate with your own Milvus knowledge base
4. **Extend Functionality**: Add new workflow nodes or endpoints

## Support

If you encounter issues:

1. Check the troubleshooting section above
2. Review the logs for error messages
3. Verify all prerequisites are met
4. Check the full documentation in `README.md` and `API_DOCUMENTATION.md`

## Quick Commands Reference

```bash
# Start services
ollama serve
python rag/api_interface.py

# Test system
python rag/test_simple_api.py
curl http://localhost:8100/health

# Switch models
curl -X POST http://localhost:8100/activate_model \
  -H "Content-Type: application/json" \
  -d '{"model": "llama3.1:8b-instruct-q4_K_M"}'

# Chat example
curl -X POST http://localhost:8100/chat/stream \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user", "session_id": "session", "input": "Hello"}'
``` 