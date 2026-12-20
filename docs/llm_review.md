# Протокол проверки ИИ-кода

## Запрос и первоначальный ответ

Задача генерации: написать функцию извлечения текстового результата из
JSON-ответа Ollama. Функция должна проверить, что тело — словарь, а поле
response — строка; результат должен быть непустым после очистки пробелов.

Первоначальный фрагмент ИИ-реализации, сохраненный в первом коммите
`09c1e0c` (app/llm.py):

```python
def extract_response(data: object) -> str:
    if not isinstance(data, dict):
        raise LLMError("Invalid LLM response")
    answer = data.get("response")
    if not isinstance(answer, str):
        raise LLMError("Invalid LLM response")
    return answer.strip()
```

Это черновик, сгенерированный ИИ для данной работы; отдельная внешняя
модель для генерации не использовалась.

## Ревью намерения

Проверяли соответствие HTTP-контракту, проверку типов, пустой ввод,
пограничные значения, исключения сети и безопасность вывода.
Проблема: строка из пробелов проходит проверку isinstance, после strip()
становится пустой и принимается как успешный результат. CLI возвращает
код 0, хотя ответа по существу нет. Это логический баг, а не ошибка синтаксиса.

## Регрессионный тест

```python
def test_blank_response_regression() -> None:
    with pytest.raises(LLMError, match="Empty LLM response"):
        extract_response({"response": "  \n\t "})
```

Запуск на первом коммите:

```bash
python -m pytest -q tests/test_lab8.py::test_blank_response_regression
```

Фактический результат: FAILED, DID NOT RAISE <class 'app.llm.LLMError'>.
См. evidence/regression-before.txt.

## Исправление

В коммите `97e587f` заменили последние строки функции:

```python
    answer = answer.strip()
    if not answer:
        raise LLMError("Empty LLM response")
    return answer
```

Повтор того же теста: 1 passed (evidence/regression-after.txt).
Дополнительный тест в финальной версии проверяет код возврата CLI 1.

## Воспроизведение без изменения основной папки

В корне репозитория (активирован .venv):

```bash
git worktree add --detach ../lab8-before 09c1e0c
(cd ../lab8-before && python -m pytest -q tests/test_lab8.py::test_blank_response_regression)
python -m pytest -q tests/test_lab8.py::test_blank_response_regression
git worktree remove ../lab8-before
```

Первый тест намеренно красный, второй — зеленый.

## Инженерная проверка

1. Ревью: выявили логическую ошибку в пограничном случае.
2. pytest: тест воспроизвел дефект и подтвердил исправление.
3. ruff/mypy: проверили стиль и типы.
4. Bandit: проверили исполняемый код. Для статической инспекции .pyc
   отказались от прямого marshal.loads, который Bandit справедливо
   отметил как опасный при недоверенных данных; применили чтение собственного
   артефакта через SourcelessFileLoader.get_code без выполнения.
5. Безопасность: сетевые сбои, пустой/слишком длинный ввод, некорректный
   JSON и схема, ASCII-вывод, учебная prompt injection.

Итоговая проверка всех инструментов: evidence/quality.txt.
Логическая ошибка не обязательно обнаруживается линтером или
анализатором типов; поэтому одних статических проверок недостаточно.
Отдельный аудит CVE зависимостей pip-audit не проводился (он не входит
в обязательные четыре инструмента из задания ЛР8).
