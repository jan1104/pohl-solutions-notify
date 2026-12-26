# Projektanalyse und Übergabe: 0.5.18

Stand: 26.12.2026. Nur Analyse, keine Funktionsänderung oder Veröffentlichung.
Basis: develop / v0.5.17 / f2fb1d0. Lokaler Arbeitsbranch: fix/next-0.5.18.
Ziel: zuverlässige zusätzliche Alarmierung für Home Assistant, Android/iOS und Browser; Auslöser über Node-RED, HA-Aktionen und authentifizierte HTTP-Aufrufe.
Kein Ersatz für eine eigenständige/zertifizierte Brand- oder Einbruchmeldeanlage.

## Versionsverteilung

Am 26.12.2026 direkt aus Git und GitHub REST geprüft:
- main: 47f170b, 0.3.27 (absichtlich eingefrorener Ausgangsstand).
- develop: f2fb1d0, 0.5.17; Tag v0.5.17 zeigt darauf.
- Neuester veröffentlichter regulärer Release: v0.5.7 (04.11.2026).
- v0.5.8 bis v0.5.17 sind Git-Tags, keine veröffentlichten GitHub-Releases.
- Manifest, const.py, README und panel.js auf develop stimmen bei 0.5.17 überein.
- HA ab 2026.11 nutzt Marketplace statt des separaten HACS; hacs.json bleibt gültig.
- Zur Freigabe nach praktischer Prüfung neue Version 0.5.18 konsistent setzen, neuen Tag plus regulären GitHub-Release veröffentlichen, Marketplace-Metadaten aktualisieren und Installation/Panelversion überprüfen. Alte Tags und main nicht bewegen.

## Priorisierte Befunde

Kennzeichnung: R = mit vorhandenen HA-Importadaptern nachgestellt; C = direkt aus dem Quellcode, nicht auf einem echten Gerät verifiziert; H = Hypothese/Prüfbedarf.

