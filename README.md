# Die Drachen von Laas in Python

> Dieses Repository enthält **keine Spieldateien**. Du brauchst eine eigene Kopie des
> DOS-Originals (siehe [original/LIESMICH.md](original/LIESMICH.md)). Das Spiel
> „Die Drachen von Laas“ (c) 1991 ATTIC gehört seinen Rechteinhabern; dieses Projekt
> steht in keiner Verbindung zu ihnen.

Ein Nachbau des deutschen Textadventures in Python. Er läuft ohne DOSBox und liest die
Spieldaten aus den Dateien des Originals.

## Starten

Benötigt Python 3 mit tkinter, sonst nichts. Zuerst diese Dateien aus dem DOS-Original in
den Ordner `original/` kopieren:

    original/
        items
        restore
        story
        world
        LAASPIC/p1 bis p22     (Bilder der Orte)
        titel.vga              (Titelbild, kann fehlen)
        attic.dat              (ATTIC-Logo, kann fehlen)

Die `laas.exe` wird nicht gebraucht. Dann starten:

    python -m laas

Mit `--ordner` und `--spielstaende` lassen sich andere Ordner wählen.

## Bedienung

Im Fenster steht der Text; `Entf` zeigt das Bild zum Ort, bis die nächste Taste kommt. `F1` bis `F10` geben Befehle,
mit Umschalttaste tippen sie den belegten Text, `Einfg` wechselt die Figur, `Esc` löscht
die Zeile, `Tab` holt die vorige Eingabe zurück. Ist eine Seite Text voll, geht es bei „(Taste)“ mit einer Taste weiter.
`save` speichert, `load` lädt, `quit` beendet. Spielstände landen als lesbares
JSON in `saves`; die Originaldateien bleiben unverändert.

## Unterschiede zum Original

Verglichen wurde mit dem DOS-Programm in einem Emulator. Bewusst oder bekannt anders:

- DOS-Spielstände lassen sich nicht laden.
- Kein Drucker, kein Piepton.
- Einige Fehler des Originals sind nicht nachgebildet, etwa wenn lange Texte dort Daten
  überschreiben.
- Andere Fehler des Originals verhalten sich wie dort, etwa nach zwei Befehlen in einer
  Zeile: Ein kürzerer Befehl danach kann den zweiten noch einmal ausführen.

Gleiches Verhalten ist nur für die geprüften Spielverläufe belegt. Ein vollständiges
Durchspielen bis zum Ende wurde nicht geprüft.

## Rechtliches

Dieses Projekt steht unter keiner Lizenz. Alle Rechte am Originalspiel liegen bei seinen
Rechteinhabern. `laas/data.py` und `laas/vocabulary.py` enthalten Texte, Namen, Werte und Wörter aus dem Programm des
Originals.
