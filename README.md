# Telegram 集合仓自助下单机器人

面向海外电子烟集合仓的 Telegram 自助下单系统，包含商品浏览、文本快捷下单、实时价格库存、购物车、地址管理、USDT-TRC20 充值、余额支付、订单通知和管理员审核。

## 已实现功能

- **商品浏览**：按分类、品牌查看，支持搜索和商品编号快捷查找。
- **文本快捷下单**：按固定格式发送订单，自动匹配商品、扣库存和余额。
- **购物车下单**：选商品、数量、地址后一次结算。
- **实时价格库存**：商品数据统一存放在数据库，机器人实时读取。
- **USDT-TRC20 充值**：自动生成充值订单和收款二维码，客服核实到账后入账。
- **余额支付**：充值、消费、退款全部记账。
- **订单通知**：新订单自动发到管理员群，支持确认、发货、完成、取消退款。
- **管理员工具**：Telegram 内修改价格、库存，支持上传 CSV 批量更新商品。
- **数据安全**：Token 和收款地址走环境变量，不在代码中硬编码。

## 下单格式

客人发送 `/order`，或直接复制下面模板：

```text
姓名 电话
详细地址
产品名称
数量
仓库
```

示例：

```text
王 138****1888
广东省茂名市信宜市育才路碧桂园小区门口
水果系列 冰草莓
2
深圳仓
```

也支持单行格式（推荐使用换行格式，识别更准确）：

```text
王 138****1888 广东省茂名市信宜市育才路碧桂园小区门口 水果系列 冰草莓 2 深圳仓
```

还支持竖线分隔：

```text
王 138****1888｜广东省茂名市信宜市育才路碧桂园小区门口｜水果系列 冰草莓｜2｜深圳仓
```

订单通知会按下面的格式发到仓库群：

```text
【新订单】O......
王 138****1888
广东省茂名市信宜市育才路碧桂园小区门口
产品名称：水果系列 · 冰草莓
产品数量：2
仓库：深圳仓
金额：$25.00
状态：已支付，待仓库确认
```

## 充值规则

- 网络：**USDT-TRC20**
- 汇率：**1 USDT = 1 美元余额**
- 最低充值：默认 **10 USDT**
- 固定档位：10 / 20 / 50 / 100 USDT，也支持自定义金额
- 到账方式：客服核对链上到账后，在管理员群点击“确认到账”
- 超时时间：默认 30 分钟
- 防重复：同一充值订单只能确认一次

> 客服 `@xiaous888` 默认是唯一管理员。请务必同时配置 `ADMIN_USER_IDS`，避免用户名被修改后失去管理员权限。

## 项目结构

```text
telegram_shop_bot/
├── main.py                 # Telegram 机器人入口
├── config.py               # 环境变量配置
├── database.py             # SQLite 表结构和连接
├── services.py             # 商品、购物车、余额、充值、订单业务
├── keyboards.py            # 内联键盘
├── seed.py                 # CSV 商品导入工具
├── products.example.csv    # 商品 CSV 示例
├── tests/
│   └── test_core.py        # 核心业务测试
├── requirements.txt
├── .env.example
├── railway.json
├── Procfile
└── README.md
```

## 本地运行

### 1. 安装依赖

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Windows：

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env`，填写：

```env
BOT_TOKEN=你的BotToken
USDT_ADDRESS=你的TRC20收款地址
ADMIN_USERNAME=xiaous888
ADMIN_CHAT_ID=你的管理员群ID
ADMIN_USER_IDS=你的Telegram数字ID
```

### 3. 导入商品

编辑 `products.example.csv`，然后执行：

```bash
python seed.py --file products.example.csv
```

### 4. 启动

```bash
python main.py
```

## Railway 部署

1. 把整个 `telegram_shop_bot` 项目上传到 GitHub。
2. Railway → **New Project** → **Deploy from GitHub repo**。
3. 在 **Variables** 中添加 `.env.example` 里的变量。
4. 在 **Settings → Volumes** 添加一个 Volume，挂载到 `/data`。
5. 设置 `DB_PATH=/data/shop.db`，避免重新部署后数据库丢失。
6. Railway 会根据 `railway.json` 自动使用 `python main.py` 启动。
7. 部署成功后，在 Telegram 私聊机器人发送 `/start`。

### 获取管理员群 ID

1. 把机器人拉进管理员群。
2. 在群里发送 `/chatid`。
3. 把返回的负数 ID 填入 `ADMIN_CHAT_ID`。

### 更新商品

方式一：管理员在 Telegram 发送 CSV 文件，机器人会自动导入。

方式二：本地执行：

```bash
python seed.py --file products.csv
```

方式三：管理员命令：

```text
/setstock A01 100
/setprice A01 12.50
/product A01
/products
```

CSV 格式见 `products.example.csv`，价格以美元计，库存为整数。

## 管理员命令

| 命令 | 用途 |
|---|---|
| `/admin` | 打开管理面板 |
| `/setstock A01 100` | 修改商品库存 |
| `/setprice A01 12.50` | 修改商品价格 |
| `/product A01` | 查看商品详情 |
| `/products` | 查看商品列表 |
| `/importproducts` | 发送 CSV 文件批量更新商品 |
| `/chatid` | 获取当前会话 ID |
| `/cancel` | 取消当前输入流程 |

## 测试

```bash
python -m unittest discover -s tests -v
```

## 重要说明

1. **SQLite 必须挂持久化 Volume**，否则 Railway 重新部署后订单、余额和商品数据会丢失。
2. **收款地址只放公钥地址**，绝不要把 USDT 私钥或助记符写进代码、`.env` 示例或 GitHub。
3. **充值以链上实际到账为准**，不能只凭截图确认。
4. 一个 Bot Token 只能运行一个实例，否则会出现 Telegram `409 Conflict`。
5. 电子烟销售和支付必须符合经营所在地法律；请配置年龄验证、税务和退款流程。
6. 建议同时准备一个备用 Bot，主 Bot 出现异常时可以减少中断时间。
