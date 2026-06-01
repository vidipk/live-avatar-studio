DELIMITER //

CREATE PROCEDURE add_column_if_missing(
  IN p_table_name VARCHAR(64),
  IN p_column_name VARCHAR(64),
  IN p_column_definition TEXT,
  IN p_after_column VARCHAR(64)
)
BEGIN
  IF NOT EXISTS (
    SELECT 1
    FROM INFORMATION_SCHEMA.COLUMNS
    WHERE TABLE_SCHEMA = DATABASE()
      AND TABLE_NAME = p_table_name
      AND COLUMN_NAME = p_column_name
  ) THEN
    SET @ddl = CONCAT(
      'ALTER TABLE `', p_table_name, '` ADD COLUMN `', p_column_name, '` ',
      p_column_definition,
      IF(p_after_column IS NULL OR p_after_column = '', '', CONCAT(' AFTER `', p_after_column, '`'))
    );
    PREPARE stmt FROM @ddl;
    EXECUTE stmt;
    DEALLOCATE PREPARE stmt;
  END IF;
END//

CREATE PROCEDURE add_unique_key_if_missing(
  IN p_table_name VARCHAR(64),
  IN p_index_name VARCHAR(64),
  IN p_index_definition TEXT
)
BEGIN
  IF NOT EXISTS (
    SELECT 1
    FROM INFORMATION_SCHEMA.STATISTICS
    WHERE TABLE_SCHEMA = DATABASE()
      AND TABLE_NAME = p_table_name
      AND INDEX_NAME = p_index_name
  ) THEN
    SET @ddl = CONCAT('ALTER TABLE `', p_table_name, '` ADD UNIQUE KEY `', p_index_name, '` ', p_index_definition);
    PREPARE stmt FROM @ddl;
    EXECUTE stmt;
    DEALLOCATE PREPARE stmt;
  END IF;
END//

DELIMITER ;

CALL add_column_if_missing('organizations', 'slug', 'VARCHAR(120) NULL', 'name');

UPDATE organizations
SET slug = LOWER(TRIM(BOTH '-' FROM REGEXP_REPLACE(name, '[^a-zA-Z0-9]+', '-')))
WHERE slug IS NULL OR slug = '';

ALTER TABLE organizations MODIFY slug VARCHAR(120) NOT NULL;
CALL add_unique_key_if_missing('organizations', 'uq_organizations_slug', '(slug)');

CALL add_column_if_missing('organizations', 'updated_at', 'TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP', 'created_at');

CALL add_column_if_missing('modules', 'description', 'TEXT NULL', 'name');
CALL add_column_if_missing('modules', 'updated_at', 'TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP', 'created_at');

CALL add_column_if_missing('plans', 'monthly_price', 'DECIMAL(10, 2) NOT NULL DEFAULT 0.00', 'name');
CALL add_column_if_missing('plans', 'monthly_price_cents', 'INT NOT NULL DEFAULT 0', 'monthly_price');
CALL add_column_if_missing('plans', 'max_users', 'INT NULL', 'monthly_price_cents');
CALL add_column_if_missing('plans', 'monthly_ai_credits', 'INT NULL', 'max_users');
CALL add_column_if_missing('plans', 'limits_json', 'JSON NULL', 'monthly_ai_credits');
CALL add_column_if_missing('plans', 'updated_at', 'TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP', 'created_at');

CALL add_column_if_missing('organization_modules', 'updated_at', 'TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP', 'created_at');
CALL add_column_if_missing('organization_users', 'updated_at', 'TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP', 'created_at');

CALL add_column_if_missing('subscriptions', 'starts_at', 'DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP', 'status');
CALL add_column_if_missing('subscriptions', 'ends_at', 'DATETIME NULL', 'starts_at');
CALL add_column_if_missing('subscriptions', 'updated_at', 'TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP', 'created_at');

CALL add_column_if_missing('ai_usage_logs', 'input_tokens', 'INT NOT NULL DEFAULT 0', 'model');
CALL add_column_if_missing('ai_usage_logs', 'output_tokens', 'INT NOT NULL DEFAULT 0', 'input_tokens');
CALL add_column_if_missing('ai_usage_logs', 'prompt_tokens', 'INT NOT NULL DEFAULT 0', 'output_tokens');
CALL add_column_if_missing('ai_usage_logs', 'completion_tokens', 'INT NOT NULL DEFAULT 0', 'prompt_tokens');
CALL add_column_if_missing('ai_usage_logs', 'total_tokens', 'INT NOT NULL DEFAULT 0', 'completion_tokens');
CALL add_column_if_missing('ai_usage_logs', 'estimated_cost', 'DECIMAL(10, 4) NOT NULL DEFAULT 0', 'total_tokens');
CALL add_column_if_missing('ai_usage_logs', 'cost_cents', 'DECIMAL(10, 4) NOT NULL DEFAULT 0', 'estimated_cost');
CALL add_column_if_missing('ai_usage_logs', 'metadata_json', 'JSON NULL', 'cost_cents');

DROP PROCEDURE add_column_if_missing;
DROP PROCEDURE add_unique_key_if_missing;
