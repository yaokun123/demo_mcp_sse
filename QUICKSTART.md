# 快速入门指南

5 分钟让 Cursor 连接到您的 MySQL 数据库！

## 前置要求

- ✅ Python 3.8 或更高版本
- ✅ MySQL 数据库（已运行）
- ✅ Cursor IDE

## 方式一：自动安装（推荐）

### 1. 运行安装脚本

```bash
cd /Users/yaokun/www/cursor_demo/demo_mcp_sse
chmod +x setup.sh
./setup.sh
```

脚本会自动：
- 创建虚拟环境
- 安装依赖
- 配置数据库连接
- 测试连接

### 2. 配置 Cursor

打开 Cursor 的 MCP 配置文件：

```bash
# Mac
open ~/Library/Application\ Support/Cursor/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json
```

添加以下配置（复制安装脚本的输出）：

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

### 3. 重启 Cursor

完全退出并重新启动 Cursor。

### 4. 测试

在 Cursor 中问 AI：

```
"列出数据库中的所有表"
```

✅ 如果看到表列表，说明配置成功！

---

## 方式二：手动安装

### 步骤 1：安装依赖

```bash
cd /Users/yaokun/www/cursor_demo/demo_mcp_sse

# 创建虚拟环境（可选但推荐）
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 步骤 2：配置数据库连接

创建 `.env` 文件：

```bash
cat > .env << 'EOF'
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=your_username
MYSQL_PASSWORD=your_password
MYSQL_DATABASE=your_database
EOF
```

**替换为您的实际信息**：
- `your_username`: 您的 MySQL 用户名
- `your_password`: 您的 MySQL 密码
- `your_database`: 数据库名称

### 步骤 3：测试连接

```bash
python3 test_connection.py
```

如果看到 ✅ 测试通过，继续下一步。

### 步骤 4：配置 Cursor

#### 4.1 找到 Python 路径

```bash
which python3
# 输出示例：/Users/yaokun/anaconda3/envs/company_desc_2/bin/python
```

#### 4.2 获取项目路径

```bash
pwd
# 输出示例：/Users/yaokun/www/cursor_demo/demo_mcp_sse
```

#### 4.3 编辑 Cursor 配置

打开配置文件：

```bash
# Mac
open ~/Library/Application\ Support/Cursor/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json

# 或使用编辑器
vim ~/Library/Application\ Support/Cursor/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json
```

添加配置（使用上面获取的实际路径）：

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

### 步骤 5：重启 Cursor

完全退出并重新启动 Cursor。

### 步骤 6：开始使用

在 Cursor 中问 AI：

```
"列出数据库中的所有表"
"查看 users 表的结构"
"统计订单总数"
```

---

## 常见问题

### Q: 提示"数据库连接失败"

**A:** 检查以下几点：

1. MySQL 服务是否运行：
```bash
mysql -u your_username -p
```

2. 用户名和密码是否正确

3. 数据库是否存在：
```sql
SHOW DATABASES;
```

### Q: Cursor 找不到 MCP 服务器

**A:** 

1. 检查配置文件路径是否正确
2. 确认 JSON 格式正确（使用 [JSONLint](https://jsonlint.com/) 验证）
3. 检查 Python 和 server.py 的路径是否正确
4. 完全重启 Cursor

### Q: Python 依赖安装失败

**A:**

```bash
# 升级 pip
pip install --upgrade pip

# 重新安装
pip install -r requirements.txt
```

### Q: 权限错误

**A:**

```bash
# 给脚本添加执行权限
chmod +x server.py test_connection.py setup.sh
```

---

## 安全建议

### 创建只读用户（强烈推荐）

```bash
# 连接到 MySQL
mysql -u root -p
```

```sql
-- 创建只读用户
CREATE USER 'cursor_readonly'@'localhost' IDENTIFIED BY 'secure_password';

-- 授予只读权限
GRANT SELECT ON your_database.* TO 'cursor_readonly'@'localhost';

-- 授予查看权限
GRANT SHOW VIEW ON your_database.* TO 'cursor_readonly'@'localhost';

-- 刷新权限
FLUSH PRIVILEGES;

-- 验证
SHOW GRANTS FOR 'cursor_readonly'@'localhost';
```

然后在 `.env` 中使用这个用户：

```env
MYSQL_USER=cursor_readonly
MYSQL_PASSWORD=secure_password
```

---

## 下一步

### 📖 学习使用

查看 [EXAMPLES.md](EXAMPLES.md) 了解各种查询示例。

### 🔧 详细配置

查看 [CURSOR_CONFIG.md](CURSOR_CONFIG.md) 了解高级配置选项。

### 🛠️ 完整文档

查看 [README.md](README.md) 了解完整功能和故障排除。

---

## 验证清单

安装完成后，确认以下几点：

- [ ] 依赖已安装：`pip list | grep -E "mcp|pymysql"`
- [ ] 数据库连接成功：`python3 test_connection.py`
- [ ] Cursor 配置已添加
- [ ] Cursor 已重启
- [ ] AI 能够查询数据库

全部打勾？🎉 恭喜！开始享受 AI 驱动的数据库查询吧！

---

## 使用示例

配置完成后，尝试这些查询：

### 基础查询
```
"显示所有表"
"查看 users 表结构"
"查询前 10 条用户记录"
```

### 数据分析
```
"统计每个月的订单数量"
"分析用户增长趋势"
"找出销售额最高的产品"
```

### 报表生成
```
"生成本月销售报表"
"统计各城市用户分布"
"计算平均订单金额"
```

---

**需要帮助？**

- 📧 查看 [故障排除](README.md#故障排除)
- 📚 阅读 [使用示例](EXAMPLES.md)
- 🔐 了解 [安全配置](CURSOR_CONFIG.md#安全建议)

