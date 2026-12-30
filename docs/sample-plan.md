# CLI 预览示例

~~~json
{
  "goal": "Show files without writing them",
  "tasks": [
    {"id": "cli", "files": ["cli.py"], "depends": [], "approval": true,
     "acceptance": "preview exits 0 without writes", "rollback": "remove the preview switch"},
    {"id": "tests", "files": ["tests/test_cli.py"], "depends": ["cli"],
     "acceptance": "CLI smoke test passes", "rollback": "remove preview test"}
  ]
}
~~~
