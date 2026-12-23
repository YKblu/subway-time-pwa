#!/usr/bin/env python3
"""Strict security & integrity validator for data/stations.json."""
import json
import re
import sys

HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")
BAD_CHARS_RE = re.compile(r"[<>\"'`]|javascript:|data:", re.I)
REQUIRED_REGIONS = {"capital", "busan", "daegu", "daejeon", "gwangju"}
MIN_TOTAL_STATIONS = 700  # guard against sudden truncated/poisoned data

def check_text(val, label, max_len=40):
    if not isinstance(val, str) or not val.strip():
        raise ValueError(f"{label}: empty or non-string")
    if len(val) > max_len:
        raise ValueError(f"{label}: too long ({len(val)} > {max_len}): {val!r}")
    if BAD_CHARS_RE.search(val):
        raise ValueError(f"{label}: disallowed characters in {val!r}")

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "data/stations.json"
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, dict):
        raise ValueError("Root must be a JSON object")
    missing = REQUIRED_REGIONS - set(data.keys())
    if missing:
        raise ValueError(f"Missing regions: {sorted(missing)}")

    total_unique = 0
    for rk, rv in data.items():
        check_text(rv.get("name"), f"{rk}.name", 20)
        lines = rv.get("lines")
        if not isinstance(lines, list) or not lines:
            raise ValueError(f"{rk}.lines must be a non-empty list")

        adj = {}
        stations = set()
        line_ids = set()

        def add_edge(a, b):
            adj.setdefault(a, set()).add(b)
            adj.setdefault(b, set()).add(a)

        for ln in lines:
            lid = ln.get("id")
            check_text(lid, f"{rk}.line.id", 24)
            if lid in line_ids:
                raise ValueError(f"Duplicate line id {lid} in {rk}")
            line_ids.add(lid)
            check_text(ln.get("name"), f"{rk}.{lid}.name", 24)
            color = ln.get("color", "")
            if not HEX_RE.match(color):
                raise ValueError(f"Invalid HEX color {color!r} in {rk}.{lid}")
            step = ln.get("step")
            if not isinstance(step, (int, float)) or not (0.5 <= step <= 20):
                raise ValueError(f"Invalid step {step!r} in {rk}.{lid}")
            st_list = ln.get("stations")
            if not isinstance(st_list, list) or len(st_list) < 2:
                raise ValueError(f"{rk}.{lid}.stations must have >= 2 stations")
            for s in st_list:
                check_text(s, f"{rk}.{lid}.station", 30)
                stations.add(s)
            for i in range(1, len(st_list)):
                add_edge(st_list[i-1], st_list[i])
            if ln.get("loop") and len(st_list) > 2:
                add_edge(st_list[-1], st_list[0])
            for br in ln.get("branches", []):
                bst = br.get("stations", [])
                for s in bst:
                    check_text(s, f"{rk}.{lid}.branch.station", 30)
                    stations.add(s)
                for i in range(1, len(bst)):
                    add_edge(bst[i-1], bst[i])

        if rv.get("defaultStart") not in stations:
            raise ValueError(f"{rk}.defaultStart missing from stations")
        for h in rv.get("hubs", []):
            if h not in stations:
                raise ValueError(f"{rk}.hub {h!r} missing from stations")
        for lh in rv.get("lightHeaders", []):
            if lh not in line_ids:
                raise ValueError(f"{rk}.lightHeaders {lh!r} missing from line ids")

        # Connectivity check
        start = rv["defaultStart"]
        seen = {start}
        stack = [start]
        while stack:
            cur = stack.pop()
            for nxt in adj.get(cur, ()):
                if nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        unreach = stations - seen
        if unreach:
            raise ValueError(f"{rk}: unreachable stations: {sorted(unreach)[:10]}")

        total_unique += len(stations)
        print(f"OK {rk}: {len(lines)} lines, {len(stations)} stations")

    if total_unique < MIN_TOTAL_STATIONS:
        raise ValueError(f"Total stations too low: {total_unique} < {MIN_TOTAL_STATIONS}")
    print(f"PASS: total {total_unique} stations validated.")

if __name__ == "__main__":
    main()
