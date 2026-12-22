import re

URGENCY = ["عاجل", "فورا", "خلال 24 ساعة", "تم إيقاف" , "معلق"]
ACTIONS = ["انقر على الرابط", "اضغط هنا", "سجل دخولك", "أرسل رمز التحقق" , "حدث بياناتك" , "ادخل على الرابط"]
LURES = ["ربحت", "مبروك", "جائزة", "هدية مجانية"]
SENSITIVE = ["رقم البطاقة", "كلمة المرور", "الرقم السري", "رقمك السري",]
DIACRITICS = re.compile("[\u064B-\u065F\u0670\u0640]")


def normalize(text):
    text = text.lower()
    text = DIACRITICS.sub("", text)
    for letter in "أإآ":
        text = text.replace(letter, "ا")
    text = text.replace("ى", "ي")
    text = text.replace("ة", "ه")
    return text
def find_hits(message, words):
    message = normalize(message)
    found = []
    for word in words:
        if normalize(word) in message:
            found.append(word)
    return found

RISKY_ENDINGS = [".xyz", ".top", ".click", ".tk"]
SHORTENERS = ["bit.ly", "tinyurl.com", "cutt.ly"]
BRANDS = {
    "stc": "stc.com.sa",
    "alrajhi": "alrajhibank.com.sa",
    "absher": "absher.sa",
    "nafath": "nafath.sa",
    "smsa": "smsaexpress.com",
    "paypal": "paypal.com",
}

def find_urls(message):
    return re.findall(r"https?://[^\s]+", message)

def get_domain(url):
    url = url.split("//")[1]
    return url.split("/")[0].lower()


def check_brand(url):
    domain = get_domain(url)
    for name, official in BRANDS.items():
        if name in domain:
            if domain != official and not domain.endswith("." + official):
                return "fake brand: " + name
    return None


def check_url(url):
    problems = []
    if url.startswith("http://"):
        problems.append("no HTTPS")
    for ending in RISKY_ENDINGS:
        if ending in url:
            problems.append("risky ending: " + ending)
    for site in SHORTENERS:
        if site in url:
            problems.append("short link: " + site)
    fake = check_brand(url)
    if fake:
        problems.append(fake)
    return problems


def analyze(message):
    score = 0
    reasons = []

    if find_hits(message, URGENCY):
        score += 20
        reasons.append("urgency words")
    if find_hits(message, ACTIONS):
        score += 15
        reasons.append("asks you to act")
    if find_hits(message, LURES):
        score += 30
        reasons.append("lure / prize")
    if find_hits(message, SENSITIVE):
        score += 30
        reasons.append("sensitive information")

    for url in find_urls(message):
        for problem in check_url(url):
            if problem.startswith("fake brand"):
                score += 30
            else:
                score += 15
            reasons.append(problem)

    if score > 100:
        score = 100

    if score >= 60:
        verdict = "DANGEROUS"
    elif score >= 30:
        verdict = "SUSPICIOUS"
    else:
        verdict = "SAFE"

    return score, verdict, reasons


