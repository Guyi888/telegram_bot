# 全能助手机器人 - 完整使用手册

## 一、环境要求

| 项目 | 要求 |
|------|------|
| 操作系统 | Linux CentOS 7 / Ubuntu 20.04+ |
| Python | 3.6+ |
| 内存 | 512MB+ |
| 宝塔面板 | 任意版本 |

---

## 二、首次搭建步骤

### 1. 创建机器人
1. Telegram 搜索 @BotFather
2. 发送 /newbot
3. 设置机器人名称和用户名
4. 保存 Bot Token

### 2. 获取 API Key
- 天气 API：注册 openweathermap.org，免费获取 API Key
- 汇率 API：无需注册，免费使用

### 3. 上传源码
1. 宝塔文件管理 → /www/wwwroot/
2. 新建文件夹 telegrambot
3. 上传所有源码文件

### 4. 配置 config.py
```python
TELEGRAM_TOKEN = "你的Bot Token"
WEATHER_API_KEY = "你的OpenWeather API Key"
SUPER_ADMIN_ID = "你的Telegram ID"  # 用 @userinfobot 查询
USDT_WALLET = "你的USDT钱包地址(TRC20)"
```

### 5. 配置 bot.py
修改第8行的IP地址：
```python
WEBHOOK_URL = "https://你的服务器IP:8443/webhook"
```

### 6. 生成 SSL 证书
```bash
mkdir -p /www/wwwroot/telegrambot/ssl
cd /www/wwwroot/telegrambot/ssl
openssl req -newkey rsa:2048 -sha256 -nodes -keyout private.key -x509 -days 365 -out cert.pem -subj "/CN=你的服务器IP"
```

### 7. 安装依赖
```bash
cd /www/wwwroot/telegrambot/
pip3 install flask requests schedule gunicorn
```

### 8. 开放防火墙端口
宝塔面板 → 安全 → 防火墙 → 添加规则 → 端口 8443 → 放行

### 9. 设置守护进程
宝塔面板 → 软件商店 → 安装进程守护管理器

添加守护进程：
- 名称：telegrambot
- 启动命令：gunicorn -w 1 -k gthread --threads 10 -b 0.0.0.0:8443 --certfile=/www/wwwroot/telegrambot/ssl/cert.pem --keyfile=/www/wwwroot/telegrambot/ssl/private.key bot:app
- 运行目录：/www/wwwroot/telegrambot/
- 启动用户：root

### 10. 手动设置 Webhook
```bash
curl -F "url=https://你的IP:8443/webhook" -F "certificate=@/www/wwwroot/telegrambot/ssl/cert.pem" "https://api.telegram.org/bot你的Token/setWebhook"
```

### 11. 上传 USDT 收款截图
将收款地址截图命名为 usdt_address.jpg 上传到 /www/wwwroot/telegrambot/

---

## 三、BotFather 设置

### 设置命令列表
发送 /setcommands 给 @BotFather，选择机器人，发送：
```
start - 🏠 主菜单
checkin - ✅ 每日签到
mypoints - 💎 我的积分
rank - 🏆 积分排行榜
stats - 📊 群组活跃排行
weather - 🌤 查询天气
exchange - 💱 今日汇率
news - 📰 今日新闻
member - 👑 会员中心
settings - ⚙️ 群组设置
admin - 🔧 管理员后台
```

### 设置简介
发送 /setabouttext，选择机器人，发送：
```
🤖 天气/汇率/新闻推送 | 签到积分兑换会员 | 群组管理 | 马来西亚华人专属
```

### 关闭隐私模式（群组读取消息必须）
发送 /setprivacy → 选择机器人 → 选择 Disable

---

## 四、功能说明

### 私聊命令
| 命令 | 中文触发词 | 说明 |
|------|-----------|------|
| /start | 菜单、帮助、开始 | 打开主菜单 |
| /checkin | 签到、每日签到 | 每日签到获积分 |
| /mypoints | 积分、我的积分 | 查看积分和会员状态 |
| /rank | 排行、排行榜 | 积分排行榜 |
| /exchange | 汇率、今日汇率 | 今日马币汇率 |
| /news | 新闻、今日新闻 | 今日新闻摘要 |
| /weather 城市 | 天气 | 查询城市天气 |
| /member | 会员 | 会员中心 |
| /admin | — | 管理员后台 |
| /settings | — | 群组设置 |

