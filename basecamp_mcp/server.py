"""Basecamp MCP Server.

Exposes Basecamp CLI commands as MCP tools. Each tool shells out to the
`basecamp` binary with `--agent` flag, so all auth/config/output is handled
by the CLI.

Usage:
    basecamp-mcp                      # HTTP on :8818
    basecamp-mcp --transport stdio    # stdio for local Claude Code
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from typing import Any

from fastmcp import FastMCP

mcp = FastMCP(
    "Basecamp",
    instructions="Basecamp project management tools. Requires `basecamp` CLI to be installed and authenticated.",
)

# ---------------------------------------------------------------------------
# CLI execution
# ---------------------------------------------------------------------------

BASECAMP_BINARY = os.environ.get("BASECAMP_BINARY", "basecamp")


def run_basecamp(args: list[str]) -> str:
    """Execute the basecamp CLI and return its output."""
    binary = BASECAMP_BINARY
    if binary == "basecamp":
        resolved = shutil.which("basecamp")
        if resolved is None:
            return json.dumps({"error": "basecamp CLI not found on PATH. Install it first."})
        binary = resolved

    cmd = [binary, "--agent", *args]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        output = result.stdout.strip()
        if result.returncode != 0:
            err_output = result.stderr.strip() or output or f"Command failed with exit code {result.returncode}"
            return err_output
        return output or "(no output)"
    except subprocess.TimeoutExpired:
        return json.dumps({"error": "Command timed out after 60 seconds"})
    except Exception as e:
        return json.dumps({"error": str(e)})


def build_args(
    command: str,
    action: str | None = None,
    *,
    account: str | None = None,
    project: str | None = None,
    todolist: str | None = None,
    positional: str | list[str] | None = None,
    **flags: Any,
) -> list[str]:
    """Build CLI argument list from structured parameters."""
    args = [command]
    if action:
        args.append(action)

    # Global context flags
    if account:
        args.extend(["--account", str(account)])
    if project:
        args.extend(["--project", str(project)])
    if todolist:
        args.extend(["--todolist", str(todolist)])

    # Positional arguments
    if positional is not None:
        if isinstance(positional, list):
            args.extend(str(p) for p in positional)
        else:
            args.append(str(positional))

    # Named flags
    for key, value in flags.items():
        if value is None:
            continue
        flag = f"--{key.replace('_', '-')}"
        if isinstance(value, bool):
            if value:
                args.append(flag)
        elif isinstance(value, list):
            for item in value:
                args.extend([flag, str(item)])
        else:
            args.extend([flag, str(value)])

    return args


# ---------------------------------------------------------------------------
# Core commands
# ---------------------------------------------------------------------------


# --- Projects ---

@mcp.tool
def basecamp_projects_list(
    account: str | None = None,
    status: str | None = None,
    limit: int | None = None,
    page: int | None = None,
) -> str:
    """List Basecamp projects."""
    return run_basecamp(build_args("projects", "list", account=account, status=status, limit=limit, page=page))


@mcp.tool
def basecamp_projects_show(project: str, account: str | None = None) -> str:
    """Show details of a specific project."""
    return run_basecamp(build_args("projects", "show", account=account, positional=project))


@mcp.tool
def basecamp_projects_create(name: str, account: str | None = None, description: str | None = None) -> str:
    """Create a new project."""
    return run_basecamp(build_args("projects", "create", account=account, positional=name, description=description))


# --- Todos ---

@mcp.tool
def basecamp_todos_list(
    project: str | None = None,
    todolist: str | None = None,
    account: str | None = None,
    assignee: str | None = None,
    status: str | None = None,
    completed: bool = False,
    overdue: bool = False,
    limit: int | None = None,
    page: int | None = None,
    sort: str | None = None,
) -> str:
    """List todos in a project or todolist."""
    return run_basecamp(build_args(
        "todos", "list",
        account=account, project=project, todolist=todolist,
        assignee=assignee, status=status, completed=completed,
        overdue=overdue, limit=limit, page=page, sort=sort,
    ))


@mcp.tool
def basecamp_todos_show(todo_id: str, account: str | None = None, project: str | None = None) -> str:
    """Show details of a specific todo."""
    return run_basecamp(build_args("todos", "show", account=account, project=project, positional=todo_id))


@mcp.tool
def basecamp_todos_create(
    content: str,
    project: str | None = None,
    todolist: str | None = None,
    account: str | None = None,
    assignee: str | None = None,
    due: str | None = None,
    description: str | None = None,
) -> str:
    """Create a new todo."""
    return run_basecamp(build_args(
        "todos", "create",
        account=account, project=project, todolist=todolist,
        positional=content, assignee=assignee, due=due, description=description,
    ))


@mcp.tool
def basecamp_todos_complete(todo_ids: str, account: str | None = None, project: str | None = None) -> str:
    """Complete one or more todos. Pass space-separated IDs."""
    ids = todo_ids.split()
    return run_basecamp(build_args("todos", "complete", account=account, project=project, positional=ids))


@mcp.tool
def basecamp_todos_uncomplete(todo_ids: str, account: str | None = None, project: str | None = None) -> str:
    """Uncomplete (reopen) one or more todos."""
    ids = todo_ids.split()
    return run_basecamp(build_args("todos", "uncomplete", account=account, project=project, positional=ids))


@mcp.tool
def basecamp_todos_update(
    todo_id: str,
    account: str | None = None,
    project: str | None = None,
    content: str | None = None,
    description: str | None = None,
    due: str | None = None,
    assignee: str | None = None,
) -> str:
    """Update a todo."""
    return run_basecamp(build_args(
        "todos", "update",
        account=account, project=project, positional=todo_id,
        content=content, description=description, due=due, assignee=assignee,
    ))


# --- Todolists ---

@mcp.tool
def basecamp_todolists_list(
    project: str | None = None,
    account: str | None = None,
    limit: int | None = None,
) -> str:
    """List todolists in a project."""
    return run_basecamp(build_args("todolists", "list", account=account, project=project, limit=limit))


@mcp.tool
def basecamp_todolists_show(todolist_id: str, account: str | None = None, project: str | None = None) -> str:
    """Show a specific todolist."""
    return run_basecamp(build_args("todolists", "show", account=account, project=project, positional=todolist_id))


@mcp.tool
def basecamp_todolists_create(
    name: str,
    project: str | None = None,
    account: str | None = None,
    description: str | None = None,
) -> str:
    """Create a new todolist."""
    return run_basecamp(build_args("todolists", "create", account=account, project=project, positional=name, description=description))


# --- Messages ---

@mcp.tool
def basecamp_messages_list(
    project: str | None = None,
    account: str | None = None,
    limit: int | None = None,
    page: int | None = None,
) -> str:
    """List messages in a project."""
    return run_basecamp(build_args("messages", "list", account=account, project=project, limit=limit, page=page))


@mcp.tool
def basecamp_messages_show(message_id: str, account: str | None = None, project: str | None = None) -> str:
    """Show a specific message."""
    return run_basecamp(build_args("messages", "show", account=account, project=project, positional=message_id))


@mcp.tool
def basecamp_messages_create(
    subject: str,
    project: str | None = None,
    account: str | None = None,
    content: str | None = None,
    category: str | None = None,
) -> str:
    """Create a new message in a project."""
    return run_basecamp(build_args(
        "messages", "create",
        account=account, project=project, positional=subject,
        content=content, category=category,
    ))


# --- Comments ---

@mcp.tool
def basecamp_comments_create(
    content: str,
    on: str,
    account: str | None = None,
    project: str | None = None,
) -> str:
    """Add a comment to an item (todo, message, etc.)."""
    return run_basecamp(build_args("comments", "create", account=account, project=project, positional=content, on=on))


@mcp.tool
def basecamp_comments_list(
    on: str,
    account: str | None = None,
    project: str | None = None,
    limit: int | None = None,
) -> str:
    """List comments on an item."""
    return run_basecamp(build_args("comments", "list", account=account, project=project, on=on, limit=limit))


# --- Chat ---

@mcp.tool
def basecamp_chat_list(account: str | None = None, project: str | None = None) -> str:
    """List campfire chat rooms."""
    return run_basecamp(build_args("chat", "list", account=account, project=project))


@mcp.tool
def basecamp_chat_messages(
    room: str | None = None,
    account: str | None = None,
    project: str | None = None,
    limit: int | None = None,
) -> str:
    """Show messages in a campfire room."""
    return run_basecamp(build_args("chat", "messages", account=account, project=project, room=room, limit=limit))


@mcp.tool
def basecamp_chat_post(
    content: str,
    room: str | None = None,
    account: str | None = None,
    project: str | None = None,
) -> str:
    """Post a message to a campfire room."""
    return run_basecamp(build_args("chat", "post", account=account, project=project, positional=content, room=room))


# --- Cards (Kanban) ---

@mcp.tool
def basecamp_cards_list(
    project: str | None = None,
    account: str | None = None,
    limit: int | None = None,
    column: str | None = None,
) -> str:
    """List Kanban cards."""
    return run_basecamp(build_args("cards", "list", account=account, project=project, limit=limit, column=column))


@mcp.tool
def basecamp_cards_show(card_id: str, account: str | None = None, project: str | None = None) -> str:
    """Show a specific card."""
    return run_basecamp(build_args("cards", "show", account=account, project=project, positional=card_id))


@mcp.tool
def basecamp_cards_create(
    title: str,
    project: str | None = None,
    account: str | None = None,
    column: str | None = None,
    content: str | None = None,
) -> str:
    """Create a new Kanban card."""
    return run_basecamp(build_args("cards", "create", account=account, project=project, positional=title, column=column, content=content))


@mcp.tool
def basecamp_cards_move(
    card_id: str,
    column: str,
    account: str | None = None,
    project: str | None = None,
) -> str:
    """Move a card to a different column."""
    return run_basecamp(build_args("cards", "move", account=account, project=project, positional=card_id, column=column))


@mcp.tool
def basecamp_cards_columns(account: str | None = None, project: str | None = None) -> str:
    """List card table columns."""
    return run_basecamp(build_args("cards", "columns", account=account, project=project))


# --- Files ---

@mcp.tool
def basecamp_files_list(
    project: str | None = None,
    account: str | None = None,
    limit: int | None = None,
) -> str:
    """List files in a project."""
    return run_basecamp(build_args("files", "list", account=account, project=project, limit=limit))


@mcp.tool
def basecamp_files_show(file_id: str, account: str | None = None, project: str | None = None) -> str:
    """Show file details."""
    return run_basecamp(build_args("files", "show", account=account, project=project, positional=file_id))


# --- Schedule ---

@mcp.tool
def basecamp_schedule_entries(
    project: str | None = None,
    account: str | None = None,
    limit: int | None = None,
) -> str:
    """List schedule entries."""
    return run_basecamp(build_args("schedule", "entries", account=account, project=project, limit=limit))


@mcp.tool
def basecamp_schedule_create(
    title: str,
    starts_at: str,
    project: str | None = None,
    account: str | None = None,
    ends_at: str | None = None,
    description: str | None = None,
    all_day: bool = False,
) -> str:
    """Create a schedule entry."""
    return run_basecamp(build_args(
        "schedule", "create",
        account=account, project=project, positional=title,
        starts_at=starts_at, ends_at=ends_at, description=description, all_day=all_day,
    ))


# --- People ---

@mcp.tool
def basecamp_people_list(account: str | None = None, project: str | None = None) -> str:
    """List people in the account or project."""
    return run_basecamp(build_args("people", "list", account=account, project=project))


@mcp.tool
def basecamp_people_show(person_id: str, account: str | None = None) -> str:
    """Show a person's profile."""
    return run_basecamp(build_args("people", "show", account=account, positional=person_id))


