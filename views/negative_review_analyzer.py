import pandas as pd
import re

def language_selector():
    print("請選擇你希望使用的語言 / Please select your preferred language:")
    print("1️⃣ 中文")
    print("2️⃣ English")
    choice = input("請輸入 1 或 2 / Enter 1 or 2: ")
    return "zh" if choice.strip() == "1" else "en"

def load_csv():
    filepath = input("請輸入顧客評論 CSV 檔案路徑 / Enter path to your customer review CSV file: ")
    try:
        df = pd.read_csv(filepath)
        print("✅ 檔案成功載入 / File loaded successfully.")
        return df
    except Exception as e:
        print("❌ 載入失敗 / Failed to load file:", e)
        return None

def filter_negative_reviews(df):
    if 'rating' not in df.columns or 'review' not in df.columns:
        raise ValueError("❌ CSV 檔案需包含 'rating' 和 'review' 欄位 / CSV must include 'rating' and 'review' columns.")
    return df[df['rating'] <= 4]

def categorize_review(text, lang="en"):
    # Simple keyword-based classifier (can later expand into NLP)
    patterns = {
        'performance': r"(slow|lag|freeze|反應慢|卡|當機)",
        'quality': r"(broke|crack|壞|裂|品質差)",
        'design': r"(bad design|不合理|不好用|設計差)",
        'compatibility': r"(not compatible|不相容|不能用)",
        'safety': r"(fire|shock|overheat|燒|爆|安全問題)"
    }
    categories = []
    for cat, pat in patterns.items():
        if re.search(pat, text, flags=re.IGNORECASE):
            categories.append(cat)
    return categories if categories else ["other"]

def analyze_reviews(df, lang="en"):
    issues = {}
    quotes = {}
    for _, row in df.iterrows():
        review = row['review']
        cats = categorize_review(review, lang)
        for cat in cats:
            issues[cat] = issues.get(cat, 0) + 1
            if cat not in quotes:
                quotes[cat] = review
    return issues, quotes

def display_report(issues, quotes, total_reviews, lang="en"):
    if lang == "zh":
        print("\n📊 執行摘要：")
        print(f"共 {total_reviews} 則負面評論被分析，分類如下：\n")
        for cat, count in issues.items():
            percent = round((count / total_reviews) * 100, 2)
            print(f"🟠 問題類型：{cat} — {count} 則評論（{percent}%）")
            print(f"  範例評論：{quotes[cat]}")
    else:
        print("\n📊 Executive Summary:")
        print(f"{total_reviews} negative reviews were analyzed and categorized as follows:\n")
        for cat, count in issues.items():
            percent = round((count / total_reviews) * 100, 2)
            print(f"🟠 Issue Type: {cat} — {count} reviews ({percent}%)")
            print(f"  Sample Review: {quotes[cat]}")

# Main program
lang = language_selector()
df = load_csv()
if df is not None:
    negative_df = filter_negative_reviews(df)
    issues, quotes = analyze_reviews(negative_df, lang)
    display_report(issues, quotes, len(negative_df), lang)
