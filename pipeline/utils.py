"""Utilitaires partagés du pipeline."""
import json
import time
from pathlib import Path
from datetime import datetime


def save_artefact(data, output_dir, filename):
    path = Path(output_dir) / filename
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"  -> Artefact sauvegardé: {path.name} ({path.stat().st_size / 1024:.1f} KB)")
    return path


def load_artefact(output_dir, filename):
    path = Path(output_dir) / filename
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def timer(label):
    """Context manager pour chronométrer une étape."""
    class Timer:
        def __enter__(self):
            self.start = time.time()
            print(f"\n{'='*60}")
            print(f"  {label}")
            print(f"{'='*60}")
            return self
        def __exit__(self, *args):
            elapsed = time.time() - self.start
            print(f"  [{label}] terminé en {elapsed:.1f}s")
    return Timer()


def write_manifest(output_dir, theme_key, theme_name, steps_completed, artefacts):
    manifest = {
        "pipeline_version": "1.0.0",
        "theme_key": theme_key,
        "theme_name": theme_name,
        "generated_at": datetime.now().isoformat(),
        "steps_completed": steps_completed,
        "artefacts": artefacts,
    }
    save_artefact(manifest, output_dir, "MANIFEST.json")
    return manifest
