# Plastikfront in den Microsoft Store bringen

## 1. Anmelden (nur du)
Auf https://developer.microsoft.com/microsoft-store/register als **Einzelperson** registrieren. Zeigt die Seite eine Gebühr an, vor dem Bezahlen überlegen, ob du das möchtest.

## 2. Namen reservieren
Im Partner Center eine neue App vom Typ **MSIX oder PWA** anlegen und den Namen "Plastikfront" reservieren. Ist er vergeben, einen anderen wählen.

## 3. Drei Werte holen
Unter **Produktverwaltung > Produktidentität** stehen Identity Name, Publisher und PublisherDisplayName. Es sind keine Passwörter, sie stehen später in jedem Paket.
`store.example.json` als `store.json` kopieren und die Werte eintragen. Oder Claude schicken.

## 4. Paket bauen
    bash build/rebuild.sh
    python3 build/store/build-store.py
    python3 build/store/check-store.py build/store/out/<Paket>.msix

Das Paket mit `_TEST` im Namen hat nur Platzhalter und wird vom Store abgelehnt.

## 5. Auf Windows ausprobieren (noch nie gemacht!)
1. In den Windows-Einstellungen den **Entwicklermodus** einschalten.
2. Die `.msix` in `.zip` umbenennen und entpacken.
3. PowerShell in dem Ordner öffnen: `Add-AppxPackage -Register .\AppxManifest.xml`
4. "Plastikfront" im Startmenü starten. Prüfen: Vollbild, Ton, eine Welle spielen, beenden, neu starten, Spielstand noch da?
5. Danach die Test-App wieder deinstallieren und den Entwicklermodus ausschalten.

## 6. Hochladen
Paket hochladen, Texte aus `STORE-TEXTE.md` und Bilder aus `bilder/` einfügen, dann einreichen.
Den Fragebogen zur Altersfreigabe ehrlich beantworten: Es gibt Comic-Gewalt zwischen Spielzeugfiguren und **zufällige Kisten mit Spielwährung**, aber keine Käufe mit echtem Geld.

## Unterschiede zur normalen App
- Kein eingebauter Updater: Für jedes Update ein neues Paket hochladen.
- Der Spielstand liegt im Benutzerordner. Alte Spielstände der normalen App werden nicht automatisch übernommen, sondern über Speichern/Laden (Diskettensymbol).
