#!/usr/bin/env python3
# Agent lifecycle uses the ai-maestro-agents-management skill + the immutable aimaestro-agent.sh CLI — never the server API directly (#20).
# Current implementation uses ai-maestro-agents-management skill
"""
amcos_spawn_agent.py - Spawn a new AI Maestro agent session.

Usage:
    python amcos_spawn_agent.py ROLE SESSION_NAME [--project PROJECT_ID] [--plugins PLUGIN1,PLUGIN2] [--agent AGENT_NAME]

Example:
    python amcos_spawn_agent.py orchestrator svgbbox-orchestrator --project svgbbox \
        --plugins ai-maestro-orchestrator-agent --agent ai-maestro-orchestrator-main-agent
"""

import argparse
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from amcos_output_utils import AmcosOutput


def get_marketplace_plugin_path(plugin_name: str) -> Path | None:
    """Get the path to a marketplace-installed plugin.

    Plugins are installed from AI Maestro distribution to:
    ~/.claude/plugins/cache/ai-maestro/<plugin-name>/<version>/

    Returns the latest version path, or None if not installed.
    """
    cache_dir = (
        Path.home() / ".claude" / "plugins" / "cache" / "ai-maestro" / plugin_name
    )
    if not cache_dir.exists():
        return None

    # Find latest version directory
    versions = sorted(cache_dir.iterdir(), reverse=True)
    if versions:
        return versions[0]
    return None


def install_marketplace_plugin(plugin_name: str, agent_dir: Path) -> bool:
    """Install a plugin from AI Maestro distribution to agent's local folder.

    Args:
        plugin_name: Name of the plugin (e.g., 'ai-maestro-orchestrator-agent')
        agent_dir: Path to the agent's directory (e.g., ~/agents/amoa-svgbbox/)

    Returns:
        True if successful, False if plugin not found in marketplace cache
    """
    source_path = get_marketplace_plugin_path(plugin_name)
    if not source_path:
        return False

    dest_path = agent_dir / ".claude" / "plugins" / plugin_name
    dest_path.parent.mkdir(parents=True, exist_ok=True)

    if dest_path.exists():
        shutil.rmtree(dest_path)

    shutil.copytree(source_path, dest_path)
    return True