| ID | Priorität | Befund | Quelle / Auswirkung |
| --- | --- | --- | --- |
| B01 | P0 | R: Gerät UND Benutzer können bei offener Restore-Lease nicht gelöscht werden. | engine.py ensure_device_idle; __init__.py ws_manage user_remove / device_remove. Offline-Handy blockiert die Konfiguration. |
| B02 | P0 | R: Auch deaktiviertes Gerät eines deaktivierten Benutzers wird zur automatischen Kategorieeinrichtung eingeplant. | engine.py schedule_category_setup prüft weder enabled des Geräts noch des Benutzers. Kann Sperren wiederholt erzeugen. |
| B03 | P0 | R: Schon Öffnen des erneuten Gerätetests setzt tested auf false; reguläre Empfängerliste fällt auf null. | panel.js openDevice(test=true); __init__.py device_test_begin; model.py recipients. Abbruch des Assistenten stellt Freigabe nicht wieder her; echte Alarmierung kann während Test fehlen. |
| B04 | P0 | R: Android mit unbekannten Klingel-/Lautstärkesensoren sendet nur stumme Meldung; auch separat aktivierte TTS entfällt. | engine.py play_device, early return vor speech. Unabhängige Sprachansage und Push robust als Fallback behandeln. |
| B05 | P0 | R: Zwei direkte Alarmaktionen verschiedener Typen mit Standardwert alarm_key=message kollidieren. | __init__.py raise_alarm schema; model.py raise_alarm. FIRE + INTRUSION ohne manuelle Schlüssel ergibt ValueError. Zusätzlich source_id=manual globaler Standard; nach Beenden ist Wiederbewaffnung über source_normal zu beachten. |
| B06 | P0 | C: Globale Transportsperre wird auch während Kategorieeinrichtung, Sensorwartezeit, Netzwerkaufrufen und Wiederherstellungen gehalten. | engine.py prepare_categories, cycle, retry_restorations. Langsames Gerät/Setup kann unabhängige Alarmzustellung verzögern. Per-Gerät-Worker und priorisierte Zustellung prüfen. |
| B07 | P0 | C: Initiale Befehle für Klingelmodus/Lautstärke werden ohne Prüfung der Rückgabe fortgesetzt; 0,5 s Wartezeit ersetzt keine Gerätebestätigung. | engine.py play_device. Gefahr, dass Ton im alten Modus ankommt. Originalzustand ist vor Änderung gespeichert; diese Schutzregel erhalten. |
| B08 | P0 | C/H: Restore verlangt frische Sensorberichte auch bei identischem Wert; Companion command_update_sensors kann laut Doku nur geänderte Werte senden. | engine.py wait_for_restored_state. Auf echtem Handy prüfen, ob unveränderte Sensoren eine frische Meldung liefern. Nicht einfach 4-Sekunden-Grenze entfernen oder Restore-Daten verwerfen. |
| B09 | P1 | C: Ton- und TTS-Zeit sind manuell begrenzt, Standard 5 s Ton und 8 s Sprache. | engine.py finish_android_cycle, alarm_types.py: TTS max 12 s, Ton max 15 s, Legacy pro Gerät. Tatsächlicher Tonstart und Wiedergabeende unbekannt. |
| B10 | P1 | C: Für INFO/WARNING werden Ton und TTS unmittelbar nacheinander angefordert; kein verlässliches Sequenzieren. | engine.py simple_message; TTS nutzt music_stream, Alarm TTS alarm_stream_max. Beide können überlappen, normale Medienlautstärke kann 0 sein. |
| B11 | P1 | C: Jede Profiländerung macht zugeordnete Geräte ungeprüft; Geräteeditor führt nach Speichern immer Gerätestartprüfung aus. Pflichtprüfung immer FIRE + INTRUSION, selbst bei reinen Info-/Custom-/Browser-Geräten. | __init__.py alarm_type_upsert, device_test_begin, device_confirm; panel.js openDevice / form.onsubmit / updateTestConfirmation. Prüfstatus getrennt von Aktivierung und pro Ausgabe führen. |
| B12 | P1 | C/H: Oberfläche rendert Admin-Listen über innerHTML bei Zustandsaktualisierung neu; Menüs schließen auf pointerleave/focusout; Interaktionspuffer nur 150 ms. | panel.js refreshUI, renderAdmin, bindMenus. Mögliches Verschwinden von Menüs bzw. verlorene Klicks; echtes mobiles UI testen. |
| B13 | P1 | C: Browser-Mod-Popup ist kein Android-Vollbildalarm. Screen-On und WebView werden nur bei Popup/Browserzuordnung angefordert. | engine.py show_popup. Gesperrtes Gerät bleibt gesperrt; native Benachrichtigung als primärer Weg, Browser separat. |
| B14 | P1 | C/H: Benachrichtigungsbestätigung misst Empfang, nicht Ton oder TTS; Dienstaufruf misst nur Anforderung. Späte/fehlende Bestätigungen und Wiederholungen können Transportstatus verfälschen. | engine.py notify, observe_playback_receipt, finish_android_cycle. Klare Status und Zeitmessungen, Rate Limits beachten. |
| B15 | P1 | C: Verwaltung, Alarmverlauf, aktuelle Meldungen, Konfiguration auf einer Seite; Geräte/Alarmarten/Melder besitzen überlappende Ausgabeschalter. | panel.js (~120 KB/389 sehr lange Zeilen), engine.py (~1164 Zeilen), __init__.py (~461 Zeilen). Verantwortlichkeiten trennen; keine Komplett-Neuentwicklung ohne Migration. |

## Zielstruktur und Produktspezifikation

