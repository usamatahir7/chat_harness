"""Chat in the terminal.

    python main.py
    python main.py --profile slow --delay get_quote=10 --fail get_stock=0.5
    python main.py --baseline
"""

import argparse
import asyncio
import textwrap
import time
from pathlib import Path

from dotenv import load_dotenv
from prompt_toolkit import PromptSession
from prompt_toolkit.patch_stdout import patch_stdout

from harness.baseline import BaselineChat
from harness.chat import HELP, Chat
from harness.service import PART_NAMES, TOOLS, Service, profile
from harness.trace import Trace


def setting(text: str) -> tuple[str, float]:
    tool, _, value = text.partition("=")
    if tool not in TOOLS:
        raise argparse.ArgumentTypeError(f"tool must be one of {', '.join(TOOLS)}")
    return tool, float(value)


async def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--profile", choices=["fast", "normal", "slow", "broken"], default="normal")
    parser.add_argument("--delay", type=setting, action="append", default=[], metavar="TOOL=SECONDS")
    parser.add_argument("--fail", type=setting, action="append", default=[], metavar="TOOL=RATE")
    parser.add_argument("--baseline", action="store_true", help="chat with the baseline instead")
    args = parser.parse_args()

    load_dotenv()
    config = profile(args.profile)
    config.delay.update(args.delay)
    config.fail.update(args.fail)
    trace = Trace(Path("chats") / f"{time.strftime('%Y%m%d-%H%M%S')}.jsonl")
    chat = (BaselineChat if args.baseline else Chat)(
        Service(trace, config), trace, lambda text: print(textwrap.indent(text, "  ") + "\n"))

    print(f"Parts: {', '.join(PART_NAMES)}.")
    print("Ask about price, stock, weight, material, supplier or lead time.")
    print(HELP if not args.baseline else "Baseline chat. /quit leaves.")
    print()
    session = PromptSession("> ")
    # patch_stdout prints replies above the line being typed.
    with patch_stdout():
        while True:
            try:
                text = (await session.prompt_async()).strip()
            except (EOFError, KeyboardInterrupt):
                break
            if text in ("/quit", "/exit"):
                break
            if text:
                chat.submit(text)
    await chat.close()
    print(f"Trace saved. API cost: ${trace.cost():.4f}")
    trace.close()


if __name__ == "__main__":
    asyncio.run(main())
