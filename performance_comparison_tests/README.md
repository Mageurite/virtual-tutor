# Performance Comparison Tests

This folder contains all tests and benchmarks for comparing optimized vs unoptimized performance.

## TTS Performance Tests

### quick_tts_demo.py
Fast TTS performance comparison demo (async streaming vs synchronous)
- Shows latency improvements
- Visual comparison of first-byte latency
- Demonstrates ~95% latency reduction

**Usage:**
```bash
python quick_tts_demo.py
```

## LLM Performance Tests

### compare_latency.py
Complete LLM latency comparison tool
- Compares original vs optimized LLM service
- Tests multiple scenarios
- Detailed performance metrics

### test_latency_optimization.py
LLM optimization test script
- Compares original and optimized versions
- Performance difference analysis

### quick_test.py
Quick LLM test script
- Fast smoke test for LLM service
- Basic functionality verification

## Concurrency Tests

### test_concurrent_chat.py
Real chat concurrency test
- Tests concurrent user chat capabilities
- Simulates multiple users

### test_real_user_concurrency.py
Real user concurrency simulation
- Realistic user behavior simulation
- Multi-user concurrent access test

### backend_test_concurrency.py
Backend concurrency test
- Tests backend service concurrent processing
- Load testing

### avatar_demo_concurrent.py
Avatar concurrent demo
- Tests concurrent avatar instances
- Multi-user avatar support

## End-to-End Latency Tests

### test_e2e_latency.py
End-to-end latency test
- Complete system latency measurement
- From request to response

### test_service_latency.py
Service latency test
- Individual service latency measurement
- Component-level performance

### test_avatar_video_latency.py
Avatar video latency test
- Video generation latency
- Avatar response time

### test_real_video_latency.py
Real video latency test
- Actual video playback latency
- User-perceived delay

## Simple Tests

### test_latency_simple.py
Simple latency test
- Basic latency measurement
- Quick verification

### batch_test.py
Batch testing script
- Run multiple tests in sequence
- Automated test execution

### run_quick_test.py
Quick test runner
- Fast test execution
- Basic health check

## Utilities

### get_jwt_token.py
JWT token utility
- Get authentication tokens for testing
- Token management

## Output

Test results are stored in the `output/` directory.

## Notes

- All tests use the optimized implementations by default
- Original versions are preserved for comparison
- Tests are non-destructive and safe to run
