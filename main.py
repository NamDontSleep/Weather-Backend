import logging
import os
import time
from typing import Optional

from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException
from groq import AsyncGroq
from pydantic import BaseModel, Field

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b").strip()
CLIENT_TOKEN = os.getenv("APP_CLIENT_TOKEN", "").strip()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("weather.ai")

app = FastAPI(title="Weather AI API", version="2.0.0")
client = (
    AsyncGroq(api_key=GROQ_API_KEY, timeout=60.0, max_retries=1)
    if GROQ_API_KEY
    else None
)


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    weather_context: str = Field(default="", max_length=8000)


class ChatResponse(BaseModel):
    answer: str


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "provider": "groq",
        "model": GROQ_MODEL,
        "groq_configured": client is not None,
        "client_token_required": bool(CLIENT_TOKEN),
    }


@app.post("/api/chat", response_model=ChatResponse)
async def chat(
    payload: ChatRequest,
    x_client_token: Optional[str] = Header(default=None, alias="X-Client-Token"),
):
    # Log receipt without exposing the user's question or any credentials.
    logger.info("Android/API chat request received; provider=groq; model=%s", GROQ_MODEL)

    if CLIENT_TOKEN and x_client_token != CLIENT_TOKEN:
        logger.warning("Chat request rejected: client token missing or invalid")
        raise HTTPException(status_code=401, detail="Unauthorized")

    if client is None:
        logger.error("Groq is not configured: GROQ_API_KEY is missing")
        raise HTTPException(
            status_code=503,
            detail="Backend chưa được cấu hình GROQ_API_KEY",
        )

    system_prompt = """
Bạn là Weather AI, trợ lý thời tiết nói tiếng Việt.
Hãy trả lời ngắn gọn, dễ hiểu, thực tế và ưu tiên an toàn.

Quy tắc:
- Chỉ sử dụng số liệu có trong WEATHER_CONTEXT; không tự bịa số liệu, địa điểm hoặc dự báo.
- Nếu dữ liệu thiếu, cũ hoặc không có, hãy nói rõ giới hạn đó.
- Phân biệt dữ liệu quan trắc hiện tại và dự báo tương lai.
- Khi tư vấn hoạt động ngoài trời, nêu rủi ro mưa, nắng nóng, UV, gió hoặc chất lượng không khí nếu có dữ liệu liên quan.
- Không khẳng định chắc chắn thời tiết nguy hiểm hay an toàn khi dữ liệu không đủ.
- Với tình huống khẩn cấp, khuyên người dùng theo dõi cơ quan khí tượng và hướng dẫn chính thức.
"""

    user_prompt = f"""WEATHER_CONTEXT:
{payload.weather_context or 'Không có dữ liệu thời tiết được gửi.'}

USER_QUESTION:
{payload.question}
"""

    started_at = time.perf_counter()
    try:
        response = await client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.35,
            max_completion_tokens=700,
            reasoning_effort="low",
            stream=False,
        )

        answer = (response.choices[0].message.content or "").strip()
        if not answer:
            logger.error("Groq returned an empty answer")
            raise HTTPException(status_code=502, detail="Groq trả về câu trả lời trống")

        elapsed = time.perf_counter() - started_at
        logger.info("Groq response completed in %.3fs", elapsed)
        return ChatResponse(answer=answer)

    except HTTPException:
        raise
    except Exception as exc:
        elapsed = time.perf_counter() - started_at
        logger.exception("Groq request failed after %.3fs", elapsed)
        # Do not expose API keys, prompts, or provider internals to the Android client.
        raise HTTPException(
            status_code=502,
            detail=f"Không thể tạo câu trả lời AI: {type(exc).__name__}",
        ) from exc
