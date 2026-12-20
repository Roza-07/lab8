import json

import httpx

from app.config import Config


class LLMError(Exception):
    pass


def extract_response(data: object) -> str:
    if not isinstance(data, dict):
        raise LLMError("Invalid LLM response")
    answer = data.get("response")
    if not isinstance(answer, str):
        raise LLMError("Invalid LLM response")
    answer = answer.strip()
    if not answer:
        raise LLMError("Empty LLM response")
    return answer


def ask_local_llm(
    code: str, config: Config, transport: httpx.BaseTransport | None = None
) -> str:
    if not code.strip() or len(code) > 8000:
        raise ValueError("Code must contain 1 to 8000 characters")
    payload = {
        "model": config.model,
        "system": config.system_prompt,
        "prompt": json.dumps({"code": code}, ensure_ascii=True),
        "stream": False,
        "options": {"temperature": config.temperature},
    }
    try:
        with httpx.Client(timeout=config.timeout, transport=transport, trust_env=False) as client:
            response = client.post(config.url, json=payload)
            response.raise_for_status()
            return extract_response(response.json())
    except httpx.TimeoutException as exc:
        raise LLMError("LLM request timed out") from exc
    except httpx.HTTPError as exc:
        raise LLMError("LLM unavailable or HTTP error") from exc
    except (ValueError, httpx.InvalidURL) as exc:
        raise LLMError("Invalid LLM response or URL") from exc
