from __future__ import annotations

import argparse
import logging
import sys
import time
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
        "--loop",
        action="store_true",
        help="启用循环模式：结算后领奖重挑战，金额达标时暂停退出当前营业",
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

    logger = logging.getLogger("coffee_bot")
    started_at = time.perf_counter()
    try:
        config = load_config(args.config)
        bot = CoffeeBot(config)
        result = bot.run_live(
            countdown_override=args.countdown,
            loop=args.loop,
        )
    except AbortRequested as exc:
        logger.warning("%s", exc)
        logger.info("本次运行耗时：%.2f 秒", time.perf_counter() - started_at)
        return 130
    except BotError as exc:
        logger.error("执行失败：%s", exc)
        return 2
    except KeyboardInterrupt:
        logger.warning("用户中断，已停止。")
        return 130
    if result == 0:
        logger.info("本次运行耗时：%.2f 秒", time.perf_counter() - started_at)
    return result


if __name__ == "__main__":
    sys.exit(main())
