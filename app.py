from flask import Flask, request, jsonify, send_file
import requests
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO

app = Flask(__name__)

# ===== الإعدادات =====
VALID_KEY = "mehdi"
ICON_API = "https://iconapi.wasmer.app/"
DEFAULT_BG = "https://a.top4top.io/p_37167kgnl0.jpg"
FONT_PATH = "Oswald.ttf"

# ===== دوال مساعدة =====
def fetch_image(url):
    try:
        r = requests.get(url, timeout=10)
        if r.status_code == 200:
            return Image.open(BytesIO(r.content)).convert("RGBA")
    except:
        return None
    return None

def load_font(size):
    try:
        return ImageFont.truetype(FONT_PATH, size)
    except:
        return ImageFont.load_default()

@app.route("/")
def home():
    return jsonify({"message": "xza Panel Running ✅"})

@app.route("/banner", methods=["GET"])
def elegant_banner():
    uid = request.args.get("uid")
    key = request.args.get("key")

    if key != VALID_KEY:
        return jsonify({"error": "Wrong Key"}), 401
    if not uid:
        return jsonify({"error": "Missing UID"}), 400

    # ===== جلب بيانات اللاعب =====
    try:
        r = requests.get(f"https://xza-info-api-v2.vercel.app/player-info?uid={uid}&region=ME", timeout=10)
        if r.status_code != 200:
            return jsonify({"error": "Player Not Found"}), 404
        data = r.json()
    except:
        return jsonify({"error": "API Error"}), 500

    # ===== استخراج البيانات من API =====
    try:
        nickname = data.get("AccountName", "Unknown")
        level = data.get("AccountLevel", 0)
        liked = data.get("AccountLikes", 0)
        avatar_id = data.get("AccountAvatarId")
        banner_id = data.get("AccountBannerId")
        
        # تحويل القيم الرقمية
        if isinstance(liked, str):
            liked = int(liked)
        if isinstance(level, str):
            level = int(level)
    except Exception as e:
        return jsonify({"error": f"Data parsing error: {str(e)}"}), 500

    # ===== إعداد القماش =====
    W, H = 800, 400
    canvas = fetch_image(DEFAULT_BG)
    if not canvas:
        canvas = Image.new("RGBA", (W, H), (30, 30, 30, 255))
    else:
        canvas = canvas.resize((W, H), Image.Resampling.LANCZOS)

    draw = ImageDraw.Draw(canvas)
    font_small = load_font(20)

    # ===== البانر في منتصف الخلفية =====
    banner_width = 600
    banner_height = 160
    banner_x = (W - banner_width) // 2
    banner_y = (H - banner_height) // 2
    
    if banner_id and banner_id != 0 and banner_id != "null" and banner_id is not None:
        banner_img = fetch_image(f"{ICON_API}{banner_id}")
        if banner_img:
            banner_img = banner_img.resize((banner_width, banner_height), Image.Resampling.LANCZOS)
            canvas.paste(banner_img, (banner_x, banner_y), banner_img)
        else:
            overlay = Image.new("RGBA", (banner_width, banner_height), (0, 0, 0, 150))
            canvas.paste(overlay, (banner_x, banner_y), overlay)
    else:
        overlay = Image.new("RGBA", (banner_width, banner_height), (0, 0, 0, 150))
        canvas.paste(overlay, (banner_x, banner_y), overlay)

    # ===== اسم اللاعب فوق البانر =====
    if nickname:
        name_font = load_font(32)
        bbox = draw.textbbox((0, 0), nickname, font=name_font)
        name_text_width = bbox[2] - bbox[0]
        name_text_height = bbox[3] - bbox[1]
        name_x = banner_x + (banner_width - name_text_width) // 2
        name_y = banner_y - name_text_height - 10
        draw.text((name_x, name_y), nickname, font=name_font, fill=(255, 215, 0))

    # ===== دمج الأفاتار على اليسار =====
    avatar_size = 140
    avatar_x, avatar_y = 30, (H - avatar_size) // 2
    
    if avatar_id and avatar_id != 0 and avatar_id != "null" and avatar_id is not None:
        avatar_img = fetch_image(f"{ICON_API}{avatar_id}")
        if avatar_img:
            avatar_img = avatar_img.resize((avatar_size, avatar_size), Image.Resampling.LANCZOS)
            # إنشاء إطار أبيض للأفاتار
            border = Image.new("RGBA", (avatar_size + 6, avatar_size + 6), (255, 255, 255, 255))
            canvas.paste(border, (avatar_x - 3, avatar_y - 3))
            canvas.paste(avatar_img, (avatar_x, avatar_y), avatar_img)

    # ===== نصوص موزعة على أطراف الخلفية =====
    draw.text((30, 20), f"Level: {level}", font=font_small, fill=(255, 255, 255))
    draw.text((W - 180, 20), f"Likes: {liked}", font=font_small, fill=(255, 255, 255))
    draw.text((30, H - 30), "@xza_antiban", font=font_small, fill=(200, 200, 200))

    # ===== حفظ وإرسال الصورة =====
    img_io = BytesIO()
    canvas.save(img_io, "PNG")
    img_io.seek(0)
    return send_file(img_io, mimetype="image/png")

# ===== تشغيل محلي فقط =====
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)