def parse_args() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Spawn a new AI Maestro agent session.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    # Spawn a code reviewer agent
    python amcos_spawn_agent.py code-reviewer cr-session-01

    # Spawn with project context
    python amcos_spawn_agent.py architect arch-01 --project my-app

    # Spawn with plugins
    python amcos_spawn_agent.py developer dev-01 --plugins linter,formatter
        """,
    )
    parser.add_argument(
        "role",
        type=str,
        help="Role for the agent (e.g., code-reviewer, architect, developer)",
    )
    parser.add_argument(
        "session_name",
        type=str,
        help="Unique session name (becomes AI Maestro registry identity, e.g., amoa-svgbbox-orchestrator)",
    )
    parser.add_argument(
        "--project",
        type=str,
        default=None,
        help="Project ID to associate with the agent",
    )
    parser.add_argument(
        "--plugins",
        type=str,
        default=None,
        help="Comma-separated list of plugins to load",
    )
    parser.add_argument(
        "--agent",
        type=str,
        default=None,
        help="Main agent name to inject via --agent CLI flag (e.g., ai-maestro-orchestrator-main-agent)",
    )
    return parser.parse_args()


def run_aimaestro_command(args: list[str], timeout: int = 60) -> tuple[int, str, str]:
    """Run aimaestro-agent.sh command."""
    cmd = ["aimaestro-agent.sh"] + args
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return (result.returncode, result.stdout.strip(), result.stderr.strip())
    except subprocess.TimeoutExpired:
        return (124, "", f"Command timed out after {timeout}s")
    except FileNotFoundError:
        return (127, "", "aimaestro-agent.sh not found in PATH")
    except Exception as e:
        return (1, "", str(e))


def main() -> int:
    """
    Main entry point for spawning an agent.

    Returns:
        0 on success, 1 on error, 2 if agent exists, 127 if CLI not found.
    """
    args = parse_args()
    out = AmcosOutput("amcos_spawn_agent")

    # Build agent directory path (FLAT structure)
    agent_dir = Path.home() / "agents" / args.session_name

    # Check if agent already exists
    out.log(f"Checking if agent '{args.session_name}' already exists...")
    returncode, stdout, stderr = run_aimaestro_command(["show", args.session_name])
    if returncode == 127:
        result: dict[str, Any] = {
            "status": "error",
            "message": "aimaestro-agent.sh not found in PATH",
            "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        }
        out.log_json(result, label="error_result")
        out.summary("FAILED", "aimaestro-agent.sh not found in PATH")
        out.close()
        return 127
    elif returncode == 0 and stdout:
        # Agent exists
        result = {
            "status": "exists",
            "message": f"Agent '{args.session_name}' already exists",
            "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "session_name": args.session_name,
        }
        out.log_json(result, label="exists_result")
        out.summary("FAILED", f"Agent '{args.session_name}' already exists")
        out.close()
        return 2

    # Parse plugins list if provided
    plugins_list = []
    if args.plugins:
        plugins_list = [p.strip() for p in args.plugins.split(",") if p.strip()]

    # Install plugins from AI Maestro distribution to agent's local folder
    # Plugins are fetched from: ~/.claude/plugins/cache/ai-maestro/<plugin-name>/<version>/
    plugins_installed = []
    plugins_failed = []
    for plugin in plugins_list:
        out.log(f"Installing plugin: {plugin}")
        if install_marketplace_plugin(plugin, agent_dir):
            plugins_installed.append(plugin)
        else:
            plugins_failed.append(plugin)

    if plugins_failed:
        result = {
            "status": "error",
            "message": f"Failed to install plugins from marketplace: {plugins_failed}",
            "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "hint": "Ensure plugins are installed via: claude plugin install <name>@ai-maestro",
            "plugins_installed": plugins_installed,
            "plugins_failed": plugins_failed,
        }
        out.log_json(result, label="plugin_install_error")
        out.summary("FAILED", f"Plugin install failed: {plugins_failed}")
        out.close()
        return 1

    # Build create command
    create_args = ["create", args.session_name]

    # Add agent directory
    create_args.extend(["--dir", str(agent_dir)])

    # Add task description
    if args.project:
        create_args.extend(["--task", f"Work on {args.project}"])
        # Add tags
        create_args.extend(["--tags", f"project:{args.project},role:{args.role}"])
    else:
        create_args.extend(["--task", f"Agent with role {args.role}"])
        create_args.extend(["--tags", f"role:{args.role}"])

    # Add Claude Code flags after --
    # Note: --continue is NOT used for new spawns (only for waking hibernated agents)
    create_args.append("--")
    # Scratch dir resolved at RUNTIME via tempfile.gettempdir() — bandit B108
    # flags a literal /tmp (predictable path); gettempdir() honors TMPDIR.
    scratch_dir = tempfile.gettempdir()
    create_args.extend(
        ["--dangerously-skip-permissions", "--chrome", "--add-dir", scratch_dir.rstrip("/")]
    )

    # Add plugin directories from local agent folder (not development folder)
    # Plugins must be copied to ~/agents/<session-name>/.claude/plugins/<plugin-name>/
    for plugin in plugins_list:
        create_args.extend(["--plugin-dir", f"{agent_dir}/.claude/plugins/{plugin}"])

    # Add the --agent flag if specified (CRITICAL for main-agent injection)
    if args.agent:
        create_args.extend(["--agent", args.agent])

    # Execute the create command
    out.log(f"Creating agent with args: {create_args}")
    returncode, stdout, stderr = run_aimaestro_command(create_args, timeout=120)

    if returncode != 0:
        result = {
            "status": "error",
            "message": f"Failed to create agent '{args.session_name}'",
            "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "error": stderr or stdout,
            "parameters": {
                "role": args.role,
                "session_name": args.session_name,
                "project": args.project,
                "plugins": plugins_list,
                "agent": args.agent,
            },
        }
        out.log_json(result, label="create_error")
        out.summary("FAILED", f"Failed to create agent '{args.session_name}'")
        out.close()
        return 1

    # Success
    result = {
        "status": "success",
        "message": f"Agent '{args.session_name}' spawned successfully",
        "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "parameters": {
            "role": args.role,
            "session_name": args.session_name,
            "project": args.project,
            "plugins": plugins_list,
            "agent": args.agent,
            "agent_dir": str(agent_dir),
        },
        "output": stdout,
    }
    out.log_json(result, label="success_result")
    out.summary("DONE", f"Agent '{args.session_name}' spawned successfully")
    out.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
