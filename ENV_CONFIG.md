# 环境配置说明

## .env 文件配置

`.env` 文件用于存储数据库连接信息。这个文件**不应该**提交到版本控制系统（已在 `.gitignore` 中）。

### 创建 .env 文件

在项目根目录创建 `.env` 文件：

```bash
cd /Users/yaokun/www/cursor_demo/demo_mcp_sse
touch .env
```

### 配置内容

将以下内容复制到 `.env` 文件中，并替换为您的实际信息：

```env
# MySQL 数据库连接配置（必需）
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=your_username
MYSQL_PASSWORD=your_password
MYSQL_DATABASE=your_database

# 可选配置
MYSQL_CHARSET=utf8mb4
MYSQL_CONNECT_TIMEOUT=10
```

## 配置项说明

### 必需配置

| 配置项 | 说明 | 示例 |
|--------|------|------|
| `MYSQL_HOST` | MySQL 服务器地址 | `localhost` 或 `192.168.1.100` |
| `MYSQL_PORT` | MySQL 服务器端口 | `3306`（默认端口） |
| `MYSQL_USER` | 数据库用户名 | `root` 或 `myuser` |
| `MYSQL_PASSWORD` | 数据库密码 | `your_secure_password` |
| `MYSQL_DATABASE` | 要连接的数据库名称 | `myapp_db` |

### 可选配置

| 配置项 | 说明 | 默认值 | 可选值 |
|--------|------|--------|--------|
| `MYSQL_CHARSET` | 字符集 | `utf8mb4` | `utf8`, `utf8mb4`, `latin1` 等 |
| `MYSQL_CONNECT_TIMEOUT` | 连接超时时间（秒） | `10` | 任意整数 |

## 配置示例

### 本地开发环境

```env
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=dev_user
MYSQL_PASSWORD=dev_password
MYSQL_DATABASE=dev_database
```

### 远程数据库

```env
MYSQL_HOST=db.example.com
MYSQL_PORT=3306
MYSQL_USER=remote_user
MYSQL_PASSWORD=remote_password
MYSQL_DATABASE=production_db
MYSQL_CONNECT_TIMEOUT=30
```

### 使用只读用户（推荐）

```env
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=cursor_readonly
MYSQL_PASSWORD=readonly_secure_pass
MYSQL_DATABASE=myapp_db
```

## 创建只读用户

为了安全，强烈建议创建一个只读数据库用户用于 Cursor MCP：

### 方法一：使用 MySQL 命令行

```bash
mysql -u root -p
```

然后执行以下 SQL：

```sql
-- 创建只读用户
CREATE USER 'cursor_readonly'@'localhost' IDENTIFIED BY 'your_secure_password';

-- 授予 SELECT 权限
GRANT SELECT ON your_database.* TO 'cursor_readonly'@'localhost';

-- 授予查看权限（可选，用于查看表结构等）
GRANT SHOW VIEW ON your_database.* TO 'cursor_readonly'@'localhost';

-- 刷新权限
FLUSH PRIVILEGES;

-- 验证权限
SHOW GRANTS FOR 'cursor_readonly'@'localhost';
```

### 方法二：允许远程连接

如果需要从其他机器连接：

```sql
-- 允许从任何主机连接（不推荐生产环境）
CREATE USER 'cursor_readonly'@'%' IDENTIFIED BY 'your_secure_password';
GRANT SELECT ON your_database.* TO 'cursor_readonly'@'%';

-- 或者只允许特定 IP
CREATE USER 'cursor_readonly'@'192.168.1.100' IDENTIFIED BY 'your_secure_password';
GRANT SELECT ON your_database.* TO 'cursor_readonly'@'192.168.1.100';

FLUSH PRIVILEGES;
```

## Cursor 配置方式

### 方式一：使用 .env 文件（推荐）

在 Cursor 的 MCP 配置中**不包含**数据库信息：

```json
{
  "mcpServers": {
    "mysql-database": {
      "command": "/Users/yaokun/anaconda3/envs/company_desc_2/bin/python",
      "args": [
        "/Users/yaokun/www/cursor_demo/demo_mcp_sse/server.py"
      ]
    }
  }
}
```

MCP 服务器会自动从项目目录的 `.env` 文件读取配置。

**优点**：
- ✅ 敏感信息不出现在 Cursor 配置中
- ✅ 便于管理和更新
- ✅ 可以为不同项目使用不同的数据库

**缺点**：
- ⚠️ 需要确保 `.env` 文件存在且配置正确

### 方式二：在 Cursor 配置中包含环境变量

直接在 Cursor 的 MCP 配置中设置环境变量：