- Hauptnavigation: Alarme (aktuell/Quittierung), Verlauf, Einrichtung, Diagnose.
- Einrichtung: Alarmarten (Text, Priorität, Ausgaben, Kanal), Personen & Geräte (zuordnen, aktiviert/deaktiviert, Gesundheitsstatus, Test/Löschen), Melder & Auslöser (Sensor, Node-RED, Service/HTTP), System (Sicherung, Version, erweiterte Optionen).
- Einfachpfad: Benutzer auswählen, vorhandenes Companion-Gerät wählen, Alarmarten zuordnen, einzelne Ausgaben testen. Keine Browser-Mod- oder Sensorpflicht für Push, keine Produktionsdeaktivierung durch bloßes Öffnen eines Tests.
- Konfiguration: Profil legt Verhalten fest; Geräte setzen technische Möglichkeiten und individuelle Abwahl; Benutzer wählt Alarmarten; Melder wählt eine Alarmart. Vorschau zeigt exakte Ausschlussgründe.
- Löschablauf: sofort weitere Alarm-/Setupaufträge für das explizit entfernte Gerät unterbinden; nur dessen Test/Jobs stoppen; sichere Wiederherstellung versuchen; offline ggf. getrennt persistierte Recovery-Aufgabe mit ursprünglichen Daten, klare Admin-Option für dauerhaft ausgemustertes Gerät (vorher verständliche Warnung und manuelle Kontrolle). Andere Geräte und Alarmereignisse unberührt lassen; Historie erhalten. Keine unkontrollierte Entsorgung von Restore-Daten.
- Ausgabearchitektur: persistiertes Ereignis -> Routing -> unabhängige schnelle Push-Ausgabe -> gerätebezogener Audio-/Popup-Worker -> Empfangsdiagnose -> Rückmeldung/Beendigung. Regel für Einbruch vor Feuer auf gemeinsamen Geräten wurde früher ausdrücklich vereinbart; nicht ungefragt ändern.
- Eingänge: bestehende HA-Aktion alarm_system.raise_alarm + source_normal kompatibel halten. Standardgruppen nach Alarmart trennen; eindeutige Quell-ID, idempotente Wiederholung, Normal-/Endzustand übersichtlich dokumentieren. REST /api/services/alarm_system/raise_alarm mit Bearer-Token, keine unauthentifizierten Endpunkte; Node-RED HA Action und Binary-Sensor weiter unterstützen.
- Audio: Die Companion-API liefert kein dokumentiertes Wiedergabeende des frei in Android gewählten Kanaltons oder TTS. Alarmkanäle und freie Tonwahl erhalten; für 0.5.18 Tonzeit optional zentral je Kanal bzw. einmalige Kalibrierung, Sprachzeit automatisch anhand des fertig aufgelösten Texts schätzen und als Näherung kennzeichnen. Exakter Übergang erfordert kontrollierte lokale Wiedergabe mit Ende-Ereignissen oder ein zusammenhängendes Audio; native optionale Android-App als separates Folgeprojekt entscheiden. Nicht behaupten, Wortzahl ermögliche exakte Berechnung.
- Lock-Screen: native dringende Push-Meldung mit sichtbarem Inhalt, Aktionen, optional Bildschirm einschalten auch ohne Browser-Mod; echtes erzwungenes Vollbild über Sperrbildschirm nicht zuverlässig über HA Companion/Browser garantierbar. Native Android-Alarm-App benötigt passende Full-screen-Intent-Berechtigung; für iOS getrennte kritische Hinweise.
- Zustand: sichtbar zwischen angefordert, empfangen, Ausgabe unbestätigt, quittiert und Fehler unterscheiden. Zustellung im Offline-Fall nicht als garantiert darstellen.

## Ergänzung des Nutzers: klare Produktgrenzen und Mehrbenutzerbetrieb

- Node-RED bleibt allein für die fachliche Logik verantwortlich (Schwellwerte, UND/ODER, Zeitbedingungen, Hysterese). Notify hat keinen eigenen Automationseditor. Ein Eingang ist pro Melder eindeutig zugeordnet; TRUE/ON aktiviert, FALSE/OFF meldet Normalzustand. Wiederholtes TRUE muss nicht für jedes Telegramm einen neuen Alarm auslösen.
- INFO und WARNING: einmalige visuelle Meldungen für z. B. Speicher 50 % / Warnung 30 %, kein Alarmzyklus, kein Alarmton, keine TTS, keine erzwungene Lautstärke. Normale optische Smartphone-Benachrichtigung und optional Browser-Popup, sofern die Plattform das zulässt; eigene erkennbare Farben/Status. Bei FALSE die aktuelle Meldung aus der Übersicht nehmen (Vorschlag), Historie behalten.
- FIRE, INTRUSION und eigene echte Alarmarten: native dringende Smartphone-Benachrichtigung, definierter Ton, anschließend gesprochener Text, bei Bedarf wiederholen bis quittiert. FALSE bedeutet zunächst Melder wieder normal; ob es den Alarm automatisch beendet, ist insbesondere bei Feuer noch als Produktentscheidung abzustimmen. Standardempfehlung: Sicherheitsereignis bleibt bis bewusster Quittierung/Beendigung sichtbar.
- Mehrbenutzer: normale Nutzer sehen aktuelle eigene Meldungen, aktive Alarme, Rückmeldung (Ich komme, Fehlalarm/Beenden soweit berechtigt) und Verlauf. Nur Administratoren verwalten Regeln, Personen, Geräte und System. Individuelle Konfiguration soll nicht für jeden Nutzer nötig sein. Keine Löschung des HA-Accounts, nur der Notify-Zuordnung.
- Standardprofile mit sinnvollen Voreinstellungen statt mehrfacher Checkboxgruppen; gewöhnlicher Nutzer richtet Geräte nicht selbst technisch ein. Geräteansicht zeigt „bereit“, „Test erforderlich“, „nicht erreichbar“, „Ausgabe eingeschränkt“ mit konkretem Grund. Erweitertes optional einklappen.
- Der Nutzer möchte die erfolgreiche Tonwiedergabe sicherstellen. Mit der bestehenden Companion-App kann der Server nur Anforderung/Empfang, nicht das vollständige Abspielen des in Android gewählten Kanaltons nachweisen. Kanalton und Sprache sollen künftig nicht überlappen. Für belastbare Start-/Ende-/Fehlerrückmeldung muss ein kontrollierter Android-Player den Ton selbst wiedergeben und die Playback-Ereignisse an HA senden; TTS mit UtteranceProgressListener (oder ein vollständig vorbereitetes Audio) und Wiederholungslogik. Eine Ende-Rückmeldung ist dennoch kein physischer Schalldrucknachweis. Ein separater nativer Client wäre ein optionales Folgeprojekt und keine stillschweigende Zusage für 0.5.18.
- Für 0.5.18 zunächst die HA-Integration stabilisieren, visuelle Meldungen vereinfachen, vorhandene Kanäle/Tonwahl erhalten und Diagnose/Abnahme verbessern. Separat entscheiden, ob native Wiedergabe als nächste Entwicklungsstufe erforderlich ist.

