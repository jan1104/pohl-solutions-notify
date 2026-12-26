# Notify 0.5.18 für die Geräteprüfung

Ausgangspunkt ist v0.5.17. Keine Veröffentlichung und kein automatisches Deployment.
Vor dem Update die komplette HA-Instanz sichern. Den Ordner custom_components/alarm_system aus dem Installationsarchiv ersetzen, HA neu starten und das Panel neu laden. Im Kopf muss 0.5.18 stehen. Zur Rückkehr den vorherigen Quellstand und bei Bedarf die zugehörige HA-Sicherung verwenden.

## Bedienung

Aktive Alarme bleiben auch bei geöffneter Diagnose sichtbar. Normale Nutzer sehen Alarme und Verlauf. Administratoren wählen unter Einrichtung erst ein Konto und dessen Meldungsarten, danach das zugehörige Gerät. Bei Mobilgeräten ist Browser Mod optional. Die Android-Kategorien Feueralarm und Einbruchalarm am Gerät mit Ton und geeigneter Berechtigung einrichten. Alarmstatus stumm lassen. INFO und WARNING versenden eine visuelle Benachrichtigung oder ein optionales Browserfenster. Bestehende reine Audio-Profile für diese Meldungen haben keine Ausgabe mehr. Bitte Push oder Browserfenster aktivieren und im Einzeltest kontrollieren. Die Anzeige eines Popups hängt von den Geräteeinstellungen ab.

Für neue Geräte die angezeigten Prüfungen abschließen. Reine Info-Geräte benötigen keinen lauten Test. Bei eigenen Alarmen ohne zugeordneten Systemalarm wird ein eigener Alarm als Stichprobe verwendet. Jeden weiteren wichtigen Kanal separat testen. Mit „Ich komme“ die Wiederholung stoppen, dann den Melder beenden. Test abbrechen zählt nicht. Beim Nachtest bleiben bestätigte Geräte erreichbar. Änderungen an Ausgabeschaltern oder an der Geräteverbindung können eine erneute Prüfung verlangen.

Bei einem gescheiterten Kategorienaufbau Gerät öffnen und „Erneut versuchen“ wählen. Vor dem Entfernen aktive Tests beenden. Bei ausstehender Wiederherstellung zuerst die angezeigte Lautstärke und den Klingelmodus am Gerät prüfen und zurücksetzen. Nur mit zweiter Bestätigung werden Wiederholungsversuche beendet. Beim Entfernen eines Benutzers entfallen dessen Notify-Zuordnungen. Das HA-Konto bleibt bestehen.

## Direkter Eingang

Node-RED berechnet die Bedingung. Die HA-Action alarm_system.raise_alarm erhält z. B. folgende Daten. Dieselben Daten funktionieren als JSON über einen authentifizierten POST an /api/services/alarm_system/raise_alarm. Ein berechtigtes HA-Konto und bei Fernzugriff HTTPS verwenden. Token nur im geschützten Verbindungsspeicher hinterlegen.

```json
{"type":"WARNING","source_id":"speicher_30","message":"Speicher bei 30 %","active":true}
```

Zum Rücksetzen denselben Typ und dieselbe Quellen-ID mit active false senden. Echte boolesche Werte verwenden. Je Eingang eine stabile, eindeutige ID wählen. Falls alarm_key angegeben wird, diesen ebenfalls beibehalten und für verschiedene Alarmarten trennen. Ohne Schlüssel ist die Gruppe direct_ gefolgt von der Alarmart. Bestehende Automationen mit vormals impliziter Gruppe message bei Bedarf explizit auf diesen Schlüssel setzen und vor dem Wechsel offene Alarme beenden. Wiederholtes true bei aktivem Eingang löst keinen weiteren Alarm aus. false meldet die Quelle normal, ein laufendes Sicherheitsereignis benötigt weiterhin eine bewusste Beendigung. Ohne active bleibt der Einzelaufruf erhalten. Für binäre HA-Sensoren wie bisher den Melder unter Einrichtung zuordnen. Pro Signal nur einen Weg wählen.

## Grenzen und Abnahme

Die automatische Sprachzeit schätzt die Dauer des fertig eingesetzten Textes für die nächste Wiederholung. Bei expliziten bisherigen Profilzeiten bleibt die manuelle Einstellung erhalten. Unter Alarmarten ist die Automatik umschaltbar. Die Tonphase einmal je Alarmart auf die gewählte Dateilänge einstellen. Der Server erhält keine sichere Rückmeldung über das Abspielende. Die Lautstärke wird nur bei bekannten Ausgangswerten angehoben. Fehlende Sensoren lassen Push und aktivierte TTS grundsätzlich zu, ausstehende Wiederherstellung kann Audio weiterhin verhindern. Der gemeinsame Transport kann Ton verzögern. Bei belegtem Transport erhalten Android-Geräte mit Push und Ton vorab eine stumme Meldung. Das Einschalten des Displays entsperrt das Gerät nicht.

Vor produktiver Nutzung mit echten Android-/iOS-Geräten, gesperrtem Display, Anruf, Stummschaltung, mehreren Empfängern, Browser Mod und HA-Neustart testen. Wiederherstellung des vorherigen Zustands kontrollieren. Notify ist als ergänzende Benachrichtigung vorgesehen. Es ersetzt keine eigenständige Gefahrenmeldeanlage.
