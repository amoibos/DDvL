# Hier kommen die Originaldateien hin

Die Spieldateien sind urheberrechtlich geschützt und nicht Teil dieses
Repositorys. Kopiere sie aus deiner eigenen Version des Spiels in diesen Ordner:

    world  restore  items  story
    LAASPIC/p1 ... p22

Dazu kommt eine Datei, die aus der `laas.exe` geschnitten wird (die
Tonfolgen und Wortskripte aus dem Datensegment, 4 172 Bytes):

    python -m laas.extract original/laas.exe

Das legt `MUSIK.BIN` im selben Ordner an. Danach liest die Engine nur noch
Dateien, nie die ausführbare Datei; `laas.exe` kann gelöscht werden.

Optional: `attic.dat` (ATTIC-Logo) und `titel.ega` / `titel.vga` (Titelbild).
Fehlen sie, überspringt die Engine das Logo und das Titelbild.
