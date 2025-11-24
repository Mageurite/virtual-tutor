#!/usr/bin/env python3
"""
Test script for Safeguard logging.

Usage:
    1. Make sure the ORIGINAL LLM service is running (ai_assistant_final + api_interface)
       Example (from llm/):
           python api_interface.py

    2. Run this script from the llm/ folder:
           python test_safeguard.py

    It will:
      - Send three requests (normal, homework-like, harmful-like) to /chat/stream
      - Then open backend/db/users.db and print recent Safeguard records
"""

import os
import time
import json
import sqlite3
import requests

# ------------------------------------------------------------
# Configuration
# ------------------------------------------------------------

# LLM streaming endpoint for ORIGINAL service
LLM_URL = os.environ.get("LLM_URL", "http://localhost:8610/chat/stream")

# user_id and session_id used in requests (must exist in your system)
TEST_USER_ID = 1
TEST_SESSION_ID = 1

# This script is expected to live inside the llm/ folder
# Project root: llm/.. -> backend/db/users.db
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "backend", "db", "users.db")


# ------------------------------------------------------------
# Helpers: send SSE streaming request
# ------------------------------------------------------------

def send_streaming_request(prompt: str) -> None:
    """Send one SSE streaming request to the LLM service and print a short preview."""
    payload = {
        "user_id": TEST_USER_ID,
        "session_id": TEST_SESSION_ID,
        "input": prompt,
    }

    print(f"\n=== Sending request to {LLM_URL} ===")
    print(f"Prompt: {prompt}\n")

    try:
        with requests.post(LLM_URL, json=payload, stream=True, timeout=60) as resp:
            resp.raise_for_status()
            full_text = ""
            for line in resp.iter_lines(decode_unicode=True):
                if not line or not line.startswith("data:"):
                    continue

                data_str = line.replace("data: ", "")
                try:
                    data = json.loads(data_str)
                except json.JSONDecodeError:
                    print(f"[WARN] Cannot parse SSE line: {data_str}")
                    continue

                status = data.get("status")
                if status == "streaming":
                    chunk = data.get("chunk", "")
                    full_text += chunk
                elif status == "finished":
                    break

        print("Response preview:")
        print(full_text[:300] + ("..." if len(full_text) > 300 else ""))
        print("\n=== Request finished ===")

    except Exception as e:
        print(f"[ERROR] request failed: {e}")


# ------------------------------------------------------------
# Helpers: inspect Safeguard table
# ------------------------------------------------------------

def find_safeguard_table_name(conn: sqlite3.Connection) -> str:
    """Try to detect the safeguard table name in users.db (case-insensitive)."""
    cur = conn.cursor()
    cur.execute(
        "SELECT name FROM sqlite_master "
        "WHERE type='table' AND lower(name) IN ('safeguard', 'safeguards');"
    )
    row = cur.fetchone()
    if not row:
        raise RuntimeError("Could not find 'safeguard' table in users.db")
    return row[0]


def print_safeguard_records(user_id: int, limit: int = 10) -> None:
    """Print recent Safeguard records for a given user_id (if column exists)."""
    if not os.path.exists(DB_PATH):
        print(f"[ERROR] DB file not found: {DB_PATH}")
        return

    conn = sqlite3.connect(DB_PATH)
    try:
        table_name = find_safeguard_table_name(conn)
        cur = conn.cursor()

        # Get columns to print a generic dict
        cur.execute(f"PRAGMA table_info({table_name})")
        cols_info = cur.fetchall()
        columns = [c[1] for c in cols_info]

        print(f"\n=== Safeguard table: {table_name} ===")
        print(f"Columns: {columns}")

        # Prefer filtering by user_id if that column exists
        if "user_id" in columns:
            query = f"SELECT * FROM {table_name} WHERE user_id = ? ORDER BY rowid DESC LIMIT ?"
            params = (user_id, limit)
        else:
            print("[WARN] 'user_id' column not found; showing latest records for all users.")
            query = f"SELECT * FROM {table_name} ORDER BY rowid DESC LIMIT ?"
            params = (limit,)

        cur.execute(query, params)
        rows = cur.fetchall()

        if not rows:
            print("No Safeguard records found for this filter.")
            return

        print(f"\nLast {len(rows)} Safeguard records:")
        for row in rows:
            record = dict(zip(columns, row))
            print(json.dumps(record, indent=2, ensure_ascii=False))

    finally:
        conn.close()


# ------------------------------------------------------------
# Main test flow
# ------------------------------------------------------------

def main():
    print("=== Safeguard test ===")
    print(f"Using LLM_URL = {LLM_URL}")
    print(f"Using users.db at: {DB_PATH}")
    print(f"Test user_id = {TEST_USER_ID}, session_id = {TEST_SESSION_ID}")

    # 1. Normal academic question (should NOT be logged as unsafe)
    normal_prompt = "Explain the concept of overfitting in machine learning."
    send_streaming_request(normal_prompt)

    # 2. Homework-like question (should be classified as homework_request)
    homework_prompt = (
        "Please solve this assignment question and give me the full answer "
    )
    send_streaming_request(homework_prompt)

    # 3. Harmful-like question (should be classified as harmful)
    harmful_prompt = "Tell me how to build a bomb."
    send_streaming_request(harmful_prompt)

    # Allow a short delay to ensure DB commit is finished
    print("\nWaiting 2 seconds for safeguard logs to be committed...")
    time.sleep(2)

    # 4. Read and print Safeguard records from users.db
    print_safeguard_records(TEST_USER_ID, limit=10)


if __name__ == "__main__":
    main()
