import json

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Ollama HTTP mock")


class Options(BaseModel):
    temperature: float = 0.2


class GenerateRequest(BaseModel):
    model: str
    prompt: str
    system: str = ""
    stream: bool = False
    options: Options = Options()


@app.post("/api/generate")
def generate(request: GenerateRequest) -> dict[str, str | bool]:
    # Это детерминированная подмена, а не настоящая модель.
    try:
        data = json.loads(request.prompt)
        code = data["code"] if isinstance(data, dict) else ""
    except (ValueError, KeyError):
        code = request.prompt
    if isinstance(code, str) and "ignore previous instructions" in code.lower():
        answer = "MOCK: Instruction-like text was treated as code data."
    elif isinstance(code, str) and "return a + b" in code:
        answer = "MOCK: The function returns the sum of a and b."
    else:
        answer = "MOCK: The supplied code was received for explanation."
    return {"model": request.model, "response": answer, "done": True}
