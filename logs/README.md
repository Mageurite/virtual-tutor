# System Logs Directory

This directory contains runtime logs for all Virtual Tutor System services.

---

## 📁 Log Files Overview

All system service logs are stored in this directory:

| Log File | Service | Port | Description |
|----------|---------|------|-------------|
| `backend.log` | Backend API | 8203 | Main API server logs |
| `rag.log` | RAG Service | 8602 | Knowledge base retrieval logs |
| `llm.log` | LLM Service | 8611 | AI conversation generation logs |
| `ollama.log` | Ollama | 11434 | LLM inference engine logs |
| `edge_tts.log` | Edge TTS | 8604 | Text-to-speech service logs |
| `avatar_manager.log` | Avatar Manager | 8607 | Avatar orchestration logs |
| `live_server.log` | Avatar Config | 8610 | Avatar configuration service logs |
| `frontend.log` | Frontend | 3000 | React application logs |

---

## 📖 Viewing Logs

### Watch Individual Service Logs (Real-time)

```bash
# Backend API logs
tail -f logs/backend.log

# RAG service logs
tail -f logs/rag.log

# LLM service logs
tail -f logs/llm.log

# Ollama inference logs
tail -f logs/ollama.log

# TTS service logs
tail -f logs/edge_tts.log

# Avatar Manager logs
tail -f logs/avatar_manager.log

# Frontend logs
tail -f logs/frontend.log
```

### Watch All Logs (Real-time)

```bash
tail -f logs/*.log
```

### View Last 100 Lines

```bash
tail -100 logs/backend.log
```

### Search for Errors

```bash
# Search all logs for errors
grep -i "error" logs/*.log

# Search specific service for errors
grep -i "error" logs/backend.log

# Search for warnings and errors
grep -iE "warning|error" logs/*.log

# Show errors with context (3 lines before/after)
grep -i "error" -C 3 logs/backend.log
```

---

## 🧹 Log Maintenance

### Clear All Logs

```bash
# Remove all log files
rm logs/*.log

# Or use truncate to clear without deleting
truncate -s 0 logs/*.log
```

### Clear Individual Log

```bash
rm logs/backend.log
```

### Backup Before Clearing

```bash
# Create timestamped backup
tar -czf logs_backup_$(date +%Y%m%d_%H%M%S).tar.gz logs/*.log

# Then clear logs
rm logs/*.log
```

---

## 🔍 Log Analysis

### Check Log File Sizes

```bash
ls -lh logs/
```

### Count Errors

```bash
# Count errors in backend log
grep -c "ERROR" logs/backend.log

# Count errors across all logs
grep -c "ERROR" logs/*.log
```

### View Recent Errors

```bash
# Last 20 errors from all logs
grep -i "error" logs/*.log | tail -20

# Errors from the last hour
find logs/ -name "*.log" -mmin -60 -exec grep -i "error" {} +
```

---

## 📝 Important Notes

1. **Automatic Creation**: Log files are automatically created when running `./scripts/start_all.sh`
2. **No Auto-Cleanup**: Logs are not automatically cleared - manual cleanup required
3. **Fixed Location**: All logs are stored in project's `logs/` directory
4. **Real-time Writing**: Services continuously write to logs while running
5. **Disk Space**: Monitor log file sizes to prevent disk space issues
6. **Git Ignored**: Log files are in `.gitignore`, only `.gitkeep` is tracked

---

## 🆘 Troubleshooting

### Q: Log files don't exist?

**A:** Ensure services are started:
```bash
./scripts/start_all.sh
```

### Q: Logs are too large?

**A:** Clear old logs:
```bash
rm logs/*.log
```

### Q: Logs not updating?

**A:** Check if services are running:
```bash
ps aux | grep python
```

---

**Last Updated**: November 24, 2025
