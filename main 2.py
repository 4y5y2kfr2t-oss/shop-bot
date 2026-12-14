import telebot
from telebot import types
import json
import os
import re
import secrets
import threading
import time
from datetime import datetime

# ==================== 配置（只需要改这里） ====================
BOT_TOKEN = os.getenv("BOT_TOKEN", "你的BotToken")          # 从 @BotFather 获取

ADMINS = [
    "@xiaous888",
    "@YunduoVape",
    "@hanruotian"
]

USDT_ADDRESS = "TAHsA7jRc7NvN3Bx5zUYAwDDMW88888888"

# 订单通知群 Chat ID（负数，如 -1001234567890）
# 获取方法：把机器人拉进群，在群里发 /chatid
NOTIFY_CHAT_ID = "-5511284891"  # 默认发单群

# 可选：不同仓库发到不同群。填写后优先使用这里，未填写的仓库仍发到 NOTIFY_CHAT_ID。
WAREHOUSE_GROUP_IDS = {
    # "宾利仓库": "-1001234567890",
    # "小野仓": "-1001234567891",
}

PAYMENT_TIP = (
    "💵 推荐使用 USDT 结账（当天汇率）\n\n"
    f"`{USDT_ADDRESS}`\n\n"
    "点击地址即可复制\n"
    "四舍五入精确到小数点后一位\n"
    "例如：3.1415 → 付款 3.1\n\n"
    "⚠️ 请核对：\n"
    "前四位：TAHs\n"
    "尾端：88888888\n"
    "地址永不变，手续费自理"
)

# ==================== 初始化 ====================
bot = telebot.TeleBot(BOT_TOKEN)
user_data = {}
BALANCE_FILE = "balances.json"
ORDERS_FILE = "orders.json"

