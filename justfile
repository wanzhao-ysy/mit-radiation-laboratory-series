[windows]
set shell := ["pwsh.exe", "-NoLogo", "-NoProfile", "-Command"]

default:
    @just --list

fmt:
    uv run python scripts/fmt_tex.py
    badness format .
    uv run ruff check --fix scripts
    uv run ruff format scripts
    just --fmt --unstable

emblem: fmt
    $ErrorActionPreference = 'Stop'; $out = ("$PWD/build/tmp/emblem" -replace '\\', '/'); latexmk -outdir="$out" -cd common/radlab-emblem.tex

build vol: emblem
    $ErrorActionPreference = 'Stop'; $v = ("{{ vol }}" -replace '^vol', '').PadLeft(2, '0'); $out = ("$PWD/build/tmp/vol$v" -replace '\\', '/'); latexmk -outdir="$out" -cd "volumes/vol$v/main.tex"; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }; Copy-Item "$out/main.pdf" "build/vol$v.pdf" -Force

build-all: emblem
    $ErrorActionPreference = 'Stop'; Get-ChildItem volumes/vol*/main.tex | Sort-Object FullName | ForEach-Object { $v = $_.Directory.Name; $out = ("$PWD/build/tmp/$v" -replace '\\', '/'); latexmk -outdir="$out" -cd $_.FullName; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }; Copy-Item "$out/main.pdf" "build/$v.pdf" -Force }

bundle:
    uv run python scripts/bundle.py

check vol="all" *flags:
    badness format --check .
    uv run ruff check scripts
    uv run ruff format --check scripts
    just --fmt --check --unstable
    uv run python scripts/check.py "{{ vol }}" {{ flags }}

clean:
    if (Test-Path build) { Remove-Item -Recurse -Force build }
