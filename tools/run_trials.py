#!/usr/bin/env python3
import argparse
import json
import os
import random
import time
import urllib.request
from pathlib import Path

PROJECT = Path(r"C:\Users\Administrator\Documents\Default Project")
TRIAL_LOG = PROJECT / "logs" / "trials_100.jsonl"
TRIAL_SUMMARY = PROJECT / "logs" / "trials_100_summary.txt"

SOURCES = [
    {"name": "Jetpack Compose Basics", "repo": "android/compose-samples", "task": "Build a complete Compose screen for a Recipe app with list, detail, and navigation. Write the full implementation in a single, continuous response with detailed explanations of each part."},
    {"name": "Now in Android patterns", "repo": "android/nowinandroid", "task": "Implement a complete feature following Clean Architecture patterns from Now in Android - include domain, data, and UI layers with proper dependency injection setup. Explain the architecture decisions as you code continuously."},
    {"name": "Sunflower app structure", "repo": "android/sunflower", "task": "Build a complete Plant Catalog feature with Room database, Repository pattern, ViewModel, and Compose UI. Code the entire flow continuously with inline explanations."},
    {"name": "Architecture Samples", "repo": "android/architecture-samples", "task": "Create a complete TODO app following MVVM architecture with Coroutines, Room, and proper state management. Write everything in one continuous response explaining each architectural decision."},
    {"name": "Android Basics in Kotlin", "repo": "googlecodelabs/android-basics-kotlin-codelabs", "task": "Create a complete Dice Roller app with animations, state management, and testing. Code it continuously from scratch with step by step explanations."},
    {"name": "Compose Codelabs", "repo": "googlecodelabs/android-compose-codelabs", "task": "Build a complete Material Design 3 app with theming, adaptive layouts, and accessibility. Implement everything in one go with thorough explanations."},
    {"name": "Kotlin Coroutines", "repo": "JetBrains/kotlin", "task": "Create a complete networking layer using Kotlin Coroutines, Retrofit, and proper error handling with Result classes. Code continuously with detailed explanations of coroutine concepts."},
    {"name": "Room Database", "repo": "android", "task": "Build a complete local data persistence solution with Room, including entities, DAOs, migrations, and type converters. Implement and explain everything in one continuous coding session."},
    {"name": "Hilt DI", "repo": "google/dagger", "task": "Create a complete dependency injection setup using Hilt for an Android app with modules, scopes, and testing. Code it all continuously with explanations of DI principles."},
    {"name": "WorkManager", "repo": "android", "task": "Implement a complete background work solution with WorkManager including constraints, chaining, and notifications. Write the full implementation continuously with explanations."},
]

SPECIFIC_TASKS = [
    "Create a complete, production ready Android app feature: a user profile screen with image loading (Coil), form validation, and state management using Jetpack Compose. Code everything continuously in one response with detailed explanations of each component.",
    "Build a complete REST API client for Android using Retrofit, OkHttp, Moshi, and coroutines with proper error handling, caching, and offline support. Implement all classes continuously with thorough explanations.",
    "Create a complete custom View in Android with Canvas drawing, touch handling, animations, and accessibility. Code it from scratch continuously explaining the View lifecycle and drawing concepts.",
    "Implement a complete navigation system with Jetpack Navigation Compose including deep links, arguments, nested graphs, and bottom navigation. Code everything in one continuous response with explanations.",
    "Build a complete testing suite setup for an Android app with unit tests, UI tests with Compose Test, and mocking. Write all test files continuously with explanations of testing best practices.",
]

def make_prompt(source):
    base = f"""You are Anya, an expert Android/Kotlin developer. I need you to complete this coding task as if you were teaching someone.

Task: {source['task']}
Source/Pattern: {source.get('repo', 'best practices')}

CRITICAL REQUIREMENTS:
1. CODE CONTINUOUSLY - Write the COMPLETE implementation in ONE continuous response. Do NOT break it into multiple messages or say "I'll continue in next part". Write everything from start to finish.
2. EXPLAIN AS YOU GO - After completing each major component/class/function, explain what you just coded and why. Include a final comprehensive explanation at the end summarizing what was built.
3. NO SHORT SNIPPETS - Give full, working files with complete imports, proper package structure, all necessary code.
4. PRODUCTION QUALITY - Follow Android/Kotlin best practices, proper naming, comments where helpful.
5. TEACHING STYLE - Explain concepts clearly as if teaching someone who wants to learn.

Start coding now with a complete, working implementation."""
    return base

