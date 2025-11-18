    %% =========================
    %% llm/ folder only
    %% =========================
    subgraph LLM["llm/ folder"]
        
        %% ---------- API layer ----------
        subgraph API["API layer"]
            API_orig[api_interface.py\nOriginal LLM API\n/ chat/stream, /health, /activate_model]
            API_opt[api_interface_optimized.py\nOptimized LLM API\n/ chat/stream, /health, /stats, /benchmark]
            Gunicorn[gunicorn_config.py\nstart_production.sh\n(Gunicorn entry)]
        end

        %% ---------- Workflow layer ----------
        subgraph WF["Workflow layer (LangGraph)"]
            WF_orig[ai_assistant_final.py\nOriginal graph\nRAG + web search + guardrails\n+ shared helpers (get_llm,\nquery_milvus_api, guardrail_check)]
            WF_opt[ai_assistant_optimized.py\nOptimized graph\nfast rewrite + parallel classify+RAG\n+ optional Redis cache]
            CP_orig[(checkpoints.db)]
            CP_opt[(checkpoints_optimized.db)]
        end

        %% ---------- RAG helpers ----------
        subgraph RAG["RAG / Milvus helpers"]
            MilvusCfg[milvus_config.py\nMilvus base URL, endpoints, k-values]
            MilvusClient[milvus_api_client.py\nHTTP client + CLI test]
        end

        %% ---------- Test scripts ----------
        subgraph Tests["Local test & benchmark scripts"]
            T_simple[test_simple_api.py\nbasic SSE check]
            T_current[test_current.py\nauto-detect running service\n& measure TTFT]
            T_latency[test_latency_optimization.py\nsingle-endpoint latency test]
            T_compare[compare_latency.py\noriginal vs optimized\nlatency comparison]
            T_quick[quick_test.py\n8610 vs 8611 quick check]
            T_safe[test_safeguard.py\nsafeguard logging E2E test]
        end

        %% ---------- Switch scripts ----------
        subgraph Switch["Switch scripts (used by whole project)"]
            Sw_opt[switch_to_optimized.sh\nswitch backend → optimized LLM\nand start optimized service]
            Sw_orig[switch_to_original.sh\nswitch backend → original LLM\nand restore original service]
        end

    end

    %% =========================
    %% Relationships inside llm/
    %% =========================
    API_orig --> WF_orig
    API_opt --> WF_opt
    Gunicorn --> API_opt

    WF_orig --> CP_orig
    WF_opt --> CP_opt

    WF_orig --> MilvusClient
    WF_opt --> MilvusClient
    MilvusClient --> MilvusCfg

    %% Optimized workflow reuses helpers from original workflow
    WF_opt --> WF_orig

    %% Tests hit the HTTP APIs
    T_simple --> API_orig
    T_current --> API_orig
    T_current --> API_opt
    T_latency --> API_opt
    T_compare --> API_orig
    T_compare --> API_opt
    T_quick --> API_orig
    T_quick --> API_opt
    T_safe --> API_orig

    %% Switch scripts affect which API the main backend uses
    Sw_opt -. manage & start .-> API_opt
    Sw_orig -. manage & start .-> API_orig
