# PostgreSQL Database Setup Guide

This guide will help you set up PostgreSQL for the chatbot backend.

## Prerequisites

- PostgreSQL installed on your system
- PostgreSQL service running

## Installation

### macOS (using Homebrew)
```bash
# Install PostgreSQL
brew install postgresql@16

# Start PostgreSQL service
brew services start postgresql@16
```

### macOS (using Postgres.app)
1. Download and install [Postgres.app](https://postgresapp.com/)
2. Open Postgres.app to start the PostgreSQL server

### Linux (Ubuntu/Debian)
```bash
# Install PostgreSQL
sudo apt update
sudo apt install postgresql postgresql-contrib

# Start PostgreSQL service
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

### Windows
1. Download and install [PostgreSQL](https://www.postgresql.org/download/windows/)
2. During installation, set a password for the `postgres` user
3. The PostgreSQL service will start automatically

## Database Setup

### 1. Create the Database

Connect to PostgreSQL and create the database:

```bash
# Connect to PostgreSQL (macOS/Linux)
psql -U postgres

# Or on Windows with default setup
psql -U postgres -h localhost
```

Then run:

```sql
-- Create the database
CREATE DATABASE chatbot_db;

-- Verify the database was created
\l

-- Exit psql
\q
```

### 2. Update .env File

Edit the `.env` file in the backend directory and update the PostgreSQL configuration:

```env
# PostgreSQL Database Configuration
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_actual_password_here
POSTGRES_DB=chatbot_db
```

**Important:** Replace `your_actual_password_here` with your PostgreSQL password.

### 3. Test the Connection

Run the test script to verify the connection:

```bash
cd backend
uv run python test_db_connection.py
```

You should see output like:

```
2026-01-20 23:10:32,241 - __main__ - INFO - Testing database connection...
2026-01-20 23:10:32,241 - __main__ - INFO - Database URL: postgresql+asyncpg://postgres:***@localhost:5432/chatbot_db
2026-01-20 23:10:32,241 - __main__ - INFO - ✓ Successfully connected to PostgreSQL!
2026-01-20 23:10:32,241 - __main__ - INFO -   Version: PostgreSQL 16.x...
2026-01-20 23:10:32,241 - __main__ - INFO - ✓ Test query successful: 1
2026-01-20 23:10:32,241 - __main__ - INFO - ✓ All database tests passed!
```

## Troubleshooting

### Connection Refused (Error 61)
**Problem:** Cannot connect to PostgreSQL
```
[Errno 61] Connect call failed ('127.0.0.1', 5432)
```

**Solutions:**
1. Make sure PostgreSQL is running:
   - macOS: `brew services list` or check Postgres.app
   - Linux: `sudo systemctl status postgresql`
   - Windows: Check Services for "postgresql-x64-XX"

2. Verify PostgreSQL is listening on port 5432:
   ```bash
   # macOS/Linux
   netstat -an | grep 5432

   # Or
   lsof -i :5432
   ```

3. Check if PostgreSQL is configured to accept local connections:
   - Edit `postgresql.conf` (location varies by OS)
   - Ensure `listen_addresses = 'localhost'` or `listen_addresses = '*'`

### Authentication Failed
**Problem:** Password authentication failed
```
FATAL: password authentication failed for user "postgres"
```

**Solutions:**
1. Verify the password in `.env` matches your PostgreSQL password
2. Reset the postgres password if needed:
   ```bash
   # macOS/Linux
   psql -U postgres

   # In psql
   ALTER USER postgres PASSWORD 'new_password';
   ```

### Database Does Not Exist
**Problem:** Database "chatbot_db" does not exist
```
FATAL: database "chatbot_db" does not exist
```

**Solution:** Create the database:
```sql
CREATE DATABASE chatbot_db;
```

## Using the Database

Once connected, you can use the database in your FastAPI endpoints:

```python
from database import get_db_session
from sqlalchemy.ext.asyncio import AsyncSession

@app.get("/users")
async def get_users(session: AsyncSession = Depends(get_db_session)):
    result = await session.execute(select(User))
    return result.scalars().all()
```

## Health Check Endpoints

The backend includes database health check endpoints:

- `GET /health` - General health check with database status
- `GET /security/db` - Detailed database health check

Test them:
```bash
curl http://localhost:8000/health
curl http://localhost:8000/health/db
```

## Next Steps

After setting up the database:
1. Create your database models in `backend/models/`
2. Import models in `backend/database.py` within `init_db()`
3. Use `get_db_session()` dependency in your endpoints
4. Tables will be auto-created on application startup
