#!/usr/bin/env python3
"""Render a project's status report as `STATUS.html` at its root.

The status snapshot helper calls the same renderer after each committed change.
The CLI renders an existing snapshot or a supplied report without changing the JSON.

    python3 status-page.py <project-root> [report.json | --snapshot]     # report from the file, or stdin

Issue and PR titles are user-written strings, so the report never travels in a shell word. It is
embedded with `<`, `>` and `&` escaped, so nothing in it can close the script tag it sits in, and
the template inserts every string as text, never as markup.

The page is written to a scratch file beside it and moved into place, so a failed run leaves the
existing page untouched.

Exit: 0 written (the path is printed)   2 usage, or no such project root   3 the report is not a
JSON object   4 the template is missing or carries no placeholder   5 the page could not be written
"""

import json
import os
import sys
import tempfile
import runpy

PLACEHOLDER = "/*__PROJECT_STATUS__*/"
TEMPLATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir,
                        "status-template.html")


class RenderError(ValueError):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def render_page(root, report):
    """Atomically replace the HTML with a render of the caller's exact report."""
    try:
        with open(TEMPLATE, encoding="utf-8") as handle:
            template = handle.read()
    except OSError as err:
        raise RenderError(4, f"cannot read the template: {err}") from err
    if template.count(PLACEHOLDER) != 1:
        raise RenderError(4, f"the template carries {template.count(PLACEHOLDER)} placeholders, expected 1")

    data = (json.dumps(report, ensure_ascii=False)
            .replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e"))
    page = template.replace(PLACEHOLDER, data)

    target = os.path.join(root, "STATUS.html")
    scratch = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n",
                                         dir=root, delete=False) as handle:
            scratch = handle.name
            handle.write(page)
        os.replace(scratch, target)
    except OSError as err:
        try:
            if scratch is not None:
                os.remove(scratch)
        except OSError:
            pass
        raise RenderError(5, f"cannot write {target}: {err}") from err
    return target


def main(argv):
    if len(argv) not in (2, 3):
        print("usage: status-page.py <project-root> [report.json | --snapshot]", file=sys.stderr)
        return 2
    root = argv[1]
    if not os.path.isdir(root):
        print("status-page.py: %s is not a directory" % root, file=sys.stderr)
        return 2

    try:
        if len(argv) == 3 and argv[2] == "--snapshot":
            store = runpy.run_path(os.path.join(os.path.dirname(__file__), "status-snapshot.py"))
            path = store["snapshot"](store["Path"](root))
            # Read and install under the writers’ lock, never publish an older snapshot.
            with store["locked"](path.with_suffix(".json.lock")):
                target = render_page(root, store["current"](path))
            print(target)
            return 0
        elif len(argv) == 3:
            with open(argv[2], encoding="utf-8-sig") as handle:
                report = json.load(handle)
        else:
            report = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
    except RenderError as err:
        print(f"status-page.py: {err}", file=sys.stderr)
        return err.code
    except (OSError, ValueError) as err:
        print("status-page.py: cannot read the report as JSON: %s" % err, file=sys.stderr)
        return 3
    if not isinstance(report, dict):
        print("status-page.py: the report is not a JSON object", file=sys.stderr)
        return 3

    try:
        print(render_page(root, report))
    except RenderError as err:
        print(f"status-page.py: {err}", file=sys.stderr)
        return err.code
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
