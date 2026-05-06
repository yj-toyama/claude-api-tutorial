import os
import anthropic
from flask import Flask, render_template, request, redirect, url_for, jsonify
from dotenv import load_dotenv
from db import init_db, get_conn

load_dotenv()
init_db()

app = Flask(__name__)
client = anthropic.Anthropic()

MODEL = "claude-haiku-4-5"
SYSTEM_PROMPT = "あなたは親切で簡潔な日本語アシスタントです。"


def get_history(conversation_id: int) -> list[dict]:
    """DB から会話履歴を取得し、Claude API に渡せる形にして返す"""
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT role, content FROM messages "
            "WHERE conversation_id = ? ORDER BY id ASC",
            (conversation_id,),
        ).fetchall()
    return [{"role": r["role"], "content": r["content"]} for r in rows]


def save_message(conversation_id: int, role: str, content: str):
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO messages (conversation_id, role, content) "
            "VALUES (?, ?, ?)",
            (conversation_id, role, content),
        )


@app.route("/")
def index():
    """会話一覧表示。なければ新規作成して飛ばす"""
    with get_conn() as conn:
        convs = conn.execute(
            "SELECT id, title, created_at FROM conversations "
            "ORDER BY id DESC"
        ).fetchall()
    if not convs:
        return redirect(url_for("new_conversation"))
    return redirect(url_for("show_conversation", cid=convs[0]["id"]))


@app.route("/new", methods=["POST", "GET"])
def new_conversation():
    with get_conn() as conn:
        cur = conn.execute("INSERT INTO conversations (title) VALUES (?)",
                           ("新しい会話",))
        cid = cur.lastrowid
    return redirect(url_for("show_conversation", cid=cid))


@app.route("/c/<int:cid>")
def show_conversation(cid):
    with get_conn() as conn:
        convs = conn.execute(
            "SELECT id, title FROM conversations ORDER BY id DESC"
        ).fetchall()
        msgs = conn.execute(
            "SELECT role, content FROM messages "
            "WHERE conversation_id = ? ORDER BY id ASC", (cid,)
        ).fetchall()
    return render_template("chat.html", cid=cid, convs=convs, msgs=msgs)


@app.route("/c/<int:cid>/send", methods=["POST"])
def send_message(cid):
    user_input = (request.json or {}).get("message", "").strip()
    if not user_input:
        return jsonify({"error": "empty message"}), 400

    # 1. ユーザー発言を保存
    save_message(cid, "user", user_input)

    # 2. 履歴を取得してClaudeに送信
    #    なぜ全履歴を送るか: Claude API はステートレスなので、
    #    過去のやり取りを覚えていない。毎回コンテキストを渡す必要がある。
    history = get_history(cid)
    response = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=history,
    )

    # 3. アシスタント応答を取り出して保存
    #    content はブロックの配列。Phase 1 ではテキストブロック1つだけ想定。
    assistant_text = response.content[0].text
    save_message(cid, "assistant", assistant_text)

    return jsonify({"reply": assistant_text})


if __name__ == "__main__":
    app.run(debug=True, port=5000)