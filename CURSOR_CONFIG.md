# Cursor MCP 配置指南

## 配置文件位置

### Mac/Linux
```
~/Library/Application Support/Cursor/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json
```

### Windows
```
%APPDATA%\Cursor\User\globalStorage\saoudrizwan.claude-dev\settings\cline_mcp_settings.json
```

## 方式一：环境变量在 Cursor 配置中（推荐）

这种方式最安全，数据库密码不会出现在项目文件中。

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

**注意**：请将上面的配置替换为您的实际信息：
- `command`: Python 解释器的完整路径
- `args[0]`: server.py 文件的完整路径
- `env`: 您的 MySQL 数据库连接信息

## 方式二：使用 .env 文件

如果您已经创建了 `.env` 文件，可以使用简化的配置：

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

这种方式下，服务器会自动从项目根目录的 `.env` 文件读取配置。

## 配置步骤

### 1. 找到 Python 路径

在终端运行：
```bash
which python3
# 或者如果使用 conda
which python
```

### 2. 确认项目路径

```bash
cd /Users/yaokun/www/cursor_demo/demo_mcp_sse
pwd
```

### 3. 创建或编辑配置文件

使用文本编辑器打开 Cursor 的 MCP 配置文件：

```bash
# Mac
open ~/Library/Application\ Support/Cursor/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json

# 或者使用 VS Code
code ~/Library/Application\ Support/Cursor/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json
```

### 4. 添加配置

如果文件不存在，创建一个新文件并粘贴上面的配置。

如果文件已存在，在 `mcpServers` 对象中添加 `mysql-database` 配置。

### 5. 保存并重启 Cursor

配置完成后，完全退出并重启 Cursor。

## 验证配置

重启 Cursor 后，您可以在 AI 对话中测试：

```
"列出数据库中的所有表"
"查看 users 表的结构"
```

如果 AI 能够正确响应并查询数据库，说明配置成功！

## 故障排除

### 问题 1：Cursor 提示找不到 MCP 服务器

**解决方案**：
1. 检查配置文件路径是否正确
2. 确认 JSON 格式是否正确（可以使用 JSON 验证工具）
3. 检查 Python 路径是否正确：`which python3`
4. 检查 server.py 文件路径是否正确

### 问题 2：数据库连接失败

**解决方案**：
1. 测试数据库连接：
```bash
cd /Users/yaokun/www/cursor_demo/demo_mcp_sse
source venv/bin/activate  # 如果使用虚拟环境
python3 -c "from dotenv import load_dotenv; import pymysql, os; load_dotenv(); pymysql.connect(host=os.getenv('MYSQL_HOST'), user=os.getenv('MYSQL_USER'), password=os.getenv('MYSQL_PASSWORD'), database=os.getenv('MYSQL_DATABASE')); print('连接成功')"
```

2. 检查 MySQL 服务是否运行：
```bash
mysql -u your_username -p
```

3. 检查防火墙和网络配置

### 问题 3：权限错误

**解决方案**：
1. 确保 server.py 有执行权限：
```bash
chmod +x /Users/yaokun/www/cursor_demo/demo_mcp_sse/server.py
```

2. 检查 Python 虚拟环境权限

### 问题 4：依赖缺失

**解决方案**：
```bash
cd /Users/yaokun/www/cursor_demo/demo_mcp_sse
pip install -r requirements.txt
```

## 高级配置

### 只读用户（推荐）

为了安全，建议创建一个只读数据库用户：

```sql
-- 连接到 MySQL
mysql -u root -p

-- 创建只读用户
CREATE USER 'mcp_readonly'@'localhost' IDENTIFIED BY 'secure_password';

-- 授予只读权限
GRANT SELECT ON your_database.* TO 'mcp_readonly'@'localhost';

-- 刷新权限
FLUSH PRIVILEGES;
```

然后在 Cursor 配置中使用这个只读用户。

### 多数据库配置

如果需要连接多个数据库，可以配置多个 MCP 服务器：

```json
{
  "mcpServers": {
    "mysql-database-prod": {
      "command": "/Users/yaokun/anaconda3/envs/company_desc_2/bin/python",
      "args": ["/Users/yaokun/www/cursor_demo/demo_mcp_sse/server.py"],
      "env": {
        "MYSQL_HOST": "prod-host",
        "MYSQL_DATABASE": "prod_db",
        "MYSQL_USER": "prod_user",
        "MYSQL_PASSWORD": "prod_pass"
      }
    },
    "mysql-database-dev": {
      "command": "/Users/yaokun/anaconda3/envs/company_desc_2/bin/python",
      "args": ["/Users/yaokun/www/cursor_demo/demo_mcp_sse/server.py"],
      "env": {
        "MYSQL_HOST": "localhost",
        "MYSQL_DATABASE": "dev_db",
        "MYSQL_USER": "dev_user",
        "MYSQL_PASSWORD": "dev_pass"
      }
    }
  }
}
```

## 安全建议

1. ⚠️ **不要在生产环境使用管理员账户**
2. ⚠️ **使用只读用户限制权限**
3. ⚠️ **定期更换数据库密码**
4. ⚠️ **不要将 .env 文件提交到版本控制**
5. ⚠️ **使用 SSL/TLS 加密数据库连接（如果是远程连接）**

## 获取帮助

如果遇到问题，请查看：
1. 项目 README.md
2. Cursor 控制台日志
3. MCP 服务器日志（stderr 输出）

