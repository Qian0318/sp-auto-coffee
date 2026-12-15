from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from coffee_bot import (
    AbortRequested,
    BotError,
    CoffeeBot,
    load_config,
)

ROOT = Path(__file__).resolve().parent


def setup_logging(verbose: bool) -> None:
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        datefmt="%H:%M:%S",
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="白银之城咖啡工坊自动化脚本"
    )
    parser.add_argument(
        "--config",
        default=str(ROOT / "config.json"),
        help="配置文件路径，默认是项目内的 config.json",
    )
    parser.add_argument(
        "--countdown",
        type=float,
        default=None,
        help="覆盖启动等待秒数；之后自动切换到游戏窗口",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="输出调试日志",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = build_parser()
    args = parser.parse_args(argv)
    setup_logging(args.verbose)

    try:
        config = load_config(args.config)
        bot = CoffeeBot(config)
        return bot.run_live(countdown_override=args.countdown)
    except AbortRequested as exc:
        logging.getLogger("coffee_bot").warning("%s", exc)
        return 130
    except BotError as exc:
        logging.getLogger("coffee_bot").error("执行失败：%s", exc)
        return 2
    except KeyboardInterrupt:
        logging.getLogger("coffee_bot").warning("用户中断，已停止。")
        return 130


if __name__ == "__main__":
    sys.exit(main())