```json
{
  "mcpServers": {
    "mysql-database": {
      "command": "/Users/yaokun/anaconda3/envs/company_desc_2/bin/python",
      "args": [
        "/Users/yaokun/www/cursor_demo/demo_mcp_sse/server.py"
      ],
      "env": {
        "MYSQL_HOST": "localhost",
        "MYSQL_PORT": "3306",
        "MYSQL_USER": "your_username",
        "MYSQL_PASSWORD": "your_password",
        "MYSQL_DATABASE": "your_database"
      }
    }
  }
}
```

**优点**：
- ✅ 不需要 `.env` 文件
- ✅ 配置集中管理

**缺点**：
- ⚠️ 敏感信息（密码）暴露在配置文件中
- ⚠️ 不便于在团队中共享配置

## 环境变量优先级

MCP 服务器按以下优先级读取配置：

1. **Cursor MCP 配置中的 `env` 字段**（最高优先级）
2. **系统环境变量**
3. **项目 `.env` 文件**（最低优先级）

## 验证配置

创建 `.env` 文件后，运行测试脚本验证配置：

```bash
cd /Users/yaokun/www/cursor_demo/demo_mcp_sse
python3 test_connection.py
```

成功输出示例：

```
==================================================
MySQL 数据库连接测试
==================================================

数据库配置：
  主机: localhost
  端口: 3306
  用户: cursor_readonly
  密码: ******************
  数据库: myapp_db

正在连接数据库...
✅ 数据库连接成功！

MySQL 版本: 8.0.32
当前数据库: myapp_db
表数量: 15

数据库中的表：
  - users
  - orders
  - products
  ...

==================================================
✅ 测试通过！数据库配置正确
==================================================
```

## 安全最佳实践

### 1. 使用只读用户

```sql
-- ✅ 推荐：只读权限
GRANT SELECT ON database.* TO 'user'@'localhost';

-- ❌ 不推荐：完全权限
GRANT ALL PRIVILEGES ON database.* TO 'user'@'localhost';
```

### 2. 使用强密码

```bash
# 生成安全密码
openssl rand -base64 32
```

### 3. 限制访问来源

```sql
-- ✅ 推荐：限制 localhost
CREATE USER 'user'@'localhost' IDENTIFIED BY 'password';

-- ⚠️ 谨慎：允许任何主机
CREATE USER 'user'@'%' IDENTIFIED BY 'password';
```

### 4. 定期轮换密码

建议每 90 天更换一次数据库密码。

### 5. 不要提交 .env 文件

确保 `.gitignore` 包含：

```gitignore
.env
.env.local
.env.*.local
```

### 6. 使用环境特定的配置

```bash
# 开发环境
.env.development

# 测试环境
.env.testing

# 生产环境
.env.production
```

## 常见问题

### Q: .env 文件没有生效

**A:** 检查以下几点：

1. 文件名是否正确（`.env` 不是 `env` 或 `.env.txt`）
2. 文件是否在项目根目录
3. 配置项格式是否正确（无空格，使用 `=`）
4. 是否有隐藏字符（使用文本编辑器查看）

### Q: 密码包含特殊字符

**A:** 

如果密码包含特殊字符，**不要**使用引号：

```env
# ✅ 正确
MYSQL_PASSWORD=p@ssw0rd!#$

# ❌ 错误
MYSQL_PASSWORD="p@ssw0rd!#$"
```

### Q: 如何连接多个数据库

**A:**

在 Cursor 配置中创建多个 MCP 服务器：

```json
{
  "mcpServers": {
    "mysql-database-1": {
      "command": "/path/to/python",
      "args": ["/path/to/server.py"],
      "env": {
        "MYSQL_DATABASE": "database1",
        "MYSQL_USER": "user1",
        "MYSQL_PASSWORD": "pass1"
      }
    },
    "mysql-database-2": {
      "command": "/path/to/python",
      "args": ["/path/to/server.py"],
      "env": {
        "MYSQL_DATABASE": "database2",
        "MYSQL_USER": "user2",
        "MYSQL_PASSWORD": "pass2"
      }
    }
  }
}
```

## 故障排除

### 连接被拒绝

```
Error: (2003, "Can't connect to MySQL server on 'localhost'")
```

**解决方案**：
1. 检查 MySQL 服务是否运行
2. 检查主机地址和端口是否正确
3. 检查防火墙设置

### 认证失败

```
Error: (1045, "Access denied for user 'user'@'localhost'")
```

**解决方案**：
1. 检查用户名和密码
2. 验证用户是否存在
3. 检查用户权限

### 数据库不存在

```
Error: (1049, "Unknown database 'database_name'")
```

**解决方案**：
1. 检查数据库名称拼写
2. 验证数据库是否存在：`SHOW DATABASES;`
3. 创建数据库：`CREATE DATABASE database_name;`

---

**提示**：始终使用只读用户，并定期审查数据库访问日志！