# --- Search & Browse ---

@mcp.tool
def basecamp_search(query: str, account: str | None = None, project: str | None = None) -> str:
    """Search across Basecamp projects."""
    return run_basecamp(build_args("search", account=account, project=project, positional=query))


@mcp.tool
def basecamp_show(item_id: str, account: str | None = None) -> str:
    """Show any Basecamp item by ID."""
    return run_basecamp(build_args("show", account=account, positional=item_id))


@mcp.tool
def basecamp_recordings_list(
    account: str | None = None,
    type: str | None = None,
    status: str | None = None,
    limit: int | None = None,
    sort: str | None = None,
) -> str:
    """Browse content by type across projects (Todo, Message, Upload, etc.)."""
    kwargs: dict[str, Any] = {}
    if type:
        kwargs["type"] = type
    if status:
        kwargs["status"] = status
    if limit:
        kwargs["limit"] = limit
    if sort:
        kwargs["sort"] = sort
    return run_basecamp(build_args("recordings", "list", account=account, **kwargs))


# --- Events ---

@mcp.tool
def basecamp_events(
    account: str | None = None,
    project: str | None = None,
    limit: int | None = None,
) -> str:
    """View change history / activity events."""
    return run_basecamp(build_args("events", account=account, project=project, limit=limit))