# ==================== 积分系统 ====================
def load_balances():
    if os.path.exists(BALANCE_FILE):
        with open(BALANCE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_balances(data):
    with open(BALANCE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def get_balance(uid):
    balances = load_balances()
    return balances.get(str(uid), 0.0)

def change_balance(uid, amount):
    balances = load_balances()
    uid = str(uid)
    balances[uid] = round(balances.get(uid, 0.0) + amount, 1)
    save_balances(balances)
    return balances[uid]

# ==================== 订单保存 ====================
def load_orders():
    if os.path.exists(ORDERS_FILE):
        with open(ORDERS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_order(order_data):
    orders = load_orders()
    orders.append(order_data)
    with open(ORDERS_FILE, "w", encoding="utf-8") as f:
        json.dump(orders, f, ensure_ascii=False, indent=2)

# ==================== 仓库数据 ====================
WAREHOUSES = {
    "宾利仓库": {
        "express": "中通8",
        "products": {
            "高维": 67, "鸭嘴": 50, "鸭X": 51, "冰熊": 55, "板砖": 60,
            "冰爆": 67, "比熊": 50, "小野": 55, "星空": 80, "坦克": 55,
            "菘a38": 58, "菘a66": 60, "卡比龙": 63, "巴博": 110
        },
        "ban": ["海南", "新疆", "西藏", "北京", "河北", "内蒙古自治区鄂尔多斯市"],
        "remote": {},
        "pack_limit": 5,
        "note": "结u原价，扫码1.04手续费"
    },
    "小野仓": {
        "express": "圆通10",
        "products": {
            "崧A38": 58, "崧A29": 63, "崧A66": 66, "崧A01B": 45,
            "一代板砖": 58, "鸭嘴兽": 53, "二代板砖": 58, "鸭嘴x": 53,
            "悦刻板砖2w": 77, "冰爆12k": 66, "高维": 66, "柚子独角兽": 50,
            "冰熊冰钻": 64, "冰熊2万": 58
        },
        "ban": ["西藏", "厦门", "山东省淄博市", "河北秦皇岛", "上海", "北京", "内蒙古", "新疆", "海南"],
        "remote": {"辽宁": 20, "甘肃": 20, "黑龙江": 20, "吉林": 20, "青海": 20, "新疆": 20, "西藏": 20},
        "pack_limit": 10,
        "note": "此仓所有产品只包正品，质量问题无售后，介意勿下\n结u原价，扫码1.04手续费"
    },
    "明星仓": {
        "express": "顺丰10",
        "products": {
            "relxGA4": 53, "relx小彩条": 63, "relx1.0大板砖": 55, "relx2.0大板砖": 83,
            "relx ACE": 85, "relx 1.0套装": 78, "relx 3.0套装": 110, "relx 3代积木杆": 73,
            "relx 3.5蛋": 78, "relx 2.2蛋": 75, "relx能量盒杆子": 85, "relx能量盒蛋": 63,
            "relx 三颗装": 63, "relx 单颗": 33, "relx plus杆": 170,
            "鸭嘴兽": 47, "鸭嘴兽X": 53, "高维1.8": 65, "莱爆3.0": 66,
            "冰熊2w": 66, "冰爆1.2w": 77, "A38": 60, "A66": 63,
            "yooz蛋": 19, "刻米杆": 35, "6p": 21
        },
        "ban": ["深圳", "新疆", "西藏"],
        "remote": {"辽宁": 20, "甘肃": 20, "宁夏": 20, "吉林": 20, "黑龙江": 20, "青海": 20},
        "pack_limit": 10,
        "note": "结u原价，扫码1.04手续费"
    },
    "财神仓": {
        "express": "韵达8",
        "products": {
            "柚子板砖": 65, "崧a38": 59, "雪茄大板砖": 67, "冰爆12000口": 70,
            "冰熊传奇10k": 51, "冰熊20000口": 70, "鸭嘴2代": 60, "独角兽": 61,
            "小火箭": 57, "悦刻ACE 30k": 95, "悦刻积木3.5口": 80, "正品高维1.8口": 70,
            "正品比熊SOLO": 59, "悦刻板砖": 85, "冰熊弹6.0S": 21, "冰熊弹6pIus": 21,
            "Gowif高维弹": 19, "悦刻外贸弹": 30
        },
        "ban": ["北京", "海南", "新疆", "西藏", "深圳"],
        "remote": {},
        "pack_limit": 20,
        "note": "结u原价，扫码1.04手续费"
    },
    "雪茄仓": {
        "express": "顺丰10",
        "products": {
            "A38": 53, "X鸭嘴": 53, "鸭嘴": 53, "板砖": 63, "新板砖": 63,
            "冰爆": 65, "米鹿": 58, "高维": 61, "冰熊传奇": 55, "冰熊两万": 61,
            "冰熊2.8万": 65, "柚子乐高": 43, "冰熊12K": 57, "柚子独角兽": 59,
            "柚子六代蛋": 21, "冰熊6.0puls蛋": 21, "bubb巴博": 130,
            "雪加积木": 58, "雪茄积木蛋": 43, "正品悦刻海外杆6puls": 198
        },
        "ban": ["海南", "新疆", "宁夏"],
        "remote": {},
        "pack_limit": 10,
        "note": "结u原价，扫码1.04手续费"
    },
    "果园仓": {
        "express": "韵达7",
        "products": {
            "a29": 62, "米鹿": 29, "乐高": 29, "冰爆": 63, "板砖": 58,
            "老鸭嘴": 45, "悦克积木蛋": 38, "悦克积木套": 50, "小野双吸": 60,
            "冰熊两万口": 45, "冰熊12k": 45, "巴博三代蛋": 69, "巴博三代杆": 59,
            "冰熊6P": 21
        },
        "ban": ["海南", "新疆", "西藏"],
        "remote": {},
        "pack_limit": 5,
        "note": "结u原价，扫码1.04手续费"
    },
    "哈夫克仓": {
        "express": "顺丰10",
        "products": {
            "A29": 61, "大板砖": 60, "鸭嘴": 50, "冰熊两万": 60, "冰熊12K": 57,
            "巴博": 120, "积木套装": 55, "积木蛋": 40
        },
        "ban": ["海南", "新疆", "宁夏"],
        "remote": {},
        "pack_limit": 10,
        "note": "结u原价，扫码1.04手续费"
    },
    "轩尼诗仓": {
        "express": "韵达8",
        "products": {
            "小火箭": 50, "冰熊20k": 53, "冰熊28k": 60, "冰爆1.2w": 62,
            "崧A29": 56, "崧A38": 52, "崧A55": 56, "崧盒（新版）": 44,
            "麋鹿": 38, "雪茄鸭嘴兽": 42, "悦刻Ace": 80, "悦刻彩条": 53,
            "悦刻Maxgo": 38, "柚子独角兽": 49, "小野外星人": 50, "乐米": 53,
            "莱米爆": 54, "鸭嘴X": 50, "悦刻ace杆子": 100, "悦刻Ace蛋": 60,
            "雪茄大板砖二代": 53
        },
        "ban": ["海南", "新疆", "西藏", "深圳"],
        "remote": {"内蒙古": 18, "青海": 18, "甘肃": 18, "宁夏": 18},
        "pack_limit": 5,
        "note": "结u原价，扫码1.04手续费\n（ace杆 买5蛋送一杆）"
    },
    "极端仓": {
        "express": "顺丰11",
        "products": {
            "冰爆": 65, "板砖": 63, "高维": 65, "米粒": 32, "VTV爆": 53,
            "悦刻12000": 56, "悦刻16000杆": 75, "悦刻板砖两万口": 75,
            "冰熊两万口": 58, "悦刻单颗": 31, "小S通配单颗": 16
        },
        "ban": ["安徽", "山东", "海南"],
        "remote": {},
        "pack_limit": 5,
        "note": "结u原价，扫码1.04手续费"
    },
    "A6仓": {
        "express": "顺丰10",
        "products": {
            "冰爆": 68, "高维": 70, "PP爆": 55, "崧A55": 63, "悦刻ACE": 90,
            "冰熊2W": 61, "冰熊冰钻": 65, "小野3w": 73, "柚子板砖": 65,
            "VTV爆": 47, "崧A38": 55, "鸭嘴兽": 53, "鸭嘴兽X": 55,
            "柚子独角兽": 56, "雪加板砖二代": 65, "雪茄板砖一代": 63,
            "莱米小胖丁": 81, "悦刻Lumi": 78, "悦刻ACE弹": 65, "悦刻ACE杆": 120,
            "冰熊6P": 22, "UFO": 31, "悦刻单颗": 31, "冰熊通用杆": 40,
            "悦刻PLUS杆": 155
        },
        "ban": ["周口市", "宁波市", "海南", "内蒙古", "宁夏", "新疆", "西藏"],
        "remote": {},
        "pack_limit": 5,
        "note": "结u原价，扫码1.04手续费"
    },
    "香蕉仓": {
        "express": "京东10",
        "products": {
            "鸭嘴兽": 55, "冰爆": 85, "莱爆": 65, "大板砖": 70,
            "冰熊2w": 65, "冰熊传奇": 53, "悦刻蛋": 31, "冰熊6.0s": 23,
            "冰熊6.0puls": 24
        },
        "ban": [],
        "remote": {"新疆": 25, "西藏": 25, "内蒙古": 25},
        "pack_limit": 10,
        "note": "结u原价，扫码1.04手续费"
    },
    "吉仓": {
        "express": "京东10",
        "products": {
            "克罗心": 125, "牛头板砖": 30, "徕鸭": 33, "崧A66": 65, "崧A38": 56,
            "鸭嘴兽": 53, "鸭嘴兽X": 53, "小野双吸": 65, "冰熊2W": 60,
            "徕米冰爆": 60, "冰爆1.2": 64, "冰爆4000": 42, "徕米大冰盒": 77,
            "雪加板砖2W": 62, "YOOZ独角兽": 53, "悦刻积木弹": 45, "悦刻5w": 87,
            "悦刻lumi": 70, "雪加板砖": 60, "GOLEX双吸": 57, "悦刻三颗": 50,
            "悦刻单颗": 26, "悦刻GA": 50, "冰熊mini杆": 33, "悦刻plus杆": 185,
            "悦刻革调": 195
        },
        "ban": ["山东", "安徽", "新疆", "西藏"],
        "remote": {},
        "pack_limit": 6,
        "note": "结u原价，扫码1.04手续费"
    },
    "沃尔玛仓": {
        "express": "京东8",
        "products": {
            "冰熊杆": 32, "卡比龙": 79, "冰爆": 84, "独角兽": 54, "鸭嘴X": 54,
            "新板砖": 62, "A38": 59, "A66": 64, "A01B": 38, "A29": 63,
            "鸭嘴": 56, "板砖": 62, "牛头": 53, "Lumi": 66, "ACE": 91,
            "雪茄积木套装": 40, "雪茄积木蛋": 48, "阿尔法赫蛋": 40, "阿尔法赫换弹": 77,
            "悦刻单颗": 32, "柚子单颗": 23, "duck积木": 39, "高维": 65,
            "零度积木蛋": 40, "悦刻12K彩条": 57, "悦刻Maxgo": 50, "克罗心": 117,
            "悦刻通用杆子": 35, "雪茄ACE杆": 130, "雪茄ACE蛋": 44,
            "悦刻一代积木杆": 57, "悦刻GA8000": 57, "悦刻积木2.5": 70,
            "悦刻五万": 87, "雪茄ufo": 31, "崧蛋": 40, "崧杆": 77
        },
        "ban": ["济南", "山东", "安徽", "海南", "新疆", "西藏", "南平"],
        "remote": {"内蒙": 15, "青海": 15, "宁夏": 15, "黑龙江": 15, "吉林": 15},
        "pack_limit": 10,
        "note": "结u原价，扫码1.04手续费"
    },
    "青玄仓": {
        "express": "京东10",
        "products": {
            "悦刻Pro杆": 165, "悦刻ACE": 88, "悦刻大板砖": 80, "悦刻LUMI": 73,
            "冰爆12000": 67, "高维": 65, "悦刻积木杆3.0": 82, "悦刻透明积木弹": 75,
            "悦刻能量匣杆": 70, "悦刻能量匣弹": 55, "雪茄大板砖": 63, "雪茄新版板砖": 63,
            "比熊SOLO": 58, "鸭嘴兽X": 68, "鸭嘴兽": 54, "雪茄UFO": 30,
            "高维七代杆": 36, "高维七代弹": 19
        },
        "ban": ["山东", "安徽", "海南", "西藏", "呼和浩特", "新疆"],
        "remote": {"内蒙": 12, "吉林": 12, "宁夏": 12, "甘肃": 12, "青海": 12, "黑龙江": 12},
        "pack_limit": 7,
        "note": "结u原价，扫码1.04手续费"
    },
    "韩品实拍": {
        "express": "普快8 / 顺丰18",
        "products": {
            "炫彩一代": 166, "炫彩二三代套装": 180, "炫彩一体机": 175,
            "炫彩二三代替换蛋": 100, "炫彩四蛋一机": 416, "炫彩五蛋": 396,
            "炫彩四代机器": 366, "巴博四代油": 125, "炫彩四代空仓": 65,
            "冰神elf duke": 175, "冰神pro": 180, "冰王一代": 170,
            "elf冰王二代积木套装": 170, "elf冰王二代积木弹": 116,
            "0.98尼马龙克罗心": 180, "jujubar": 185, "0尼爱心包": 180,
            "香水包": 146, "巴博细支": 75, "阿童木": 205, "solobar": 180,
            "韩版鸭嘴兽": 85, "韩版菘鸭": 120,
            "iqos一体机": 360, "iqos侧开": 469, "iqos翻盖": 650
        },
        "ban": ["北京", "西藏", "深圳", "成都", "河北"],
        "remote": {},
        "pack_limit": 5,
        "note": "不备注要顺丰默认发普快\n结u原价，扫码1.04手续费"
    },
    "老黑精工": {
        "express": "圆通6",
        "products": {
            "外贸": 21, "ub": 20, "cf6代": 21, "5代": 29, "6代": 33,
            "黑条": 18, "鸭嘴": 24, "高维": 38, "冰爆": 28
        },
        "ban": ["北京", "海南", "新疆", "西藏", "上海", "甘肃省金昌市"],
        "remote": {"新疆": 25, "西藏": 25, "青海": 25},
        "pack_limit": 10,
        "note": "结u原价，扫码1.04手续费"
    },
    "老白精工": {
        "express": "圆通8",
        "products": {
            "7ml 小黑条": 27, "终章鸭嘴": 33, "PUA冰爆": 35, "蓝屏 ice冰爆": 34,
            "新款冰雹": 35, "黑条三代": 38, "复刻巴博": 58, "正品维基": 40,
            "9e冰条": 20, "冰神": 45, "高维": 41, "香水包": 50, "独角兽": 41,
            "雪茄板砖": 43, "正品克莱尔": 60, "冰熊 2W": 45, "巴博三代弹": 45,
            "巴博三代底座": 65, "OM 弹": 18, "五代ub": 25, "外贸六代": 28,
            "cf六代": 28, "冰熊六代": 28, "马里奥": 33, "砖石冰熊": 33,
            "高精 song": 33, "冰熊 2.5": 35, "五代全码杆": 35, "艺术家": 41,
            "六代无logo杆": 41, "六代 pro 杆": 47, "六代 puls 杆": 70,
            "七代格调杆": 60
        },
        "ban": ["新疆", "西藏", "北京", "上海", "海南"],
        "remote": {"海南": 25},
        "pack_limit": 10,
        "note": "结u原价，扫码1.04手续费"
    },
    "老灰精工": {
        "express": "包邮",
        "products": {
            "黑条": 22, "冰爆": 32, "大板砖": 45, "思摩尔鸭嘴": 30,
            "巴博炫彩": 55, "原油高维（带防伪）": 45, "阿尔法1.5调冰": 63,
            "UB": 19, "外贸3颗": 25, "马里奥6代": 30,
            "6代plus套盒logo": 46, "艺术家（套盒带logo）": 58,
            "艺术家二代显频": 38, "7代皮革显频杆": 53
        },
        "ban": [],
        "remote": {
            "新疆": 15, "内蒙": 15, "西藏": 15,
            "宁夏": 10, "青海": 10, "甘肃": 10, "海南": 5
        },
        "pack_limit": 10,
        "note": "包邮，坏一补一（补邮费）\n结u原价，扫码1.04手续费"
    },
    "A7仓": {
        "express": "京东10",
        "products": {
            "冰爆": 65, "冰爆4k": 40, "鸭嘴": 51, "A55": 61, "悦客板砖": 72,
            "大板砖": 45, "冰钻": 68, "冰熊2w": 59, "柚子板砖": 57, "A38": 59
        },
        "ban": ["新疆", "西藏", "内蒙古", "海南"],
        "remote": {"山东": 18, "安徽": 18, "黑龙江": 18, "吉林": 18, "宁夏": 18, "青海": 18},
        "pack_limit": 6,
        "note": "结u原价，扫码1.04手续费"
    },
    "A8仓": {
        "express": "韵达10",
        "products": {
            "悦刻板砖2W": 79, "悦刻ACE": 85, "悦刻小彩条": 57, "冰熊2万": 59,
            "悦刻4000": 35, "悦刻积木杆": 78, "悦刻七代杆子": 150, "牛头板砖": 40,
            "SONG/A38": 56, "YOOZV3杆子": 40, "YOOZ独角兽": 55, "雪茄鸭嘴兽": 51,
            "鸭嘴兽X": 51, "徕爆": 60, "徠鸭": 35, "小野双响炮": 68,
            "俄DUKE": 160, "韩冰雹": 63, "韩版克罗心": 145, "baGolex": 60,
            "莱米冰盒": 80, "Holo甜甜圈": 83, "悦刻蛋": 28, "UFO弹": 26,
            "YOOZ单颗弹": 20, "YOOZ双颗弹": 44, "冰熊6S蛋": 21, "小野V7弹": 30,
            "悦刻积木弹3.5（透明）": 73, "悦刻积木弹3.5": 71, "马来悦刻积木弹": 43
        },
        "ban": ["新疆", "西藏", "海南", "呼和浩特"],
        "remote": {},
        "pack_limit": 10,
        "note": "结u原价，扫码1.04手续费"
    }
}

ACTIVITIES = {
    "宾利仓活动": "老款冰爆 168三支随机口味（不换不退，保正）",
    "雪茄仓活动": "120随机三只鸭嘴兽，顺丰包邮",
    "吉仓活动": "来鸭盲盒148五个 / 冰爆盲盒118三个",
    "A7仓活动": "悦客ACE弹买五送一杆\n大板砖活动40一支\n鸭嘴限定口味（手打柠檬茶/柠檬青柠）30一支（无售后）\n爆4k：45买三送一 / 40买五送一",
    "A8仓活动": "除鸭嘴兽外，其他任意一次性满4支送RELX GA4000（可叠加）\nYOOZ双颗弹满三盒送一支杆子"
}


# ==================== 快捷下单配置 ====================
PENDING_TTL_SECONDS = 30 * 60
pending_orders = {}
pending_lock = threading.Lock()

ORDER_TEMPLATE = (
    "姓名 电话\n"
    "详细地址\n"
    "产品名称\n"
    "产品数量\n"
    "仓库"
)

ORDER_EXAMPLE = (
    "王138****1888\n"
    "广东省茂名市信宜市育才路碧桂园小区门口\n"
    "高维\n"
    "2\n"
    "宾利仓库"
)

# ==================== 数据读写 ====================
def load_balances():
    if os.path.exists(BALANCE_FILE):
        try:
            with open(BALANCE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return {}
    return {}


def save_balances(data):
    with open(BALANCE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_balance(uid):
    return load_balances().get(str(uid), 0.0)


def change_balance(uid, amount):
    balances = load_balances()
    uid = str(uid)
    balances[uid] = round(balances.get(uid, 0.0) + amount, 1)
    save_balances(balances)
    return balances[uid]


def load_orders():
    if os.path.exists(ORDERS_FILE):
        try:
            with open(ORDERS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return []
    return []


def save_order(order_data):
    orders = load_orders()
    orders.append(order_data)
    with open(ORDERS_FILE, "w", encoding="utf-8") as f:
        json.dump(orders, f, ensure_ascii=False, indent=2)


# ==================== 仓库与商品工具 ====================
def normalize_text(value):
    return re.sub(r"\s+", "", str(value or "")).lower()


def resolve_warehouse(value):
    target = normalize_text(value)
    if not target:
        return None
    for name in WAREHOUSES:
        if normalize_text(name) == target:
            return name
    for name in WAREHOUSES:
        short = normalize_text(name.replace("仓库", "仓"))
        if target in {normalize_text(name), short}:
            return name
    return None


def resolve_product(warehouse, product_name):
    products = WAREHOUSES.get(warehouse, {}).get("products", {})
    target = normalize_text(product_name)
    if not target:
        return None
    for name, price in products.items():
        if normalize_text(name) == target:
            return name, price
    for name, price in products.items():
        if target and target in normalize_text(name):
            return name, price
    return None


def find_product_warehouses(product_name):
    matches = []
    for warehouse in WAREHOUSES:
        resolved = resolve_product(warehouse, product_name)
        if resolved:
            matches.append((warehouse, resolved[0], resolved[1]))
    return matches


def check_ban(warehouse, address):
    for ban in WAREHOUSES[warehouse].get("ban", []):
        if ban in address:
            return True, ban
    return False, None


def calc_remote_fee(warehouse, address):
    for area, fee in WAREHOUSES[warehouse].get("remote", {}).items():
        if area in address:
            return fee
    return 0


def is_admin(user):
    username = (user.username or "").lstrip("@").lower()
    return username in {admin.lstrip("@").lower() for admin in ADMINS}


def group_for_warehouse(warehouse):
    return WAREHOUSE_GROUP_IDS.get(warehouse) or NOTIFY_CHAT_ID


def send_group_message(chat_id, text):
    if not chat_id:
        raise ValueError("未配置通知群 Chat ID")
    return bot.send_message(chat_id, text)


def cleanup_pending():
    now = time.time()
    expired = [
        token for token, item in list(pending_orders.items())
        if now - item.get("created_at", now) > PENDING_TTL_SECONDS
    ]
    for token in expired:
        pending_orders.pop(token, None)


# ==================== 文本订单解析 ====================
def parse_order_text(text):
    raw = (text or "").strip().replace("\r\n", "\n")
    lines = [line.strip() for line in raw.split("\n") if line.strip()]
    if len(lines) < 4:
        raise ValueError("格式不完整，请按照 5 行模板发送。")

    first = lines[0]
    match = re.match(r"^(.+?)\s*(\d[\d\s*\-]{5,}\d)$", first)
    if not match:
        raise ValueError("第一行格式应为：姓名 电话，例如 王138****1888")
    name, phone = match.group(1).strip(), match.group(2).strip()
    address = lines[1]

    warehouse_hint = None
    possible_warehouse = resolve_warehouse(lines[-1])
    if possible_warehouse:
        warehouse_hint = possible_warehouse
        lines = lines[:-1]

    product_lines = lines[2:]
    if len(product_lines) == 1:
        product_match = re.match(r"^(.*?)\s*[x×*]?\s*(\d+)\s*(?:支|盒|个|套)?$", product_lines[0], re.I)
        if not product_match:
            raise ValueError("产品行格式应为：产品名称 数量，例如 高维 2")
        product_name = product_match.group(1).strip()
        quantity = int(product_match.group(2))
    elif len(product_lines) == 2:
        product_name = product_lines[0].strip()
        qty_match = re.match(r"^(\d+)\s*(?:支|盒|个|套)?$", product_lines[1])
        if not qty_match:
            raise ValueError("产品数量应为数字，例如 2")
        quantity = int(qty_match.group(1))
    else:
        raise ValueError("目前每次支持一个产品，请把产品名称和数量分成两行。")

    if not product_name:
        raise ValueError("产品名称不能为空。")
    if quantity <= 0 or quantity > 999:
        raise ValueError("产品数量应在 1 到 999 之间。")

    return {
        "name": name,
        "phone": phone,
        "name_phone": first,
        "address": address,
        "product_name": product_name,
        "quantity": quantity,
        "warehouse_hint": warehouse_hint,
    }


# ==================== 订单金额与文案 ====================
def calculate_order(parsed, warehouse):
    resolved = resolve_product(warehouse, parsed["product_name"])
    if not resolved:
        raise ValueError(f"【{warehouse}】没有找到产品【{parsed['product_name']}】。")
    product_name, unit_price = resolved
    quantity = parsed["quantity"]
    banned, ban_area = check_ban(warehouse, parsed["address"])
    if banned:
        raise ValueError(f"【{warehouse}】禁发【{ban_area}】，请更换仓库。")
    remote_fee = calc_remote_fee(warehouse, parsed["address"])
    goods_total = unit_price * quantity
    total = goods_total + remote_fee
    pack_limit = WAREHOUSES[warehouse].get("pack_limit", 0)
    pack_tip = ""
    if pack_limit and quantity > pack_limit:
        packs = (quantity + pack_limit - 1) // pack_limit
        pack_tip = f"\n提示：超过{pack_limit}支限制，建议分{packs}包发出"
    return {
        "warehouse": warehouse,
        "product_name": product_name,
        "unit_price": unit_price,
        "quantity": quantity,
        "goods_total": goods_total,
        "remote_fee": remote_fee,
        "total": total,
        "pack_tip": pack_tip,
    }


def build_order_text(parsed, calc, user, order_id):
    warehouse = calc["warehouse"]
    info = WAREHOUSES[warehouse]
    username = f"@{user.username}" if user.username else "无用户名"
    return (
        f"📦 新订单 {order_id}\n"
        f"{'─' * 22}\n"
        f"{parsed.get('name_phone', parsed['name'] + ' ' + parsed['phone'])}\n"
        f"{parsed['address']}\n"
        f"{calc['product_name']}\n"
        f"{calc['quantity']}\n"
        f"{warehouse}\n"
        f"{'─' * 22}\n"
        f"单价：¥{calc['unit_price']}\n"
        f"商品合计：¥{calc['goods_total']}\n"
        f"偏远运费：¥{calc['remote_fee']}\n"
        f"应付总额：¥{calc['total']}\n"
        f"快递：{info.get('express', '')}\n"
        f"客户：{username}（ID：{user.id}）\n"
        f"时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        f"{calc['pack_tip']}\n"
        f"{'─' * 22}\n"
        f"{info.get('note', '')}"
    )


def submit_fast_order(token, warehouse, user):
    with pending_lock:
        pending = pending_orders.get(token)
        if not pending or pending.get("status") != "waiting":
            raise ValueError("订单已处理或已过期，请重新发送下单格式。")
        if pending.get("user_id") != user.id:
            raise ValueError("只能由本人提交该订单。")
        pending["status"] = "processing"

    try:
        calc = calculate_order(pending["parsed"], warehouse)
        order_id = datetime.now().strftime("%Y%m%d%H%M%S") + secrets.token_hex(2).upper()
        order_text = build_order_text(pending["parsed"], calc, user, order_id)
        group_id = group_for_warehouse(warehouse)
        send_group_message(group_id, order_text)

        order_data = {
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "order_id": order_id,
            "user_id": user.id,
            "username": user.username or "",
            "warehouse": warehouse,
            "product": calc["product_name"],
            "quantity": calc["quantity"],
            "amount": calc["total"],
            "pay_method": "USDT转账",
            "status": "待支付",
            "order_text": order_text,
        }
        save_order(order_data)
        with pending_lock:
            pending["status"] = "sent"
            pending["order_id"] = order_id
            pending["group_id"] = group_id
        return {
            "order_id": order_id,
            "order_text": order_text,
            "group_id": group_id,
            "total": calc["total"],
            "warehouse": warehouse,
        }
    except Exception:
        with pending_lock:
            if pending.get("status") == "processing":
                pending["status"] = "waiting"
        raise


# ==================== 菜单与提示 ====================
def start_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    markup.add("📝 下单格式", "📦 仓库列表", "💰 我的积分", "🔥 当前活动")
    return markup


def warehouse_keyboard(token, matches):
    markup = types.InlineKeyboardMarkup(row_width=2)
    buttons = []
    for index, (warehouse, product_name, price) in enumerate(matches):
        buttons.append(types.InlineKeyboardButton(
            f"{warehouse}｜¥{price}",
            callback_data=f"fast_wh:{token}:{index}",
        ))
    markup.add(*buttons)
    return markup


def send_start_message(chat_id):
    bot.send_message(
        chat_id,
        "✅ 快捷下单已开启\n\n"
        "直接按下面格式发送，仓库填写后会自动发到群里：\n\n"
        f"{ORDER_TEMPLATE}\n\n"
        "示例：\n"
        f"{ORDER_EXAMPLE}\n\n"
        "仓库也可以不写，发送后点击仓库按钮即可。",
        reply_markup=start_keyboard(),
    )


def send_order_to_user(message, parsed):
    token = secrets.token_hex(6)
    matches = find_product_warehouses(parsed["product_name"])
    if not matches:
        bot.reply_to(message, f"❌ 没有找到产品【{parsed['product_name']}】，请检查名称后重试。")
        return

    warehouse = parsed.get("warehouse_hint")
    if warehouse:
        if not resolve_product(warehouse, parsed["product_name"]):
            available = "、".join(item[0] for item in matches)
            bot.reply_to(
                message,
                f"❌ 【{warehouse}】没有【{parsed['product_name']}】。\n"
                f"该产品可用仓库：{available}\n\n"
                "请把仓库改成上述其中一个，或删掉仓库行后重新发送。",
            )
            return
        with pending_lock:
            pending_orders[token] = {
                "parsed": parsed,
                "user_id": message.from_user.id,
                "created_at": time.time(),
                "status": "waiting",
            }
        try:
            result = submit_fast_order(token, warehouse, message.from_user)
        except ValueError as exc:
            bot.reply_to(message, f"❌ {exc}")
            return
        except Exception as exc:
            print(f"快捷下单失败: {exc}")
            bot.reply_to(message, "❌ 订单发送失败，请联系客服或稍后重试。")
            return

        bot.reply_to(
            message,
            f"✅ 订单已直接发送到【{warehouse}】\n"
            f"订单号：{result['order_id']}\n"
            f"应付金额：¥{result['total']}\n\n"
            "请按以下信息支付，付款后把截图发给机器人：\n\n"
            f"{PAYMENT_TIP}",
            parse_mode="Markdown",
        )
        return

    with pending_lock:
        pending_orders[token] = {
            "parsed": parsed,
            "user_id": message.from_user.id,
            "created_at": time.time(),
            "status": "waiting",
        }
    preview = (
        "✅ 已识别订单，请选择仓库：\n\n"
        f"{parsed.get('name_phone', parsed['name'] + ' ' + parsed['phone'])}\n"
        f"{parsed['address']}\n"
        f"{parsed['product_name']} × {parsed['quantity']}\n\n"
        "点击下方仓库后，订单会直接发到群里。"
    )
    bot.reply_to(message, preview, reply_markup=warehouse_keyboard(token, matches))


# ==================== 命令 ====================
@bot.message_handler(commands=["start", "help", "order"])
def start(message):
    send_start_message(message.chat.id)


@bot.message_handler(commands=["chatid"])
def get_chat_id(message):
    bot.reply_to(
        message,
        f"当前会话 Chat ID：{message.chat.id}\n类型：{message.chat.type}",
    )


@bot.message_handler(commands=["warehouses"])
def list_warehouses(message):
    lines = ["📦 仓库列表："]
    for name, info in WAREHOUSES.items():
        lines.append(f"• {name}｜{len(info.get('products', {}))}个产品｜{info.get('express', '')}")
    bot.reply_to(message, "\n".join(lines))


@bot.message_handler(commands=["price"])
def query_price(message):
    parts = (message.text or "").split(maxsplit=1)
    if len(parts) < 2:
        bot.reply_to(message, "格式：/price 产品名称\n例如：/price 高维")
        return
    matches = find_product_warehouses(parts[1].strip())
    if not matches:
        bot.reply_to(message, "❌ 没有找到该产品。")
        return
    lines = [f"【{parts[1].strip()}】可用仓库："]
    for warehouse, product_name, price in matches:
        lines.append(f"• {warehouse}｜{product_name}｜¥{price}")
    bot.reply_to(message, "\n".join(lines))


@bot.message_handler(commands=["balance", "积分", "余额"])
def check_balance(message):
    bot.reply_to(message, f"您当前积分余额：{get_balance(message.chat.id)} USDT")


@bot.message_handler(commands=["addpoints"])
def admin_add_points(message):
    if not is_admin(message.from_user):
        bot.reply_to(message, "无权限")
        return
    try:
        parts = message.text.split()
        if len(parts) != 3:
            bot.reply_to(message, "格式：/addpoints 用户ID 金额\n例如：/addpoints 123456789 50")
            return
        target_uid = parts[1]
        amount = float(parts[2])
        new_balance = change_balance(target_uid, amount)
        bot.reply_to(
            message,
            f"✅ 已为用户 {target_uid} {'增加' if amount > 0 else '扣除'} {abs(amount)} 积分\n"
            f"当前余额：{new_balance}",
        )
        try:
            bot.send_message(
                int(target_uid),
                f"✅ 管理员已为您{'充值' if amount > 0 else '扣除'} {abs(amount)} 积分\n"
                f"当前余额：{new_balance}",
            )
        except Exception:
            pass
    except Exception as exc:
        bot.reply_to(message, f"操作失败：{exc}")


@bot.message_handler(commands=["stats", "今日订单"])
def daily_stats(message):
    if not is_admin(message.from_user):
        bot.reply_to(message, "无权限")
        return
    orders = load_orders()
    today = datetime.now().strftime("%Y-%m-%d")
    today_orders = [order for order in orders if order.get("time", "").startswith(today)]
    if not today_orders:
        bot.reply_to(message, "今日暂无订单")
        return
    total_amount = sum(order.get("amount", 0) for order in today_orders)
    text = (
        f"📊 今日订单统计（{today}）\n\n"
        f"总订单数：{len(today_orders)}\n"
        f"总金额：¥{total_amount}\n\n"
    )
    for index, order in enumerate(today_orders[-15:], 1):
        text += (
            f"{index}. {order.get('time', '')[11:16]} | {order.get('warehouse', '')} | "
            f"¥{order.get('amount', 0)} | {order.get('status', '')}\n"
        )
    bot.reply_to(message, text)


@bot.message_handler(commands=["orders"])
def recent_orders(message):
    if not is_admin(message.from_user):
        bot.reply_to(message, "无权限")
        return
    orders = load_orders()
    if not orders:
        bot.reply_to(message, "暂无订单记录")
        return
    text = "📋 最近10笔订单：\n\n"
    for index, order in enumerate(orders[-10:][::-1], 1):
        text += (
            f"{index}. {order.get('time', '')}\n"
            f"订单号：{order.get('order_id', '无')}\n"
            f"用户：{order.get('user_id', '')} (@{order.get('username', '')})\n"
            f"仓库：{order.get('warehouse', '')} | ¥{order.get('amount', 0)}\n"
            f"支付：{order.get('pay_method', '')} | {order.get('status', '')}\n"
            f"{'─' * 20}\n"
        )
    bot.reply_to(message, text)


@bot.message_handler(func=lambda m: m.text == "📝 下单格式")
def show_template(message):
    bot.reply_to(message, f"请直接发送：\n\n{ORDER_TEMPLATE}\n\n示例：\n{ORDER_EXAMPLE}")


@bot.message_handler(func=lambda m: m.text == "📦 仓库列表")
def show_warehouses(message):
    list_warehouses(message)


@bot.message_handler(func=lambda m: m.text == "💰 我的积分")
def my_balance(message):
    check_balance(message)


@bot.message_handler(func=lambda m: m.text == "🔥 当前活动")
def show_activities(message):
    text = "【当前活动】\n\n"
    for name, content in ACTIVITIES.items():
        text += f"• {name}：{content}\n\n"
    bot.reply_to(message, text)


# ==================== 快捷下单回调 ====================
@bot.callback_query_handler(func=lambda call: (call.data or "").startswith("fast_wh:"))
def choose_warehouse_callback(call):
    try:
        _, token, index_text = call.data.split(":", 2)
        index = int(index_text)
        with pending_lock:
            pending = pending_orders.get(token)
            if not pending or pending.get("status") != "waiting":
                bot.answer_callback_query(call.id, "订单已处理或已过期，请重新发送。", show_alert=True)
                return
            matches = find_product_warehouses(pending["parsed"]["product_name"])
            if index < 0 or index >= len(matches):
                bot.answer_callback_query(call.id, "仓库选项无效，请重新发送订单。", show_alert=True)
                return
            warehouse = matches[index][0]
        result = submit_fast_order(token, warehouse, call.from_user)
        try:
            bot.edit_message_text(
                f"✅ 订单已发送到【{warehouse}】\n订单号：{result['order_id']}\n应付金额：¥{result['total']}",
                call.message.chat.id,
                call.message.message_id,
            )
        except Exception:
            pass
        bot.answer_callback_query(call.id, "已发送到群里")
        bot.send_message(
            call.from_user.id,
            "订单已提交，请按以下信息支付，付款后把截图发给机器人：\n\n"
            f"{PAYMENT_TIP}",
            parse_mode="Markdown",
        )
    except ValueError as exc:
        bot.answer_callback_query(call.id, str(exc), show_alert=True)
    except Exception as exc:
        print(f"仓库回调失败: {exc}")
        bot.answer_callback_query(call.id, "发送失败，请稍后重试或联系客服。", show_alert=True)


# ==================== 文本快捷下单 ====================
@bot.message_handler(content_types=["text"])
def handle_text_order(message):
    text = (message.text or "").strip()
    if not text or text.startswith("/"):
        return
    cleanup_pending()
    try:
        parsed = parse_order_text(text)
    except ValueError as exc:
        bot.reply_to(
            message,
            f"❌ {exc}\n\n请使用这个格式：\n{ORDER_TEMPLATE}\n\n"
            "仓库可以不写，发送后会让你点选。",
        )
        return
    send_order_to_user(message, parsed)


# ==================== 付款截图 ====================
@bot.message_handler(content_types=["photo"])
def handle_payment_photo(message):
    uid = message.chat.id
    username = message.from_user.username or "无用户名"
    caption = message.caption or "（无备注）"
    tip = (
        "📸 收到用户付款截图\n\n"
        f"用户ID：{uid}\n"
        f"用户名：@{username}\n"
        f"备注：{caption}\n\n"
        "请核实后加积分，命令：\n"
        f"/addpoints {uid} 金额\n\n"
        f"例如：/addpoints {uid} 50"
    )
    if NOTIFY_CHAT_ID:
        try:
            bot.forward_message(NOTIFY_CHAT_ID, uid, message.message_id)
        except Exception as exc:
            print(f"转发付款截图失败: {exc}")
    try:
        send_group_message(NOTIFY_CHAT_ID, tip)
    except Exception as exc:
        print(f"付款通知失败: {exc}")
    bot.reply_to(message, "✅ 已收到您的付款截图，已通知管理员核实。确认到账后会为您增加积分，请稍等。")


# ==================== 启动 ====================
if __name__ == "__main__":
    print("快捷下单机器人已启动...")
    bot.infinity_polling()

