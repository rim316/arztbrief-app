# Test Plan - eArztbrief MVP

## Phase 8: End-to-End Testing & Polish

### Test Environment
- **Local**: Docker Compose (`http://localhost:8080`)
- **Credentials**: `demo` / `demo123`
- **Test Data**: Pre-seeded patients (Müller, Schmidt, Weber) and recipients

---

## Test Scenarios

### 1. User Authentication
**Test Case 1.1: Login with Valid Credentials**
- [ ] Navigate to `http://localhost:8080`
- [ ] Enter username: `demo`, password: `demo123`
- [ ] Verify redirect to dashboard
- [ ] Verify user info displayed

**Test Case 1.2: Login with Invalid Credentials**
- [ ] Enter incorrect password
- [ ] Verify error message displayed
- [ ] Verify no redirect occurs

---

### 2. Patient Management
**Test Case 2.1: View Patient List**
- [ ] Navigate to Patients section
- [ ] Verify all seeded patients displayed (Müller, Schmidt, Weber)
- [ ] Verify patient details visible (name, DOB, insurance)

**Test Case 2.2: Create New Patient**
- [ ] Click "Neuer Patient"
- [ ] Fill in all required fields
- [ ] Submit form
- [ ] Verify patient appears in list

---

### 3. Letter Creation & Editing

**Test Case 3.1: Create New Letter**
- [ ] Click "Neuer Brief"
- [ ] Select patient: "Hans Müller"
- [ ] Select recipient: "Dr. med. Anna Schmidt"
- [ ] Verify letter created with status "Entwurf"
- [ ] Verify letter opens in editor

**Test Case 3.2: Manual Text Entry**
- [ ] Enter text in Diagnose section
- [ ] Enter text in Anamnese section
- [ ] Click "Speichern"
- [ ] Verify success message
- [ ] Verify text persisted after reload

---

### 4. Audio Dictation (Mock)

**Test Case 4.1: Record and Transcribe Audio**
- [ ] Click "🎤 Diktieren" button in Befunde section
- [ ] Click "Record" in audio recorder
- [ ] Speak for 3-5 seconds
- [ ] Click "Stop"
- [ ] Click "Use Recording"
- [ ] Verify mock transcription appears in text area
- [ ] Verify version history shows "Diktiert" entry

**Test Case 4.2: Cancel Audio Recording**
- [ ] Click "🎤 Diktieren"
- [ ] Click "Record"
- [ ] Click "Cancel"
- [ ] Verify no text added
- [ ] Verify no version entry created

---

### 5. AI Text Enhancement

**Test Case 5.1: Enhance Medical Text**
- [ ] Enter raw text in Therapie section: "patient bekommt aspirin 100mg täglich"
- [ ] Click "🤖 KI-Optimierung"
- [ ] Verify loading indicator appears
- [ ] Verify enhanced text returned (professional German cardiology style)
- [ ] Verify version history shows "KI-Optimierung" entry

**Test Case 5.2: Generate Subject Line**
- [ ] Fill in all letter sections
- [ ] Click "Betreff generieren"
- [ ] Verify AI-generated subject line appears
- [ ] Verify subject matches letter content

---

### 6. Version History & Audit Trail

**Test Case 6.1: View Version Timeline**
- [ ] Create letter
- [ ] Perform sequence: Dictate → AI Enhance → Manual Edit → Save
- [ ] Scroll to "Versionshistorie" section
- [ ] Verify timeline shows all actions in chronological order
- [ ] Verify icons correct: 🎤 (transcribed), 🤖 (AI), ✏️ (edited)

**Test Case 6.2: Expand Version Details**
- [ ] Click on version entry in timeline
- [ ] Verify full content snapshot displayed
- [ ] Verify all sections visible (Diagnose, Anamnese, etc.)
- [ ] Verify content matches that version's state

