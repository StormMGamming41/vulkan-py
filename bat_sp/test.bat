
@echo off

py -m venv .venv
.\.venv\scripts\python.exe -m pip install --index-url https://test.pypi.org/simple/ --no-deps vulkan_py
.\.venv\scripts\python.exe -c "import vulkan_py; print(vulkan_py.__file__)"

echo Done
