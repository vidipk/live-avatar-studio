INSERT INTO modules (slug, name, description, status)
VALUES ('ielts', 'IELTS AI Tutor', 'AI-powered IELTS preparation module.', 'active')
ON DUPLICATE KEY UPDATE name = VALUES(name), description = VALUES(description), status = VALUES(status);

INSERT INTO plans (slug, name, monthly_price, monthly_price_cents, max_users, monthly_ai_credits, limits_json, status)
VALUES
  ('starter', 'Starter', 0.00, 0, 25, 100000, JSON_OBJECT('included_ai_tokens', 100000, 'seats', 25), 'active'),
  ('growth', 'Growth', 99.00, 9900, 250, 1000000, JSON_OBJECT('included_ai_tokens', 1000000, 'seats', 250), 'active'),
  ('enterprise', 'Enterprise', 0.00, 0, 10000, 5000000, JSON_OBJECT('included_ai_tokens', 5000000, 'seats', 10000, 'custom_contract', true), 'active')
ON DUPLICATE KEY UPDATE
  name = VALUES(name),
  monthly_price = VALUES(monthly_price),
  monthly_price_cents = VALUES(monthly_price_cents),
  max_users = VALUES(max_users),
  monthly_ai_credits = VALUES(monthly_ai_credits),
  limits_json = VALUES(limits_json),
  status = VALUES(status);
