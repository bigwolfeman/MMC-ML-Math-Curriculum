"""Main entry point for the Olympiad-AI Training Wizard.

Usage:
    python tools/wizard/main.py
    python -m tools.wizard
"""

from __future__ import annotations

import sys


def main():
    """Run the training wizard."""
    try:
        from tools.wizard.engine import WizardEngine

        engine = WizardEngine()
        commands = engine.run()

        if not commands:
            sys.exit(1)

    except KeyboardInterrupt:
        print("\n\nWizard cancelled.")
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {e}", file=sys.stderr)
        raise


if __name__ == "__main__":
    main()
