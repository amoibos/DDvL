# Die Drachen von Laas in Python

> Dieses Repository enthält **keine Spieldateien**. Du brauchst eine eigene Kopie des
> DOS-Originals (siehe [original/LIESMICH.md](original/LIESMICH.md)). Das Spiel
> „Die Drachen von Laas“ (c) 1991 ATTIC gehört seinen Rechteinhabern; dieses Projekt
> steht in keiner Verbindung zu ihnen.

Ein Nachbau des deutschen Textadventures in Python. Er läuft ohne DOSBox und liest die
Spieldaten aus den Dateien des Originals.

## Starten

Benötigt Python 3 mit tkinter, sonst nichts. Zuerst die Spieldateien nach `original/`
kopieren und einmalig die Wortlisten aus der `laas.exe` schneiden:

    python -m laas.extract original/laas.exe
    python -m laas

Mit `--ordner` und `--spielstaende` lassen sich andere Ordner wählen.

## Bedienung

Im Fenster steht oben das Bild zum Ort, darunter der Text. `F1` bis `F10` geben Befehle,
mit Umschalttaste tippen sie den belegten Text, `Einfg` wechselt die Figur, `Esc` löscht
die Zeile. `save` speichert, `load` lädt, `quit` beendet. Spielstände landen als lesbares
JSON in `saves`; die Originaldateien bleiben unverändert.

## Unterschiede zum Original

Verglichen wurde mit dem DOS-Programm in einem Emulator. Bewusst oder bekannt anders:

- Das Bild zum Ort ist immer zu sehen, im Original erst auf `Entf` oder „bild“.
- DOS-Spielstände lassen sich nicht laden.
- Keine Seitenpause bei langen Texten, kein Drucker, kein Piepton.
- `Tab` holt die vorige Eingabezeile nicht zurück.
- Einige Fehler des Originals sind nicht nachgebildet, etwa beim Wort „Troll“ oder nach
  zwei Befehlen in einer Zeile.

Gleiches Verhalten ist nur für die geprüften Spielverläufe belegt. Ein vollständiges
Durchspielen bis zum Ende wurde nicht geprüft.

## Rechtliches

Dieses Projekt steht unter keiner Lizenz. Alle Rechte am Originalspiel liegen bei seinen
Rechteinhabern. `laas/data.py` enthält Texte, Namen und Werte aus dem Programm des
Originals.
