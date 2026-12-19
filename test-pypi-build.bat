@REM  Build and check spacelab

cls

@REM  rmdir /s /q build
rmdir /s /q dist
rmdir /s /q space_laboratory.egg-info

python -m build

twine check dist/*
