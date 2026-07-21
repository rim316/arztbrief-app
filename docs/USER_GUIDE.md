# eArztbrief - Benutzerhandbuch

## Schnellstart

### Anmeldung
1. Öffnen Sie `http://localhost:8080`
2. Anmeldedaten:
   - **Benutzername**: `demo`
   - **Passwort**: `demo123`

---

## Arbeitsablauf: Arztbrief erstellen

### Schritt 1: Neuen Brief erstellen
1. Klicken Sie auf **"Neuer Brief"**
2. Wählen Sie einen **Patienten** aus der Liste
3. Wählen Sie einen **Empfänger** (Arzt oder Institution)
4. Der Brief wird im Status **"Entwurf"** erstellt

### Schritt 2: Briefinhalt erfassen

Sie haben **drei Möglichkeiten**, Text einzugeben:

#### Option A: Manuell tippen
- Klicken Sie in ein Textfeld (z.B. "Diagnose")
- Geben Sie den Text direkt ein
- Klicken Sie **"Speichern"**

#### Option B: Diktieren (Mock-Modus)
1. Klicken Sie auf **"🎤 Diktieren"**
2. Klicken Sie auf **"Record"**
3. Sprechen Sie den Text (wird aktuell als Mock-Text zurückgegeben)
4. Klicken Sie auf **"Stop"**
5. Hören Sie die Aufnahme ab (optional)
6. Klicken Sie **"Use Recording"**
7. Der transkribierte Text erscheint im Textfeld

#### Option C: KI-Optimierung nutzen
1. Geben Sie Rohtext ein (z.B. "patient hat herzinfarkt gehabt")
2. Klicken Sie auf **"🤖 KI-Optimierung"**
3. Die KI verbessert den Text in professionelles medizinisches Deutsch
4. Der optimierte Text ersetzt den Rohtext

### Schritt 3: Betreff generieren (optional)
- Klicken Sie auf **"Betreff generieren"**
- Die KI erstellt eine passende Betreffzeile basierend auf dem Briefinhalt

### Schritt 4: Anlagen hochladen (optional)
1. Klicken Sie auf **"📎 Datei hochladen"**
2. Wählen Sie eine Datei (z.B. EKG-Befund als PDF)
3. Die Datei wird hochgeladen und erscheint in der Liste
4. **Erlaubte Dateitypen**: PDF, DOCX, PNG, JPG
5. **Maximale Größe**: 10 MB pro Datei

### Schritt 5: Brief freigeben
1. Überprüfen Sie alle Abschnitte
2. Klicken Sie auf **"✓ Genehmigen"**
3. Der Status wechselt zu **"Freigegeben"**
4. **Hinweis**: Nach der Freigabe können keine Änderungen mehr vorgenommen werden

### Schritt 6: Dokumente herunterladen
- Klicken Sie auf **"📄 PDF herunterladen"** für professionelle PDF-Ausgabe
- Klicken Sie auf **"📄 Word herunterladen"** für editierbare DOCX-Datei

### Schritt 7: Brief versenden
1. Stellen Sie sicher, dass der Empfänger eine **E-Mail-Adresse** hat
2. Klicken Sie auf **"📧 Senden"**
3. Der Status wechselt zu **"Gesendet"**
4. Der Brief wird per E-Mail versendet (aktuell Mock-Modus)

---

## Versionshistorie

### Zweck
Die Versionshistorie dokumentiert **alle Änderungen** am Brief für Compliance und Nachvollziehbarkeit.

### Anzeigen
- Scrollen Sie im Brief-Editor nach unten zum Bereich **"Versionshistorie"**
- Sie sehen eine Zeitleiste mit allen Aktionen

### Symbole
- **📝 Erstellt**: Brief wurde angelegt
- **🎤 Diktiert**: Sprachaufnahme wurde transkribiert
- **🤖 KI-Optimierung**: Text wurde durch KI verbessert
- **✏️ Bearbeitet**: Manuelle Textänderung
- **✅ Freigegeben**: Brief wurde genehmigt

### Details anzeigen
1. Klicken Sie auf einen Eintrag in der Zeitleiste
2. Es werden alle Briefabschnitte zum Zeitpunkt dieser Version angezeigt
3. Sie können zwischen Versionen vergleichen

---

## Briefabschnitte

| Abschnitt | Beschreibung | Beispiel |
|-----------|--------------|----------|
| **Diagnose** | Hauptdiagnose(n) | "Akuter Myokardinfarkt (STEMI)" |
| **Anamnese** | Krankengeschichte | "Der Patient stellte sich mit akuten Thoraxschmerzen..." |
| **Befunde** | Untersuchungsergebnisse | "EKG: ST-Hebungen in V1-V4" |
| **Therapie** | Durchgeführte Behandlung | "Koronarangiographie mit PCI und Stent-Implantation" |
| **Procedere** | Weitere Behandlung | "ASS 100mg 1-0-0, Clopidogrel 75mg 1-0-0" |

---

## Häufige Aufgaben

### Brief bearbeiten
1. Öffnen Sie die Briefliste
2. Klicken Sie auf den Brief (nur möglich im Status "Entwurf")
3. Nehmen Sie Änderungen vor
4. Klicken Sie **"Speichern"**

### Anlage löschen
1. Öffnen Sie den Brief
2. Scrollen Sie zu **"Anlagen"**
3. Klicken Sie auf das **X** neben der Datei
4. Bestätigen Sie die Löschung

### Brief löschen
1. Öffnen Sie die Briefliste
2. Klicken Sie auf **"Löschen"** beim entsprechenden Brief
3. Bestätigen Sie die Löschung
4. **Achtung**: Diese Aktion kann nicht rückgängig gemacht werden

