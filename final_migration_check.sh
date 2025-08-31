#!/bin/bash
# final_migration_check.sh

echo "🚀 Starting Rajasthan Voice Tour Guide Migration Validation..."

cd backend

echo "1️⃣ Checking Alembic Status..."
alembic current
if [ $? -ne 0 ]; then
    echo "❌ Alembic status check failed"
    exit 1
fi

echo "2️⃣ Validating Model Integration..."
python ../scripts/migration_validation.py
if [ $? -ne 0 ]; then
    echo "❌ Model validation failed"
    exit 1
fi

echo "3️⃣ Running Migration Tests..."
pytest tests/test_migration_integrity.py -v
if [ $? -ne 0 ]; then
    echo "❌ Migration tests failed"
    exit 1
fi

echo "✅ All migration checks passed! Ready for production deployment."
