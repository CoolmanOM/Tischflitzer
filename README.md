# Tischflitzer

Kart-Rennspiel fürs Handy: ein Korken in der Sardinendose, gelenkt durch Neigen.

Spielen: https://coolmanom.github.io/Tischflitzer/

- `index.html`: das ganze Spiel. Abschnitte: Fahrlogik (`SIM`), Grafik (`makeView`), Steuerung und Ablauf
- Strecken: Liste `TRACKS` in der Fahrlogik, jeder Punkt ist `[x, z, Höhe]`, `bank` bestimmt die Steilkurven, `tall` die Höhe der Hügel, `gaps` die Lücken; `SIZE` und `HALF` legen Größe und Breite fest
- Farben je Strecke: `THEMES` am Anfang der Grafik
- Fahrgefühl abstimmen: Werte in `CFG` ganz oben in der Fahrlogik
- `three.module.min.js`: 3D-Bibliothek Three.js 0.170.0 (MIT-Lizenz)
- `sw.js`: lädt immer die neueste Version, spielt ohne Netz aus dem Speicher
