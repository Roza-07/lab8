import argparse
import sys
from collections.abc import Sequence
from typing import NoReturn

import httpx

from app.config import Config
from app.llm import LLMError, ask_local_llm


def ascii_output(text: str) -> str:
    return "".join(
        char if char in "\n\t" or 32 <= ord(char) <= 126 else ascii(char)[1:-1]
        for char in text
    )


class ASCIIArgumentParser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        super().error(ascii_output(message))


def main(
    argv: Sequence[str] | None = None, transport: httpx.BaseTransport | None = None
) -> int:
    parser = ASCIIArgumentParser(prog="code-explainer", description="Explain a code snippet")
    parser.add_argument("code", help="Code to explain")
    args = parser.parse_args(argv)
    try:
        config = Config.from_env()
        answer = ask_local_llm(args.code, config, transport)
    except ValueError:
        print("Error: invalid code or configuration", file=sys.stderr)
        return 2
    except LLMError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print(ascii_output(answer))
    return 0


if __name__ == "__main__":
    sys.exit(main())
