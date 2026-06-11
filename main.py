#!/usr/bin/env python3
"""Local interview preparation agent — voice in, voice out, fully offline."""

import argparse
import sys

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.rule import Rule

console = Console()

EXIT_PHRASES = {"exit", "quit", "stop", "end interview", "stop interview", "goodbye"}


def _extract_question(response: str) -> str:
    """Pull the question sentence(s) from the agent reply for TTS."""
    candidates = [line.strip() for line in response.splitlines() if "?" in line]
    if candidates:
        return candidates[-1]
    lines = [l.strip() for l in response.splitlines() if l.strip()]
    return lines[-1] if lines else response


def _load_models(args) -> tuple:
    """Initialize STT and TTS, return (stt_instance | None, tts_module | None)."""
    stt = None
    tts_module = None

    if not args.no_stt:
        console.print("  Loading Whisper (STT)…", end=" ")
        try:
            from stt import STT
            stt = STT()
            console.print("[green]✓[/green]")
        except Exception as e:
            console.print(f"[yellow]failed ({e}) — falling back to keyboard input[/yellow]")

    if not args.no_tts:
        console.print("  Loading Kokoro (TTS)…", end=" ")
        try:
            import tts as _tts
            _tts.speak("")          # warm-up loads the Kokoro pipeline
            tts_module = _tts
            console.print("[green]✓[/green]")
        except Exception as e:
            console.print(f"[yellow]failed ({e}) — TTS disabled[/yellow]")

    return stt, tts_module


def main() -> None:
    parser = argparse.ArgumentParser(description="Local Interview Preparation Agent")
    parser.add_argument("--role", default=None, help="Job role (e.g. 'Senior Python Engineer')")
    parser.add_argument("--topic", default=None, help="Topics to focus on (e.g. 'System Design')")
    parser.add_argument("--model", default=None, help="Ollama model override")
    parser.add_argument("--no-tts", action="store_true", help="Disable spoken output")
    parser.add_argument("--no-stt", action="store_true", help="Use keyboard input instead of mic")
    parser.add_argument("--questions", type=int, default=0, help="Auto-stop after N questions (0 = unlimited)")
    args = parser.parse_args()

    console.print()
    console.print(Panel.fit("[bold cyan]Interview Prep Agent[/bold cyan]  •  local · offline · voice-first", border_style="cyan"))
    console.print()

    role = args.role or Prompt.ask("[bold]Role[/bold]  (e.g. Senior Python Engineer)", default="Software Engineer")
    topic = args.topic or Prompt.ask("[bold]Topic[/bold]  (e.g. System Design, Python, DSA)", default="General Software Engineering")

    console.print()
    console.print(Rule("[dim]Loading models[/dim]"))
    stt, tts_module = _load_models(args)
    console.print(Rule())

    # Import here so startup errors above still show cleanly
    import config
    from agent import InterviewAgent
    import recorder

    model_name = args.model or config.OLLAMA_MODEL
    agent = InterviewAgent(role=role, topic=topic, model=model_name)

    console.print(f"\n[dim]Model:[/dim] {model_name}   [dim]STT:[/dim] {'whisper' if stt else 'keyboard'}   [dim]TTS:[/dim] {'kokoro/say' if tts_module else 'off'}")
    console.print("[dim]Say or type  'exit'  at any time to end the interview.[/dim]\n")

    # ── First question ──────────────────────────────────────────────────
    with console.status("Generating first question…"):
        response = agent.start()

    console.print(Panel(response, title=f"[cyan]Interviewer  [Q1][/cyan]", border_style="blue"))

    if tts_module:
        tts_module.speak(_extract_question(response))

    # ── Main loop ────────────────────────────────────────────────────────
    try:
        while True:
            q_num = agent.question_count

            if args.questions and q_num > args.questions:
                console.print("\n[cyan]Question limit reached.[/cyan]")
                break

            # --- Capture answer ---
            if stt:
                console.print("\n[dim]Press [bold]Enter[/bold] to start recording, then speak. Pause when done.[/dim]")
                try:
                    input()
                except EOFError:
                    break

                audio = recorder.record_until_silence()

                if audio.size == 0:
                    console.print("[yellow]No audio detected — please try again or type your answer.[/yellow]")
                    answer = Prompt.ask("[green]Your answer[/green]")
                else:
                    with console.status("Transcribing…"):
                        answer = stt.transcribe(audio)

                    if not answer:
                        console.print("[yellow]Could not transcribe — please type your answer.[/yellow]")
                        answer = Prompt.ask("[green]Your answer[/green]")
                    else:
                        console.print(Panel(answer, title="[green]You[/green]", border_style="green"))
            else:
                answer = Prompt.ask("\n[green]Your answer[/green]")

            # --- Check for exit commands ---
            if answer.strip().lower() in EXIT_PHRASES:
                console.print("\n[cyan]Ending interview…[/cyan]")
                break

            # --- Next question + feedback ---
            with console.status("Thinking…"):
                response = agent.next_turn(answer)

            console.print(Panel(response, title=f"[cyan]Interviewer  [Q{q_num + 1}][/cyan]", border_style="blue"))

            if tts_module:
                tts_module.speak(_extract_question(response))

    except KeyboardInterrupt:
        console.print("\n[yellow]Interrupted.[/yellow]")

    # ── Summary ──────────────────────────────────────────────────────────
    if agent.question_count < 2:
        console.print("\n[dim]Session too short for a summary.[/dim]")
        return

    console.print(Rule("[cyan]Performance Summary[/cyan]"))
    with console.status("Analysing your performance…"):
        summary = agent.summary()

    console.print(Panel(summary, title="[bold cyan]Interview Report[/bold cyan]", border_style="cyan"))
    console.print()


if __name__ == "__main__":
    main()
