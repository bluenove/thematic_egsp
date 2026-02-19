#!/usr/bin/env python3
"""Utility to save MCP-extracted data to JSON for offline pipeline use."""
import json
from pathlib import Path


def save_db_data(output_path, keywords, verbatims_citoyens, verbatims_pros, cross_segment):
    """Save pre-extracted MCP data to JSON."""
    data = {
        "keywords": keywords,
        "verbatims_citoyens": verbatims_citoyens,
        "verbatims_pros": verbatims_pros,
        "cross_segment": cross_segment,
    }
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(keywords)} keywords, {len(verbatims_citoyens)} citoyens verbatims, {len(verbatims_pros)} pros verbatims, {len(cross_segment)} cross-segment rows to {output_path}")


if __name__ == "__main__":
    print("Use save_db_data() to save MCP-extracted data")
