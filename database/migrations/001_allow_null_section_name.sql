-- Migration: Allow NULL section_name for approval/sent version entries
-- Date: 2026-07-18
-- Reason: Approval and sent actions apply to entire letter, not specific sections

ALTER TABLE letter_versions ALTER COLUMN section_name DROP NOT NULL;
