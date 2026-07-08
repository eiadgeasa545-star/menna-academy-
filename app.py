from flask import Flask, request, jsonify
from flask_cors import CORS
import google.generativeai as genai
import os
import traceback

app = Flask(__name__)
CORS(app)

# ===== إعداد مفتاح API =====
API_KEY = os.environ.get("GEMINI_API_KEY")
if not API_KEY:
    print("⚠️ تحذير: لم يتم العثور على مفتاح API")

genai.configure(api_key=API_KEY)
model = genai.GenerativeModel('gemini-1.5-flash')

# ===== قاعدة المعرفة =====
KNOWLEDGE = """
أكاديمية منة الله لتحفيظ القرآن الكريم

📌 الباقات الشهرية:
- باقة 30 دقيقة (قرآن فقط): 4 حصص/160 ج.م، 8 حصص/320 ج.م، 12 حصة/480 ج.م
- باقة 45 دقيقة (قرآن + تجويد/تفسير): 4 حصص/240 ج.م، 8 حصص/480 ج.م، 12 حصة/720 ج.م
- باقة 60 دقيقة (قرآن + تجويد/تفسير/تربية): 4 حصص/320 ج.م، 8 حصص/640 ج.م، 12 حصة/960 ج.م

📌 الحصة التجريبية:
- مجانية بالكامل.
- مدتها 30 دقيقة.
- تُقدّم مرة واحدة لكل طالب جديد.

📌 سياسة الدفع:
- الدفع مقدم للشهر.
- يمكن تأجيل السداد حتى نهاية الحصة الثانية.
- بعد الحصة الثانية دون سداد، تُوقف الحصص.

📌 طرق التواصل:
- عبر واتساب أو البريد الإلكتروني.

📌 نظام التعليم:
- حفظ القرآن مع مراجعة.
- تجويد نظري وعملي.
- تفسير ميسر للآيات.
- دروس تربوية لبناء الشخصية.
"""

# ===== نقطة البداية =====
@app.route('/')
def home():
    return "مرحباً بك في أكاديمية منة الله 🤖"

# ===== نقطة الأسئلة =====
@app.route('/ask', methods=['POST'])
def ask():
    try:
        # 1- استقبال البيانات
        data = request.get_json()
        if not data:
            return jsonify({'answer': '⚠️ لم يتم إرسال بيانات صحيحة.'}), 400
        
        question = data.get('question', '').strip()
        student = data.get('student', {})
        
        if not question:
            return jsonify({'answer': '⚠️ من فضلك اكتب سؤالك.'}), 400
        
        # 2- بناء الرسالة
        student_info = f"الطالب: {student.get('name', 'غير معروف')}, عمره: {student.get('age', 'غير معروف')}"
        
        prompt = f"""
        أنت مساعد أكاديمية منة الله لتحفيظ القرآن.
        
        معلومات عن الطالب: {student_info}
        
        المعلومات المتاحة عن الأكاديمية:
        {KNOWLEDGE}
        
        سؤال المستخدم: {question}
        
        أجب بأسلوب ودود، واضح، ومختصر. استخدم الإيموجي 🌸🎓🌟.
        إذا كان السؤال عن الباقات، شجع المستخدم على تجربة الحصة المجانية.
        """
        
        # 3- توليد الرد
        response = model.generate_content(prompt)
        answer = response.text if response.text else "⚠️ عذراً، لم أستطع معالجة سؤالك."
        
        return jsonify({'answer': answer})
        
    except Exception as e:
        # 4- التعامل مع الأخطاء
        error_msg = str(e)
        print(f"❌ خطأ: {error_msg}")
        print(traceback.format_exc())
        return jsonify({'answer': f'⚠️ حدث خطأ: {error_msg[:100]}'}), 500

# ===== تشغيل التطبيق =====
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=True, host='0.0.0.0', port=port)