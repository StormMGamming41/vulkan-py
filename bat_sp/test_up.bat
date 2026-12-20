
@echo off

py -m twine upload --repository testpypi dist/*

echo Done