# --- Accounts ---

@mcp.tool
def basecamp_accounts_list() -> str:
    """List available Basecamp accounts."""
    return run_basecamp(build_args("accounts", "list"))


# --- Me ---

@mcp.tool
def basecamp_me(account: str | None = None) -> str:
    """Show current user profile."""
    return run_basecamp(build_args("me", account=account))


# --- Shortcuts ---

@mcp.tool
def basecamp_todo(
    content: str,
    project: str | None = None,
    todolist: str | None = None,
    account: str | None = None,
    assignee: str | None = None,
    due: str | None = None,
    description: str | None = None,
) -> str:
    """Quick-create a todo (shortcut for todos create)."""
    return run_basecamp(build_args(
        "todo",
        account=account, project=project, todolist=todolist,
        positional=content, assignee=assignee, due=due, description=description,
    ))


@mcp.tool
def basecamp_done(todo_ids: str, account: str | None = None, project: str | None = None) -> str:
    """Complete one or more todos (shortcut). Pass space-separated IDs."""
    ids = todo_ids.split()
    return run_basecamp(build_args("done", account=account, project=project, positional=ids))


@mcp.tool
def basecamp_comment(
    content: str,
    on: str,
    account: str | None = None,
    project: str | None = None,
) -> str:
    """Add a comment (shortcut). Requires --on <item_id>."""
    return run_basecamp(build_args("comment", account=account, project=project, positional=content, on=on))


