import json
from pathlib import Path


def _validate_data_stream(event: dict):
    if type(event) != dict:
        raise TypeError(f"Event must be dict, is currently {type(event)}.")

    required_keys = ["time_ns"]
    for req_key in required_keys:
        if req_key not in event.keys():
            raise ValueError(f"Event {event} is missing key: {req_key}.")

def serialize_to_json(events: list, output_path: str | Path) -> None:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8", newline="\n") as f:
        for event in events:
            _validate_data_stream(event)
            line = json.dumps(event, separators=(",", ":"))
            f.write(line + "\n")

