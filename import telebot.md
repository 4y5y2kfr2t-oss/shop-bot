import telebot  
from telebot import types  
import json  
import os  
from datetime import datetime  
  
# ==================== 配置（只需要改这里） ====================  
BOT_TOKEN = "你的BotToken"          # 从 @BotFather 获取  
  
ADMINS = [  
    "@xiaous888",  
    "@YunduoVape",  
    "@hanruotian"  
]  
  
USDT_ADDRESS = "TAHsA7jRc7NvN3Bx5zUYAwDDMW88888888"  
  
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
  
# ==================== 工具函数 ====================  
def get_warehouse_keyboard():  
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)  
    buttons = [types.KeyboardButton(name) for name in WAREHOUSES.keys()]  
    markup.add(*buttons)  
    markup.add(types.KeyboardButton("🔥 当前活动"), types.KeyboardButton("💰 我的积分"), types.KeyboardButton("❌ 取消下单"))  
    return markup  
  
def get_product_keyboard(warehouse):  
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)  
    products = WAREHOUSES[warehouse]["products"]  
    buttons = [types.KeyboardButton(f"{name} ¥{price}") for name, price in products.items()]  
    markup.add(*buttons)  
    markup.add(types.KeyboardButton("✅ 完成选购"), types.KeyboardButton("⬅️ 返回仓库"))  
    return markup  
  
def check_ban(warehouse, address):  
    for ban in WAREHOUSES[warehouse]["ban"]:  
        if ban in address:  
            return True, ban  
    return False, None  
  
def calc_remote_fee(warehouse, address):  
    for area, fee in WAREHOUSES[warehouse].get("remote", {}).items():  
        if area in address:  
            return fee  
    return 0  
  
def is_admin(user):  
    username = f"@{user.username}" if user.username else ""  
    return username in ADMINS or (user.username and user.username in [a.lstrip("@") for a in ADMINS])  
  
# ==================== 命令处理 ====================  
@bot.message_handler(commands=['start', 'help'])  
def start(message):  
    text = (  
        "欢迎使用自助下单机器人\n\n"  
        "请选择仓库开始下单：\n"  
        "（下单过程中可随时点击「取消下单」重新开始）"  
    )  
    bot.send_message(message.chat.id, text, reply_markup=get_warehouse_keyboard())  
  
@bot.message_handler(commands=['balance', '积分', '余额'])  
def check_balance(message):  
    balance = get_balance(message.chat.id)  
    bot.send_message(message.chat.id, f"您当前积分余额：{balance} USDT")  
  
@bot.message_handler(commands=['addpoints'])  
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
        bot.reply_to(message, f"✅ 已为用户 {target_uid} {'增加' if amount > 0 else '扣除'} {abs(amount)} 积分\n当前余额：{new_balance}")  
        try:  
            bot.send_message(int(target_uid), f"✅ 管理员已为您{'充值' if amount > 0 else '扣除'} {abs(amount)} 积分\n当前余额：{new_balance}")  
        except:  
            pass  
    except Exception as e:  
        bot.reply_to(message, f"操作失败：{e}")  
  
@bot.message_handler(commands=['stats', '今日订单'])  
def daily_stats(message):  
    if not is_admin(message.from_user):  
        bot.reply_to(message, "无权限")  
        return  
  
    orders = load_orders()  
    today = datetime.now().strftime("%Y-%m-%d")  
    today_orders = [o for o in orders if o["time"].startswith(today)]  
  
    if not today_orders:  
        bot.reply_to(message, "今日暂无订单")  
        return  
  
    total_amount = sum(o["amount"] for o in today_orders)  
    paid_count = len([o for o in today_orders if o["status"] == "已支付"])  
    pending_count = len([o for o in today_orders if o["status"] == "待支付"])  
  
    text = (  
        f"📊 今日订单统计（{today}）\n\n"  
        f"总订单数：{len(today_orders)}\n"  
        f"已支付：{paid_count}\n"  
        f"待支付：{pending_count}\n"  
        f"总金额：¥{total_amount}\n\n"  
        f"{'─'*20}\n"  
    )  
  
    for i, o in enumerate(today_orders[-15:], 1):  
        text += f"{i}. {o['time'][11:16]} | {o['warehouse']} | ¥{o['amount']} | {o['pay_method']} | {o['status']}\n"  
  
    bot.reply_to(message, text)  
  
