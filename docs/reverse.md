# Статический реверс .pyc

Выбран второй вариант из задания (инспекция .pyc собственного модуля), а
не GGUF, поскольку для мока нет файла весов модели.

Команда: `python tools/inspect_pyc.py`.

1. py_compile создает app/__pycache__/llm.cpython-312.pyc.
2. Читаются первые четыре байта (magic) и флаги заголовка.
3. SourcelessFileLoader.get_code читает скомпилированный объект code из
   .pyc (десериализует код без импорта и исполнения модуля).
4. Среди co_consts модуля находим объект extract_response.
5. dis.dis показывает инструкции, а co_consts, co_varnames и co_names —
   константы, локальные имена и используемые имена.

Фактический результат на Python 3.12.16:

```text
Artifact: llm.cpython-312.pyc
Magic: cb0d0d0a
Header flags: 0
Function: extract_response
co_consts: (None, 'Invalid LLM response', 'response', 'Empty LLM response')
co_varnames: ('data', 'answer')
co_names: ('isinstance', 'dict', 'LLMError', 'get', 'str', 'strip')
```

Полная дизассемблированная последовательность — evidence/disassembly.txt.

| Инструкция | Что видно без запуска |
|---|---|
| LOAD_FAST data | Загружается аргумент функции |
| LOAD_GLOBAL isinstance | Проверяется тип данных |
| LOAD_CONST response | Известен ключ JSON |
| CALL / STORE_FAST answer | Извлекается и сохраняется ответ |
| LOAD_ATTR strip / CALL | Удаляются начальные и конечные пробелы |
| POP_JUMP_IF_TRUE | Условный переход для проверки |
| RAISE_VARARGS | При ошибке возбуждается исключение |
| RETURN_VALUE | Возвращается очищенный непустой текст |

В .pyc остаются имена, строки, константы и структура ветвлений. Можно понять
валидацию ответа без выполнения функции и без сетевого запроса. В этом
смысл статического реверса; как в лекции, dis близок по роли к objdump,
но Python-байткод сохраняет больше информации об исходном коде.

Magic и опкоды отличаются между версиями CPython. Программа создает свой
артефакт заново и сравнивает magic с importlib.util.MAGIC_NUMBER.
Не следует читать неизвестные чужие .pyc: десериализация недоверенного
байткода небезопасна.
