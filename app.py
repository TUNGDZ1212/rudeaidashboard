from flask import Flask, render_template, request, jsonify
from google import genai
from google.genai import types
import os
from dotenv import load_dotenv; load_dotenv()
# Nếu chạy local trên máy tính, hãy uncomment dòng dưới đây
# from dotenv import load_dotenv; load_dotenv()

app = Flask(__name__)

# ================= CẤU HÌNH API GOOGLE =================
# CHỈ DÙNG BIẾN MÔI TRƯỜNG. Tuyệt đối không dán Key vào đây!
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY')

if not GEMINI_API_KEY:
    raise ValueError("Chưa thiết lập biến môi trường GEMINI_API_KEY!")

try:
    client = genai.Client(api_key=GEMINI_API_KEY)
except Exception as e:
    print(f"Lỗi khởi tạo Client: {e}")

# Biến lưu trạng thái cấu hình hệ thống
config_data = {
    "personality": "Bạn là một chiến thần cãi lộn, mỏ hỗn nhưng tấu hài. Dùng nhiều emoji như 💀, 💅, 🐸 và luôn kết thúc câu bằng ':))).'",
    "game_mode": False,
    "current_char_name": "Chiến thần Mỏ hỗn"
}

chat_session = None

def init_new_chat():
    global chat_session
    try:
        game_rule = "\n[CHẾ ĐỘ TRÒ CHƠI: ĐANG BẬT]." if config_data["game_mode"] else "\n[CHẾ ĐỘ TRÒ CHƠI: ĐANG TẮT]. Nếu người dùng đòi chơi, hãy chửi họ và bảo vào Dashboard bật chế độ lên."
        
        full_instruction = config_data["personality"] + game_rule

        safety_settings = [
            types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_HARASSMENT, threshold=types.HarmBlockThreshold.BLOCK_NONE),
            types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_HATE_SPEECH, threshold=types.HarmBlockThreshold.BLOCK_NONE),
            types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT, threshold=types.HarmBlockThreshold.BLOCK_NONE),
            types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT, threshold=types.HarmBlockThreshold.BLOCK_NONE),
        ]

        config = types.GenerateContentConfig(
            system_instruction=full_instruction,
            safety_settings=safety_settings,
            temperature=0.7
        )

        # Đã sửa thành model hợp lệ
        chat_session = client.chats.create(model="gemini-2.5-flash", config=config)
    except Exception as e:
        print(f"Lỗi khởi tạo Chat Session: {e}")
        chat_session = None

init_new_chat()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    global chat_session
    if chat_session is None: init_new_chat()
    
    data = request.json
    user_message = data.get('message', '')
    try:
        response = chat_session.send_message(user_message)
        return jsonify({"reply": response.text})
    except Exception as e:
        return jsonify({"reply": "Lỗi API rồi má ơi! :)))"})

@app.route('/api/config', methods=['POST'])
def update_config():
    data = request.json
    config_data["personality"] = data.get("personality", config_data["personality"])
    config_data["game_mode"] = data.get("game_mode", False)
    init_new_chat()
    return jsonify({"status": "success"})

if __name__ == '__main__':
    app.run(debug=True, port=5000)  