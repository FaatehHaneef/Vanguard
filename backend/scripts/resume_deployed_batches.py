"""Finish the deployed-* batches on the public server (docs/results/deployed.md).

Posting a batch again continues it: only the missing runs are queued. Each batch is
posted, then watched; if it makes no progress for 6 minutes (free-tier 429s), it is
posted again after a pause, up to 5 times, before moving on.

    python backend/scripts/resume_deployed_batches.py [https://<host>] [batch_id ...]
"""

import json
import sys
import time
import urllib.request

HEADERS = {"Content-Type": "application/json", "User-Agent": "vanguard-batch/1.0"}


def request(batch_id: str, site: str, task: str, provider: str) -> dict:
    """The settings every deployed batch was started with: 2 personas x 2 options x 2 repeats."""
    return {
        "batch_id": batch_id,
        "site_id": site,
        "task_ids": [task],
        "persona_ids": ["keyboard-only", "unrestricted"],
        "enforcements": [["prompt_only"], ["gate"]],
        "conditions": [],
        "provider": provider,
        "repeats": 2,
        "actions_per_call": 4,
        "seed": 0,
    }


BATCHES = {
    "deployed-willowbrook": request(
        "deployed-willowbrook", "willowbrook", "wb-ahmed-days", "gemini"
    ),
    "deployed-northgate": request("deployed-northgate", "northgate", "ng-author", "gemini"),
    "deployed-tallowmere": request("deployed-tallowmere", "tallowmere", "tm-add-moss", "gemini"),
    "deployed-riverside": request("deployed-riverside", "riverside", "rc-report-recover", "gemini"),
    "deployed-groq-tallowmere": request(
        "deployed-groq-tallowmere", "tallowmere", "tm-add-moss", "groq"
    ),
    "deployed-groq-riverside": request(
        "deployed-groq-riverside", "riverside", "rc-report-recover", "groq"
    ),
}


def main(host: str, names: list[str]) -> None:
    api = host.rstrip("/") + "/api"

    def call(method: str, path: str, body: dict | None = None):
        data = json.dumps(body).encode() if body else None
        req = urllib.request.Request(api + path, data, HEADERS, method=method)
        with urllib.request.urlopen(req, timeout=60) as response:
            return json.load(response)

    def remaining(batch_id: str) -> int:
        return call("GET", f"/batches/{batch_id}")["remaining"]

    for name in names:
        left = remaining(name)
        for attempt in range(5):
            if left == 0:
                break
            call("POST", "/batches", BATCHES[name])
            print(
                time.strftime("%H:%M"),
                f"posted {name} (try {attempt}, remaining {left})",
                flush=True,
            )
            idle = 0
            while left and idle < 6:
                time.sleep(60)
                now = remaining(name)
                idle = idle + 1 if now == left else 0
                left = now
            print(time.strftime("%H:%M"), f"{name} remaining={left}", flush=True)
            if left:
                time.sleep(120)
    for name in names:
        print(name, "remaining", remaining(name))


if __name__ == "__main__":
    args = sys.argv[1:]
    host = args.pop(0) if args and args[0].startswith("http") else "https://74.241.248.161.sslip.io"
    main(host, args or [n for n in BATCHES if n.endswith("riverside") or n.endswith("tallowmere")])
