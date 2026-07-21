-- ============================================================================
-- eArztbrief System - PostgreSQL Database Schema
-- ============================================================================
-- Creates tables for users, patients, recipients, letters, versions, attachments
-- ============================================================================

-- Enable UUID extension (if needed later)
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================
-- Users (authentication)
-- ============================================
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    email VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- ============================================
-- Patients (synthetic test data)
-- ============================================
CREATE TABLE patients (
    id SERIAL PRIMARY KEY,
    patient_id VARCHAR(50) UNIQUE NOT NULL,  -- e.g., "P-10001"
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    date_of_birth DATE NOT NULL,
    gender VARCHAR(20),
    insurance_name VARCHAR(200),
    insurance_number VARCHAR(100),
    address TEXT,
    phone VARCHAR(50),
    email VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- ============================================
-- Recipients (physicians, institutions)
-- ============================================
CREATE TABLE recipients (
    id SERIAL PRIMARY KEY,
    recipient_type VARCHAR(50) NOT NULL,  -- 'physician', 'institution'
    title VARCHAR(50),                    -- 'Dr. med.', 'Prof. Dr.'
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    institution_name VARCHAR(200),
    department VARCHAR(200),
    address TEXT,
    postal_code VARCHAR(20),
    city VARCHAR(100),
    phone VARCHAR(50),
    fax VARCHAR(50),
    email VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- ============================================
-- Letters (main document)
-- ============================================
CREATE TABLE letters (
    id SERIAL PRIMARY KEY,
    patient_id INTEGER REFERENCES patients(id) ON DELETE CASCADE,
    recipient_id INTEGER REFERENCES recipients(id) ON DELETE SET NULL,
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,

    -- Letter metadata
    letter_date DATE NOT NULL DEFAULT CURRENT_DATE,
    status VARCHAR(50) NOT NULL DEFAULT 'draft',  -- 'draft', 'approved', 'sent'

    -- Generated subject line
    subject TEXT,

    -- Section content (current approved version)
    patientendaten JSONB,     -- Auto-filled from patient record
    empfaenger JSONB,          -- Auto-filled from recipient
    betreff TEXT,
    anamnese TEXT,
    diagnosen TEXT,
    befunde TEXT,
    untersuchungen TEXT,
    medikation TEXT,
    therapie TEXT,
    beurteilung TEXT,
    empfehlungen TEXT,
    weiterbehandlung TEXT,

    -- File paths for generated documents
    pdf_path VARCHAR(500),
    docx_path VARCHAR(500),

    -- Audit fields
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    approved_at TIMESTAMP,
    sent_at TIMESTAMP
);

-- ============================================
-- Letter Versions (audit trail)
-- ============================================
CREATE TABLE letter_versions (
    id SERIAL PRIMARY KEY,
    letter_id INTEGER REFERENCES letters(id) ON DELETE CASCADE,
    section_name VARCHAR(100),           -- 'anamnese', 'diagnosen', etc. (NULL for approval/sent actions)
    version_type VARCHAR(50) NOT NULL,   -- 'transcription', 'ai_suggestion', 'user_edit', 'approval', 'sent'
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    created_by INTEGER REFERENCES users(id) ON DELETE SET NULL
);

-- ============================================
-- Attachments (Anlagen)
-- ============================================
CREATE TABLE attachments (
    id SERIAL PRIMARY KEY,
    letter_id INTEGER REFERENCES letters(id) ON DELETE CASCADE,
    filename VARCHAR(255) NOT NULL,
    original_filename VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    file_size INTEGER,
    mime_type VARCHAR(100),
    description TEXT,
    uploaded_at TIMESTAMP DEFAULT NOW()
);

-- ============================================
-- Indexes for performance
-- ============================================
CREATE INDEX idx_letters_patient ON letters(patient_id);
CREATE INDEX idx_letters_status ON letters(status);
CREATE INDEX idx_letters_date ON letters(letter_date);
CREATE INDEX idx_letter_versions_letter ON letter_versions(letter_id);
CREATE INDEX idx_attachments_letter ON attachments(letter_id);
CREATE INDEX idx_patients_patient_id ON patients(patient_id);
CREATE INDEX idx_recipients_type ON recipients(recipient_type);

-- ============================================
-- Triggers for updated_at
-- ============================================
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_patients_updated_at BEFORE UPDATE ON patients
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_recipients_updated_at BEFORE UPDATE ON recipients
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_letters_updated_at BEFORE UPDATE ON letters
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
