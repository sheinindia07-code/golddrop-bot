# language: Python, file: gdbot.py, target: golddropgolddhamaka.com
#!/usr/bin/env python3
import base64, hashlib, hmac, json, os, random, sys, time
import requests

# ---------------- CONFIG ----------------
BOT_TOKEN = os.getenv("BOT_TOKEN", "9133194908:AAEnOtapDd3o31A6vrHgUHymFippUUmt8rw")
SOLVER_TYPE = os.getenv("SOLVER_TYPE", "solvercf")
SOLVER_KEY  = os.getenv("SOLVER_KEY", "96a6e4a8-18ca-4769-82b3-f35d77bd8ccc")

BASE_URL = "https://golddropgolddhamaka.com"
DOMAIN   = "golddropgolddhamaka.com"
IP_API_KEY = "W3uwTeHN4EN2hAd"
MASTER_KEY = "1435467957"
SITEKEY = "0x4AAAAAAGE1rl5Luu7yDEl0"
BATCHES = ["KKD2LS01261026", "MKLS01L261026"]
PINS = ["500001","509412","501101","505532","500034"]
FIRST_NAMES = ["Aarav","Priya","Vikram","Rahul","Sai","Rohit","Kiran","Vamsi","Ravi","Neha","Ananya"]
LAST_NAMES = ["Sharma","Reddy","Kumar","Gupta","Rao","Verma","Patel","Naidu"]

WIN_IMG  = "https://files.catbox.moe/ylacu4.jpg"
LOSE_IMG = "https://files.catbox.moe/iu6el6.jpg"
PHOTO    = os.getenv("PHOTO_URL", "https://files.catbox.moe/c4j329.jpg")

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Linux; Android 11; V2033) AppleWebKit/537.36 Chrome/157.0 Mobile Safari/537.36",
    "Accept": "*/*", "Origin": BASE_URL, "Referer": BASE_URL + "/",
    "accept-language": "en-US,en;q=0.9",
}

# ---------------- Retry helper ----------------
def safe_request(func, *args, retries=3, **kwargs):
    last = None
    for i in range(retries):
        try:
            kwargs.setdefault("timeout", 60)
            return func(*args, **kwargs)
        except Exception as e:
            last = e
            print(f"[retry {i+1}] {e}")
            time.sleep(2)
    raise last

# ---------------- Helpers ----------------
def b64fix(s): s=s.strip(); return s+"="*(-len(s)%4)

def decode(raw):
    if hasattr(raw,"json") and not isinstance(raw,(dict,list)):
        try: raw=raw.json()
        except: return {"raw":getattr(raw,"text","")[:300]}
    if isinstance(raw,dict) and "resp" in raw:
        try: return json.loads(base64.b64decode(b64fix(raw["resp"])).decode("utf-8","replace"))
        except: return {"raw":str(raw)[:300]}
    return raw if isinstance(raw,dict) else {"raw":str(raw)[:300]}

def encode_payload(payload, data_key):
    t = str(int(time.time()*1000)); pl = {**payload,"t":t}
    tb = base64.b64encode(t.encode()).decode()
    jb = base64.b64encode(json.dumps(pl,separators=(",",":")).encode()).decode()
    h = hmac.new(data_key[4:18].encode(), (tb+"."+jb).encode(), hashlib.sha256).hexdigest()
    f = base64.b64encode(h.encode()).decode()
    p, rl = random.randint(1,6), random.randint(2,8)
    rs = "".join(random.choices("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789", k=rl))
    return f"{tb}.{jb}.{rl}{p}{f[:p]}{rs}{f[p:]}"

def get_photo():
    for p in [PHOTO, "/sdcard/Download/pack.jpg", "pack.jpg"]:
        if p and os.path.isfile(p): return open(p,"rb").read()
    if PHOTO.startswith("http"):
        r = safe_request(requests.get, PHOTO)
        return r.content
    raise Exception("Photo missing: PHOTO_URL set karo")

def get_img(path):
    if path and os.path.isfile(path): return open(path,"rb").read()
    if path and path.startswith("http"):
        r = safe_request(requests.get, path)
        return r.content
    return None

def clean_mobile(txt):
    d = "".join(ch for ch in str(txt) if ch.isdigit())
    if len(d) == 12 and d.startswith("91"): d = d[2:]
    elif len(d) == 13 and d.startswith("091"): d = d[3:]
    return d if len(d) == 10 else ""

