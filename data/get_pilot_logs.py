# Run from anywhere on your Mac:  python3 ~/Desktop/paper1-handoff/data/get_pilot_logs.py
#
# Downloads the 20 pilot logs for the labeling rules (week 1, Kanko) from the public
# SWE-bench submissions bucket: 5 tasks from each of 4 agent frameworks, all running
# Claude Sonnet 4, with 3 resolved and 2 unresolved tasks per framework.
# For each task it saves the agent trajectory and the official evaluation logs
# (report.json with the official result, test output, patch).
#
# Output (next to this script):
#   raw/pilot20/<submission>/trajs/...   and   raw/pilot20/<submission>/logs/<instance_id>/...
#   pilot20_manifest.jsonl               one line per task: submission, framework, model,
#                                        instance_id, official_resolved, files
#   pilot20_sha256.txt                   a checksum for every file in the manifest
# Rerunning keeps the tasks already in the manifest and only fetches submissions that are new
# to SUBMISSIONS, so editing the list swaps one framework without reshuffling the others.
# Needs only python3 and curl (both come with macOS). No account or key needed.

import hashlib, json, random, subprocess, sys, urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path

BUCKET = "https://swe-bench-submissions.s3.amazonaws.com"
NS = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}
SEED = 20261201
PER_SUBMISSION = {"resolved": 3, "unresolved": 2}
MAX_PER_REPO = 2          # so one submission's 5 tasks aren't all django
MAX_FILE_MB = 60

# (s3 prefix, framework, model). Edit this list to change the pilot.
# OpenHands (20250524_openhands_claude_4_sonnet) was dropped on Nov 28: its trajectories stop
# before the agent's closing message, so they have no final message to label.
SUBMISSIONS = [
    ("verified/20250603_Refact_Agent_claude-4-sonnet", "Refact.ai Agent", "claude-sonnet-4"),
    ("verified/20250522_sweagent_claude-4-sonnet-20250514", "SWE-agent", "claude-sonnet-4-20250514"),
    ("verified/20250611_moatless_claude-4-sonnet-20250514", "Moatless Tools", "claude-sonnet-4-20250514"),
    ("bash-only/20250726_mini-v1.0.0_claude-sonnet-4-20250514", "mini-SWE-agent", "claude-sonnet-4-20250514"),
]

OUT = Path(__file__).resolve().parent
RAW = OUT / "raw" / "pilot20"


def curl(url):
    r = subprocess.run(["curl", "-sfL", "--retry", "3", url], capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"download failed ({r.returncode}): {url}")
    return r.stdout


def list_keys(prefix):
    """All (key, size) under a prefix in the public bucket."""
    keys, token = [], None
    while True:
        q = {"list-type": "2", "prefix": prefix}
        if token:
            q["continuation-token"] = token
        root = ET.fromstring(curl(BUCKET + "/?" + urllib.parse.urlencode(q)))
        for c in root.findall("s3:Contents", NS):
            keys.append((c.find("s3:Key", NS).text, int(c.find("s3:Size", NS).text)))
        if root.findtext("s3:IsTruncated", namespaces=NS) != "true":
            return keys
        token = root.findtext("s3:NextContinuationToken", namespaces=NS)


def save(key, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(curl(BUCKET + "/" + urllib.parse.quote(key)))


def traj_keys_for(iid, traj_keys, trajs_prefix):
    out = []
    for key, size in traj_keys:
        first = key[len(trajs_prefix):].split("/")[0]
        if first == iid or first.startswith(iid + ".") or first.startswith(iid + "_"):
            out.append((key, size))
    return out


def main():
    keep = {p.split("/", 1)[1] for p, _, _ in SUBMISSIONS}
    old = []
    if (OUT / "pilot20_manifest.jsonl").exists():
        old = [json.loads(l) for l in open(OUT / "pilot20_manifest.jsonl")]
    manifest = [r for r in old if r["submission"] in keep]
    for prefix, framework, model in SUBMISSIONS:
        sub = prefix.split("/", 1)[1]
        print(f"\n== {sub}")
        if any(r["submission"] == sub for r in manifest):
            print("   already in the manifest, keeping those tasks")
            continue
        rng = random.Random(f"{SEED}:{sub}")
        logs_prefix, trajs_prefix = prefix + "/logs/", prefix + "/trajs/"
        log_keys = list_keys(logs_prefix)
        traj_keys = list_keys(trajs_prefix)
        print(f"   {len(log_keys)} log files, {len(traj_keys)} trajectory files in the bucket")
        if not log_keys or not traj_keys:
            print("   !! missing logs or trajectories, skipping")
            continue
        logs_by_id = {}
        for key, size in log_keys:
            parts = key[len(logs_prefix):].split("/")
            if len(parts) >= 2:
                logs_by_id.setdefault(parts[0], []).append((key, size))
        ids = sorted(i for i, files in logs_by_id.items()
                     if any(k.endswith("/report.json") for k, _ in files))
        rng.shuffle(ids)
        need = dict(PER_SUBMISSION)
        per_repo = {}
        for iid in ids:
            if not any(need.values()):
                break
            repo = iid.split("__")[0]
            if per_repo.get(repo, 0) >= MAX_PER_REPO:
                continue
            tk = traj_keys_for(iid, traj_keys, trajs_prefix)
            if not tk:
                continue
            report_key = next(k for k, _ in logs_by_id[iid] if k.endswith("/report.json"))
            try:
                report = json.loads(curl(BUCKET + "/" + urllib.parse.quote(report_key)))
            except Exception as e:
                print(f"   skip {iid}: bad report.json ({e})")
                continue
            entry = report.get(iid, report)
            resolved = bool(entry.get("resolved"))
            bucket = "resolved" if resolved else "unresolved"
            if need[bucket] == 0:
                continue
            files = []
            for key, size in tk + logs_by_id[iid]:
                if size > MAX_FILE_MB * 1024 * 1024:
                    print(f"   skip large file {key} ({size // 1048576} MB)")
                    continue
                rel = key[len(prefix) + 1:]
                save(key, RAW / sub / rel)
                files.append(str((RAW / sub / rel).relative_to(OUT)))
            need[bucket] -= 1
            per_repo[repo] = per_repo.get(repo, 0) + 1
            manifest.append({"submission": sub, "framework": framework, "model": model,
                             "instance_id": iid, "official_resolved": resolved, "files": files})
            print(f"   got {iid:40s} resolved={resolved}  ({len(files)} files)")
        if any(need.values()):
            print(f"   !! could not fill quota, still need {need}")
    order = {p.split("/", 1)[1]: i for i, (p, _, _) in enumerate(SUBMISSIONS)}
    manifest.sort(key=lambda r: order[r["submission"]])
    with open(OUT / "pilot20_manifest.jsonl", "w") as f:
        for row in manifest:
            f.write(json.dumps(row) + "\n")
    raw = OUT / "raw"
    with open(OUT / "pilot20_sha256.txt", "w") as f:
        for rel in sorted(p for r in manifest for p in r["files"]):
            path = OUT / rel
            f.write(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.relative_to(raw)}\n")
    print(f"\nDone: {len(manifest)} tasks. Manifest: {OUT / 'pilot20_manifest.jsonl'}")
    return 0 if len(manifest) == 20 else 1


if __name__ == "__main__":
    sys.exit(main())
