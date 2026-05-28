INSERT INTO modules (slug, name, status)
VALUES ('ielts', 'IELTS AI Tutor', 'active')
ON DUPLICATE KEY UPDATE name = VALUES(name), status = VALUES(status);

INSERT INTO plans (slug, name, monthly_price_cents, limits_json, status)
VALUES
  ('starter', 'Starter', 0, JSON_OBJECT('included_ai_tokens', 100000, 'seats', 25), 'active'),
  ('growth', 'Growth', 9900, JSON_OBJECT('included_ai_tokens', 1000000, 'seats', 250), 'active'),
  ('enterprise', 'Enterprise', 0, JSON_OBJECT('included_ai_tokens', 5000000, 'seats', 10000, 'custom_contract', true), 'active')
ON DUPLICATE KEY UPDATE
  name = VALUES(name),
  monthly_price_cents = VALUES(monthly_price_cents),
  limits_json = VALUES(limits_json),
  status = VALUES(status);