def make_persona():
    fn = random.choice(FIRST_NAMES); ln = random.choice(LAST_NAMES)
    name = f"{fn} {ln}"
    email = f"{fn.lower()}{ln.lower()}.vx{random.randint(10,99)}xnemjg{random.randint(100,999)}@gmail.com"
    return {"name":name,"email":email,"pincode":random.choice(PINS),"code":random.choice(BATCHES)}

def parse_reward(reward):
    if isinstance(reward, dict):
        val = reward.get("face_value", reward.get("amount", reward.get("value", "")))
        nm = reward.get("name", "")
        return val, nm
    return reward, ""

# ---------------- Solver ----------------
class Solver:
    def __init__(self, kind, key, base=""):
        self.kind=kind.lower(); self.key=key.strip(); self.base=base.strip().rstrip("/")
    def base_url(self):
        return self.base or {
            "capsolver":"https://api.capsolver.com",
            "solvercf":"https://solvercf.com/token/extension",
            "2captcha":"https://2captcha.com",
            "anticaptcha":"https://api.anti-captcha.com",
            "capmonster":"https://api.capmonster.cloud",
            "yescaptcha":"https://api.yescaptcha.com",
            "xsolve":"http://127.0.0.1:80",
        }.get(self.kind,"")
    def solve(self, url, sitekey):
        k=self.kind; b=self.base_url()
        if k in ("capsolver","solvercf","anticaptcha","capmonster","yescaptcha","custom"):
            task={"type":"TurnstileTaskProxyless","websiteUrl":url,"websiteURL":url,"websiteKey":sitekey}
            if k=="capsolver": task["type"]="AntiTurnstileTaskProxyLess"
            if k=="solvercf": task["type"]="TurnstileTask"
            r = safe_request(requests.post, b+"/createTask", json={"clientKey":self.key,"task":task}).json()
            if r.get("errorId"): raise Exception(f"{k}: {r.get('errorDescription')}")
            tid=r.get("taskId")
            for _ in range(40):
                time.sleep(3)
                rr = safe_request(requests.post, b+"/getTaskResult", json={"clientKey":self.key,"taskId":tid}).json()
                if rr.get("status")=="ready":
                    sol=rr.get("solution") or {}
                    tok=sol.get("token") or sol.get("gRecaptchaResponse")
                    if tok: return tok
                if rr.get("errorId"): raise Exception(f"{k}: {rr.get('errorDescription')}")
            raise Exception(f"{k} timeout")
        if k in ("2captcha","xsolve"):
            r = safe_request(requests.post, b+"/in.php", data={"key":self.key,"method":"turnstile","sitekey":sitekey,"pageurl":url,"json":1}).json()
            if r.get("status")!=1: raise Exception(f"{k}: {r.get('request')}")
            cid=r["request"]
            for _ in range(40):
                time.sleep(4)
                rr = safe_request(requests.get, b+"/res.php", params={"key":self.key,"action":"get","id":cid,"json":1}).json()
                if rr.get("status")==1: return rr["request"]
                if rr.get("request")!="CAPCHA_NOT_READY": raise Exception(f"{k}: {rr.get('request')}")
            raise Exception(f"{k} timeout")

# ---------------- Telegram ----------------
def tg(method, payload, files=None):
    for attempt in range(3):
        try:
            if files:
                r = requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/{method}", data=payload, files=files, timeout=45)
            else:
                r = requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/{method}", json=payload, timeout=45)
            return r.json()
        except Exception as e:
            print(f"[tg retry {attempt+1}] {e}")
            time.sleep(2)
    return {"ok":False}

def send_msg(cid, text, kb=None):
    p={"chat_id":cid,"text":text,"parse_mode":"HTML","disable_web_page_preview":True}
    if kb: p["reply_markup"]={"inline_keyboard":kb}
    return tg("sendMessage", p)

def edit_msg(cid, mid, text, kb=None):
    p={"chat_id":cid,"message_id":mid,"text":text,"parse_mode":"HTML","disable_web_page_preview":True}
    if kb: p["reply_markup"]={"inline_keyboard":kb}
    return tg("editMessageText", p)

def send_photo_bytes(cid, img_bytes, caption="", kb=None):
    if not img_bytes: return send_msg(cid, caption, kb)
    p={"chat_id":cid,"caption":caption,"parse_mode":"HTML"}
    if kb: p["reply_markup"]=json.dumps({"inline_keyboard":kb})
    return tg("sendPhoto", p, files={"photo":("img.jpg",img_bytes)})

