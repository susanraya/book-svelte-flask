"""Write the API's OpenAPI document, the source of the frontend's typed API client.

Run from backend/: `python -m scripts.export_openapi ../frontend/src/api/openapi.json`.
The frontend's `npm run gen:api` runs it, then generates src/api/schema.ts from the file.
The document needs no database: `create_app()` creates its tables in an in-memory one.
"""

import argparse
import json
import os
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="Write the API's OpenAPI document.")
    parser.add_argument("output", type=Path, help="where to write the JSON document")
    output: Path = parser.parse_args().output
    os.environ["DATABASE_URL"] = "sqlite://"
    from app import create_app

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(create_app().api_doc, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {output}")


if __name__ == "__main__":
    main()
