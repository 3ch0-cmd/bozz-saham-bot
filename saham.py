import requests

SAHAM = ["BBCA","BBRI","BMRI","BBNI","TLKM","ASII","UNVR","ICBP","INDF","KLBF","AMRT","CPIN","ANTM","MDKA","PGAS","PTBA","ADRO","BRIS","GOTO","BUMI"]
headers = {"User-Agent": "Mozilla/5.0"}
hasil = []

for kode in SAHAM:
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{kode}.JK?interval=1d&range=6mo"
    try:
        data = requests.get(url, headers=headers, timeout=15).json()
        result = data["chart"]["result"][0]
        q = result["indicators"]["quote"][0]
        candles = [(q["high"][i], q["low"][i], q["close"][i]) for i in range(len(q["close"])) if q["close"][i] is not None]
    except Exception:
        continue
    high = [c[0] for c in candles]
    low = [c[1] for c in candles]
    close = [c[2] for c in candles]
    periode, mult = 10, 3
    tr = [high[0] - low[0]]
    for i in range(1, len(close)):
        tr.append(max(high[i]-low[i], abs(high[i]-close[i-1]), abs(low[i]-close[i-1])))
    atr = [sum(tr[:periode])/periode]
    for i in range(periode, len(tr)):
        atr.append((atr[-1]*(periode-1)+tr[i])/periode)
    atr = [0]*(periode-1) + atr
    upper, lower, trend = [], [], []
    for i in range(len(close)):
        hl2 = (high[i]+low[i])/2
        up, dn = hl2+mult*atr[i], hl2-mult*atr[i]
        if i == 0:
            upper.append(up); lower.append(dn); trend.append(1)
        else:
            lower.append(dn if dn > lower[-1] or close[i-1] < lower[-1] else lower[-1])
            upper.append(up if up < upper[-1] or close[i-1] > upper[-1] else upper[-1])
            if trend[-1] == 1 and close[i] < lower[-1]:
                trend.append(-1)
            elif trend[-1] == -1 and close[i] > upper[-1]:
                trend.append(1)
            else:
                trend.append(trend[-1])
    harga, a = close[-1], atr[-1]
    sinyal = "BUY" if trend[-1] == 1 else "SELL"
    print(kode, sinyal, round(harga,2))
    if sinyal == "BUY":
        hasil.append(f"{kode} BUY {harga:.0f} TP {harga+2.25*a:.0f} SL {harga-1.5*a:.0f}")

pesan = "BOZZ Saham:\n" + ("\n".join(hasil) if hasil else "Tidak ada sinyal BUY hari ini")
print(pesan)
requests.post("https://ntfy.sh/bozz-gold-3ch0-x7k9p2", data=pesan.encode())
print("Notifikasi terkirim")
