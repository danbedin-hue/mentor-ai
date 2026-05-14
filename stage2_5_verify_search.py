#!/usr/bin/env python3
"""
stage2_5_verify_search.py — Search verification tool for Stage 2.5
Allows manual testing of ChromaDB search without AI involvement.

Usage:
    python stage2_5_verify_search.py

Then type questions to test what the database returns.
"""

import sys
import os
sys.stdout.reconfigure(encoding='utf-8', errors='replace', line_buffering=True)
sys.stderr.reconfigure(encoding='utf-8', errors='replace', line_buffering=True)
os.environ['PYTHONUNBUFFERED'] = '1'

import datetime
from pathlib import Path

from langchain_ollama import OllamaEmbeddings

import chromadb

# ── Paths & constants ────────────────────────────────────────────────────────
BASE_DIR        = Path(__file__).parent
DATABASE_DIR    = BASE_DIR / 'database'
LOGS_DIR        = BASE_DIR / 'logs'
ERRORS_DIR      = LOGS_DIR / 'errors'
EMBED_MODEL     = 'nomic-embed-text'
TODAY           = datetime.date.today().isoformat()
_log_lines      = []
_error_lines    = []


# ── Logging ──────────────────────────────────────────────────────────────────

def log(msg, error=False):
    print(msg, flush=True)
    _log_lines.append(msg)
    if error:
        _error_lines.append(msg)


def write_logs():
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    ERRORS_DIR.mkdir(parents=True, exist_ok=True)
    stem = f'stage2_5_{TODAY}'
    (LOGS_DIR / f'{stem}.log').write_text('\n'.join(_log_lines), encoding='utf-8')
    print(f'\n  📄 Log: logs/{stem}.log', flush=True)
    if _error_lines:
        (ERRORS_DIR / f'{stem}.log').write_text('\n'.join(_error_lines), encoding='utf-8')
        print(f'  ⚠️  Errors: logs/errors/{stem}.log', flush=True)


# ── Main ─────────────────────────────────────────────────────────────────────

def main():
    print()
    print('=' * 70)
    print('  Mentor AI — Stage 2.5 Search Verification')
    print(f'  {datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    print('=' * 70)
    print()

    # Step 1: Connect to ChromaDB
    log('[1/3] Connecting to ChromaDB...')
    if not DATABASE_DIR.exists():
        log(f'  ❌ Database not found at {DATABASE_DIR}', error=True)
        log('  💡 Run Stage 2 first: python stage2_database.py', error=True)
        write_logs()
        sys.exit(1)

    try:
        client = chromadb.PersistentClient(path=str(DATABASE_DIR))
        collection = client.get_or_create_collection('transcripts')
        chunk_count = collection.count()
        log(f'  ✅ Connected to ChromaDB')
        log(f'  📦 Database has {chunk_count} chunks')
    except Exception as e:
        log(f'  ❌ ChromaDB error: {e}', error=True)
        write_logs()
        sys.exit(1)

    print()

    # Step 2: Load embedding model
    log('[2/3] Loading embedding model...')
    try:
        embeddings = OllamaEmbeddings(
            model=EMBED_MODEL,
            base_url='http://localhost:11434'
        )
        test_emb = embeddings.embed_query('test')
        if not test_emb or len(test_emb) == 0:
            raise ValueError('Embedding returned empty vector')
        log(f'  ✅ Connected to Ollama ({EMBED_MODEL})')
    except Exception as e:
        log(f'  ❌ Ollama connection failed: {e}', error=True)
        log(f'  💡 Make sure Ollama is running: ollama serve', error=True)
        write_logs()
        sys.exit(1)

    print()

    # Step 3: Interactive search loop
    log('[3/3] Ready for manual search testing')
    print()
    print('─' * 70)
    print('  Type your question and press Enter to search.')
    print('  Type "exit" or "quit" to stop.')
    print('─' * 70)
    print()

    search_count = 0
    while True:
        try:
            question = input('❓ Your question: ').strip()

            if question.lower() in ['exit', 'quit', 'q']:
                print()
                log(f'  ✅ Completed {search_count} searches')
                break

            if not question:
                print('  ⚠️  Please enter a question')
                print()
                continue

            search_count += 1
            print()
            log(f'  🔍 Searching for: "{question}"')
            print()

            # Embed question using Ollama (same model as database), then search
            query_embedding = embeddings.embed_query(question)
            results = collection.query(
                query_embeddings=[query_embedding],
                n_results=5,
                include=['documents', 'metadatas', 'distances']
            )

            if not results or not results['documents'] or len(results['documents'][0]) == 0:
                log('  ⚠️  No results found', error=True)
                print()
                continue

            # Display results
            for i, (doc, metadata, distance) in enumerate(
                zip(
                    results['documents'][0],
                    results['metadatas'][0],
                    results['distances'][0]
                ),
                1
            ):
                # L2 distance: lower = more similar. Convert to 0-100% score.
                relevance = max(0, 100 - distance / 100)
                print(f'━━━ Result {i}/5 (distance: {distance:.1f} — {"excellent" if distance < 500 else "good" if distance < 2000 else "fair"} match) ━━━')
                print(f'  📺 Video: {metadata.get("video_title", "Unknown")}')
                print(f'  🎬 Channel: {metadata.get("channel", "Unknown")}')
                print(f'  🔗 URL: {metadata.get("youtube_url", "N/A")}')
                print(f'  📍 Chunk: {metadata.get("chunk_index", 0)}/{metadata.get("chunk_count", "?")}')
                print()
                print('  ' + '─' * 66)
                # Indent the chunk text
                chunk_lines = doc.split('\n')
                for line in chunk_lines:
                    print(f'  {line}')
                print('  ' + '─' * 66)
                print()

            print()

        except KeyboardInterrupt:
            print()
            log(f'  ✅ Stopped by user after {search_count} searches')
            break
        except Exception as e:
            log(f'  ❌ Search error: {e}', error=True)
            print()

    print()
    print('=' * 70)
    log(f'  ✅ Stage 2.5 Complete — Search verification finished')
    print('=' * 70)
    print()

    write_logs()


if __name__ == '__main__':
    main()
