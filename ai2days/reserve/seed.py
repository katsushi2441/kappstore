"""第18弾の撮影用の見本の予約（架空のお客様）を作る。公開デモの台帳は来訪者が入れたものなので撮らない。"""
import json, random, secrets, datetime as dt
NAMES = ["山田 花子", "佐藤 美咲", "鈴木 一郎", "高橋 由美", "田中 健", "伊藤 さくら", "渡辺 真理", "中村 翔太", "小林 愛", "加藤 恵", "吉田 涼子", "山本 大輔"]
def seed(services, hours_fn, days=7, seed_no=18):
    random.seed(seed_no); out = []; today = dt.date.today()
    keys = list(services.keys())
    for d in range(-3, days):
        day = today + dt.timedelta(days=d); h = hours_fn(day)
        if not h: continue
        t = dt.datetime.combine(day, dt.datetime.strptime(h[0], "%H:%M").time()); end = dt.datetime.combine(day, dt.datetime.strptime(h[1], "%H:%M").time())
        while t < end:
            if random.random() < 0.45:
                k = random.choice(keys); m = services[k]["minutes"]
                if t + dt.timedelta(minutes=m) > end: break
                n = random.choice(NAMES)
                out.append({"id": secrets.token_hex(4).upper(), "token": secrets.token_hex(16), "service": k, "date": day.isoformat(), "time": t.strftime("%H:%M"),
                            "minutes": m, "name": n, "phone": f"090-0000-{random.randint(1000, 9999)}", "email": "", "note": random.choice(["", "", "初めてです", "前回と同じで", "（管理画面から追加）"]),
                            "status": "cancelled" if random.random() < 0.08 else "confirmed", "created_at": dt.datetime.now().isoformat()})
                t += dt.timedelta(minutes=m)
            else:
                t += dt.timedelta(minutes=30)
    return {"bookings": out}
