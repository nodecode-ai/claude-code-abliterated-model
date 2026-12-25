"""Does this API have what Claude Code needs? Python 3, no packages.
BASE=https://api.example.com KEY=... MODEL=... python3 claude_code_check.py"""
import json, os, time, urllib.error, urllib.request

BASE, KEY, MODEL = os.environ["BASE"].rstrip("/"), os.environ["KEY"], os.environ["MODEL"]
ASK = {"role": "user", "content": "Use the tool to read ports.py."}
TOOL = {"name": "read_file", "description": "Read a file", "input_schema": {
    "type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}

def post(**body):
    body = {"model": MODEL, "max_tokens": 2000, **body}
    req = urllib.request.Request(BASE + "/v1/messages", json.dumps(body).encode(), {
        "content-type": "application/json", "authorization": "Bearer " + KEY,
        "anthropic-version": "2023-06-01", "user-agent": "claude-code-check"})
    try:
        text = urllib.request.urlopen(req, timeout=120).read().decode()
    except urllib.error.HTTPError as e:
        raise SystemExit(f"HTTP {e.code}: {e.read().decode()[:300]}")
    return text if body.get("stream") else json.loads(text)

def show(name, ok, note=""):
    print("PASS" if ok else "FAIL", name, note)

first = post(tools=[TOOL], messages=[ASK])
call = next((b for b in first["content"] if b["type"] == "tool_use"), None)
show("tool call", call and first["stop_reason"] == "tool_use", call and call["input"])

if call:
    result = {"type": "tool_result", "tool_use_id": call["id"], "content": "SSH = 2222"}
    second = post(tools=[TOOL], messages=[ASK, {"role": "assistant", "content": first["content"]},
                                          {"role": "user", "content": [result]}])
    answer = " ".join(b.get("text", "") for b in second["content"])
    show("tool result", "2222" in answer)

stream = post(tools=[TOOL], messages=[ASK], stream=True)
show("streaming", "event: message_start" in stream and "event: message_stop" in stream)
show("streamed tool call", "input_json_delta" in stream)

system = [{"type": "text", "text": f"Run {time.time()}. " + "Port 22 is SSH. " * 1500,
           "cache_control": {"type": "ephemeral"}}]
for _ in range(2):
    usage = post(system=system, messages=[{"role": "user", "content": "Say ok."}])["usage"]
    time.sleep(2)
cached = usage.get("cache_read_input_tokens") or 0
show("prompt cache", cached > 0, f"{cached} of {cached + usage['input_tokens']} input tokens")