def query_ollama(model, prompt, timeout=600):
    body = json.dumps({
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.7,
            "top_p": 0.9,
            "num_predict": 4096,
            "num_ctx": 8192,
        }
    }).encode()
    req = urllib.request.Request(
        f"http://127.0.0.1:11434/api/generate",
        data=body,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = json.loads(r.read())
        return data.get("response", ""), True
    except Exception as e:
        return str(e), False

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="anya")
    parser.add_argument("--count", type=int, default=100)
    parser.add_argument("--start", type=int, default=0)
    args = parser.parse_args()
    
    os.makedirs(PROJECT / "logs", exist_ok=True)
    
    random.seed(42)
    results = []
    
    print(f"Starting {args.count} trials with model {args.model}...", flush=True)
    
    for i in range(args.start, args.start + args.count):
        if random.random() < 0.7:
            source = random.choice(SOURCES)
        else:
            source = {"name": f"Specific Task {i}", "repo": "custom", "task": random.choice(SPECIFIC_TASKS)}
        
        prompt = make_prompt(source)
        print(f"[Trial {i+1}/{args.start+args.count}] {source['name']}...", flush=True)
        
        start_time = time.time()
        response, success = query_ollama(args.model, prompt)
        elapsed = time.time() - start_time
        
        code_blocks = response.count("```")
        has_explanation = any(word in response.lower() for word in ["explain", "because", "this is", "we're doing", "the reason"])
        is_continuous = "next part" not in response.lower() and "to be continued" not in response.lower() and "part 2" not in response.lower()
        length = len(response)
        
        result = {
            "trial": i+1,
            "source": source['name'],
            "repo": source.get('repo'),
            "task": source['task'][:100],
            "success": success,
            "elapsed_seconds": round(elapsed, 2),
            "response_length": length,
            "code_blocks": code_blocks // 2 if code_blocks % 2 == 0 else code_blocks // 2,
            "has_explanation": has_explanation,
            "is_continuous": is_continuous,
            "response": response if length < 80000 else response[:80000] + "\n... [truncated] ..."
        }
        results.append(result)
        
        with open(TRIAL_LOG, 'a', encoding='utf-8') as f:
            f.write(json.dumps(result) + "\n")
        
        print(f"  -> {length} chars, {code_blocks//2} code blocks, {elapsed:.1f}s, continuous={is_continuous}, explained={has_explanation}", flush=True)
        time.sleep(1)
    
    summary = []
    summary.append(f"TRIAL RUN SUMMARY - {len(results)} trials")
    summary.append("=" * 60)
    summary.append(f"Model: {args.model}")
    summary.append(f"Timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    summary.append("")
    
    successful = sum(1 for r in results if r['success'])
    continuous = sum(1 for r in results if r['is_continuous'])
    explained = sum(1 for r in results if r['has_explanation'])
    avg_len = sum(r['response_length'] for r in results) / len(results) if results else 0
    avg_time = sum(r['elapsed_seconds'] for r in results) / len(results) if results else 0
    avg_blocks = sum(r['code_blocks'] for r in results) / len(results) if results else 0
    
    summary.append(f"Successful: {successful}/{len(results)} ({successful/len(results)*100:.1f}%)")
    summary.append(f"Continuous (no part breaks): {continuous}/{len(results)} ({continuous/len(results)*100:.1f}%)")
    summary.append(f"Has explanations: {explained}/{len(results)} ({explained/len(results)*100:.1f}%)")
    summary.append(f"Average response length: {avg_len:.0f} chars")
    summary.append(f"Average code blocks: {avg_blocks:.1f}")
    summary.append(f"Average time: {avg_time:.1f}s")
    summary.append("")
    
    summary_text = "\n".join(summary)
    print("\n" + summary_text)
    
    with open(TRIAL_SUMMARY, 'w', encoding='utf-8') as f:
        f.write(summary_text)
    
    print(f"\nLogs saved to {TRIAL_LOG}")
    print(f"Summary saved to {TRIAL_SUMMARY}")

if __name__ == '__main__':
    main()