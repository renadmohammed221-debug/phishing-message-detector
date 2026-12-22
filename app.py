from flask import Flask, render_template, request
from detector import analyze

app = Flask(__name__)

VERDICTS = {
    "SAFE": "آمن نسبياً",
    "SUSPICIOUS": "مشبوه",
    "DANGEROUS": "خطير",
}

REASONS = {
    "urgency words": "كلمات استعجال أو تهديد",
    "asks you to act": "يطلب منك إجراءً أو بيانات",
    "lure / prize": "إغراء أو جائزة",
    "sensitive information": "يطلب معلومات حساسة",
    "no HTTPS": "رابط بدون تشفير HTTPS",
}


def translate_reason(reason):
    if reason in REASONS:
        return REASONS[reason]
    if reason.startswith("risky ending: "):
        return "امتداد موقع مشبوه: " + reason.replace("risky ending: ", "")
    if reason.startswith("short link: "):
        return "رابط مختصر يخفي الوجهة: " + reason.replace("short link: ", "")
    if reason.startswith("fake brand: "):
        return "الرابط ينتحل اسم جهة: " + reason.replace("fake brand: ", "")
    return reason


@app.route("/", methods=["GET", "POST"])
def home():
    result = None
    message = ""
    if request.method == "POST":
        message = request.form.get("message", "")
        score, verdict, reasons = analyze(message)
        result = {
            "score": score,
            "verdict": VERDICTS[verdict],
            "level": verdict.lower(),
            "reasons": [translate_reason(r) for r in reasons],
        }
    return render_template("index.html", message=message, result=result)


if __name__ == "__main__":
    app.run(debug=True)