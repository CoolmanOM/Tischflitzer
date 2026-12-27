# Tischflitzer

Kart-Rennspiel fürs Handy: ein Korken in der Sardinendose, gelenkt durch Neigen.

Spielen: https://coolmanom.github.io/Tischflitzer/

- `index.html`: das ganze Spiel. Abschnitte: Fahrlogik (`SIM`), Grafik (`makeView`), Steuerung und Ablauf
- Strecken: Liste `TRACKS` in der Fahrlogik, jeder Punkt ist `[x, z, Höhe]`; `bank` = Steilkurven, `tall` = Höhe der Hügel, `gaps` = Lücken, `SIZE` und `HALF` = Größe und Breite
- Farben je Strecke: `THEMES` am Anfang der Grafik
- Fahrgefühl abstimmen: Werte in `CFG` ganz oben in der Fahrlogik
- `assets/kueche/`: Frühstückstisch mit vorberechnetem Licht. Erzeugt mit Blender durch die Skripte in `blender/` (Reihenfolge: `export.js`, `tex.py`, `bake.py`, `fertig.py`; Pfade darin anpassen). Ändert sich Verlauf oder Gegenstände der Strecke, muss neu berechnet werden.
- `three.module.min.js`: 3D-Bibliothek Three.js 0.170.0 (MIT-Lizenz)
- `sw.js`: lädt immer die neueste Version, spielt ohne Netz aus dem Speicher
