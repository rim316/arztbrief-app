-- ============================================================================
-- DATABASE INITIALIZATION SCRIPT
-- ============================================================================
-- This script runs automatically when the database container starts for the
-- first time. Add your schema definitions here.
--
-- Works with: PostgreSQL, pgvector, MySQL
-- For vector databases (Chroma, Qdrant): Use their respective APIs instead
-- ============================================================================

-- Example: Users table (PostgreSQL syntax)
-- CREATE TABLE IF NOT EXISTS users (
--     id SERIAL PRIMARY KEY,
--     email VARCHAR(255) NOT NULL UNIQUE,
--     name VARCHAR(255) NOT NULL,
--     created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
-- );

-- Example: Enable pgvector extension (for Dockerfile.pgvector)
-- CREATE EXTENSION IF NOT EXISTS vector;
--
-- CREATE TABLE IF NOT EXISTS documents (
--     id SERIAL PRIMARY KEY,
--     content TEXT,
--     embedding vector(1536)  -- OpenAI embedding dimension
-- );

-- Add your tables below:


-- ============================================================================
-- eArztbrief System - Seed Data (Synthetic Test Data)
-- ============================================================================
-- This file is GITIGNORED and contains obviously fake data for demo purposes
-- ============================================================================

-- ============================================
-- Test User (password: demo123)
-- ============================================
-- Password hash generated with bcrypt for 'demo123'
INSERT INTO users (username, password_hash, email) VALUES
('dr.kardio', '$2b$12$w4nktD08hHBtmP1Fdi9AE.rY9M/tkwBzTIMsfELUs/AlYyEDFEhk.', 'kardio@demo.test');

-- ============================================
-- Synthetic Patients (obviously fake)
-- ============================================
INSERT INTO patients (patient_id, first_name, last_name, date_of_birth, gender, insurance_name, insurance_number, address, phone, email) VALUES
('P-10001', 'Max', 'Mustermann', '1965-03-15', 'männlich', 'AOK Bayern', 'A123456789', 'Musterstraße 1, 80331 München', '+49 89 12345678', 'max.mustermann@demo.test'),
('P-10002', 'Erika', 'Musterfrau', '1978-07-22', 'weiblich', 'TK', 'T987654321', 'Beispielweg 42, 80331 München', '+49 89 87654321', 'erika.musterfrau@demo.test'),
('P-10003', 'Hans', 'Schmidt', '1952-11-30', 'männlich', 'Barmer', 'B555666777', 'Testplatz 3, 80335 München', '+49 89 55566677', 'hans.schmidt@demo.test'),
('P-10004', 'Anna', 'Schneider', '1980-01-10', 'weiblich', 'DAK', 'D111222333', 'Demoallee 7, 80333 München', '+49 89 11122233', 'anna.schneider@demo.test'),
('P-10005', 'Klaus', 'Müller', '1945-05-05', 'männlich', 'IKK', 'I999888777', 'Probierweg 99, 80337 München', '+49 89 99988877', 'klaus.mueller@demo.test'),
('P-10006', 'Maria', 'Wagner', '1960-09-12', 'weiblich', 'AOK Bayern', 'A777888999', 'Beispielstraße 15, 80339 München', '+49 89 77788899', 'maria.wagner@demo.test'),
('P-10007', 'Thomas', 'Fischer', '1972-04-28', 'männlich', 'TK', 'T444555666', 'Testweg 8, 80331 München', '+49 89 44455566', 'thomas.fischer@demo.test'),
('P-10008', 'Petra', 'Becker', '1985-12-03', 'weiblich', 'Barmer', 'B222333444', 'Musterplatz 21, 80335 München', '+49 89 22233344', 'petra.becker@demo.test'),
('P-10009', 'Wolfgang', 'Schulz', '1958-08-17', 'männlich', 'DAK', 'D666777888', 'Demostraße 33, 80333 München', '+49 89 66677788', 'wolfgang.schulz@demo.test'),
('P-10010', 'Sabine', 'Hoffmann', '1975-02-25', 'weiblich', 'IKK', 'I333444555', 'Probeplatz 5, 80337 München', '+49 89 33344455', 'sabine.hoffmann@demo.test');

-- ============================================
-- Synthetic Recipients (physicians/institutions)
-- ============================================
INSERT INTO recipients (recipient_type, title, first_name, last_name, institution_name, department, address, postal_code, city, phone, fax, email) VALUES
-- Individual physicians
('physician', 'Dr. med.', 'Thomas', 'Weber', 'Gemeinschaftspraxis Kardiologie München', 'Kardiologie', 'Maximilianstraße 15', '80539', 'München', '+49 89 12341234', '+49 89 12341235', 'weber@kardio-muenchen.test'),
('physician', 'Dr. med.', 'Julia', 'Hartmann', 'Hausarztpraxis Dr. Hartmann', 'Allgemeinmedizin', 'Sendlinger Straße 22', '80331', 'München', '+49 89 23452345', '+49 89 23452346', 'hartmann@hausarzt.test'),
('physician', 'Prof. Dr. med.', 'Michael', 'Krüger', 'Kardiologische Privatpraxis', 'Kardiologie', 'Nymphenburger Straße 44', '80335', 'München', '+49 89 34563456', '+49 89 34563457', 'krueger@kardio-privat.test'),

-- Medical institutions
('institution', NULL, NULL, NULL, 'Universitätsklinikum München', 'Klinik für Innere Medizin', 'Marchioninistraße 15', '81377', 'München', '+49 89 4400-0', '+49 89 4400-1234', 'innere@klinikum-muenchen.test'),
('institution', NULL, NULL, NULL, 'Herzzentrum München', 'Abteilung für Kardiologie', 'Lazarettstraße 36', '80636', 'München', '+49 89 1218-0', '+49 89 1218-4567', 'kardio@herzzentrum.test'),
('institution', NULL, NULL, NULL, 'Klinikum Großhadern', 'Medizinische Klinik I', 'Marchioninistraße 15', '81377', 'München', '+49 89 4400-0', '+49 89 4400-2345', 'med1@klinikum-grosshadern.test');

-- ============================================
-- Sample Letter Template (optional - for testing)
-- ============================================
-- Uncomment to create a sample draft letter
-- INSERT INTO letters (patient_id, recipient_id, user_id, status, subject, anamnese, diagnosen) VALUES
-- (1, 1, 1, 'draft', 'Kardiologischer Befundbericht - Max Mustermann',
--  'Patient stellt sich vor mit Belastungsdyspnoe seit 3 Monaten.',
--  'Herzinsuffizienz NYHA II, arterielle Hypertonie');
