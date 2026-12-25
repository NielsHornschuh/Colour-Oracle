"""Startpunt van Colour Oracle. Start het spel met: python main.py"""

import sys

from colour_oracle.validation import find_problems


def main():
    # Controleer eerst de instellingen, zodat een tikfout geen onduidelijke crash geeft
    problems = find_problems()
    if problems:
        sys.exit("Er klopt iets niet in colour_oracle/config.py:\n- " + "\n- ".join(problems))

    from colour_oracle.ui.app import App
    App().mainloop()


if __name__ == "__main__":
    main()
