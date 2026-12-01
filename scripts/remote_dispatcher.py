#!/usr/bin/env python3
"""
remote_dispatcher.py — Remote Task Dispatcher for Antigravity & Google Cloud Vertex AI.

Dispatches compute-heavy or background agent tasks to Google Cloud Vertex AI and Cloud Run
with an intelligent model fallback waterfall:
  gemini-4-carbon -> gemini-4-neon -> gemini-4-hydrogen -> gemini-3.8-flash
and synchronizes execution updates to the desktop Antigravity session via agentapi.

Exit Codes:
  0 — Task dispatched and executed successfully (or dry-run succeeded)
  1 — Task execution failed across all waterfall tiers
  2 — CLI invocation or configuration error
"""

from __future__ import annotations

import argparse
import asyncio
import os
import shutil
import subprocess
import sys
from typing import List, Optional, Tuple

DEFAULT_MODEL_WATERFALL: List[str] = [
    "gemini-4-carbon",
    "gemini-4-neon",
    "gemini-4-hydrogen",
    "gemini-3.8-flash",
]

DEFAULT_LOCATION = os.environ.get("GCP_REGION", "us")
DEFAULT_PROJECT = os.environ.get("GCP_PROJECT_ID", "default-project")


def send_agentapi_notification(
    conversation_id: str,
    message: str,
    title: str = "Cloud Task Update",
) -> bool:
    """Sends a notification directly into an Antigravity desktop conversation."""
    agentapi_cmd = shutil.which("agentapi") or shutil.which("agentapi.bat")
    if not agentapi_cmd:
        print(f"[agentapi] Info: agentapi CLI not found in PATH; logging update to stdout.")
        print(f"[{title}] ({conversation_id}): {message}")
        return True

    try:
        cmd = [agentapi_cmd, "send-message", f"--title={title}", conversation_id, message]
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        print(f"[agentapi] Notification sent: {res.stdout.strip()}")
        return True
    except subprocess.SubprocessError as exc:
        print(f"[agentapi] Warning: Failed to send notification via CLI: {exc}", file=sys.stderr)
        return False


def start_new_agentapi_conversation(
    prompt: str,
    title: str = "Remote Task Review",
    model: Optional[str] = None,
) -> bool:
    """Spawns a new conversation in Antigravity desktop with the given prompt."""
    agentapi_cmd = shutil.which("agentapi") or shutil.which("agentapi.bat")
    if not agentapi_cmd:
        print(f"[agentapi] Info: agentapi CLI not found in PATH; logging prompt to stdout.")
        print(f"[{title}] New conversation: {prompt}")
        return True

    try:
        cmd = [agentapi_cmd, "new-conversation", f"--title={title}"]
        if model:
            cmd.append(f"--model={model}")
        cmd.append(prompt)
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        print(f"[agentapi] New conversation started: {res.stdout.strip()}")
        return True
    except subprocess.SubprocessError as exc:
        print(f"[agentapi] Warning: Failed to start new conversation: {exc}", file=sys.stderr)
        return False


async def attempt_agent_run(
    prompt: str,
    project: str,
    location: str,
    model_name: str,
    dry_run: bool = False,
) -> str:
    """Attempts running the prompt with a specific model on Vertex AI."""
    if dry_run:
        print(f"[dry-run] Simulating task execution with model '{model_name}' on project '{project}' ({location})")
        return f"[dry-run-success] Completed simulation for model '{model_name}'"

    # Attempt dynamic import of google.antigravity SDK if present in runtime
    try:
        from google.antigravity import (  # type: ignore
            Agent,
            CapabilitiesConfig,
            LocalAgentConfig,
            ModelAPIRetryConfig,
            RetryConfig,
        )
    except ImportError as e:
        raise RuntimeError(
            f"Google Antigravity SDK not found in Python environment. "
            f"Ensure google.antigravity is installed or use --dry-run for offline verification."
        ) from e

    retry_cfg = RetryConfig(
        api_retry=ModelAPIRetryConfig(
            max_retries=1,
            initial_sleep_duration_ms=500,
        )
    )

    config = LocalAgentConfig(
        system_instructions="You are an autonomous cloud worker executing a delegated task. Deliver concise, complete results.",
        capabilities=CapabilitiesConfig(),
        retry_config=retry_cfg,
        vertex=True,
        project=project,
        location=location,
        model=model_name,
    )

    result_chunks: List[str] = []
    async with Agent(config) as agent:
        response = await agent.chat(prompt)
        async for token in response:
            result_chunks.append(token)
            sys.stdout.write(token)
            sys.stdout.flush()

    return "".join(result_chunks)


async def run_with_waterfall(
    prompt: str,
    project: str,
    location: str,
    candidate_models: List[str],
    dry_run: bool = False,
) -> Tuple[str, str]:
    """Tries models sequentially in waterfall order until one succeeds."""
    last_error: Optional[Exception] = None
    for model in candidate_models:
        print(f"[*] Attempting execution with model: '{model}' on Vertex AI...")
        try:
            output = await attempt_agent_run(prompt, project, location, model, dry_run=dry_run)
            print(f"\n[+] Success using model: '{model}'")
            return output, model
        except Exception as e:
            last_error = e
            print(f"\n[-] Model '{model}' unavailable or exhausted: {e}")
            print("    Falling back to next model in priority order...\n")

    raise RuntimeError(
        f"All models in waterfall exhausted. Last error encountered: {last_error}"
    )


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Remote Task Dispatcher for Antigravity & Google Cloud Vertex AI"
    )
    parser.add_argument("--task", type=str, required=True, help="Task description or prompt to execute")
    parser.add_argument("--conversation-id", type=str, default=None, help="Current Antigravity conversation ID for updates")
    parser.add_argument("--title", type=str, default="Cloud Task Update", help="Title for the desktop notification")
    parser.add_argument("--new-conversation", action="store_true", help="Spawn a new Antigravity conversation upon completion")
    parser.add_argument("--project", type=str, default=DEFAULT_PROJECT, help="GCP Project ID")
    parser.add_argument("--location", type=str, default=DEFAULT_LOCATION, help="GCP Region / Location for Vertex AI")
    parser.add_argument("--models", nargs="+", default=DEFAULT_MODEL_WATERFALL, help="Custom model fallback sequence")
    parser.add_argument("--dry-run", action="store_true", help="Simulate execution without issuing cloud API calls")
    parser.add_argument("--no-sync", action="store_true", help="Skip desktop agentapi synchronization")
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)

    print(f"=== Remote Task Dispatcher ===")
    print(f"Project:     {args.project}")
    print(f"Location:    {args.location}")
    print(f"Waterfall:   {' -> '.join(args.models)}")
    print(f"Dry Run:     {args.dry_run}")
    print(f"==============================\n")

    try:
        output, successful_model = asyncio.run(
            run_with_waterfall(
                prompt=args.task,
                project=args.project,
                location=args.location,
                candidate_models=args.models,
                dry_run=args.dry_run,
            )
        )
    except Exception as exc:
        print(f"\n[FATAL] Execution failed: {exc}", file=sys.stderr)
        return 1

    if not args.no_sync:
        if args.new_conversation:
            start_new_agentapi_conversation(
                prompt=output,
                title=f"{args.title} ({successful_model})",
                model=successful_model,
            )
        elif args.conversation_id:
            summary = (output[:400] + "...") if len(output) > 400 else output
            send_agentapi_notification(
                conversation_id=args.conversation_id,
                message=f"Task complete via {successful_model}:\n{summary}",
                title=args.title,
            )

    return 0


if __name__ == "__main__":
    sys.exit(main())
