CREATE TABLE IF NOT EXISTS items (
  id SERIAL PRIMARY KEY,
  payload JSONB NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Seed-Datensätze (IDs 1 bis 100) für reproduzierbare Read-Tests
INSERT INTO items (payload)
SELECT jsonb_build_object(
  'seedIndex', g,
  'category', 'benchmark',
  'text', repeat('x', 256)
)
FROM generate_series(1, 100) AS g;