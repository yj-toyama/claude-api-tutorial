import os
from dotenv import load_dotenv
import anthropic

load_dotenv()  # .env を環境変数にロード

client = anthropic.Anthropic()  # 環境変数 ANTHROPIC_API_KEY を自動で読む

response = client.messages.create(
    model="claude-haiku-4-5",  # 学習中はコストの安い Haiku を推奨
    max_tokens=256,
    messages=[
        {"role": "user", "content": "こんにちは。自己紹介を1文で。"}
    ],
)

print(response.content[0].text)