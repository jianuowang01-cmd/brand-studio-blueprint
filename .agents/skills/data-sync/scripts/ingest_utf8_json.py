#!/usr/bin/env python3
"""
ingest_utf8_json.py — Encoding-safe CSV/TSV/JSON -> UTF-8 JSON ingestor.
防乱码数据转码入库脚本：自动识别 UTF-8-SIG / UTF-8 / GB18030，输出无 BOM 的 UTF-8 JSON 并打印 ?v=<hash>。
"""

import argparse
import csv
import hashlib
import io
import json
import os
import sys

ENCODINGS = ("utf-8-sig", "utf-8", "gb18030")


def decode_bytes(raw: bytes):
    for enc in ENCODINGS:
        try:
            text = raw.decode(enc)
            return text, enc
        except UnicodeDecodeError:
            continue
    raise ValueError("Unable to decode input file with utf-8-sig, utf-8, or gb18030.")


def load_records(input_path: str):
    with open(input_path, "rb") as f:
        raw = f.read()
    text, used_encoding = decode_bytes(raw)

    ext = os.path.splitext(input_path)[1].lower()
    if ext == ".json":
        data = json.loads(text)
        if not isinstance(data, list):
            raise ValueError("JSON dataset must be a top-level array of objects.")
        return data, used_encoding

    delimiter = "\t" if ext == ".tsv" else ","
    reader = csv.DictReader(io.StringIO(text), delimiter=delimiter)
    rows = []
    for row in reader:
        cleaned = {
            (k.strip() if isinstance(k, str) else k): (v.strip() if isinstance(v, str) else v)
            for k, v in row.items()
            if k is not None
        }
        if any(str(v).strip() for v in cleaned.values()):
            rows.append(cleaned)
    return rows, used_encoding


def main():
    parser = argparse.ArgumentParser(description="Transcode CSV/TSV/JSON into clean UTF-8 JSON.")
    parser.add_argument("--input", required=True, help="Source .csv, .tsv, or .json file")
    parser.add_argument("--output", required=True, help="Destination UTF-8 .json path")
    parser.add_argument("--pretty", action="store_true", help="Pretty-print JSON with 2-space indent")
    args = parser.parse_args()

    rows, used_encoding = load_records(args.input)
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)

    serialized = json.dumps(
        rows,
        ensure_ascii=False,
        indent=2 if args.pretty else None,
        separators=None if args.pretty else (",", ":"),
    ) + "\n"
    payload = serialized.encode("utf-8")

    with open(args.output, "wb") as f:
        f.write(payload)

    short_hash = hashlib.sha256(payload).hexdigest()[:16]
    print(f"OK  source_encoding={used_encoding} rows={len(rows)} bytes={len(payload)}")
    print(f"HASH  ?v={short_hash}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
