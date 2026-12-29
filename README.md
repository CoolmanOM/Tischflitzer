# Tischflitzer

Kart-Rennspiel fürs Handy: ein Korken in der Sardinendose, gelenkt durch Neigen.

Spielen: https://coolmanom.github.io/Tischflitzer/

- `index.html`: das ganze Spiel. Abschnitte: Fahrlogik (`SIM`), Grafik (`makeView`), Steuerung und Ablauf
- Strecken: Liste `TRACKS` in der Fahrlogik, jeder Punkt ist `[x, z, Höhe]`; `bank` = Steilkurven, `tall` = Höhe der Hügel, `gaps` = Lücken, `SIZE` und `HALF` = Größe und Breite
- Farben je Strecke: `THEMES` am Anfang der Grafik
- Fahrgefühl abstimmen: Werte in `CFG` ganz oben in der Fahrlogik
- `assets/`: je Strecke Netze und vorberechnetes Licht, dazu das Kart. Erzeugt mit Blender durch die Skripte in `blender/` (Pfade darin anpassen):
  - `export.js` schreibt den Streckenverlauf, `tex.py` und `tex2.py` malen die Oberflächen
  - `szene.py` ist der Frühstückstisch, `welt.py` und `dinge.py` sind die anderen drei Strecken, `kart.py` das Kart mit Fahrer Korki
  - `bake.py <strecke>` berechnet das Licht, `fertig.py <strecke>` entrauscht und verpackt
  - Ändert sich Verlauf oder Gegenstände einer Strecke, muss sie neu berechnet werden
- Rennstrecken (`assets/spielberg`, `spa`, `zandvoort`, `portimao`, `assets/land`): eigener Weg, weil dort tausende Bäume stehen
  - `landexport.mjs` schreibt Bodenbilder und Gelände, `boden.py` macht daraus natürliche Farben, `himmel.py` malt den Himmel, `kacheln.py` Gras, Kies und Asphalt
  - `bilder.py` und `blatt.py` rendern Pflanzen und Zuschauer aus acht Richtungen, Licht je Strecke steht in `landlib.py`
  - `bauten.py` enthält die Gebäude, `land.py <strecke> 1` berechnet das Licht (etwa 6 bis 9 Minuten), `landfertig.py <strecke>` verpackt
- `three.module.min.js`: 3D-Bibliothek Three.js 0.170.0 (MIT-Lizenz)
- `sw.js`: lädt immer die neueste Version, spielt ohne Netz aus dem Speicher

## Echte Rennstrecken

Die Verläufe von Spielberg, Spa, Zandvoort und Portimão basieren auf [bacinger/f1-circuits](https://github.com/bacinger/f1-circuits) (MIT-Lizenz, © 2019-2025 Tomislav Bacinger). Die Höhen stammen aus EU-DEM (Copernicus, 25-m-Raster), abgefragt über opentopodata.org. Verläufe und Höhen sind fürs Spiel verkleinert, geglättet und überzeichnet.
