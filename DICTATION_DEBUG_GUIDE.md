# Dictation Debug Guide

## Issue
User reports that dictation returns fallback message instead of section-specific text.

## Backend Testing - ✅ WORKING

Backend is confirmed working with correct mock transcriptions:

```bash
curl -u "dr.kardio:demo123" -X POST http://localhost:8080/api/transcribe \
  -F "letter_id=1" \
  -F "section_name=anamnese" \
  -F "audio=@/tmp/dummy.webm;type=audio/webm"

Response:
{
  "text": "Patient stellt sich vor mit Belastungsdyspnoe seit etwa drei Monaten...",
  "section": "anamnese",
  "audio_size": 20
}
```

## Debug Logs Added

### Backend (`backend/routers/transcription.py`)
```python
print(f"[Transcription] Received section_name: '{section_name}'")
print(f"[Transcription] Looking up key: '{section_key}'")
print(f"[Transcription] Found in dict: {section_key in mock_transcriptions}")
print(f"[Transcription] Returning text preview: {transcription[:50]}...")
```

### Frontend (`AudioRecorder.jsx`)
```javascript
console.log('[AudioRecorder] handleFinalize called');
console.log('[AudioRecorder] Blob size:', blob.size, 'Section:', sectionName);
```

### Frontend (`LetterEditor.jsx`)
```javascript
console.log('[LetterEditor] handleTranscription called', { letterId, sectionKey, blobSize });
console.log('[LetterEditor] Transcription result:', result);
```

## Testing Steps

### 1. Open Application
```
http://localhost:8080
Login: dr.kardio / demo123
```

### 2. Open Browser DevTools
Press `F12` to open Developer Tools
- Go to **Console** tab (for logs)
- Go to **Network** tab (for API calls)

### 3. Create/Open Letter
- Create new letter OR open existing

### 4. Test Dictation with Logging

**In Console Tab**, you should see:

**Step 1: Click "Diktieren"**
- (No logs yet)

**Step 2: Click "Aufnahme starten"**
- Browser requests microphone permission (click Allow)

**Step 3: Record for 3-5 seconds**
- Recording indicator shows duration

**Step 4: Click "Stopp"**
- (No logs yet, audio ready for playback)

**Step 5: Click "Transkribieren"**

**Expected Console Logs**:
```
[AudioRecorder] handleFinalize called
[AudioRecorder] Blob size: 12345 Section: anamnese
[LetterEditor] handleTranscription called {letterId: 1, sectionKey: "anamnese", blobSize: 12345}
[LetterEditor] Transcription result: {text: "Patient stellt sich vor...", section: "anamnese", ...}
```

**In Network Tab**, you should see:
```
POST http://localhost:8080/api/transcribe
Status: 200 OK
Response: {
  "text": "Patient stellt sich vor mit Belastungsdyspnoe...",
  "section": "anamnese",
  ...
}
```

## Expected Mock Transcriptions by Section

| Section | Text Preview |
|---------|--------------|
| anamnese | "Patient stellt sich vor mit Belastungsdyspnoe seit etwa drei Monaten..." |
| diagnosen | "Herzinsuffizienz NYHA Klasse zwei, arterielle Hypertonie..." |
| befunde | "Echokardiografie zeigt linksventrikuläre Ejektionsfraktion von 45 Prozent..." |
| untersuchungen | "Belastungs-EKG durchgeführt, 75 Watt erreicht..." |
| medikation | "Ramipril 5 mg eins zu null zu null, Metoprolol 50 mg..." |
| therapie | "Einstellung auf medikamentöse Herzinsuffizienztherapie..." |
| beurteilung | "Stabile Herzinsuffizienz bei erhaltener Ejektionsfraktion..." |
| empfehlungen | "Fortführung der aktuellen Medikation, regelmäßige kardiologische Kontrollen" |
| weiterbehandlung | "Wiedervorstellung in drei Monaten zur echokardiografischen Verlaufskontrolle" |

## Fallback Text
If you see this text, the section name didn't match:
```
"Dies ist eine Beispiel-Transkription für den Abschnitt [section]. In der Produktionsversion würde hier die echte Spracherkennung erfolgen."
```

## What to Report

If the issue persists, provide:

### 1. Browser Console Logs
Copy all logs starting with `[AudioRecorder]` and `[LetterEditor]`

### 2. Network Tab Details
- Request URL
- Request payload (FormData):
  - letter_id: ?
  - section_name: ?
  - audio: ?
- Response body (JSON)

### 3. Backend Logs
```bash
docker-compose logs backend --tail=50 | grep "Transcription"
```

### 4. Specific Section Tested
Which section did you test? (anamnese, diagnosen, befunde, etc.)

### 5. Text Received
What text appeared in the textarea after transcription?

## Quick Backend Log Check

```bash
# Test specific section
curl -u "dr.kardio:demo123" -X POST http://localhost:8080/api/transcribe \
  -F "letter_id=1" \
  -F "section_name=befunde" \
  -F "audio=@/tmp/dummy.webm" | jq .

# View backend logs
docker-compose logs backend --tail=20 | grep "Transcription"
```

Expected backend output:
```
[Transcription] Received section_name: 'befunde' (type: str)
[Transcription] Looking up key: 'befunde'
[Transcription] Found in dict: True
[Transcription] Returning text preview: Echokardiografie zeigt linksventrikuläre Eje...
```

## Common Issues

### Issue 1: All Sections Return Same Text
**Likely Cause**: Frontend sending wrong section_name
**Check**: Browser console logs for `section_name` value

### Issue 2: Fallback Text Appears
**Likely Cause**: Section name doesn't match dictionary keys
**Check**: Backend logs show what key was received

### Issue 3: No Text Appears At All
**Likely Cause**: JavaScript error or response parsing issue
**Check**: Browser console for errors (red text)

### Issue 4: Network Request Fails
**Likely Cause**: Authentication or backend not running
**Check**: Network tab shows 401/500 error

## Files with Debug Logs

1. `backend/routers/transcription.py` - Lines 48-70
2. `frontend/src/components/AudioRecorder.jsx` - Lines 60-68
3. `frontend/src/components/LetterEditor.jsx` - Lines 221-232

---

**Status**: Debug logs active  
**Last Updated**: 2026-07-18 14:00  
**Test URL**: http://localhost:8080