TESTS = [
    ("عاجل تم إيقاف حسابك سجل دخولك http://bank-login.xyz/verify", True),
    ("مبروك ربحت جائزة اضغط هنا https://bit.ly/abc", True),
    ("عاجل أرسل رمز التحقق خلال 24 ساعة", True),
    ("مرحبا كيف حالك اليوم", False),
    ("اجتماع الفريق غدا الساعة 10 https://www.google.com", False),
    ("هدية مجانية لك", True),
    ("عاجل: تم تحديث سياسة الخصوصية في تطبيقنا", False),
    ("عزيزي العميل، تم خصم 50 ريال من حسابك. للاستفسار تواصل معنا", False),
    ("شحنتك تعذر توصيلها ادفع الرسوم http://smsa-track.click/ABC", True),
    ("حسابك البنكي معلق، ادخل على الرابط وحدث بياناتك https://alrajhi-secure.com", True),
    ("مبروك عليك الوظيفة الجديدة! اضغط هنا لتأكيد حضورك http://mycompany.com/event", False),
("تنبيه أمني: تم رصد دخول مشبوه لحسابك. أكد هويتك الآن https://stc-verify-account.top/login", True),
    ("مبروك! تم اختيارك للفوز بآيفون. ادفع رسوم الشحن فقط 20 ريال http://free-phone.click/win", True),
    ("عزيزي العميل بطاقتك ستنتهي صلاحيتها اليوم، حدّث بياناتك عبر الرابط https://bit.ly/3kd92", True),
    ("وزارة الداخلية: لديك مخالفة مرورية. سدد خلال 24 ساعة لتجنب الحجز http://moi-fines.xyz/pay", True),
    ("طردك وصل المستودع وبانتظار تأكيد العنوان ورقم البطاقة لإتمام التوصيل", True),
    ("تم استلام طلبك رقم 4821 وسيصلك خلال 3 أيام. شكرا لتسوقك معنا", False),
    ("تذكير: موعدك في العيادة غدا الساعة 5 مساء. نتمنى لك الصحة", False),
    ("رمز التحقق الخاص بك هو 5521 لا تشاركه مع أحد", False),
    ("عاجل: تم تغيير موعد الاجتماع إلى الساعة 3 العصر", False),
    ("اهلا، هذا رابط المحاضرة على زوم https://zoom.us/j/123456", False),
    ("تم إيقاف خدمة الجوال الخاصة بك، اتصل فورا لتفعيلها https://mobily-support.top/fix", True),
    ("عميلنا الكريم، فاتورتك المستحقة 320 ريال. سددها الآن لتفادي الفصل http://pay-bill.click/now", True),
    ("تهانينا! فزت بجائزة كبرى، أرسل رقمك السري لاستلامها", True),
    ("حاول شخص الدخول إلى حسابك من جهاز جديد. إذا لم تكن أنت أكد هويتك https://nafath-login.xyz", True),
    ("تم تحويل راتبك لحسابك بنجاح. شكرا لثقتك بنا", False),
    ("نذكرك بدفع فاتورة الكهرباء قبل نهاية الشهر عبر تطبيق الشركة", False),
    ("مرحبا، كيف حال الدراسة؟ لا تنسي مراجعة الدرس الجديد", False),
    ("تم شحن طلبك، يمكنك تتبعه من التطبيق", False),
    ("عاجل: اجتماع طارئ اليوم الساعة 12 في قاعة المؤتمرات", False),
    ("عرض خاص لعملائنا: خصم 20% على جميع المنتجات هذا الأسبوع", False),
    ("السلام عليكم ورحمة الله وبركاته تحية طيبة تم ترشيحك لحضور مقابلة وظيفية لدى شركة التفاعل الذكي، وذلك على أحد الشواغر المتاحة وفق التفاصيل التالية: المسميات الوظيفية: مبيعات هاتفية. خدمة عملاء (عربي – إنجليزي). متطلبات وتفاصيل الوظيفة: المؤهل العلمي: الثانوية العامة. الخبرة: لا تُشترط خبرة سابقة. اللغة الإنجليزية: مستوى متقدم (لوظيفة خدمة العملاء – المسار الإنجليزي فقط). مقر العمل: الرياض - أم الحمام. طبيعة العمل: مكتبي. أيام العمل: 5 أيام أسبوعياً. ساعات العمل: 9 ساعات يومياً. العمر: أقل من 30 سنة. الرواتب: المبيعات الهاتفية: 4,500 ريال + عمولات. خدمة العملاء: من 4,500 إلى 5,000 ريال. شروط الأهلية للمقابلة: ألا تكون مسجلاً في التأمينات الاجتماعية وقت إجراء المقابلة. ألا تكون قد سبق لك الاستفادة من برنامج مهارات التابع لصندوق تنمية الموارد البشرية (هدف). موعد المقابلة: يوم الأحد 20 ديسمبر 2026، الساعة 9:30 صباحاً. موقع المقابلة: مقر شركة ماكيسموس، حي البديعة - الدور الأول. https://maps.app.goo.gl/R4MqAG1MVg5maZyn6 ملاحظة: يرجى الالتزام بالزي السعودي، وإحضار نسخة محدثة من السيرة الذاتية. نتمنى لك التوفيق.", False),
    ("Hi user, Here are three easy ways to get back into Instagram. Log in without password Reset your password Or use this code in the app: 000000 If you didn’t request a login link or a password reset, you can ignore this message and learn more about why you may have received it. Only people who know your Instagram password or click the login link in this email can log into your account.", False),

]

if __name__ == "__main__":
    correct = 0
    for i, (message, is_phishing) in enumerate(TESTS, 1):
        score, verdict, reasons = analyze(message)
        flagged = verdict != "SAFE"
        if flagged == is_phishing:
            correct += 1
        else:
            print("WRONG test", i, "| score:", score, verdict, "| expected phishing:", is_phishing)

    print("correct:", correct, "of", len(TESTS))
    print("accuracy:", round(correct / len(TESTS) * 100), "%")
