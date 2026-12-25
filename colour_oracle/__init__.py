"""Colour Oracle: houd de nauwkeurigheid van de AI onder de drempel.

Indeling van het pakket:
  config.py     instellingen die je zelf aanpast
  validation.py controle van die instellingen bij het opstarten
  modes.py      de spelvormen en hun limieten
  profile.py    scores en het geheugen van de AI, bewaard tussen spellen
  constants.py  de vier kleuren en afgeleide waarden
  i18n.py       teksten in het Nederlands en Engels
  engine/       de AI: het ensemble, de strategieën en de inzichten achteraf
  ui/           alles wat je ziet: venster, tegels, panelen en schermen

Sommige bestanden gebruiken `__lazy_modules__` (Python 3.15+): standaardmodules
worden dan pas geladen als ze nodig zijn. Dat staat alleen bij modules die niet
al tijdens het laden van het bestand zelf nodig zijn; bij tkinter heeft het geen zin. Eerdere versies van Python (3.9 tot 3.14)
negeren dit en laden ze zoals altijd.
"""