@bot.message_handler(commands=['orders'])  
def recent_orders(message):  
    if not is_admin(message.from_user):  
        bot.reply_to(message, "无权限")  
        return  
  
    orders = load_orders()  
    if not orders:  
        bot.reply_to(message, "暂无订单记录")  
        return  
  
    text = "📋 最近10笔订单：\n\n"  
    for i, o in enumerate(orders[-10:][::-1], 1):  
        text += (  
            f"{i}. {o['time']}\n"  
            f"用户：{o['user_id']} (@{o.get('username', '')})\n"  
            f"仓库：{o['warehouse']} | ¥{o['amount']}\n"  
            f"支付：{o['pay_method']} | {o['status']}\n"  
            f"{'─'*20}\n"  
        )  
  
    bot.reply_to(message, text)  
  
@bot.message_handler(func=lambda m: m.text == "❌ 取消下单")  
def cancel(message):  
    user_data.pop(message.chat.id, None)  
    bot.send_message(message.chat.id, "已取消，请重新选择仓库：", reply_markup=get_warehouse_keyboard())  
  
@bot.message_handler(func=lambda m: m.text == "🔥 当前活动")  
def show_activities(message):  
    text = "【当前活动】\n\n"  
    for k, v in ACTIVITIES.items():  
        text += f"• {k}：{v}\n\n"  
    bot.send_message(message.chat.id, text)  
  
@bot.message_handler(func=lambda m: m.text == "💰 我的积分")  
def my_balance(message):  
    check_balance(message)  
  
@bot.message_handler(func=lambda m: m.text in WAREHOUSES)  
def select_warehouse(message):  
    uid = message.chat.id  
    warehouse = message.text  
    user_data[uid] = {  
        "warehouse": warehouse,  
        "cart": {},  
        "step": "select_product"  
    }  
    info = WAREHOUSES[warehouse]  
    text = (  
        f"已选择仓库：{warehouse}\n"  
        f"快递：{info['express']}\n"  
        f"禁区：{', '.join(info['ban']) if info['ban'] else '无'}\n\n"  
        "请选择商品："  
    )  
    bot.send_message(uid, text, reply_markup=get_product_keyboard(warehouse))  
  
@bot.message_handler(func=lambda m: m.text == "⬅️ 返回仓库")  
def back_to_warehouse(message):  
    user_data.pop(message.chat.id, None)  
    bot.send_message(message.chat.id, "请选择仓库：", reply_markup=get_warehouse_keyboard())  
  
@bot.message_handler(func=lambda m: m.text and "¥" in m.text)  
def add_to_cart(message):  
    uid = message.chat.id  
    if uid not in user_data or user_data[uid].get("step") != "select_product":  
        return  
    try:  
        name, price_str = message.text.rsplit(" ¥", 1)  
        price = int(price_str)  
    except:  
        bot.send_message(uid, "格式错误，请重新选择")  
        return  
  
    user_data[uid]["temp_product"] = name  
    user_data[uid]["temp_price"] = price  
    user_data[uid]["step"] = "input_qty"  
  
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=3)  
    markup.add("1", "2", "3", "5", "10", "20")  
    markup.add("⬅️ 返回选商品")  
    bot.send_message(uid, f"请输入【{name}】的数量：", reply_markup=markup)  
  
@bot.message_handler(func=lambda m: m.text == "⬅️ 返回选商品")  
def back_to_products(message):  
    uid = message.chat.id  
    if uid in user_data:  
        user_data[uid]["step"] = "select_product"  
        bot.send_message(uid, "请继续选择商品：", reply_markup=get_product_keyboard(user_data[uid]["warehouse"]))  
  