### 群组命令
| 命令 | 说明 |
|------|------|
| /checkin | 签到 |
| /stats | 本群活跃排行 |
| /rank | 积分排行榜 |
| /exchange | 今日汇率 |
| /news | 今日新闻 |
| /weather 城市 | 天气查询 |
| /settings | 群组设置（管理员） |

### 中文关键词（群组和私聊都支持）
直接发送：签到、汇率、新闻、天气、会员、菜单、排行榜、我的积分

---

## 五、群组使用流程

1. 将机器人加入群组
2. 在群组设置里将机器人设为管理员
3. 机器人自动发送欢迎消息并注册
4. 群管理员发送 /settings 配置推送

### 群组设置说明
- 天气设置：设置城市、推送时间、开关
- 汇率推送：开关 + 设置推送时间
- 新闻推送：开关 + 设置推送时间
- 广告设置：文字、图片、按钮广告
- 活跃排行：查看群成员发言排名

注意：设置城市和时间时，机器人会私聊管理员确认输入

---

## 六、会员系统

### 会员套餐
| 套餐 | 积分兑换 | USDT | Stars |
|------|---------|------|-------|
| 1天体验 | 20积分 | 0.5 USDT | 15 ⭐ |
| 7天新星 | 100积分 | 1.5 USDT | 50 ⭐ |
| 30天钻石 | 300积分 | 3 USDT | 100 ⭐ |
| 90天至尊 | 800积分 | 8 USDT | 250 ⭐ |
| 365天王者 | 2500积分 | 20 USDT | 800 ⭐ |
| 永久传奇 | 5000积分 | 50 USDT | 1500 ⭐ |

### 会员称号
| 称号 | 图标 |
|------|------|
| 新星会员 | 🌟 |
| 钻石会员 | 💎 |
| 至尊会员 | 🔥 |
| 王者会员 | 👑 |
| 传奇永久会员 | 🏆✨ |

### 会员特权
- 签到积分双倍（10→20）
- 专属荣耀称号标识
- 签到界面专属显示
- 排行榜专属标识

---

## 七、管理员后台

私聊机器人发送 /admin 进入后台：

| 功能 | 说明 |
|------|------|
| 查看所有群组 | 查看已注册群组列表 |
| 添加管理员 | 添加机器人管理员 |
| 删除管理员 | 删除机器人管理员 |
| 管理员列表 | 查看所有管理员 |
| 生成激活码 | 生成1/7/30/90/365/永久激活码 |
| 手动激活会员 | 根据用户ID手动开通会员 |
| 查看激活码 | 查看未使用激活码 |

---

## 八、更新代码

1. 修改对应文件
2. 宝塔 → 进程守护管理器 → telegrambot → 重启

---

## 九、支持的中文城市

### 马来西亚
吉隆坡、槟城、新山、亚庇、古晋、怡保、马六甲、哥打巴鲁、芙蓉、八打灵、莎阿南、蒲种、万挠

### 中国
北京、上海、广州、深圳、香港、成都、重庆、西安、武汉、杭州、南京、天津

### 其他
新加坡、曼谷、雅加达、东京、首尔、台北、澳门

其他城市请使用英文名称，如：Kuala Lumpur、Singapore 等

---

## 十、常见问题

**机器人没反应？**
- 检查守护进程是否运行中
- 重新设置 Webhook
- 查看守护进程错误日志

**定时推送重复发送？**
- 确保守护进程只有1个worker（-w 1）
- 检查是否有多个守护进程在运行

**天气找不到城市？**
- 使用英文城市名或支持的中文城市名
- 参考上方支持的中文城市列表

**设置推送时间没反应？**
- 点击设置后机器人会私聊你
- 在私聊里发送时间格式：HH:MM（如07:30）

**Webhook 设置失败？**
- 确保8443端口已开放
- 确保SSL证书文件存在
- 手动运行curl命令重新设置
