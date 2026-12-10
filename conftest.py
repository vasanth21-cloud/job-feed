# Empty on purpose: its presence makes pytest put the repo root on sys.path,
# so plain `pytest -q` can import `jobfeed` (not only `python -m pytest`).
