"""Route synthetic media import events into named JSON-line journals."""
import argparse
import json
from contextlib import ExitStack
from pathlib import Path

ROUTES = {"ingest": "ingest.ndjson", "catalog": "catalog.ndjson"}


def route(events, output):
    """Append each validated event to exactly one journal."""
    output.mkdir(exist_ok=True)
    opened = {}
    with events.open(encoding="utf-8") as stream, ExitStack() as stack:
        for line in stream:
            event = json.loads(line)
            if not all(isinstance(event[field], str) and event[field] for field in ("import_id", "message")):
                raise ValueError("import_id and message must be nonempty strings")
            filename = ROUTES.get(event.get("route"), "main.ndjson")
            if filename not in opened:
                opened[filename] = stack.enter_context((output / filename).open("a", encoding="utf-8"))
            print(json.dumps(event, ensure_ascii=False), file=opened[filename])


def main():
    """Route a file of synthetic import events to a local journal directory."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("events", type=Path)
    parser.add_argument("journals", type=Path)
    args = parser.parse_args()
    try:
        route(args.events, args.journals)
    except (ValueError, OSError, TypeError, KeyError) as error:
        parser.exit(2, f"{error}\n")
    return 0