@mcp.tool
def basecamp_assign(
    person: str,
    on: str,
    account: str | None = None,
    project: str | None = None,
) -> str:
    """Assign someone to a todo, card, or step."""
    return run_basecamp(build_args("assign", account=account, project=project, positional=person, on=on))


@mcp.tool
def basecamp_unassign(
    person: str,
    on: str,
    account: str | None = None,
    project: str | None = None,
) -> str:
    """Remove assignment from a todo, card, or step."""
    return run_basecamp(build_args("unassign", account=account, project=project, positional=person, on=on))


# --- Notifications ---

@mcp.tool
def basecamp_notifications_list(account: str | None = None, limit: int | None = None) -> str:
    """List notifications."""
    return run_basecamp(build_args("notifications", "list", account=account, limit=limit))


# --- Reports ---

@mcp.tool
def basecamp_reports_assigned(account: str | None = None, project: str | None = None) -> str:
    """View assigned items report."""
    return run_basecamp(build_args("reports", "assigned", account=account, project=project))


@mcp.tool
def basecamp_reports_overdue(account: str | None = None, project: str | None = None) -> str:
    """View overdue items report."""
    return run_basecamp(build_args("reports", "overdue", account=account, project=project))


# --- Webhooks ---

@mcp.tool
def basecamp_webhooks_list(account: str | None = None, project: str | None = None) -> str:
    """List webhooks."""
    return run_basecamp(build_args("webhooks", "list", account=account, project=project))


@mcp.tool
def basecamp_webhooks_create(
    payload_url: str,
    account: str | None = None,
    project: str | None = None,
) -> str:
    """Create a webhook."""
    return run_basecamp(build_args("webhooks", "create", account=account, project=project, payload_url=payload_url))


# --- API (raw) ---

@mcp.tool
def basecamp_api(
    method_and_path: str,
    account: str | None = None,
    data: str | None = None,
) -> str:
    """Raw API access. Pass method and path, e.g. 'get /projects.json'."""
    parts = method_and_path.split(maxsplit=1)
    args = ["api", *parts]
    if account:
        args = ["--account", str(account), *args]
    if data:
        args.extend(["--data", data])
    return run_basecamp(args)


# --- URL ---

@mcp.tool
def basecamp_url(url: str) -> str:
    """Parse a Basecamp URL and show the referenced item."""
    return run_basecamp(build_args("url", positional=url))


# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------


def main():
    import sys

    transport = "streamable-http"
    port = 8818
    host = "127.0.0.1"

    args = sys.argv[1:]
    i = 0
    while i < len(args):
        if args[i] == "--transport" and i + 1 < len(args):
            transport = args[i + 1]
            i += 2
        elif args[i] == "--port" and i + 1 < len(args):
            port = int(args[i + 1])
            i += 2
        elif args[i] == "--host" and i + 1 < len(args):
            host = args[i + 1]
            i += 2
        elif args[i] == "--stdio":
            transport = "stdio"
            i += 1
        else:
            i += 1

    mcp.run(transport=transport, host=host, port=port)


if __name__ == "__main__":
    main()