---

## Status-Workflow

```
┌─────────┐
│ Entwurf │ ← Brief wird bearbeitet
└────┬────┘
     │ ✓ Genehmigen
     ▼
┌────────────┐
│ Freigegeben│ ← Keine Änderungen mehr möglich
└─────┬──────┘   PDF/DOCX Download verfügbar
      │ 📧 Senden
      ▼
┌───────────┐
│ Gesendet  │ ← Brief wurde versendet
└───────────┘
```

**Wichtig**: 
- Im Status "Entwurf": Bearbeitung möglich
- Im Status "Freigegeben": Nur Ansicht und Download
- Im Status "Gesendet": Nur Ansicht

---

## KI-Funktionen

### Text-Optimierung
**Was macht sie?**
- Verbessert medizinischen Text in professionelles Deutsch
- Verwendet korrekte kardiologische Terminologie
- Strukturiert den Text gemäß medizinischen Standards

**Wann verwenden?**
- Bei schnellen Notizen aus der Visite
- Bei diktierten Texten (nach Transkription)
- Zur Qualitätskontrolle

**Beispiel:**
- **Eingabe**: "patient hatte brustschmerzen, ekg zeigt herzinfarkt"
- **Ausgabe**: "Der Patient stellte sich mit akuten Thoraxschmerzen vor. Im EKG zeigten sich ST-Hebungen vereinbar mit einem akuten Myokardinfarkt."

### Betreff-Generierung
**Was macht sie?**
- Erstellt eine präzise Betreffzeile basierend auf dem Briefinhalt
- Folgt medizinischen Konventionen

**Beispiel:**
- **Briefinhalt**: Akuter Myokardinfarkt, PCI, Stent
- **Betreff**: "Kardiologischer Entlassbrief - Akuter Myokardinfarkt mit PCI"

### Vollständigkeitsprüfung
**Was macht sie?**
- Prüft, ob alle wichtigen Abschnitte ausgefüllt sind
- Warnt vor fehlenden Informationen

### Terminologie-Validierung
**Was macht sie?**
- Prüft medizinische Begriffe auf Korrektheit
- Schlägt korrekte Schreibweisen vor

---

## Tastenkombinationen

| Tastenkombination | Aktion |
|-------------------|--------|
| `Strg + S` | Brief speichern |
| `Esc` | Dialog schließen |
| `Tab` | Zum nächsten Feld |
| `Strg + Enter` | Speichern und schließen |

---

## Fehlerbehebung

### "Verbindung zum Server fehlgeschlagen"
**Lösung:**
1. Prüfen Sie, ob alle Docker-Container laufen:
   ```bash
   docker-compose ps
   ```
2. Starten Sie die Container neu:
   ```bash
   docker-compose restart
   ```

### "Transkription fehlgeschlagen"
**Hinweis:** Aktuell wird ein Mock-Transkriptionsdienst verwendet.
**Lösung:** Text manuell eingeben oder KI-Optimierung nutzen

### "PDF-Generierung fehlgeschlagen"
**Mögliche Ursachen:**
- LaTeX-Syntaxfehler im Template
- Fehlende Patientendaten

**Lösung:**
1. Überprüfen Sie Backend-Logs:
   ```bash
   docker-compose logs backend | grep -i error
   ```
2. Stellen Sie sicher, dass alle Pflichtfelder ausgefüllt sind

### "Datei-Upload fehlgeschlagen"
**Mögliche Ursachen:**
- Datei zu groß (> 10 MB)
- Nicht unterstützter Dateityp
- Speicherplatz voll

**Lösung:**
- Komprimieren Sie die Datei
- Verwenden Sie ein unterstütztes Format (PDF, DOCX, PNG, JPG)

---

## Technische Informationen

### Unterstützte Browser
- Chrome (empfohlen)
- Firefox
- Edge
- Safari

### Systemanforderungen
- Docker Desktop installiert
- Mindestens 4 GB RAM
- 2 GB freier Speicherplatz

### Datenbank
- PostgreSQL 15
- Daten werden in Docker-Volume gespeichert
- Persistenz zwischen Neustarts

### Sicherheit
- Basic Authentication
- Passwort-Hashing mit bcrypt
- Parameterisierte SQL-Queries (SQL-Injection-Schutz)
- File-Upload-Validierung
- Nginx Security Headers

---

## Entwickler-Informationen

### Lokale Entwicklung starten
```bash
# Alle Container starten
docker-compose up -d --build

# Logs anzeigen
docker-compose logs -f

# Container stoppen
docker-compose down
```

### URLs
- **Frontend**: http://localhost:8080
- **Backend API**: http://localhost:8080/api
- **Backend Health**: http://localhost:8080/api/health
- **Datenbank**: localhost:5432

### API-Dokumentation
- Swagger UI: http://localhost:8080/api/docs (wenn Backend direkt läuft)

### Umgebungsvariablen
Siehe `docker-compose.yml` für alle konfigurierten Umgebungsvariablen.

---

## Kontakt & Support

**Projekt**: eArztbrief MVP - Vibe Hackathon  
**Version**: 1.0.0  
**Status**: MVP (Mock-Transkription, Mock-Email)

**Bekannte Einschränkungen**:
- Whisper-Transkription nicht integriert (Mock-Daten)
- E-Mail-Versand simuliert (Logs statt echtem SMTP)
- Nur ein Benutzer konfiguriert
- Keine OpenAI-API-Verbindung (Platzhalter-Prompts)
