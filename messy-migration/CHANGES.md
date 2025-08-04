# CHANGES.md

## 🔍 Major Issues Identified
- Raw SQL queries vulnerable to SQL injection
- No data validation or error handling
- Weak project structure: all logic crammed in `app.py`
- Insecure login (plaintext password checks)
- No modularity or separation of concerns

## 🛠️ Changes Made
- Modularized app with Blueprints: `routes/users.py`
- Used parameterized SQL queries to prevent injection
- Added request validation and input sanitization
- Implemented HTTP status codes and JSON responses
- Created helper functions for reusability and clarity

## ⚖️ Trade-offs
- Didn't switch to ORM (SQLAlchemy) to keep setup light
- Left passwords unhashed to preserve original behavior

## ⏳ If I Had More Time
- Integrate `bcrypt` for password hashing
- Add pagination and filtering to `/users`
- Replace raw SQL with SQLAlchemy models
- Add full unit test coverage and CI setup


