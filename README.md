# Colour Oracle

Een spel waarin jij een AI probeert te slim af te zijn.

Elke ronde staan vier gekleurde tegels in willekeurige volgorde. De AI legt
vooraf vast welke kleur jij gaat kiezen. Jij houdt de nauwkeurigheid van de AI
onder de drempel tot de laatste ronde om te winnen. Na elke ronde schudden de
tegels.

De AI combineert acht strategieën met een Hedge-achtige *multiplicative
weights update*. Een strategie krijgt meer gewicht naarmate ze een hogere kans
gaf aan de kleur die jij echt koos.

## Benodigdheden

- Python 3.9+, 3.15+ aanbevolen (https://www.python.org/downloads/)
- Tkinter

Er zijn geen externe Python-pakketten nodig. Tkinter wordt meestal automatisch
meegeleverd met Python:

- **Windows:** installeer Python via [python.org](https://www.python.org/downloads/)
  en laat Tkinter en de standaardopties geselecteerd.
- **macOS:** gebruik bij voorkeur de installer van python.org.
- **Linux (Ubuntu/Debian):** installeer Tkinter met `sudo apt install python3-tk`.

## Starten

Open een terminal in de projectmap en voer uit:

```text
python main.py
```

Op macOS en Linux kan ook `python3 main.py` nodig zijn. In PyCharm of VS Code
kun je `main.py` openen en uitvoeren. De applicatie opent een Tkinter-venster.

## Spelregels

- Klik op een tegel of druk op `1`, `2`, `3` of `4`.
- De toetsen volgen de schermpositie van links naar rechts, niet de kleur.
- De AI maakt haar voorspelling voordat jij kiest.
- Na je keuze wordt de voorspelling getoond en leert de AI van het resultaat.
- Je wint als de AI na de laatste ronde strikt onder de drempel blijft.
- Staat je nederlaag vast, dan kun je met **Bekijk uitslag** direct stoppen.
- **Opnieuw** en **Menu** vragen om een tweede klik zodra je gespeeld hebt.
- Bij vier even waarschijnlijke kleuren is de gemiddelde basisnauwkeurigheid 25%.
  Voorspelbare patronen maken het voor de AI makkelijker.

Rechtsboven wissel je tussen Nederlands en Engels, ook tijdens het spel. De
standaardtaal is Nederlands. Alle knoppen werken ook met Tab en Enter of spatie.

### Spelvormen

| Spelvorm | Rondes | Drempel | Gemiddelde winkans |
| --- | --- | --- | --- |
| Snel | 25 | 33% | ongeveer 80% |
| Normaal | 50 | 30% | ongeveer 55% |
| Expert | 100 | 28% | ongeveer 40% |

De winkansen zijn een schatting, geen meting bij echte spelers. Ze zijn het
gemiddelde van vijf gesimuleerde speelstijlen, van puur willekeurig tot nooit
dezelfde kleur herhalen. Elke speelstijl speelde de drie spelvormen één keer, in
deze volgorde. Hoe meer rondes, hoe zwaarder een voorspelbaar patroon je wordt
aangerekend.

### Na afloop

Het eindscherm toont het verloop van de nauwkeurigheid en je opvallendste
gewoontes, vergeleken met toeval. Een ster betekent dat het verschil duidelijk
groter is dan je bij willekeurig kiezen verwacht.

### Pratende AI

Met **AI praat tegen de speler** in het dev screen zegt de AI om de paar rondes iets in een
tekstballon. Soms is dat een plagerij, vaker een verstopte hint naar een kleur:
"Wat een heldere lucht vandaag" zinspeelt op blauw. Het eindscherm onthult hoe
vaak ze dat deed en hoe vaak jij die kleur koos. Zonder invloed is dat ongeveer
1 op de 4 keer.

Het blijft eerlijk: de AI legt haar gok vast voordat ze praat, en de hintkleur is
willekeurig. De hint zegt dus niets over haar gok. Spellen met een pratende AI
hebben een eigen record. De teksten staan bij `SAY` in `colour_oracle/i18n.py`.

### Beloning, geheugen en een nieuwe speler

Win elke spelvorm één keer, dan meldt het scherm dat je een beloning verdient.
Een spelvorm die je al won telt niet nog eens mee, en verliezen kost je niets. Een
ster op het beginscherm markeert wat je al gewonnen hebt.

De AI leert ook van je vorige spellen (maximaal `MEMORY_GAMES`). Hoe langer je
speelt, hoe beter ze je kent.

**Nieuwe speler** in het dev screen (**Ctrl+Shift+D**) wist de gewonnen spelvormen en het
geheugen van de AI en gaat terug naar het beginscherm. Records blijven staan.
Gebruik deze knop op een showcase steeds als iemand anders gaat spelen.

Alles wordt lokaal bewaard, zonder namen. Verwijder het bestand om ook de records
te wissen.

| Je start het spel met | De voortgang staat in |
| --- | --- |
| `Colour Oracle.exe` | `colour_oracle.json`, in dezelfde map als de `.exe` |
| `python main.py` | `.colour_oracle.json`, in je gebruikersmap |

## Projectstructuur

```text
main.py
colour_oracle/
├── config.py                 # spel- en AI-instellingen
├── validation.py             # controleert config.py bij het opstarten
├── modes.py                  # spelvormen en hun limieten
├── profile.py                # scores en het geheugen van de AI
├── constants.py              # kleuren en gedeelde constanten
├── i18n.py                   # Nederlandse en Engelse teksten
├── engine/
│   ├── ensemble.py           # combinatie en gewichten van strategieën
│   ├── helpers.py            # gedeelde AI-hulpfuncties
│   ├── insights.py           # patronen van de speler, voor het eindscherm
│   ├── talker.py             # wanneer de AI praat, en waarover
│   └── strategies/           # afzonderlijke voorspellers, met base.py als basis
└── ui/                       # Tkinter-schermen, tegels, panelen en het icoon
tests/                        # automatische tests
```

De AI-logica, gebruikersinterface en configuratie zijn van elkaar gescheiden.
Daardoor kun je een strategie of een UI-onderdeel aanpassen zonder alles in
één bestand te wijzigen.

## Uitvoerbaar bestand maken

Met PyInstaller maak je één `.exe` voor Windows. Wie het opent, heeft geen Python
nodig. Voer dit uit in PowerShell, vanuit de projectmap:

```powershell
python -m venv venv
.\venv\Scripts\python -m pip install pyinstaller
.\venv\Scripts\python -m PyInstaller --onefile --windowed --name "Colour Oracle" --icon colour_oracle/ui/assets/icon.ico --add-data "colour_oracle/ui/assets;colour_oracle/ui/assets" main.py
```

Het spel staat daarna in `dist`. Zet de `.exe` in een map waar je mag schrijven,
dus niet in `Program Files`: het spel bewaart de voortgang ernaast. De instellingen uit `config.py` zitten in het
bestand vast, dus bouw het opnieuw na een wijziging.

## Tests

```text
python -m unittest
```

De tests gebruiken alleen de standaardbibliotheek en raken je eigen scores niet
aan. De tests voor de interface openen kort een venster.

## De negen strategieën

Er zijn negen strategieën. Alles behalve `random` staat standaard aan:

1. **Markov Chain (1-Step / 2-Step)** (`colours`) — voorspelt op basis van de
   vorige één of twee gekozen kleuren.
2. **Frequency & Recency Bias** (`bias`) — combineert keuze-frequentie met
   extra gewicht voor recente keuzes.
3. **Baseline Randomizer** (`random`) — een zachte willekeurige 'basisvoorspeller'.
   Staat standaard uit, omdat die niets leert en alleen ruis toevoegt.
4. **Anti-Streak Predictor** (`streak`) — herkent reeksen en voorspelt een
   herhaling of wissel.
5. **Step Habit & Position Delta** (`step`) — leert patronen in sprongen tussen
   schermposities.
6. **Gambler's Fallacy Balancer** (`lag`) — gebruikt oudere keuzes en kleuren
   die al een tijd niet gekozen zijn.
7. **Dodge & Reaction Tracker** (`reaction`) — meet reacties op de getoonde
   nauwkeurigheid, een AI-treffer of -misser en tegelbeweging.
8. **Position Habit Tracker** (`position`) — volgt voorkeuren voor
   schermposities en herhalingen.
9. **Colour-at-Position Tracker** (`pair`) — volgt kleurvoorkeuren per positie.

Elke strategie voorspelt een kansverdeling. Het ensemble mengt die
verdelingen met de actuele strategiegewichten en kiest daaruit de
AI-voorspelling.

## Instellingen aanpassen

Pas de waarden bovenaan `colour_oracle/config.py` aan en start het spel daarna
opnieuw.

| Instelling | Betekenis |
| --- | --- |
| `MODES` | Spelvormen: aantal rondes en de drempel waar de AI strikt onder moet blijven |
| `DEFAULT_MODE` | Spelvorm die bij het opstarten gekozen is |
| `SEED` | Vast getal voor herhaalbare spellen, `None` voor willekeurig |
| `MEMORY_GAMES` | Aantal spellen dat de AI van een speler onthoudt |
| `REWARD` | Beloning voor wie elke spelvorm wint: `True` of `False` |
| `AI_TALKS` | Beginstand van **AI praat tegen de speler**: `True` of `False` |
| `ETA` | Leersnelheid van de multiplicative weights update |
| `FLOOR` | Minimumgewicht voor elke actieve strategie |
| `ACTIVE_STRATEGIES` | Strategieën die aan het ensemble deelnemen |
| `CREATOR_NAME` | Naam op het beginscherm |
| `REVEAL_MS` | Tijd dat de voorspelling na een keuze zichtbaar blijft |
| `SHUFFLE_MS` | Duur van de schudanimatie |
| `DEFAULT_LANGUAGE` | Starttaal: `nl` of `en` |

Bij het opstarten controleert het spel deze waarden. Klopt er iets niet, dan
staat in de terminal wat je moet aanpassen.

Een strategie uitschakelen kan door haar sleutel uit `ACTIVE_STRATEGIES` te
halen. Voeg een nieuwe strategie toe als klasse in
`colour_oracle/engine/strategies/` die erft van `Strategy` uit `base.py`, registreer haar in `strategies/__init__.py`
en voeg haar sleutel toe aan `ACTIVE_STRATEGIES`.

## Dev screen

Druk op **Ctrl+Shift+D** om het dev screen rechts naast het spel te openen. Het
toont de live gewichten van alle strategieën. Als `reaction` actief is, worden
ook de drie vertrouwenswaarden van de zichtbare signalen getoond.

Met de schakelaar **Show AI prediction before pick**, kun je de voorspelling
vooraf zichtbaar maken. Dit is bedoeld voor demonstraties: het dev screen
verandert de werking van de AI niet, maar zo'n spel krijgt het label **DEMO** en
telt niet mee voor je scores.

De schakelaars **AI onthoudt eerdere spellen** en **AI praat tegen de speler**
gelden vanaf het volgende spel.

## Problemen oplossen

| Probleem | Oplossing |
| --- | --- |
| `No module named tkinter` | Installeer Tkinter; op Ubuntu/Debian: `sudo apt install python3-tk` |
| Windows vindt Python niet | Installeer Python opnieuw en vink **Add python.exe to PATH** aan |
| Het venster verschijnt niet | Controleer of `python main.py` vanuit de projectmap wordt uitgevoerd |

## Vragen

Wil je meer weten over de werking? Vraag het aan Niels.