**Test Case 6.3: Approval Audit**
- [ ] Approve a letter
- [ ] Verify "Freigegeben" (✅) entry in version history
- [ ] Verify approval timestamp recorded

---

### 7. Document Generation

**Test Case 7.1: Download PDF**
- [ ] Fill in complete letter
- [ ] Click "📄 PDF herunterladen"
- [ ] Verify PDF downloads
- [ ] Open PDF and verify:
  - [ ] Professional German medical formatting
  - [ ] All sections rendered correctly
  - [ ] Patient and recipient data correct
  - [ ] Date formatted correctly

**Test Case 7.2: Download DOCX**
- [ ] Click "📄 Word herunterladen"
- [ ] Verify DOCX downloads
- [ ] Open in Word/LibreOffice and verify:
  - [ ] All content present
  - [ ] Proper German formatting
  - [ ] Editable format

---

### 8. File Attachments

**Test Case 8.1: Upload Attachment**
- [ ] Click "📎 Datei hochladen"
- [ ] Select a PDF file (< 5 MB)
- [ ] Verify upload progress
- [ ] Verify file appears in attachments list
- [ ] Verify filename and size displayed

**Test Case 8.2: Download Attachment**
- [ ] Click download icon on uploaded file
- [ ] Verify file downloads correctly
- [ ] Verify content matches uploaded file

**Test Case 8.3: Delete Attachment**
- [ ] Click delete (X) button on attachment
- [ ] Verify confirmation prompt
- [ ] Confirm deletion
- [ ] Verify file removed from list

**Test Case 8.4: Attachment Size Limit**
- [ ] Attempt to upload file > 10 MB
- [ ] Verify error message displayed
- [ ] Verify upload rejected

---

### 9. Letter Workflow (State Machine)

**Test Case 9.1: Draft → Approved**
- [ ] Create letter with complete content
- [ ] Verify status = "Entwurf"
- [ ] Click "✓ Genehmigen"
- [ ] Verify status changes to "Freigegeben"
- [ ] Verify approval timestamp recorded
- [ ] Verify "Genehmigen" button no longer visible
- [ ] Verify "📧 Senden" button now visible

**Test Case 9.2: Approved → Sent**
- [ ] Approve a letter
- [ ] Verify recipient has email address
- [ ] Click "📧 Senden"
- [ ] Verify status changes to "Gesendet"
- [ ] Verify sent timestamp recorded
- [ ] Check backend logs for mock email output
- [ ] Verify "Senden" button no longer visible

**Test Case 9.3: Cannot Send Draft**
- [ ] Create draft letter
- [ ] Verify "📧 Senden" button NOT visible
- [ ] Verify cannot send without approval

---

### 10. AI Quality Checks

**Test Case 10.1: Completeness Check**
- [ ] Create letter with missing sections
- [ ] Request completeness check
- [ ] Verify warnings displayed for missing sections

**Test Case 10.2: Terminology Validation**
- [ ] Enter medical text with potential terminology issues
- [ ] Request terminology check
- [ ] Verify suggestions returned

---

### 11. Error Handling

**Test Case 11.1: Backend Unavailable**
- [ ] Stop backend container: `docker stop arztbrief-backend`
- [ ] Attempt to load letters
- [ ] Verify user-friendly error message
- [ ] Restart backend: `docker start arztbrief-backend`

**Test Case 11.2: Database Connection Lost**
- [ ] Stop database container: `docker stop arztbrief-db`
- [ ] Attempt to create letter
- [ ] Verify error handling
- [ ] Restart database: `docker start arztbrief-db`

**Test Case 11.3: Invalid Data Entry**
- [ ] Submit form with missing required fields
- [ ] Verify validation errors displayed
- [ ] Verify form not submitted

---

### 12. Security

**Test Case 12.1: Authentication Required**
- [ ] Attempt to access `/api/letters` without auth
- [ ] Verify 401 Unauthorized response

