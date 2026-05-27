"""
Convert JSON export files in data/data_json/ to CSV files in data/,
matching the format of data/yc113.csv.
"""

import json
import csv
import os
import glob

# CSV columns in order
COLUMNS = [
    "SubjectID", "block", "environment", "round", "reward", "startTime",
    "reachNumber", "startWall", "endWall", "score", "eventArray", "gamestate",
    "keypressTimeStamps", "keytapNumberArray", "keytapValueArray",
    "posX", "posY", "reachTimestamp"
]

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_DIR = os.path.join(BASE_DIR, "data", "data_json")
OUT_DIR = os.path.join(BASE_DIR, "data")


def fmt_array(arr):
    """Format a list as a Python-style string representation."""
    if arr is None:
        return ""
    return str(arr)


def trial_to_row(trial, subject_id):
    is_reach = trial.get("reachNumber") is not None

    # keypressTimeStamps: only populated for round-level trials
    kp_ts = trial.get("keyPressTimestampArray")
    if kp_ts and not all(v is None for v in kp_ts):
        keypress_ts = fmt_array(kp_ts)
    else:
        keypress_ts = ""

    # reward: populated for round-level trials, empty for reach trials
    reward = trial.get("rewardValue")
    reward_str = "" if reward is None else reward

    return {
        "SubjectID": subject_id,
        "block": trial.get("block", ""),
        "environment": trial.get("environment", ""),
        "round": trial.get("round", ""),
        "reward": reward_str,
        "startTime": trial.get("sessionStartTime", ""),
        "reachNumber": "" if not is_reach else trial["reachNumber"],
        "startWall": trial.get("startWall") or "",
        "endWall": trial.get("endWall") or "",
        "score": trial.get("currScore", ""),
        "eventArray": fmt_array(trial.get("eventArray")),
        "gamestate": fmt_array(trial.get("gameStateArray")),
        "keypressTimeStamps": keypress_ts,
        "keytapNumberArray": fmt_array(trial.get("keytapNumberArray")),
        "keytapValueArray": fmt_array(trial.get("keytapValueArray")),
        "posX": fmt_array(trial.get("posXArray")),
        "posY": fmt_array(trial.get("posYArray")),
        "reachTimestamp": fmt_array(trial.get("reachTimestampArray")),
    }


def convert(json_path):
    with open(json_path) as f:
        data = json.load(f)

    subject_id = data["subject"]["id"]
    trials = data["trials"]

    out_path = os.path.join(OUT_DIR, f"{subject_id}.csv")
    with open(out_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        for trial in trials.values():
            writer.writerow(trial_to_row(trial, subject_id))

    print(f"Written: {out_path} ({len(trials)} rows)")


if __name__ == "__main__":
    json_files = glob.glob(os.path.join(JSON_DIR, "*.json"))
    if not json_files:
        print("No JSON files found in", JSON_DIR)
    for jf in sorted(json_files):
        convert(jf)
