#!/usr/bin/env python3
"""Start the server more than one way on the same weights and report decode speed.

The question it answers, on a laptop with a small card: does the GPU path
actually help this model here? The MX350-class case is the interesting one —
a discrete card whose VRAM cannot hold the experts, next to DDR4 that can hold
all of them. Speed on a mixture of experts is decided by *which* bytes the
card can hold, so the answer is measurable but not obvious.

    moe compare --model %USERPROFILE%\\models\\uncensored-coder
    moe compare --model ... --runs 3 --tokens 128

Configurations (edit CONFIGS to add one):

    default   what `moe setup` chose (Vulkan here), automatic tiering
    cpu       --gpu none: the CPU alone, every expert in RAM
    cpu-bal   the CPU with the balanced policy instead of quality

Each is started on its own port, warmed with one request, timed on `--runs`
streamed completions, then stopped. The winner is what `--gpu`/`--policy`
should say in the launcher.
"""
import argparse
import json
import os
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
LAUNCHER = os.path.join(os.path.dirname(HERE), "c", "coli")

PROMPT = ("Write a Python function that merges two sorted lists into one sorted "
          "list, then a short docstring and three assertions. Code only.")

CONFIGS = [
    ("default", []),
    ("cpu", ["--gpu", "none"]),
    ("cpu-balanced", ["--gpu", "none", "--policy", "balanced"]),
]


def get(url, timeout=10):
    with urllib.request.urlopen(url, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def wait_ready(base, process, limit=900):
    started = time.time()
    while time.time() - started < limit:
        if process.poll() is not None:
            raise RuntimeError(f"the server exited with {process.returncode}")
        try:
            models = get(base + "/v1/models", timeout=3)
            if models.get("data"):
                return models["data"][0].get("id"), time.time() - started
        except (urllib.error.URLError, OSError, ValueError):
            pass
        time.sleep(2)
    raise RuntimeError(f"{base} did not come up within {limit} s")


def one_turn(base, model, max_tokens):
    body = json.dumps({"model": model, "stream": True, "max_tokens": max_tokens,
                       "temperature": 0.2,
                       "messages": [{"role": "user", "content": PROMPT}]}).encode()
    request = urllib.request.Request(base + "/v1/chat/completions", data=body,
                                     headers={"Content-Type": "application/json"})
    sent = time.perf_counter()
    first = last = None
    usage = {}
    with urllib.request.urlopen(request, timeout=1800) as response:
        for raw in response:
            line = raw.decode("utf-8", "replace").strip()
            if not line.startswith("data:"):
                continue
            payload = line[5:].strip()
            if payload == "[DONE]":
                break
            try:
                chunk = json.loads(payload)
            except ValueError:
                continue
            if chunk.get("usage"):
                usage = chunk["usage"]
            for choice in chunk.get("choices") or ():
                piece = (choice.get("delta") or {}).get("content")
                if piece:
                    now = time.perf_counter()
                    first = first or now
                    last = now
    tokens = (usage or {}).get("completion_tokens") or 0
    decode = (tokens - 1) / (last - first) if tokens > 1 and last and first else 0.0
    return {"tokens": tokens, "decode": decode,
            "ttf": (first - sent) if first else 0.0,
            "total": (last - sent) if last else 0.0}


def stop(process):
    if process.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        try:
            os.killpg(os.getpgid(process.pid), signal.SIGTERM)
        except OSError:
            process.terminate()
    try:
        process.wait(timeout=30)
    except subprocess.TimeoutExpired:
        process.kill()


def run_config(name, extra, model_dir, port, runs, tokens):
    base = f"http://127.0.0.1:{port}"
    command = [sys.executable, LAUNCHER, "web", "--model", model_dir, "--port", str(port),
               "--no-browser", "--auto-tier", "--preset", "off"] + extra
    print(f"\n{name}: {' '.join(command[2:])}", flush=True)
    process = subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT,
                               stdin=subprocess.DEVNULL, cwd=os.path.dirname(HERE))
    try:
        model, load = wait_ready(base, process)
        print(f"  ready in {load:.0f} s (model id {model})", flush=True)
        one_turn(base, model, tokens)                     # warm: loads the experts a turn needs
        speeds = []
        for index in range(runs):
            turn = one_turn(base, model, tokens)
            speeds.append(turn["decode"])
            print(f"  run {index + 1}: {turn['tokens']} tokens, "
                  f"first in {turn['ttf']:.2f} s, {turn['decode']:.2f} tok/s", flush=True)
        best = max(speeds) if speeds else 0.0
        mean = sum(speeds) / len(speeds) if speeds else 0.0
        return {"config": name, "best": best, "mean": mean, "load_s": load}
    finally:
        stop(process)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", required=True, help="the model directory `moe setup` built")
    parser.add_argument("--port", type=int, default=8090, help="the first port to try")
    parser.add_argument("--runs", type=int, default=2)
    parser.add_argument("--tokens", type=int, default=192)
    parser.add_argument("--only", default=None, help="one config by name")
    args = parser.parse_args(argv)

    model_dir = os.path.abspath(os.path.expanduser(args.model))
    if not os.path.isdir(model_dir):
        print(f"no model directory at {model_dir}; run `moe setup` first")
        return 1
    results = []
    for index, (name, extra) in enumerate(CONFIGS):
        if args.only and name != args.only:
            continue
        try:
            results.append(run_config(name, extra, model_dir, args.port + index,
                                      args.runs, args.tokens))
        except Exception as error:            # one configuration failing is a result too
            print(f"  {name}: {error}")
            results.append({"config": name, "best": 0.0, "mean": 0.0, "load_s": 0.0,
                            "error": str(error)})

    print("\nconfig            best tok/s   mean tok/s   load")
    winner = max(results, key=lambda r: r["best"]) if results else None
    for row in results:
        print(f"{row['config']:<16} {row['best']:>9.2f}   {row['mean']:>10.2f}   "
              f"{row['load_s']:.0f} s" + (f"   ({row.get('error', '')})" if row.get("error") else ""))
    if winner:
        print(f"\nfastest here: {winner['config']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
