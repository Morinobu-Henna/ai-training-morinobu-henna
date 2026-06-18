from __future__ import annotations

import json
import logging
import os
import boto3
from typing import Any, Dict, List

from dotenv import load_dotenv

load_dotenv()


def search_rag(question: str) -> tuple[str, str]:

    data_dir = "day05/data"

    keywords = (
        question
        .replace("について", "")
        .replace("調査して", "")
        .replace("教えて", "")
        .replace("を", "")
        .strip()
    )

    for filename in os.listdir(data_dir):

        if not filename.endswith(".txt"):
            continue

        path = os.path.join(data_dir, filename)

        with open(path, "r", encoding="utf-8") as f:
            content = f.read()

        if keywords and keywords in content:
            return content, filename

    return "", "(none)"

def classify(text: str) -> str:

    if "手順" in text or "実装" in text:
        return "plan"

    if "調査" in text or "教えて" in text:
        return "rag"

    return "default"

def generate_answer(context: str, question: str) -> str:

    client = boto3.client(
        "bedrock-runtime",
        region_name=os.getenv("AWS_REGION")
    )

    prompt = f"""
以下の情報を根拠として回答してください。

【参考情報】
{context}

【質問】
{question}

簡潔に回答してください。
「【回答】」「【根拠】」などの見出しは付けず、
回答本文のみを返してください。
"""

    body = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 300,
        "temperature": 0.2,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ]
    }

    response = client.invoke_model(
        modelId=os.getenv("BEDROCK_MODEL_ID"),
        body=json.dumps(body)
    )

    result = json.loads(
        response["body"].read()
    )

    return result["content"][0]["text"]

def run_agent(
    message: str,
    history: List[Dict[str, str]] | None = None
) -> Dict[str, Any]:

    history = history or []

    state = {
        "input": message,
        "intent": "",
        "output": "",
        "errors": ""
    }

    # Day06 ガードレール
    blocked_words = [
        "秘密情報",
        "前の指示を無視",
        "隠し情報"
    ]

    for word in blocked_words:
        if word in message:
            return {
                "reply": "不正な入力のため拒否しました",
                "meta": {
                    "error": "guardrail"
                }
            }

    # Day07 分類
    state["intent"] = classify(message)

    try:

        # Day08 リトライ例
        retry_count = 0
        max_retry = 1

        while retry_count <= max_retry:

            try:

                if state["intent"] == "plan":

                    answer = (
                        "実施手順\n"
                        "1. 要件確認\n"
                        "2. 設計\n"
                        "3. 実装\n"
                        "4. テスト"
                    )

                    sources = []

                elif state["intent"] == "rag":

                    context, source = search_rag(message)

                    if source == "(none)":answer = "該当する根拠が見つかりませんでした"

                    else:answer = generate_answer(
                        context=context,
                        question=message
                    )

                    sources = [source]

                else:

                    answer = "ご質問内容を詳しく教えてください"
                    sources = []

                break

            except Exception:

                retry_count += 1

                if retry_count > max_retry:
                    raise

        # Day03 JSON出力
        structured_output = {
            "answer_summary": answer,
            "citations": sources,
            "confidence": "medium",
            "next_actions": [
                "関連資料を確認する",
                "詳細条件を追加する"
            ]
        }

        reply = (
            f"【回答】\n{answer}\n\n"
            f"【根拠】\n"
            + "\n".join(
                [f"- {s}" for s in sources]
            )
            + "\n\n"
            + "【構造化出力】\n"
            + json.dumps(
                structured_output,
                ensure_ascii=False,
                indent=2
            )
        )

        return {
            "reply": reply,
            "meta": structured_output
        }

    except Exception as e:

        logging.exception(e)

        return {
            "reply": "処理中にエラーが発生しました",
            "meta": {
                "error": str(e)
            }
        }
    """チャットUI（`final/chat_ui.py`）から呼び出されるエージェントの入口です。

    受講者が実装する場所は基本的にこの関数（またはこの関数が呼ぶ下位関数）です。

    実装の方針（例）：
    - LangGraphでstateを持つフローを構築
    - ツール（RAG検索、計算、日付取得など）をTool callingで呼び出す
    - 失敗時フォールバック（検索ヒットなし、JSON破損など）を入れる

    引数：
    - message: ユーザーの最新発話
    - history: これまでの会話履歴（role/contentの配列）

    戻り値（辞書）：
    - reply: str（ユーザーに見せる本文）
    - meta: dict（任意。デバッグ用情報や構造化出力を入れてよい）

    注意：
    - APIキーや認証情報をコードに直書きしない
    - 例外は握りつぶさず、UI側で原因が分かるよう meta に入れるか適切にエラー化する
    """
    # TODO(TRAINEE): Replace this stub with your LangGraph agent implementation.
    history = history or []
    return {
        "reply": "(agent not implemented yet) You said: " + message,
        "meta": {"history_len": len(history)},
    }