**Test Case 12.2: SQL Injection Prevention**
- [ ] Enter SQL injection patterns in text fields
- [ ] Verify parameterized queries prevent injection
- [ ] Verify no database errors

**Test Case 12.3: File Upload Security**
- [ ] Attempt to upload executable file (.exe, .sh)
- [ ] Verify file type validation
- [ ] Verify only allowed types accepted

---

## UI/UX Polish Checklist

### Visual Consistency
- [ ] All buttons use consistent styling
- [ ] Loading states show spinners/indicators
- [ ] Error messages styled consistently (red, clear)
- [ ] Success messages styled consistently (green)
- [ ] Icons used consistently throughout

### Accessibility
- [ ] All buttons have clear labels
- [ ] Form fields have labels
- [ ] Error messages are descriptive
- [ ] Keyboard navigation works

### German Language
- [ ] All UI text in German
- [ ] Medical terminology correct
- [ ] Date formats: DD.MM.YYYY
- [ ] No English fallback text visible

### Responsive Design
- [ ] Layout works on desktop (1920x1080)
- [ ] Layout works on laptop (1366x768)
- [ ] No horizontal scrolling
- [ ] Text readable at default zoom

---

## Performance

**Test Case P.1: PDF Generation Speed**
- [ ] Generate PDF for typical letter
- [ ] Verify generation completes < 3 seconds
- [ ] Check backend logs for LaTeX errors

**Test Case P.2: AI Response Time**
- [ ] Request AI enhancement
- [ ] Verify response < 10 seconds (or appropriate timeout for LLM)

**Test Case P.3: File Upload Speed**
- [ ] Upload 5 MB file
- [ ] Verify upload completes in reasonable time
- [ ] Verify progress indicator works

---

## Regression Tests (After Any Code Change)

**Quick Smoke Test (5 minutes):**
1. [ ] Login works
2. [ ] Can view patients
3. [ ] Can create letter
4. [ ] Can save letter
5. [ ] Can approve letter
6. [ ] Can download PDF

**Full Regression (30 minutes):**
- [ ] Run all test cases above

---

## Known Limitations (MVP)

- ✅ **Mock transcription**: Faster-Whisper integration deferred
- ✅ **Mock email**: Real SMTP not configured (logs to console)
- ✅ **Single user**: Multi-user auth not implemented
- ✅ **No real LLM**: OpenAI-compatible API not connected (placeholder prompts ready)
- ✅ **No production deployment**: ECS deployment not configured

---

## Test Results Template

```
## Test Run - [Date]
**Tester**: [Name]
**Environment**: Local Docker / Codespaces
**Browser**: Chrome/Firefox/Safari [Version]

### Summary
- Total Tests: X
- Passed: Y
- Failed: Z
- Blocked: W

### Failed Tests
1. [Test Case ID]: [Description]
   - **Expected**: ...
   - **Actual**: ...
   - **Logs/Screenshots**: ...

### Notes
- [Any observations]
```

---

## Deployment Checklist (Phase 9)

**Pre-Deployment:**
- [ ] All Phase 8 tests passing
- [ ] `backend/Dockerfile` exists
- [ ] `frontend/Dockerfile` exists
- [ ] `frontend/nginx.conf` has `/health` endpoint
- [ ] Backend `/health` endpoint returns 200
- [ ] Security headers in nginx.conf
- [ ] Non-root user in Dockerfiles
- [ ] PROJECT_STATUS.md updated
- [ ] All secrets use `process.env.X` (no hardcoded values)

**Deployment:**
- [ ] `git add .`
- [ ] `git commit -m "feat: complete MVP implementation"`
- [ ] `git push`
- [ ] Wait 3-5 minutes for ECS deployment
- [ ] Access `https://dd-temp-arztbrief.vibe.intranet.cnb`
- [ ] Run smoke tests on production

**Post-Deployment:**
- [ ] Health checks green
- [ ] Login works
- [ ] Can create and save letter
- [ ] PDF generation works
- [ ] Version history visible
