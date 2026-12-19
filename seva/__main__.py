"""Allow running the CLI as: python3 -m seva"""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
