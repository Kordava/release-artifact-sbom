"""Verify release-artifact-sbom through its installed CLI."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path



def command(*args, expected=0, input=None, cwd=None):
    """Run the installed command and require the expected exit status."""
    result = subprocess.run(["release-artifact-sbom", *args], input=input, text=True, cwd=cwd,
                            capture_output=True, timeout=12)
    if result.returncode != expected:
        raise AssertionError(f"status {result.returncode}: {result.stderr}")
    return result


class CommandTests(unittest.TestCase):
    """Exercise the external command and its resulting state."""


    def test_artifact_join(self):
        """Keep exactly the measured component and report the absent package."""
        example = Path(__file__).resolve().parents[1] / "examples"
        result = command(example / "components.json")
        self.assertIn("audio-missing: artifacts/missing.whl", result.stderr)
        self.assertEqual(json.loads(result.stdout), {
            "bomFormat": "CycloneDX", "specVersion": "1.5", "version": 1,
            "components": [{"type": "library", "name": "museum-label", "version": "1.2",
                            "purl": "pkg:pypi/museum-label@1.2",
                            "hashes": [{"alg": "SHA-256", "content":
                                        "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"}]}]
        })


if __name__ == "__main__":
    unittest.main()
