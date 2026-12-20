
@echo off

py -m build
py -m twine check dist/*

echo Operation completed!