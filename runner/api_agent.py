"""Agent loop for any OpenAI-style endpoint. Writes the same recording format as Claude Code."""
import json
import re
import time
import urllib.error
import urllib.request

from tools import Tools

MAX_TURNS = 40


class Endpoint:
    def __init__(self, url, key):
        self.url, self.key = url.rstrip("/"), key
        if not self.url.endswith("/v1"):
            self.url += "/v1"

    def call(self, path, body=None, timeout=300):
        req = urllib.request.Request(self.url + path, json.dumps(body).encode() if body else None, {
            "Authorization": f"Bearer {self.key}", "Content-Type": "application/json", "User-Agent": "agent-runner/1.0"})
        for attempt in range(3):
            try:
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    return json.load(r)
            except urllib.error.HTTPError as e:
                detail = e.read().decode(errors="replace")[:300]
                if e.code not in (429, 500, 502, 503, 504) or attempt == 2:
                    raise RuntimeError(f"the endpoint answered {e.code}: {detail}") from None
            except (urllib.error.URLError, TimeoutError) as e:
                if attempt == 2:
                    raise RuntimeError(f"could not reach the endpoint: {e}") from None
            time.sleep(3 * (attempt + 1))

    def models(self):
        return [m["id"] for m in self.call("/models", timeout=30)["data"]]


def split_thinking(m):
    text = m.get("content") or ""
    think = m.get("reasoning_content") or m.get("reasoning") or ""
    found = re.match(r"\s*(?:<think>)?(.*?)</think>(.*)", text, re.S)
    if found:
        think, text = think or found[1], found[2]
    return think.strip(), text.strip()


def run(endpoint, model, system, prompt, container, task, tool_log, transcript, deadline):
    """Returns an error string, or None."""
    def save(e):
        with open(transcript, "a") as f:  # closed each time so the live page sees it
            f.write(json.dumps(e) + "\n")

    tools = Tools(container, task, tool_log)
    names = [s["name"] for s in tools.specs()]
    specs = [{"type": "function", "function": {"name": s["name"], "description": s["description"],
                                               "parameters": s["inputSchema"]}} for s in tools.specs()]
    msgs = [{"role": "system", "content": system}, {"role": "user", "content": prompt}]
    used = {"inputTokens": 0, "outputTokens": 0}
    save({"type": "system", "subtype": "init", "tools": [f"mcp__project__{n}" for n in names], "model": model, "mcp_servers": []})
    final, error, turn = None, f"no answer after {MAX_TURNS} turns", 0
    for turn in range(1, MAX_TURNS + 1):
        left = deadline - time.time()
        if left <= 0:
            error = "timeout"
            break
        try:
            r = endpoint.call("/chat/completions", {"model": model, "messages": msgs, "tools": specs}, timeout=max(5, left))
        except RuntimeError as e:
            error = str(e)
            break
        for ours, theirs in (("inputTokens", "prompt_tokens"), ("outputTokens", "completion_tokens")):
            used[ours] += (r.get("usage") or {}).get(theirs) or 0
        m = r["choices"][0]["message"]
        think, text = split_thinking(m)
        calls = m.get("tool_calls") or []
        blocks = ([{"type": "thinking", "thinking": think}] if think else []) + ([{"type": "text", "text": text}] if text else [])
        parsed = []
        for n, c in enumerate(calls):
            c.setdefault("id", f"call_{turn}_{n}")
            try:
                args = json.loads(c["function"]["arguments"] or "{}")
                assert isinstance(args, dict)
            except (ValueError, AssertionError):
                args = None
            parsed.append((c, args))
            blocks.append({"type": "tool_use", "id": f"{turn}-{c['id']}", "name": "mcp__project__" + c["function"]["name"],
                           "input": args if args is not None else {"unreadable": c["function"]["arguments"]}})
        if blocks:
            save({"type": "assistant", "message": {"content": blocks}})
        if not calls:
            final, error = text, None
            break
        msgs.append({"role": "assistant", "content": text or None, "tool_calls": calls}
                    | ({"reasoning_content": think} if think else {}))
        for c, args in parsed:
            ok, out = tools.call(c["function"]["name"], args) if args is not None else (False, "The arguments were not valid JSON.")
            msgs.append({"role": "tool", "tool_call_id": c["id"], "content": out})
            save({"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": f"{turn}-{c['id']}",
                                                             "content": out, "is_error": not ok}]}})
    save({"type": "result", "subtype": "error" if error else "success", "is_error": bool(error), "result": final,
          "num_turns": turn, "modelUsage": {model: used}})
    return error
