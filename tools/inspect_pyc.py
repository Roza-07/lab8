import dis
import importlib.util
import py_compile
from importlib.machinery import SourcelessFileLoader
from pathlib import Path
from types import CodeType


def main() -> None:
    source = Path(__file__).resolve().parents[1] / "app" / "llm.py"
    # Компилируем только собственный модуль, не импортируя и не выполняя его.
    compiled = py_compile.compile(str(source), doraise=True)
    if compiled is None:
        raise ValueError("Compilation failed")
    artifact = Path(compiled)
    raw = artifact.read_bytes()
    if raw[:4] != importlib.util.MAGIC_NUMBER:
        raise ValueError("Invalid bytecode magic")
    # get_code читает объект code из собственного .pyc без его исполнения.
    module = SourcelessFileLoader("lab8_artifact", str(artifact)).get_code("lab8_artifact")
    if not isinstance(module, CodeType):
        raise ValueError("Invalid code object")
    function = next(
        item for item in module.co_consts
        if isinstance(item, CodeType) and item.co_name == "extract_response"
    )
    print("Artifact:", artifact.name)
    print("Magic:", raw[:4].hex())
    print("Header flags:", int.from_bytes(raw[4:8], "little"))
    print("Function:", function.co_name)
    dis.dis(function)
    print("co_consts:", function.co_consts)
    print("co_varnames:", function.co_varnames)
    print("co_names:", function.co_names)


if __name__ == "__main__":
    main()