@bot.message_handler(func=lambda m: m.text and m.text.isdigit())  
def input_quantity(message):  
    uid = message.chat.id  
    if uid not in user_data or user_data[uid].get("step") != "input_qty":  
        return  
  
    qty = int(message.text)  
    name = user_data[uid]["temp_product"]  
    price = user_data[uid]["temp_price"]  
  
    if name in user_data[uid]["cart"]:  
        user_data[uid]["cart"][name]["qty"] += qty  
    else:  
        user_data[uid]["cart"][name] = {"price": price, "qty": qty}  
  
    user_data[uid]["step"] = "select_product"  
  
    cart_text = "当前购物车：\n"  
    total = 0  
    for n, item in user_data[uid]["cart"].items():  
        sub = item["price"] * item["qty"]  
        total += sub  
        cart_text += f"• {n} × {item['qty']} = ¥{sub}\n"  
    cart_text += f"\n合计：¥{total}"  
  
    bot.send_message(uid, cart_text + "\n\n继续选择商品，或点击「✅ 完成选购」",  
                     reply_markup=get_product_keyboard(user_data[uid]["warehouse"]))  
  
@bot.message_handler(func=lambda m: m.text == "✅ 完成选购")  
def finish_cart(message):  
    uid = message.chat.id  
    if uid not in user_data or not user_data[uid].get("cart"):  
        bot.send_message(uid, "购物车是空的，请先选择商品")  
        return  
  
    user_data[uid]["step"] = "input_address"  
    bot.send_message(uid,  
        "请发送收货信息（建议格式）：\n\n"  
        "姓名 手机号\n"  
        "详细地址（省市区+详细地址）\n\n"  
        "例如：\n张三 13800138000\n广东省深圳市南山区xx路xx号",  
        reply_markup=types.ReplyKeyboardRemove())  
  
@bot.message_handler(func=lambda m: user_data.get(m.chat.id, {}).get("step") == "input_address")  
def input_address(message):  
    uid = message.chat.id  
    address = message.text.strip()  
    warehouse = user_data[uid]["warehouse"]  
  
    is_ban, ban_area = check_ban(warehouse, address)  
    if is_ban:  
        bot.send_message(uid, f"❌ 该仓库禁发【{ban_area}】，请更换地址或仓库。",  
                         reply_markup=get_warehouse_keyboard())  
        user_data.pop(uid, None)  
        return  
  
    remote_fee = calc_remote_fee(warehouse, address)  
    express = WAREHOUSES[warehouse]["express"]  
  
    total_goods = 0  
    items_text = ""  
    total_qty = 0  
    for name, item in user_data[uid]["cart"].items():  
        sub = item["price"] * item["qty"]  
        total_goods += sub  
        total_qty += item["qty"]  
        items_text += f"{name} × {item['qty']} = ¥{sub}\n"  
  
    pack_limit = WAREHOUSES[warehouse].get("pack_limit", 5)  
    pack_tip = ""  
    if total_qty > pack_limit:  
        packs = (total_qty + pack_limit - 1) // pack_limit  
        pack_tip = f"\n⚠️ 超过{pack_limit}支限制，建议分{packs}包发出"  
  
    total_amount = total_goods + remote_fee  
  
    order_text = (  
        f"【新订单】{datetime.now().strftime('%Y-%m-%d %H:%M')}\n"  
        f"仓库：{warehouse}\n"  
        f"快递：{express}\n"  
        f"{'─'*20}\n"  
        f"{items_text}"  
        f"{'─'*20}\n"  
        f"商品合计：¥{total_goods}\n"  
        f"偏远运费：¥{remote_fee}\n"  
        f"应付总额：¥{total_amount}\n"  
        f"{pack_tip}\n"  
        f"{'─'*20}\n"  
        f"收货信息：\n{address}\n"  
        f"{'─'*20}\n"  
        f"{WAREHOUSES[warehouse].get('note', '')}"  
    )  
  
    user_data[uid]["order_text"] = order_text  
    user_data[uid]["total_amount"] = total_amount  
    user_data[uid]["step"] = "confirm"  
  
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)  
    markup.add("✅ 确认下单", "❌ 取消下单")  
    bot.send_message(uid, order_text + "\n\n请确认订单是否正确：", reply_markup=markup)  
  
@bot.message_handler(func=lambda m: m.text == "✅ 确认下单")  
def confirm_order(message):  
    uid = message.chat.id  
    if uid not in user_data or user_data[uid].get("step") != "confirm":  
        return  
  
    total = user_data[uid]["total_amount"]  
    balance = get_balance(uid)  
  
    user_data[uid]["step"] = "choose_pay"  
  
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)  
    if balance >= total:  
        markup.add(f"💎 使用积分支付（当前{balance}）")  
    markup.add("💵 USDT转账支付")  
    markup.add("❌ 取消下单")  
  
    bot.send_message(uid,  
        f"订单金额：¥{total}\n"  
        f"您当前积分：{balance}\n\n"  
        "请选择支付方式：",  
        reply_markup=markup)  
  
