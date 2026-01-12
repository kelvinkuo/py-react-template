#!/bin/bash

# 定义输出目录（假设在上一级，避免污染模版目录，或者就在本目录加gitignored）
OUTPUT_DIR="../_py_react_app"
db_user="py_react_user"
db_password="py_react_password"
db_name="py_react_db"

# 1. 清理旧的沙盒
rm -rf "$OUTPUT_DIR"

# 2. 强制使用默认值生成新项目 (核心是 -f --defaults，不询问，全自动)
# 也可以通过 --data 传入特定的测试参数
echo "🚀 Generating py_react build..."
copier copy . "$OUTPUT_DIR" \
    --force \
    --defaults \
    --data project_name="Py_React App" \
    --data project_slug="py_react-app" \
    --data db_user="$db_user" \
    --data db_password="$db_password" \
    --data db_name="$db_name" \
    --vcs-ref=HEAD 

# 3. 自动安装依赖
echo "📦 Installing dependencies..."
cd "$OUTPUT_DIR/backend" && python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt

# 4. 自动安装前端依赖
echo "📦 Installing frontend dependencies..."
cd "../frontend" && npm install

# 5. 创建数据库
echo "🔄 Creating database..."
export PGPASSWORD="root123"
psql -h 127.0.0.1 -U root -d postgres -c "CREATE USER $db_user WITH PASSWORD '$db_password';" 2>/dev/null || true
psql -h 127.0.0.1 -U root -d postgres -c "CREATE DATABASE $db_name OWNER $db_user;" 2>/dev/null || true

# 6. 执行数据库构建
echo "🔄 Initializing database..."
cd "../backend" && source .venv/bin/activate && alembic upgrade head

# 7. 创建示例用户
echo "👤 Creating example user..."
cd "../backend" && source .venv/bin/activate && python scripts/init_user.py

echo "✅ Done! Py_React app is at: $OUTPUT_DIR"