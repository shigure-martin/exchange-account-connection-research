#!/usr/bin/env python3
"""Fetch public research references without cookies or authentication."""

import argparse
import concurrent.futures
import datetime
import hashlib
import html.parser
import json
from pathlib import Path
import urllib.error
import urllib.request


class TextExtractor(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.hidden_depth = 0
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "noscript"}:
            self.hidden_depth += 1
        if tag in {"p", "div", "section", "li", "tr", "h1", "h2", "h3", "br"}:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in {"script", "style", "noscript"} and self.hidden_depth:
            self.hidden_depth -= 1
        if tag in {"p", "div", "section", "li", "tr", "h1", "h2", "h3"}:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.hidden_depth:
            self.parts.append(data)

    def text(self):
        return "\n".join(
            line.strip() for line in "".join(self.parts).splitlines() if line.strip()
        )


def fetch(source, cache):
    result = dict(source)
    result["retrieved_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    try:
        request = urllib.request.Request(
            source.get("retrieval_url", source["url"]),
            headers={"User-Agent": "ExchangeConnectionResearch/1.0"},
        )
        with urllib.request.urlopen(request, timeout=45) as response:
            payload = response.read(12 * 1024 * 1024 + 1)
            if len(payload) > 12 * 1024 * 1024:
                raise ValueError("Response exceeds 12 MiB")
            result["status"] = response.status
            result["resolved_url"] = response.url
            result["content_type"] = response.headers.get("Content-Type", "")
        result["bytes"] = len(payload)
        result["sha256"] = hashlib.sha256(payload).hexdigest()
        text = payload.decode("utf-8", errors="replace")
        if "html" in result["content_type"]:
            parser = TextExtractor()
            parser.feed(text)
            text = parser.text()
        result["text_characters"] = len(text)
        result["fetch_result"] = "retrieved" if text.strip() else "empty_response"
        (cache / (source["id"] + ".txt")).write_text(text, encoding="utf-8")
        (cache / (source["id"] + ".raw")).write_bytes(payload)
    except (urllib.error.URLError, TimeoutError, ValueError, OSError) as error:
        result["fetch_result"] = "failed"
        result["error"] = str(error)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args()
    sources = json.loads(args.catalog.read_text(encoding="utf-8"))
    identifiers = [source["id"] for source in sources]
    if len(identifiers) != len(set(identifiers)) or any(
        not identifier.replace("-", "").isalnum() for identifier in identifiers
    ):
        parser.error("Source IDs must be unique alphanumeric/hyphen identifiers")
    args.cache.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        results = list(executor.map(lambda source: fetch(source, args.cache), sources))
    args.manifest.parent.mkdir(parents=True, exist_ok=True)
    args.manifest.write_text(
        json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    for result in results:
        print(result["id"], result["fetch_result"], result.get("bytes", ""))
    return 1 if any(result["fetch_result"] != "retrieved" for result in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