@bot.message_handler(func=lambda m: m.text and ("使用积分支付" in m.text or m.text == "💵 USDT转账支付"))  
def choose_payment(message):  
    uid = message.chat.id  
    if uid not in user_data or user_data[uid].get("step") != "choose_pay":  
        return  
  
    total = user_data[uid]["total_amount"]  
    order_text = user_data[uid]["order_text"]  
    warehouse = user_data[uid]["warehouse"]  
  
    if "使用积分支付" in message.text:  
        balance = get_balance(uid)  
        if balance < total:  
            bot.send_message(uid, "积分不足，请选择USDT转账或先充值")  
            return  
  
        new_balance = change_balance(uid, -total)  
  
        order_data = {  
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),  
            "user_id": uid,  
            "username": message.from_user.username or "",  
            "warehouse": warehouse,  
            "amount": total,  
            "pay_method": "积分支付",  
            "status": "已支付",  
            "order_text": order_text  
        }  
        save_order(order_data)  
  
        for admin in ADMINS:  
            try:  
                bot.send_message(admin,  
                    f"✅ 积分支付订单（已扣款）\n"  
                    f"用户ID：{uid}\n"  
                    f"扣除：{total}\n"  
                    f"剩余积分：{new_balance}\n\n"  
                    f"{order_text}")  
            except:  
                pass  
  
        bot.send_message(uid,  
            f"✅ 已使用积分支付成功！\n"  
            f"扣除：{total}\n"  
            f"剩余积分：{new_balance}\n\n"  
            "订单已提交，我们会尽快安排发货。\n"  
            "如需继续下单请点击 /start",  
            reply_markup=types.ReplyKeyboardRemove())  
        user_data.pop(uid, None)  
  
    else:  
        order_data = {  
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),  
            "user_id": uid,  
            "username": message.from_user.username or "",  
            "warehouse": warehouse,  
            "amount": total,  
            "pay_method": "USDT转账",  
            "status": "待支付",  
            "order_text": order_text  
        }  
        save_order(order_data)  
  
        for admin in ADMINS:  
            try:  
                bot.send_message(admin, f"来自用户 {uid} 的新订单（待转账）：\n\n{order_text}")  
            except:  
                pass  
  
        bot.send_message(uid,  
            "✅ 订单已提交！请按照以下信息支付：\n\n"  
            f"{PAYMENT_TIP}\n\n"  
            "支付完成后请把【付款截图】发给我，并备注金额。\n"  
            "确认到账后会为您增加积分或安排发货。\n\n"  
            "如需继续下单请点击 /start",  
            parse_mode="Markdown",  
            reply_markup=types.ReplyKeyboardRemove())  
        user_data.pop(uid, None)  
  
@bot.message_handler(content_types=['photo'])  
def handle_payment_photo(message):  
    uid = message.chat.id  
    username = message.from_user.username or "无用户名"  
    caption = message.caption or "（无备注）"  
  
    for admin in ADMINS:  
        try:  
            bot.forward_message(admin, uid, message.message_id)  
            tip = (  
                f"📸 收到用户付款截图\n\n"  
                f"用户ID：`{uid}`\n"  
                f"用户名：@{username}\n"  
                f"备注：{caption}\n\n"  
                f"请核实后加积分，命令：\n"  
                f"`/addpoints {uid} 金额`\n\n"  
                f"例如：\n"  
                f"`/addpoints {uid} 50`"  
            )  
            bot.send_message(admin, tip, parse_mode="Markdown")  
        except Exception as e:  
            print(f"转发失败: {e}")  
  
    bot.reply_to(message,  
        "✅ 已收到您的付款截图，已通知管理员核实。\n"  
        "确认到账后会为您增加积分，请稍等。")  
  
# ==================== 启动 ====================  
if __name__ == "__main__":  
    print("机器人已启动...")  
    bot.infinity_polling()  
