"""Shared helpers for the interactive-code-review scripts."""
import json
import os
import re
import subprocess

TEST_PATH_PATTERN = re.compile(r'(^|/)(tests?|__tests__|__mocks__)/|(^|/)test_[^/]*$|_test\.[^/]*$|\.(test|spec)\.[^/]*$|(^|/)conftest\.py$')


def git(repo, *args):
    """Run a git command in the repository and return its output."""
    result = subprocess.run(['git', '-C', repo, *args], capture_output=True, text=True)
    if result.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed:\n{result.stderr.strip()}")
    return result.stdout


def load_config(review_dir):
    """Read the config that setup_review.py wrote for this review folder."""
    config_path = os.path.join(review_dir, 'walkthrough', 'config.json')
    if not os.path.exists(config_path):
        raise SystemExit(f'No {config_path}. Run setup_review.py for this review folder first.')
    with open(config_path) as config_file:
        return json.load(config_file)


def is_test_path(path):
    """Say whether a repository path looks like a test file."""
    return bool(TEST_PATH_PATTERN.search(path))
