# Engine API truth (local)

Probes and script pins from `docs/UE-API-TRUTH.md` land here as `*.json` and stay
gitignored. They are not `PROJECT_TRUTH.md`.

Pin a reviewed editor script (user only). The same command overwrites the hash after you change the file. Agents cannot pass `--by user`.

```
python tools/ue_api_truth.py pin --script tools/ccgs_probe_python_truth.py --by user
python tools/ue_api_truth.py check --script tools/ccgs_probe_python_truth.py
```

Then, with a game `.uproject` and `PythonScriptPlugin` enabled:

```
python tools/ue_run.py python --script tools/ccgs_probe_python_truth.py --engine 5.7
python tools/ue_api_truth.py extract --log <Saved/CCGS/.../editor.log>
python tools/ue_api_truth.py merge --pin 5.7 --python production/qa/truth/python_5.7.json --uproject <Game>.uproject --out production/qa/truth/api_truth_5.7.json
```

On 5.8, MCP read-only (editor already serving, plugins on):

```
python tools/ue_run.py mcp --port 8000 --write .mcp.json
python tools/ue_mcp_readonly.py list --url http://127.0.0.1:8000/mcp
```

`confidence: partial` is expected until a C++ symbol grep is added with `--cpp`.
