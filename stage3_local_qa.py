#!/usr/bin/env python3
"""
stage3_local_qa.py — Local Q&A using Mistral 7B + ChromaDB transcript search

Usage:
    python stage3_local_qa.py

Ask any question. Mistral reads your transcript database and answers with citations.
Everything runs locally on your RTX 3080 — cost: $0.
"""

import sys
import os
sys.stdout.reconfigure(encoding='utf-8', errors='replace', line_buffering=True)
sys.stderr.reconfigure(encoding='utf-8', errors='replace', line_buffering=True)
os.environ['PYTHONUNBUFFERED'] = '1'

import datetime
from pathlib import Path

import ollama
import chromadb
from langchain_ollama import OllamaEmbeddings

# ── Paths & constants ────────────────────────────────────────────────────────
BASE_DIR      = Path(__file__).parent
DATABASE_DIR  = BASE_DIR / 'database'
LOGS_DIR      = BASE_DIR / 'logs'
ERRORS_DIR    = LOGS_DIR / 'errors'
EMBED_MODEL   = 'nomic-embed-text'
QA_MODEL      = 'mistral'
TOP_K         = 5
TODAY         = datetime.date.today().isoformat()
_log_lines    = []
_error_lines  = []


# ── Logging ──────────────────────────────────────────────────────────────────

def log(msg, error=False):
    print(msg, flush=True)
    _log_lines.append(msg)
    if error:
        _error_lines.append(msg)


def write_logs():
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    ERRORS_DIR.mkdir(parents=True, exist_ok=True)
    stem = f'stage3_{TODAY}'
    (LOGS_DIR / f'{stem}.log').write_text('\n'.join(_log_lines), encoding='utf-8')
    if _error_lines:
        (ERRORS_DIR / f'{stem}.log').write_text('\n'.join(_error_lines), encoding='utf-8')


# ── Search ───────────────────────────────────────────────────────────────────

def search_database(collection, embeddings, question, top_k=TOP_K):
    """Embed question and find top K matching chunks."""
    query_vec = embeddings.embed_query(question)
    results = collection.query(
        query_embeddings=[query_vec],
        n_results=top_k,
        include=['documents', 'metadatas', 'distances']
    )
    chunks = []
    for doc, meta, dist in zip(
        results['documents'][0],
        results['metadatas'][0],
        results['distances'][0]
    ):
        chunks.append({
            'text':      doc,
            'title':     meta.get('video_title', 'Unknown'),
            'channel':   meta.get('channel', 'Unknown'),
            'url':       meta.get('youtube_url', ''),
            'chunk_idx': meta.get('chunk_index', 0),
            'distance':  dist
        })
    return chunks


# ── Prompt builder ───────────────────────────────────────────────────────────

def build_prompt(question, chunks):
    excerpts = []
    for i, c in enumerate(chunks, 1):
        excerpts.append(
            f"[Source {i}] {c['title']} ({c['channel']})\n"
            f"URL: {c['url']}\n\n"
            f"{c['text']}"
        )
    excerpts_text = '\n\n---\n\n'.join(excerpts)

    return f"""You are Mentor AI, a knowledgeable tutor trained on YouTube channel transcripts.

Answer the user's question using ONLY the transcript excerpts provided below.
- Be specific and practical — give actionable advice when possible
- If an excerpt contains a relevant tip, quote or paraphrase it directly
- If the excerpts don't contain enough information to answer, say so explicitly — never make things up
- Keep your answer focused and clear

TRANSCRIPT EXCERPTS:
{excerpts_text}

USER QUESTION: {question}

ANSWER:"""


# ── Q&A ──────────────────────────────────────────────────────────────────────

def ask_mistral(prompt):
    """Stream response from Mistral. Returns full response text."""
    response_text = ''
    print('  ', end='', flush=True)
    for chunk in ollama.chat(
        model=QA_MODEL,
        messages=[{'role': 'user', 'content': prompt}],
        stream=True
    ):
        token = chunk.message.content
        print(token, end='', flush=True)
        response_text += token
    print()
    return response_text


def show_sources(chunks):
    print()
    print('  ' + '─' * 66)
    print('  📚 Sources used:')
    seen = set()
    for i, c in enumerate(chunks, 1):
        key = c['url']
        if key not in seen:
            seen.add(key)
            print(f'  [{i}] {c["title"]}')
            print(f'      {c["channel"]} — {c["url"]}')
    print('  ' + '─' * 66)


