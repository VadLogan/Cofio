# Example: Project facts of a small API

## Project facts

Everything specific to this product. The skills and agents in `.claude/` hold only the process and read the facts here, so a new fact goes here, not there.

### Product

Shop API: a small REST API that the flower shop's own website calls to show an order total. It is live.

### Repos

| Tag | Path | Owns | Tests |
| --- | --- | --- | --- |
| `app` | `.` | The API (`shop/`) and its tests (`tests/`) | `python3 -m unittest` |

The tag is used in `Repos:`, in `tasks.md` and in worktree names.

Main branch: `master`. Code host: none yet (no remote), so features and fixes stop before the PR.

### Documents

The project's own documents. Read one when its last column fits, not all of them.

| Document | Where | Read it when | Group |
| --- | --- | --- | --- |
| Requirements | `docs/requirements.md` | writing or reviewing a spec | Product |
| Architecture | `docs/ARCHITECTURE.md` | changing anything in `shop/`: it says what belongs in which module | Technical |
| Readme | `README.md` | the Python version or the test command changes | Running it |

### Contract

None between repos: there is only one. The shop's website, whose code is not here, depends on the live API, so **the response format of today's requests must not change**:

- Request: POST (any path is accepted) with a JSON list of `{"n": <quantity>, "price": <price>}`.
- Response: status 200 with the total as plain text and nothing else, for example `3.00` for `[{"n": 2, "price": "1.50"}]`.

New input, such as a discount code, must be optional: a request without it gets the same response as today.

### Bugs

`app` has bugs. The best report is the request body, the response it got and the response it should get.

### Design

None: the API has no screens. Request and response examples go in the spec.

### Stack and review points

- **Versions:** Python 3.12 or newer, set by `requires-python` in `pyproject.toml`.
- **Dependencies:** none, only the standard library (`http.server`, `json`, `decimal`), so there is nothing to audit. No type checker or linter is set up.
- **Structure:** `shop/api.py` only parses requests; rules live in `shop/orders.py`, which must not import the web layer.
- **Money:** `Decimal` from input to output, never a calculation in `float`.
- **Untrusted input:** the whole request: `Content-Length`, the JSON and its shape, quantities, prices, and later discount codes.
- **Real sizes:** not known. `HTTPServer` handles one request at a time, so a slow request holds up the others.

### Safety

- The API is live. Test only against a copy you started on this machine, never against the live address.
- `python3 -m shop.api` always uses `127.0.0.1:8080`. If something already listens there (`lsof -nP -iTCP:8080 -sTCP:LISTEN`), don't stop it: use a free port as under "How QA tests". Stop only servers you started.
- Don't deploy.

### How QA tests

| What | How |
| --- | --- |
| Rules | `python3 -m unittest`, then temporary tests for the acceptance criteria |
| API | Start `python3 -m shop.api`, then `curl -i --data '[{"n":2,"price":"1.50"}]' http://127.0.0.1:8080/` returns `3.00` |
| API when port 8080 is taken | `python3 -c 'from http.server import HTTPServer; from shop.api import Handler; HTTPServer(("127.0.0.1", 8090), Handler).serve_forever()'`, then the same `curl` on 8090 |
| Today's requests | Send the same request to `master` and to the branch: status and body must be equal, except where the bug being fixed says otherwise |
