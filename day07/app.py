from __future__ import annotations

import argparse
import logging
import sys
from typing import List


def build_parser() -> argparse.ArgumentParser:
    """Day07のCLI引数を定義します（入力と分類モード）。"""
    p = argparse.ArgumentParser(prog="day07")
    p.add_argument("--text", required=True)
    p.add_argument("--mode", choices=["llm", "rule"], default="rule")
    return p


def _validate_args(args: argparse.Namespace) -> None:
    """引数の簡易バリデーションを行います（入力不備は exit code=2）。"""
    if not args.text:
        raise ValueError("--text is required")


def run_graph(*, text: str, mode: str) -> str:

    state = {
        "input": text,
        "intent": "",
        "output": "",
        "errors": "",
    }

    # 分類ノード
    if "要約" in text:
        state["intent"] = "summarize"
    elif "手順" in text or "実装" in text:
        state["intent"] = "plan"
    elif "教えて" in text or "調べて" in text:
        state["intent"] = "rag"
    else:
        state["intent"] = "default"

    logging.info("intent=%s", state["intent"])

    # 分岐処理
    if state["intent"] == "summarize":
        logging.info("branch=summarize")
        state["output"] = "要約処理を実行しました"

    elif state["intent"] == "plan":
        logging.info("branch=plan")
        state["output"] = "タスク分解を実行しました"

    elif state["intent"] == "rag":
        logging.info("branch=rag")
        state["output"] = "検索処理を実行しました"

    else:
        logging.info("branch=default")
        state["output"] = "分類できなかったためデフォルト処理を実行しました"

    return state["output"]

def main(argv: List[str] | None = None) -> int:
    """CLIのエントリポイントです。

    受講者は `run_graph()` を実装します。ここは引数解析/検証/終了コードを担当します。
    """
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    args = build_parser().parse_args(argv)

    try:
        _validate_args(args)
    except Exception as e:
        logging.error(str(e))
        print(str(e), file=sys.stderr)
        return 2

    logging.info("mode=%s", args.mode)

    try:
        out = run_graph(text=args.text, mode=args.mode)
        print(out)
        return 0
    except NotImplementedError as e:
        logging.error(str(e))
        print(str(e), file=sys.stderr)
        return 1
    except Exception as e:
        logging.error("%s", e)
        print(str(e), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
