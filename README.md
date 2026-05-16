# GTM Expert Monitor

AI 监控 GTM（Go-To-Market）领域顶级专家的最新动态，自动推送到 Telegram。

## 监控目标

| 专家 | 擅长方向 | 数据源 |
|------|----------|--------|
| April Dunford | 产品定位、Positioning | RSS + Web |
| Chris Walker | B2B Demand Gen、Dark Social | RSS + Web |
| Kyle Poyar | SaaS 定价、PLG、Growth | RSS + Web |
| Elena Verna | Product-Led Growth | Web |
| Dave Gerhardt | B2B 品牌营销、Exit Five | RSS + Web |
| Jason Lemkin | SaaS 增长、SaaStr | RSS + Web |
| Harry Stebbings | VC、20VC 播客 | RSS + Web |

## 快速开始

### 1. 创建 Telegram Bot

1. Telegram 搜索 `@BotFather`
2. 发送 `/newbot`，获取 Bot Token
3. 给 bot 发 `/start`

### 2. 配置

编辑 `monitor.py`，填入你的 Bot Token 和 Chat ID：

```python
BOT_TOKEN = "your-bot-token-here"
```

Chat ID 会自动捕获，或手动写入 `chat_id.txt`。

### 3. 运行

```bash
# 单次检查
python3 monitor.py --once

# 持续监控（每小时检查一次）
python3 monitor.py

# 快速模式（每5分钟）
python3 monitor.py --fast
```

## 数据源

- **RSS**: Substack、WordPress blog、播客 feed
- **Google News RSS**: 全网搜索相关讨论
- **X/Twitter**: 通过 Nitter RSS 抓取推文

## 文件结构

```
gtm-monitor/
├── monitor.py       # 主程序
├── config.py        # 配置文件
├── seen_urls.json   # 已推送 URL 记录（自动去重）
├── chat_id.txt      # Telegram Chat ID（自动捕获）
├── .gitignore
└── README.md
```