## Abnahme vor Release

1. Reale HA-Version, Companion-Version, Android-Gerät, Marketplace-Version erfassen. Vollständiges HA-Backup und JSON-Konfigurations-Export vor Update.
2. Gerät entfernen: online, offline, nach abgebrochenem Setup, mit Restore, Test läuft; Benutzer entfernen mit mehreren Geräten. Kein anderer Empfänger verliert Freigabe.
3. Bestehendes geprüftes Gerät testen, Editor speichern und abbrechen; reguläre Alarme laufen weiter. Neue nicht geprüfte Geräte sichtbar als eingeschränkt anzeigen; keine still deaktivierten bestehenden Routen.
4. FIRE/INTRUSION getrennt und gleichzeitig von Binary-Sensor, Node-RED Action, REST ausgelöst; doppelte HTTP-Anfrage, Quelle wieder normal, erneute Auslösung, parallele Geräte.
5. Einzeltest Push/Ton/Sprache, kombinierter Test, Bildschirm gesperrt, Rufton laut/vibrieren/stumm/Nicht stören, Telefonat, WLAN/Mobilfunk und Offline-Reconnect. Keine Umgehung der PIN.
6. Fehlende Sensoren/fehlende Rechte, Ausfall Browser Mod, langsames zweites Gerät, HA-Neustart während Alarm/Restore. Vorherigen Handy-Zustand zuverlässig wiederherstellen und prüfen.
7. Empfängerübersicht, Fehleranzeige, Meldung/Zustellstatus, Handy-/Browser-Popup, alle Lösch-/Bearbeitungsaktionen mobil prüfen.
8. Python- und Frontendtests plus ergänzende Regressionsszenarien; echte HA-Integration und Android-Abnahme dokumentieren. Erst nach Nutzerfreigabe pushen und Release als v0.5.18 anlegen.

## Verifizierte Ausgangschecks

- python scripts/validate.py: 38 Python- und 3 JSON-Dateien, Versionsstand konsistent.
- python -m unittest discover -s tests -q: 249 Tests bestanden.
- node --check custom_components/alarm_system/frontend/panel.js: bestanden.
- node --test tests/frontend_outputs.test.cjs tests/frontend_alarm_types.test.cjs: 52 Tests bestanden.
- Ad-hoc lokale Nachstellungen B01–B05 (einschließlich Testreset und unbekannten Sensoren) am unveränderten Code; keine physische HA-/Android-Zustellung getestet.
- Keine Produktänderung, kein Push, kein Release, keine HA-Konfigurationsänderung vorgenommen.

## Quellen

- GitHub REST Releases: https://api.github.com/repos/jan1104/pohl-solutions-notify/releases
- HA 2026.11 Marketplace: https://www.home-assistant.io/blog/2026/11/04/release-202611
- Releases: https://contributors.home-assistant.io/marketplace/guides/releases/
- HA REST: https://contributors.home-assistant.io/core/internals/rest-api/
- Companion: https://companion.home-assistant.io/docs/notifications/critical-notifications/
- Companion Kanäle/TTS: https://companion.home-assistant.io/docs/notifications/notifications-basic/
- Companion Commands: https://companion.home-assistant.io/docs/notifications/notification-commands/
- Companion Empfang: https://companion.home-assistant.io/docs/notifications/notification-received/
- Android Full-screen: https://developer.android.com/about/versions/14/behavior-changes-14
