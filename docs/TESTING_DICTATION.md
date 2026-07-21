# Testing Dictation Feature (Diktieren)

## Overview

The dictation feature allows users to record audio and get it transcribed into text. Currently uses mock transcription (returns pre-defined German medical text).

## How to Test

### 1. Open the Application
```
URL: http://localhost:8080
Login: dr.kardio / demo123
```

### 2. Navigate to Letter Editor
1. Click on any existing letter, OR
2. Create a new letter:
   - Click "Neuer Brief"
   - Select patient: Max Mustermann
   - Select recipient: Dr. Weber
   - Click "Erstellen"

### 3. Test Dictation
1. In any section (e.g., "Anamnese"), click **"🎤 Diktieren"**
2. AudioRecorder component should appear
3. Click **"🎤 Aufnahme starten"**
4. **Allow microphone access** when browser prompts
5. Recording indicator should show: "Aufnahme läuft: 0:XX"
6. Speak into your microphone for 3-5 seconds
7. Click **"⏹️ Stopp"**
8. Audio playback controls should appear
9. (Optional) Click play to hear your recording
10. Click **"✓ Transkribieren"**
11. Mock transcription text should appear in the textarea

## Expected Behavior

### Recording Phase
- Click "Diktieren" → AudioRecorder appears
- Click "Aufnahme starten" → Browser requests mic permission
- Recording indicator shows duration (0:01, 0:02, etc.)
- Click "Stopp" → Recording stops

### Playback Phase
- Audio player shows with recorded audio
- Can play back the recording
- Two buttons: "Verwerfen" and "Transkribieren"

### Transcription Phase
- Click "Transkribieren"
- Loading indicator shows (⏳ in button)
- Mock transcription text appears in textarea
- AudioRecorder closes automatically

## Mock Transcriptions

The system returns pre-defined German medical text based on section:

| Section | Mock Text |
|---------|-----------|
| anamnese | "Patient stellt sich vor mit Belastungsdyspnoe seit etwa drei Monaten..." |
| diagnosen | "Herzinsuffizienz NYHA Klasse zwei, arterielle Hypertonie..." |
| befunde | "Echokardiografie zeigt linksventrikuläre Ejektionsfraktion..." |
| therapie | "Einstellung auf medikamentöse Herzinsuffizienztherapie..." |

## Debugging Steps

### If Microphone Permission Denied
1. Check browser mic permissions
2. Chrome: Settings → Privacy → Site Settings → Microphone
3. Allow http://localhost:8080

### If Recording Doesn't Start
1. Open browser console (F12)
2. Look for errors like:
   - "getUserMedia is not supported"
   - "Permission denied"
   - "NotFoundError: No microphone found"

### If Transcription Doesn't Work
1. Open browser console (F12)
2. Look for logs:
   - `[AudioRecorder] handleFinalize called`
   - `[AudioRecorder] Blob size: XXX Section: anamnese`
   - `[LetterEditor] handleTranscription called`
   - `[LetterEditor] Transcription result: ...`

3. Check Network tab (F12 → Network):
   - Look for POST to `/api/transcribe`
   - Should show 200 OK
   - Check response contains `{"text": "...", ...}`

### If "Diktieren" Button Doesn't Show
- Button appears for these sections:
  - anamnese, diagnosen, befunde, untersuchungen
  - medikation, therapie, beurteilung
  - empfehlungen, weiterbehandlung

## Browser Compatibility

### Supported
- ✅ Chrome/Chromium (recommended)
- ✅ Firefox
- ✅ Edge
- ✅ Safari (macOS)

### Microphone Access Required
All browsers will prompt for microphone permission on first use.

### HTTPS Note
`getUserMedia()` requires HTTPS in production. Local development (localhost) works with HTTP.

## Common Issues

### Issue 1: "Mikrofon-Zugriff fehlgeschlagen"
**Cause**: Browser denied microphone access  
**Fix**: Grant permission in browser settings

### Issue 2: Recording Shows But No Audio
**Cause**: Microphone not working or muted  
**Fix**: 
- Check system microphone settings
- Test mic in other apps
- Try different mic if available

### Issue 3: Transcription Button Does Nothing
**Cause**: Audio blob not created  
**Fix**: Check browser console for errors

### Issue 4: Network Error on Transcribe
**Cause**: Backend not running or auth issue  
**Fix**:
```bash
# Check backend is running
docker-compose ps backend

# Check backend logs
docker-compose logs backend --tail=50

# Test endpoint directly
curl -u "dr.kardio:demo123" \
  -F "letter_id=1" \
  -F "section_name=anamnese" \
  -F "audio=@/tmp/dummy.webm" \
  http://localhost:8080/api/transcribe
```

## API Endpoint

### POST /api/transcribe

**Request**:
```
Content-Type: multipart/form-data

letter_id: 1
section_name: anamnese
audio: <blob> (audio/webm)
```

**Response**:
```json
{
  "text": "Patient stellt sich vor mit...",
  "section": "anamnese",
  "audio_size": 12345,
  "note": "Mock-Transkription - Konfigurieren Sie Faster Whisper für echte Spracherkennung"
}
```

## Testing with cURL

```bash
# Create dummy audio file
echo "test audio" > /tmp/test.webm

# Test transcription
curl -u "dr.kardio:demo123" \
  -F "letter_id=1" \
  -F "section_name=anamnese" \
  -F "audio=@/tmp/test.webm;type=audio/webm" \
  http://localhost:8080/api/transcribe | jq .
```

## Enable Real Whisper (Future)

To enable real speech-to-text:

1. Edit `backend/routers/transcription.py`
2. Uncomment Faster Whisper code
3. Install dependencies: `faster-whisper`
4. Set `ENABLE_WHISPER=true` in `.env`
5. Restart backend

## Debug Checklist

When testing dictation, verify:

- [ ] "Diktieren" button appears
- [ ] Clicking shows AudioRecorder
- [ ] Browser requests mic permission
- [ ] Recording indicator shows duration
- [ ] Stop button works
- [ ] Audio playback works
- [ ] "Transkribieren" button appears
- [ ] Clicking sends request to backend
- [ ] Text appears in textarea
- [ ] AudioRecorder closes after success

---

**Updated**: 2026-07-18  
**Status**: Debugging logs added
