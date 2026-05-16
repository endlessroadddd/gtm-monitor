# Telegram Bot 配置
BOT_TOKEN = "8253280066:AAHwEex3vcCctO0ONlUVNW3XVYvHtWnCagw"
CHAT_ID = None  # 首次运行会自动捕获，或手动填入

# 监控目标
TARGETS = [
    {
        "name": "April Dunford",
        "keywords": ["April Dunford", "positioning", "Obviously Awesome"],
        "rss": [
            "https://aprildunford.com/feed/",
        ],
        "twitter": "aprildunford",
    },
    {
        "name": "Chris Walker",
        "keywords": ["Chris Walker", "Refine Labs", "demand gen", "dark social"],
        "rss": [
            "https://www.refinelabs.com/blog/rss.xml",
        ],
        "twitter": "christopherjwalker",
    },
    {
        "name": "Kyle Poyar",
        "keywords": ["Kyle Poyar", "Growth Unhinged", "SaaS pricing"],
        "rss": [
            "https://kylepoyar.substack.com/feed",
        ],
        "twitter": "kylepoyar",
    },
    {
        "name": "Elena Verna",
        "keywords": ["Elena Verna", "PLG", "product-led growth"],
        "rss": [],
        "twitter": "elenaaverna",
    },
    {
        "name": "Dave Gerhardt",
        "keywords": ["Dave Gerhardt", "Exit Five", "B2B marketing"],
        "rss": [
            "https://exitfive.substack.com/feed",
        ],
        "twitter": "davegerhardt",
    },
    {
        "name": "Jason Lemkin",
        "keywords": ["Jason Lemkin", "SaaStr"],
        "rss": [
            "https://www.saastr.com/feed/",
        ],
        "twitter": "jasonlk",
    },
    {
        "name": "Harry Stebbings",
        "keywords": ["Harry Stebbings", "20VC", "Twenty Minute VC"],
        "rss": [
            "https://feeds.transistor.fm/the-twenty-minute-vc",
        ],
        "twitter": "HarryStebbings",
    },
]

# 检查间隔（秒）
CHECK_INTERVAL = 3600  # 每小时检查一次

# 数据文件
SEEN_FILE = "seen_urls.json"
CHAT_ID_FILE = "chat_id.txt"