def estimate_tokens(text):
    """Rough estimate: ~4 chars per token."""
    return len(text) // 4


# ── Main ─────────────────────────────────────────────────────────────────────

def main():
    print()
    print('=' * 70)
    print('  Mentor AI — Stage 3 Local Q&A (Mistral 7B)')
    print(f'  {datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    print('  Cost per answer: $0.00 (100% local)')
    print('=' * 70)
    print()

    # Step 1: Connect to ChromaDB
    log('[1/3] Connecting to database...')
    if not DATABASE_DIR.exists():
        log(f'  ❌ Database not found — run stage2_database.py first', error=True)
        write_logs()
        sys.exit(1)
    try:
        client = chromadb.PersistentClient(path=str(DATABASE_DIR))
        collection = client.get_or_create_collection('transcripts')
        chunk_count = collection.count()
        log(f'  ✅ Database connected — {chunk_count} chunks from your transcripts')
        from collections import Counter
        all_meta = collection.get(include=['metadatas'])['metadatas']
        by_channel = Counter(m.get('channel', 'Unknown') for m in all_meta)
        for ch, cnt in sorted(by_channel.items()):
            log(f'     • {ch}: {cnt} chunks')
    except Exception as e:
        log(f'  ❌ Database error: {e}', error=True)
        write_logs()
        sys.exit(1)
    print()

    # Step 2: Load embedding model
    log('[2/3] Loading embedding model...')
    try:
        embeddings = OllamaEmbeddings(model=EMBED_MODEL, base_url='http://localhost:11434')
        embeddings.embed_query('test')
        log(f'  ✅ Embedding model ready ({EMBED_MODEL})')
    except Exception as e:
        log(f'  ❌ Ollama connection failed: {e}', error=True)
        log('  💡 Run: ollama serve', error=True)
        write_logs()
        sys.exit(1)
    print()

    # Step 3: Verify Mistral is available
    log(f'[3/3] Loading {QA_MODEL}...')
    try:
        response = ollama.list()
        models = [m.model for m in response.models]
        if not any(QA_MODEL in m for m in models):
            log(f'  ⚠️  {QA_MODEL} not found — pulling now (this may take a few minutes)...')
            ollama.pull(QA_MODEL)
        log(f'  ✅ {QA_MODEL} ready')
    except Exception as e:
        log(f'  ❌ Failed to load {QA_MODEL}: {e}', error=True)
        write_logs()
        sys.exit(1)
    print()

    # Interactive Q&A loop
    print('=' * 70)
    print('  Ask any question about your mentors\' content.')
    print('  Type "exit" or "quit" to stop.')
    print('=' * 70)
    print()

    session_questions = 0
    session_tokens = 0

    while True:
        try:
            question = input('❓ Your question: ').strip()

            if question.lower() in ['exit', 'quit', 'q']:
                print()
                log(f'  Session complete — {session_questions} questions, ~{session_tokens} tokens (cost: $0.00)')
                break

            if not question:
                print('  ⚠️  Please type a question')
                print()
                continue

            session_questions += 1
            print()

            # Search for relevant chunks
            print('  🔍 Searching transcripts...', flush=True)
            chunks = search_database(collection, embeddings, question)
            print(f'  ✅ Found {len(chunks)} relevant excerpts')
            print()

            # Build prompt and ask Mistral
            print(f'  🤖 Mistral is thinking...')
            print()
            prompt = build_prompt(question, chunks)
            response = ask_mistral(prompt)

            # Show sources
            show_sources(chunks)

            # Token estimate
            prompt_tokens = estimate_tokens(prompt)
            response_tokens = estimate_tokens(response)
            total_tokens = prompt_tokens + response_tokens
            session_tokens += total_tokens
            print(f'  🪙 Tokens this answer: ~{total_tokens} (local = $0.00)')
            print()

            _log_lines.append(f'\nQ: {question}')
            _log_lines.append(f'A: {response[:500]}...')

        except KeyboardInterrupt:
            print()
            log(f'  Session ended — {session_questions} questions, ~{session_tokens} tokens (cost: $0.00)')
            break
        except Exception as e:
            log(f'  ❌ Error: {e}', error=True)
            print()

    print()
    print('=' * 70)
    print(f'  Total session: {session_questions} questions | ~{session_tokens} tokens | $0.00')
    print('=' * 70)
    print()
    write_logs()


if __name__ == '__main__':
    main()