# ---------------- Keyboards ----------------
def kb_mode():
    return [
        [{"text":"1x OTP","callback_data":"mode_1"}, {"text":"2x OTP","callback_data":"mode_2"}, {"text":"✅ 3x OTP","callback_data":"mode_3"}],
        [{"text":"👑 OFFICIAL WINNER LIST","url":f"{BASE_URL}/winners"}],
        [{"text":"⬅ BACK TO MENU","callback_data":"menu"}]
    ]
def kb_active(): return [[{"text":"🚫 CANCEL CLAIM","callback_data":"cancel"}]]
def kb_after():
    return [[{"text":"📲 CLAIM ANOTHER NUMBER","callback_data":"manual"}],
            [{"text":"🏠 MAIN MENU","callback_data":"menu"}]]
def kb_win_extra():
    return [
        [{"text":"🎁 Claim Reward","callback_data":"manual"}, {"text":"🔗 My Link","callback_data":"mylink"}],
        [{"text":"👤 My Profile","callback_data":"profile"}],
        [{"text":"📊 Leaderboard","callback_data":"leaderboard"}]
    ]

# ---------------- Messages ----------------
def msg_manual(mode):
    return (f"🧭 <b>MANUAL CLAIM ({mode}x FLOW)</b>\n━━━━━━━━━━━━━━━━━━━━\n"
            "✨ <i>CLAIM GOLD DROP REWARDS MANUALLY FOR ANY NUMBER.</i>\n\n"
            "• 🤖 <b>AUTO SOLVER:</b> AUTOMATED TURNSTILE VERIFICATION & MOBILE HEADERS.\n"
            "• 1️⃣ <b>PHONE NUMBER:</b> SEND YOUR 10-DIGIT MOBILE NUMBER IN CHAT (+91 bhi chalega).\n"
            f"• 🔄 <b>{mode}x SEQUENTIAL:</b> PROVIDE THE NUMBER ONCE; THE BOT EXECUTES {mode} CLAIM(S).\n"
            "• 👤 <b>IDENTICAL PERSONA:</b> SAME NAME, EMAIL & PINCODE ACROSS CLAIMS.\n"
            "• 📥 <b>OTP INPUT:</b> SIMPLY TYPE THE OTP CODE FOR EACH CLAIM WHEN PROMPTED.\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "⏩ <b>PLEASE TYPE AND SEND THE 10-DIGIT MOBILE NUMBER:</b>\n<i>(E.G. 9876543210 / +919876543210)</i>")

def msg_starting(claim_no, total, mobile, per):
    return (f"🔄 <b>STARTING CLAIM {claim_no} OF {total}...</b>\n━━━━━━━━━━━━━━━━━━━━\n"
            f"📱 <b>MOBILE:</b> +91 {mobile}\n👤 <b>NAME:</b> {per['name']}\n"
            f"✉️ <b>EMAIL:</b> {per['email']}\n📍 <b>PINCODE:</b> {per['pincode']}\n"
            f"🎫 <b>BATCH CODE:</b> {per['code']}\n━━━━━━━━━━━━━━━━━━━━\n"
            "🤖 <i>SOLVING TURNSTILE CAPTCHA & REQUESTING SMS OTP...</i>")

def msg_otp_prompt(claim_no, total, mobile):
    return (f"✅ <b>OTP SENT SUCCESSFULLY! [{claim_no}/{total}]</b>\n━━━━━━━━━━━━━━━━━━━━\n"
            f"📱 <b>TARGET:</b> +91 {mobile}\n\n"
            f"1️⃣ <b>PLEASE ENTER THE 6-DIGIT OTP FOR CLAIM #{claim_no}:</b>")

def msg_win(claim_no, mobile, email, win_type, reward_val, reward_name, message):
    return ("🎉 <b>CONGRATULATIONS!</b>\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            f"💰 <b>REWARD: YOU WON {reward_val} RUPEES</b>\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            f"📱 <b>NUMBER:</b> {mobile}\n"
            f"✉️ <b>E-MAIL:</b> {email}\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "📲 YOUR CASHBACK CODE AND REDEMPTION LINK WILL BE SENT TO YOUR "
            "REGISTERED NUMBER. KINDLY CHECK YOUR MESSAGE/SPAM BOX.")

def msg_lose(claim_no, mobile, email, message):
    return ("🎭 <b>OPPS YOU ARE NOT LUCKY</b>\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "🎁 <b>REWARD: BETTER LUCK NEXT TIME</b>\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            f"📱 <b>NUMBER:</b> {mobile}\n"
            f"✉️ <b>E-MAIL:</b> {email}\n"
            f"<i>{message}</i>")

# ---------------- State & Claim ----------------
USERS = {}

def get_default_solver():
    return Solver(SOLVER_TYPE, SOLVER_KEY, "")

def start_manual_claim(cid, mobile):
    st = USERS.setdefault(cid, {})
    solver = st.get("solver") or get_default_solver()
    if not solver.key: return send_msg(cid, "❌ <b>Solver key set nahi hai</b>")
    st["solver"] = solver
    mode = st.get("mode", 3)
    per = st.get("persona") or make_persona(); st["persona"] = per
    st["mobile"] = mobile; st["claim_idx"] = 1; st["total"] = mode; st["waiting_otp"] = False
    send_msg(cid, msg_starting(1, mode, mobile, per), kb_active())
    try:
        process_next_claim(cid)
    except Exception:
        time.sleep(3)
        process_next_claim(cid)

def process_next_claim(cid):
    st = USERS.get(cid, {}); idx = st.get("claim_idx", 1); total = st.get("total", 1)
    if idx > total:
        send_msg(cid, "✅ <b>Saare claims complete!</b>", kb_after()); st["claim_idx"] = 1; return
    mobile = st["mobile"]; per = st["persona"]; solver = st["solver"]
    try:
        img = get_photo(); s = requests.Session(); s.headers.update(HEADERS)
        try:
            ip = safe_request(requests.get, f"https://pro.ip-api.com/json?key={IP_API_KEY}",
                              headers={"User-Agent":HEADERS["User-Agent"],"Origin":BASE_URL,"Referer":BASE_URL+"/"}, retries=1).json()
        except: ip={"countryCode":"IN"}
        r = safe_request(s.post, f"{BASE_URL}/api/users", json={"masterKey":MASTER_KEY,"ipInfo":ip},
                         headers={**HEADERS,"Content-Type":"application/json"})
        d = decode(r); uk, dk = str(d["userKey"]), d["dataKey"]
        s.cookies.set("gold-drop-id", uk, domain=DOMAIN)
        safe_request(s.post, f"{BASE_URL}/api/users/get-start/{uk}", headers={**HEADERS,"Content-Type":"application/json"}, data=b"")
        try:
            token = solver.solve(f"{BASE_URL}/register", SITEKEY)
        except Exception as se:
            send_msg(cid, f"❌ Solver error: {se}", kb_after())
            st["claim_idx"] += 1; return
        payload = {"name":per["name"],"mobile":mobile,"email":per["email"],
                   "pincode":per["pincode"],"code":per["code"],
                   "terms_accepted":"1","token":token,"userKey":uk}
        enc = encode_payload(payload, dk)
        r = safe_request(s.post, f"{BASE_URL}/api/users/register/{uk}?t={int(time.time()*1000)}",
                         files={"data":(None,enc),"img":("photo.jpg",img,"image/jpeg")},
                         headers={k:v for k,v in HEADERS.items() if k.lower()!="content-type"})
        rd = decode(r)
        if rd.get("statusCode") != 200:
            send_msg(cid, f"❌ Claim #{idx} register fail: {rd.get('message')}", kb_after())
            st["claim_idx"] += 1; return
        st["pending"] = {"sess":s,"uk":uk,"dk":dk,"mobile":mobile}
        st["waiting_otp"] = True
        send_msg(cid, msg_otp_prompt(idx, total, mobile), kb_active())
    except Exception as e:
        send_msg(cid, f"❌ Error: {e}", kb_after())

def finish_claim(cid, otp):
    st = USERS.get(cid, {}); st["waiting_otp"] = False
    pend = st.get("pending")
    if not pend: return
    idx = st.get("claim_idx", 1); total = st.get("total", 3)
    mobile = pend["mobile"]; per = st["persona"]
    try:
        s=pend["sess"]; uk=pend["uk"]; dk=pend["dk"]
        enc2 = encode_payload({"otp":otp,"userKey":uk}, dk)
        r = safe_request(s.post, f"{BASE_URL}/api/users/verify-otp/{uk}?t={int(time.time()*1000)}",
                         json={"data":enc2}, headers={**HEADERS,"Content-Type":"application/json"})
        rr = decode(r)
        if rr.get("statusCode") == 200:
            win_type = str(rr.get("win_type") or "none").lower()
            reward = rr.get("reward")
            is_win = (win_type not in ("","none","null")) and (reward is not None)
            if is_win:
                rv, rn = parse_reward(reward)
                msg = rr.get("message") or "CONGRATULATIONS YOU'VE WON!"
                send_photo_bytes(cid, get_img(WIN_IMG), msg_win(idx, mobile, per["email"], win_type, rv, rn, msg), kb_win_extra())
            else:
                msg = rr.get("message") or "Better luck next time"
                send_photo_bytes(cid, get_img(LOSE_IMG), msg_lose(idx, mobile, per["email"], msg), kb_win_extra())
        else:
            send_msg(cid, f"❌ OTP verify fail: {rr.get('message')}", kb_active())
    except Exception as e:
        send_msg(cid, f"❌ Error: {e}", kb_active())
    st["claim_idx"] += 1
    if st["claim_idx"] <= total:
        time.sleep(1)
        send_msg(cid, msg_starting(st["claim_idx"], total, mobile, per), kb_active())
        try:
            process_next_claim(cid)
        except Exception:
            time.sleep(3)
            process_next_claim(cid)
    else:
        send_msg(cid, "✅ <b>Claims finished.</b>", kb_after())

# ---------------- Polling ----------------
OFFSET = 0
def poll():
    global OFFSET
    while True:
        try:
            r = requests.get(f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates",
                             params={"offset":OFFSET,"timeout":25}, timeout=35).json()
            if not r.get("ok"): time.sleep(3); continue
            for u in r.get("result",[]):
                OFFSET = u["update_id"]+1
                if "message" in u:
                    m=u["message"]; cid=m["chat"]["id"]; txt=(m.get("text") or "").strip()
                    st=USERS.setdefault(cid,{})
                    if st.get("waiting_otp") and txt.isdigit() and len(txt)==6:
                        finish_claim(cid, txt); continue
                    if txt.startswith("/start"):
                        st.setdefault("solver", get_default_solver())
                        send_msg(cid, msg_manual(st.get("mode",3)), kb_mode())
                    elif txt.startswith("/solver"):
                        send_msg(cid, "Solver + key:\n<code>solvercf KEY</code>\n<code>2captcha KEY</code>\n<code>capsolver KEY</code>\n<code>anticaptcha KEY</code>\n<code>capmonster KEY</code>\n<code>yescaptcha KEY</code>\n<code>xsolve URL KEY</code>")
                        st["waiting_solver"]=True
                    elif st.get("waiting_solver"):
                        p=txt.split()
                        if len(p)>=2:
                            kind=p[0].lower(); key=p[-1]; base=p[1] if len(p)>=3 else ""
                            st["solver"]=Solver(kind,key,base); st["waiting_solver"]=False
                            send_msg(cid, f"✅ Solver set: {kind}")
                    else:
                        mob = clean_mobile(txt)
                        if mob: start_manual_claim(cid, mob)
                elif "callback_query" in u:
                    cq=u["callback_query"]; cid=cq["message"]["chat"]["id"]; d=cq["data"]; mid=cq["message"]["message_id"]
                    tg("answerCallbackQuery", {"callback_query_id":cq["id"]})
                    if d=="manual": send_msg(cid, msg_manual(USERS.get(cid,{}).get("mode",3)), kb_mode())
                    elif d.startswith("mode_"):
                        mode=int(d.split("_")[1]); USERS.setdefault(cid,{})["mode"]=mode
                        edit_msg(cid, mid, msg_manual(mode), kb_mode())
                    elif d=="cancel":
                        st=USERS.get(cid,{}); st["waiting_otp"]=False; st["pending"]=None; st["claim_idx"]=1
                        send_msg(cid, "🚫 <b>Claim cancelled.</b>", kb_after())
                    elif d=="menu": send_msg(cid, msg_manual(USERS.get(cid,{}).get("mode",3)), kb_mode())
                    elif d in ("mylink","profile","leaderboard"):
                        send_msg(cid, f"ℹ️ {d} — coming soon")
        except Exception as e:
            print("[poll]",e); time.sleep(2)

if __name__=="__main__":
    print("Bot started (3x default)"); poll()
