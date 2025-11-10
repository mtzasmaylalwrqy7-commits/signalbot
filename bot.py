import telebot
import requests
import pandas as pd
import ta  # مكتبة التحليل الفني

# ضع هنا التوكن الخاص بالبوت
BOT_TOKEN = "8297629834:AAGUuZMkwqSwe9bgQQQMdy5CjjURuCyR_zc"
bot = telebot.TeleBot(BOT_TOKEN)

# مثال: جلب بيانات من Binance
def get_data(symbol="BTCUSDT", interval="1h", limit=100):
    url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval={interval}&limit={limit}"
    data = requests.get(url).json()
    df = pd.DataFrame(data, columns=[
        "timestamp", "open", "high", "low", "close", "volume", "_", "__", "___", "____", "_____", "______"
    ])
    df["close"] = df["close"].astype(float)
    return df

# حساب مؤشرات فنية (مثلاً RSI وMACD)
def analyze(symbol="BTCUSDT"):
    df = get_data(symbol)
    df["rsi"] = ta.momentum.RSIIndicator(df["close"]).rsi()
    macd = ta.trend.MACD(df["close"])
    df["macd"] = macd.macd()
    df["signal"] = macd.macd_signal()

    last_rsi = df["rsi"].iloc[-1]
    last_macd = df["macd"].iloc[-1]
    last_signal = df["signal"].iloc[-1]

    if last_rsi < 30 and last_macd > last_signal:
        return f"🔹 {symbol}: إشارة شراء محتملة (RSI={last_rsi:.2f})"
    elif last_rsi > 70 and last_macd < last_signal:
        return f"🔸 {symbol}: إشارة بيع محتملة (RSI={last_rsi:.2f})"
    else:
        return f"⚪ {symbol}: لا توجد إشارة قوية حالياً (RSI={last_rsi:.2f})"

# استقبال أوامر المستخدم
@bot.message_handler(commands=['signal'])
def send_signal(message):
    parts = message.text.split()
    symbol = parts[1].upper() if len(parts) > 1 else "BTCUSDT"
    result = analyze(symbol)
    bot.reply_to(message, result)

bot.polling()
