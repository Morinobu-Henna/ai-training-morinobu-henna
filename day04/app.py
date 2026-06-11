from __future__ import annotations

import argparse
import logging
import sys
from typing import List


def build_parser() -> argparse.ArgumentParser:
    """Day04のCLI引数を定義します（ユーザー入力テキスト）。"""
    p = argparse.ArgumentParser(prog="day04")
    p.add_argument("--text", required=True)
    return p


def _validate_args(args: argparse.Namespace) -> None:
    """引数の簡易バリデーションを行います（入力不備は exit code=2）。"""
    if not args.text:
        raise ValueError("--text is required")


def run_chain(text: str) -> str:
    from datetime import date
    from langchain_core.tools import tool
    from langchain_aws import ChatBedrockConverse

    @tool
    def today() -> str:
        """今日の日付を取得する"""
        logging.info("today tool called")
        return date.today().isoformat()

    llm = ChatBedrockConverse(
        model="apac.anthropic.claude-3-5-sonnet-20241022-v2:0",
        region_name="ap-northeast-1",
    )

    llm_with_tools = llm.bind_tools([today])

    response = llm_with_tools.invoke(text)

    # ツール呼び出しがある場合
    if response.tool_calls:
        tool_call = response.tool_calls[0]

        if tool_call["name"] != "today":
            raise ValueError("unknown tool")

        result = today.invoke({})

        return f"今日は{result}です。"

    return response.content
    """LangChain + Tool calling を使って回答（文字列）を返します。

    この関数を実装すると、`python -m day04.app --text ...` が動くようになります。

    要件（READMEの受け入れ基準）：
    - `today` または `add` のツールを1つ実装し、LLMから1回以上呼び出す
    - ツール引数のバリデーションを入れる（不正なら実行しない）
    - ツール失敗時は安全に失敗する（例外でOK。mainがexit code=1にする）

    ヒント：
    - まずはツールをPython関数として作り、ログで「呼ばれた」ことを確認
    - 次にLLM側のプロンプトで「必要ならツールを使う」よう誘導
    """
    # TODO(TRAINEE): Implement LangChain pipeline and tool calling.
    raise NotImplementedError("Implement LangChain + Tool calling")


def main(argv: List[str] | None = None) -> int:
    """CLIのエントリポイントです。

    受講者は `run_chain()` の実装に集中し、ここは原則編集しません。
    """
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        _validate_args(args)
    except Exception as e:
        logging.error(str(e))
        print(str(e), file=sys.stderr)
        return 2

    try:
        out = run_chain(args.text)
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
