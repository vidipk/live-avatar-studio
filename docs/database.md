# Database

Create a MySQL database, then import:

```bash
mysql -u root -p ai_avatar < database/schema.sql
mysql -u root -p ai_avatar < database/seed.sql
```

The schema defines organizations, users, organization roles, modules, module access, plans, subscriptions, AI usage logs, and IELTS attempt tables.

Signup creates a user, organization, ORG_ADMIN membership, starter subscription, and IELTS module access.
