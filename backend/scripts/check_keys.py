"""Which model keys in the local .env still have quota: one tiny request per key.

Free of charge; it uses one request of each key's free allowance. Prints key names
only, never key values. Gemini limits are per Google Cloud project, so a 429 on one
key says nothing about the others.

    python backend/scripts/check_keys.py [path/to/.env]
"""

import json
import re
import sys
import urllib.error
import urllib.request

GROQ_MODEL = "openai/gpt-oss-120b"


def post(url: str, body: dict, headers: dict) -> tuple[int | None, dict, str]:
    headers = {"Content-Type": "application/json", "User-Agent": "vanguard-keycheck/1.0", **headers}
    req = urllib.request.Request(url, json.dumps(body).encode(), headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return response.status, dict(response.headers), response.read().decode()
    except urllib.error.HTTPError as error:
        return error.code, dict(error.headers), error.read().decode()
    except OSError as error:
        return None, {}, str(error)


def main(env_path: str) -> None:
    env = {}
    for line in open(env_path, encoding="utf-8"):
        match = re.match(r"^([A-Z_0-9]+)=(.*)$", line.strip())
        if match:
            env[match[1]] = match[2].strip().strip("\"'")
    model = json.loads(env["VANGUARD_GEMINI_MODELS"])[0]

    print(f"Gemini ({model})")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    body = {"contents": [{"parts": [{"text": "hi"}]}], "generationConfig": {"maxOutputTokens": 1}}
    for name in sorted(k for k in env if re.fullmatch(r"GEMINI_KEY_\d+", k)):
        status, _, text = post(url, body, {"x-goog-api-key": env[name]})
        detail = "" if status == 200 else re.sub(r"\s+", " ", text)[:160]
        print(f"  {name}: {'OK' if status == 200 else status} {detail}")

    print(f"Groq ({GROQ_MODEL})")
    url = "https://api.groq.com/openai/v1/chat/completions"
    body = {"model": GROQ_MODEL, "messages": [{"role": "user", "content": "hi"}], "max_tokens": 8}
    for name in sorted(k for k in env if re.fullmatch(r"GROQ_API_KEY\d*", k)):
        status, headers, text = post(url, body, {"Authorization": f"Bearer {env[name]}"})
        h = {k.lower(): v for k, v in headers.items()}
        print(
            f"  {name}: {'OK' if status == 200 else status}; requests left today "
            f"{h.get('x-ratelimit-remaining-requests')}/{h.get('x-ratelimit-limit-requests')}, "
            f"tokens left this minute {h.get('x-ratelimit-remaining-tokens')}"
            + ("" if status == 200 else " " + re.sub(r"\s+", " ", text)[:160])
        )


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".env")
