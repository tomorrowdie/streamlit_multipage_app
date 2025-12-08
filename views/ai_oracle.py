"""
易經占卜 - I Ching Coin Divination
Three-coin method with full 64 hexagram lookup
"""

import streamlit as st
import random
from openai import OpenAI

# 64 卦 data: (name_chinese, name_pinyin, name_english)
HEXAGRAMS = {
    "111111": ("乾", "Qián", "The Creative (Heaven)"),
    "000000": ("坤", "Kūn", "The Receptive (Earth)"),
    "100010": ("屯", "Zhūn", "Difficulty at the Beginning"),
    "010001": ("蒙", "Méng", "Youthful Folly"),
    "111010": ("需", "Xū", "Waiting"),
    "010111": ("訟", "Sòng", "Conflict"),
    "010000": ("師", "Shī", "The Army"),
    "000010": ("比", "Bǐ", "Holding Together"),
    "111011": ("小畜", "Xiǎo Chù", "Small Taming"),
    "110111": ("履", "Lǚ", "Treading"),
    "111000": ("泰", "Tài", "Peace"),
    "000111": ("否", "Pǐ", "Standstill"),
    "101111": ("同人", "Tóng Rén", "Fellowship"),
    "111101": ("大有", "Dà Yǒu", "Great Possession"),
    "001000": ("謙", "Qiān", "Modesty"),
    "000100": ("豫", "Yù", "Enthusiasm"),
    "100110": ("隨", "Suí", "Following"),
    "011001": ("蠱", "Gǔ", "Work on the Decayed"),
    "110000": ("臨", "Lín", "Approach"),
    "000011": ("觀", "Guān", "Contemplation"),
    "100101": ("噬嗑", "Shì Kè", "Biting Through"),
    "101001": ("賁", "Bì", "Grace"),
    "000001": ("剝", "Bō", "Splitting Apart"),
    "100000": ("復", "Fù", "Return"),
    "100111": ("無妄", "Wú Wàng", "Innocence"),
    "111001": ("大畜", "Dà Chù", "Great Taming"),
    "100001": ("頤", "Yí", "Nourishment"),
    "011110": ("大過", "Dà Guò", "Great Exceeding"),
    "010010": ("坎", "Kǎn", "The Abysmal (Water)"),
    "101101": ("離", "Lí", "The Clinging (Fire)"),
    "001110": ("咸", "Xián", "Influence"),
    "011100": ("恆", "Héng", "Duration"),
    "001111": ("遯", "Dùn", "Retreat"),
    "111100": ("大壯", "Dà Zhuàng", "Great Power"),
    "000101": ("晉", "Jìn", "Progress"),
    "101000": ("明夷", "Míng Yí", "Darkening of the Light"),
    "101011": ("家人", "Jiā Rén", "The Family"),
    "110101": ("睽", "Kuí", "Opposition"),
    "001010": ("蹇", "Jiǎn", "Obstruction"),
    "010100": ("解", "Xiè", "Deliverance"),
    "110001": ("損", "Sǔn", "Decrease"),
    "100011": ("益", "Yì", "Increase"),
    "111110": ("夬", "Guài", "Breakthrough"),
    "011111": ("姤", "Gòu", "Coming to Meet"),
    "000110": ("萃", "Cuì", "Gathering Together"),
    "011000": ("升", "Shēng", "Pushing Upward"),
    "010110": ("困", "Kùn", "Oppression"),
    "011010": ("井", "Jǐng", "The Well"),
    "101110": ("革", "Gé", "Revolution"),
    "011101": ("鼎", "Dǐng", "The Cauldron"),
    "100100": ("震", "Zhèn", "The Arousing (Thunder)"),
    "001001": ("艮", "Gèn", "Keeping Still (Mountain)"),
    "001011": ("漸", "Jiàn", "Development"),
    "110100": ("歸妹", "Guī Mèi", "The Marrying Maiden"),
    "101100": ("豐", "Fēng", "Abundance"),
    "001101": ("旅", "Lǚ", "The Wanderer"),
    "011011": ("巽", "Xùn", "The Gentle (Wind)"),
    "110110": ("兌", "Duì", "The Joyous (Lake)"),
    "010011": ("渙", "Huàn", "Dispersion"),
    "110010": ("節", "Jié", "Limitation"),
    "110011": ("中孚", "Zhōng Fú", "Inner Truth"),
    "001100": ("小過", "Xiǎo Guò", "Small Exceeding"),
    "101010": ("既濟", "Jì Jì", "After Completion"),
    "010101": ("未濟", "Wèi Jì", "Before Completion"),
}

# Line descriptions
LINE_INFO = {
    6: {"name": "老陰", "symbol": "⚋", "changing": True, "base": 0, "description": "Old Yin → transforms to Yang"},
    7: {"name": "少陽", "symbol": "⚊", "changing": False, "base": 1, "description": "Young Yang → stable"},
    8: {"name": "少陰", "symbol": "⚋", "changing": False, "base": 0, "description": "Young Yin → stable"},
    9: {"name": "老陽", "symbol": "⚊", "changing": True, "base": 1, "description": "Old Yang → transforms to Yin"},
}

def toss_three_coins():
    """Toss 3 coins and return results"""
    # 2 = 字 (Yin/Tails), 3 = 公 (Yang/Heads)
    coins = [random.choice([2, 3]) for _ in range(3)]
    return coins, sum(coins)

def get_hexagram_binary(lines):
    """Convert 6 line values to binary string (bottom to top)"""
    binary = ""
    for value in lines:
        binary += str(LINE_INFO[value]["base"])
    return binary

def get_changed_hexagram_binary(lines):
    """Get the changed hexagram binary if there are changing lines"""
    binary = ""
    for value in lines:
        info = LINE_INFO[value]
        if info["changing"]:
            # Flip the value
            binary += str(1 - info["base"])
        else:
            binary += str(info["base"])
    return binary

def display_hexagram_visual(lines, title=""):
    """Display hexagram as visual lines"""
    # Display from top (line 6) to bottom (line 1)
    visual_lines = []
    for i, value in enumerate(reversed(lines), 1):
        info = LINE_INFO[value]
        line_num = 7 - i  # Convert to traditional numbering (bottom=1)

        if info["base"] == 1:  # Yang line
            if info["changing"]:
                visual_lines.append(f"━━━━━━━━━ ○  第{line_num}爻 (老陽變)")
            else:
                visual_lines.append(f"━━━━━━━━━    第{line_num}爻")
        else:  # Yin line
            if info["changing"]:
                visual_lines.append(f"━━━  ━━━ ✕  第{line_num}爻 (老陰變)")
            else:
                visual_lines.append(f"━━━  ━━━    第{line_num}爻")

    return "\n".join(visual_lines)

def show_page():
    # Custom CSS for better styling
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Serif+TC:wght@400;700&display=swap');

    .main-title {
        font-family: 'Noto Serif TC', serif;
        text-align: center;
        font-size: 3rem;
        color: #8B4513;
        margin-bottom: 0.5rem;
    }
    .subtitle {
        text-align: center;
        color: #666;
        margin-bottom: 2rem;
    }
    .hexagram-display {
        font-family: monospace;
        font-size: 1.2rem;
        background: linear-gradient(135deg, #f5f0e6 0%, #e8e0d0 100%);
        padding: 1.5rem;
        border-radius: 10px;
        border: 2px solid #8B4513;
        white-space: pre;
        line-height: 1.8;
        color: #000000;
    }
    .hexagram-name {
        font-family: 'Noto Serif TC', serif;
        font-size: 2.5rem;
        text-align: center;
        color: #8B4513;
        margin: 1rem 0;
    }
    .toss-result {
        background: #faf8f5;
        padding: 0.8rem;
        border-radius: 8px;
        margin: 0.5rem 0;
        border-left: 4px solid #8B4513;
        color: #000000;
    }
    .coin {
        display: inline-block;
        width: 40px;
        height: 40px;
        border-radius: 50%;
        text-align: center;
        line-height: 40px;
        margin: 0 5px;
        font-weight: bold;
    }
    .coin-yang {
        background: #FFD700;
        color: #8B4513;
    }
    .coin-yin {
        background: #4a4a4a;
        color: white;
    }
    .changing-line {
        color: #c41e3a;
        font-weight: bold;
    }
    .yin-yang {
        font-size: 4rem;
        text-align: center;
        animation: rotate 10s linear infinite;
    }
    @keyframes rotate {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }
    </style>
    """, unsafe_allow_html=True)

    # Get API key from secrets
    try:
        api_key = st.secrets.get("DEEPSEEK_API_KEY", None)
    except Exception:
        api_key = None

    # Show friendly warning if API key is missing
    if not api_key:
        st.warning("⚠️ DeepSeek API key not configured in secrets. The AI Oracle interpretation feature will be disabled. Please configure your secrets.toml file to enable this feature.")

    # Also store in session state for compatibility
    st.session_state['global_deepseek_key'] = api_key

    # Header
    st.markdown('<div class="yin-yang">☯️</div>', unsafe_allow_html=True)
    st.markdown('<h1 class="main-title">易經占卜</h1>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">Three Coin Method | 三錢法</p>', unsafe_allow_html=True)

    # Instructions
    with st.expander("📖 使用說明 | Instructions"):
        st.markdown("""
        ### 擲幣方法 Coin Method

        每次擲三枚硬幣：
        - **公 (陽/Heads)** = 3 分
        - **字 (陰/Tails)** = 2 分

        三枚硬幣相加：
        | 總數 | 爻象 | 符號 | 變化 |
        |------|------|------|------|
        | 6 | 老陰 | ⚋ | 變陽 |
        | 7 | 少陽 | ⚊ | 不變 |
        | 8 | 少陰 | ⚋ | 不變 |
        | 9 | 老陽 | ⚊ | 變陰 |

        擲六次，從下往上畫出六爻，組成一個卦。
        """)

    st.divider()

    # Initialize session state
    if "tosses" not in st.session_state:
        st.session_state.tosses = []
    if "current_toss" not in st.session_state:
        st.session_state.current_toss = 0

    # Control buttons
    col1, col2, col3 = st.columns([1, 1, 1])

    with col1:
        if st.button("🎲 擲幣 Toss", type="primary", disabled=st.session_state.current_toss >= 6):
            coins, total = toss_three_coins()
            st.session_state.tosses.append({"coins": coins, "total": total})
            st.session_state.current_toss += 1
            st.rerun()

    with col2:
        if st.button("⚡ 一次擲完 All 6"):
            st.session_state.tosses = []
            for _ in range(6):
                coins, total = toss_three_coins()
                st.session_state.tosses.append({"coins": coins, "total": total})
            st.session_state.current_toss = 6
            st.rerun()

    with col3:
        if st.button("🔄 重新開始 Reset"):
            st.session_state.tosses = []
            st.session_state.current_toss = 0
            st.rerun()

    # Progress
    st.progress(st.session_state.current_toss / 6)
    st.caption(f"已擲 {st.session_state.current_toss} / 6 次")

    # Display tosses
    if st.session_state.tosses:
        st.subheader("📊 擲幣記錄 | Toss Results")

        for i, toss in enumerate(st.session_state.tosses):
            coins = toss["coins"]
            total = toss["total"]
            info = LINE_INFO[total]

            # Format coin display
            coin_display = ""
            for c in coins:
                if c == 3:
                    coin_display += "🟡公 "
                else:
                    coin_display += "⚫字 "

            changing_class = "changing-line" if info["changing"] else ""

            st.markdown(f"""
            <div class="toss-result">
                <strong>第 {i+1} 爻:</strong> {coin_display} = <strong>{total}</strong> →
                <span class="{changing_class}">{info["name"]} {info["symbol"]}</span>
                <small>({info["description"]})</small>
            </div>
            """, unsafe_allow_html=True)

    # Display hexagram when complete
    if st.session_state.current_toss == 6:
        st.divider()
        st.subheader("☯️ 占卜結果 | Divination Result")

        lines = [t["total"] for t in st.session_state.tosses]
        binary = get_hexagram_binary(lines)

        # Get hexagram info
        if binary in HEXAGRAMS:
            hex_chinese, hex_pinyin, hex_english = HEXAGRAMS[binary]
        else:
            hex_chinese, hex_pinyin, hex_english = "未知", "Unknown", "Unknown Hexagram"

        # Display main hexagram
        col1, col2 = st.columns([1, 1])

        with col1:
            st.markdown("### 本卦 Primary Hexagram")
            st.markdown(f'<div class="hexagram-name">{hex_chinese}</div>', unsafe_allow_html=True)
            st.markdown(f"**{hex_pinyin}** - {hex_english}")
            st.markdown(f'<div class="hexagram-display">{display_hexagram_visual(lines)}</div>', unsafe_allow_html=True)

        # Check for changing lines
        has_changing = any(LINE_INFO[v]["changing"] for v in lines)

        if has_changing:
            changed_binary = get_changed_hexagram_binary(lines)
            if changed_binary in HEXAGRAMS:
                changed_chinese, changed_pinyin, changed_english = HEXAGRAMS[changed_binary]
            else:
                changed_chinese, changed_pinyin, changed_english = "未知", "Unknown", "Unknown Hexagram"

            with col2:
                st.markdown("### 變卦 Changed Hexagram")
                st.markdown(f'<div class="hexagram-name">{changed_chinese}</div>', unsafe_allow_html=True)
                st.markdown(f"**{changed_pinyin}** - {changed_english}")

                # Create changed lines visualization
                changed_lines = []
                for v in lines:
                    info = LINE_INFO[v]
                    if info["changing"]:
                        # Create a pseudo value for the changed line
                        changed_lines.append(7 if info["base"] == 0 else 8)
                    else:
                        changed_lines.append(v)

                st.markdown(f'<div class="hexagram-display">{display_hexagram_visual(changed_lines)}</div>', unsafe_allow_html=True)

        # Summary
        st.divider()
        st.markdown("### 📝 卦象總結 | Summary")

        changing_positions = [i+1 for i, v in enumerate(lines) if LINE_INFO[v]["changing"]]

        summary_text = f"""
        **本卦 Primary:** {hex_chinese} ({hex_pinyin}) - {hex_english}

        **二進制 Binary:** {binary}
        """

        if has_changing:
            summary_text += f"""

        **變爻位置 Changing Lines:** 第 {', '.join(map(str, changing_positions))} 爻

        **變卦 Changed:** {changed_chinese} ({changed_pinyin}) - {changed_english}
        """
        else:
            summary_text += "\n\n**無變爻 No changing lines**"

        st.markdown(summary_text)

        # AI Oracle Integration
        st.divider()

        # Language selector
        target_language = st.selectbox(
            "🗣️ Select Output Language | 選擇語言",
            ["English", "Traditional Chinese (繁體中文)", "Simplified Chinese (简体中文)", "Japanese (日本語)"]
        )

        if st.button("🔮 Ask AI Oracle for Interpretation", type="primary"):
            if not api_key:
                st.error("⚠️ Please enter your DeepSeek API Key in the sidebar to use the AI Oracle.")
            else:
                # Construct Prompt
                changing_lines_text = f"第 {', '.join(map(str, changing_positions))} 爻" if has_changing else "None"
                changed_hexagram_text = f"{changed_chinese} ({changed_pinyin}) - {changed_english}" if has_changing else "None"

                prompt = f"""
You are a wise I Ching Master. Interpret this divination result:

Hexagram: {hex_chinese} ({hex_pinyin}) - {hex_english}
Changing Lines: {changing_lines_text}
Result Hexagram: {changed_hexagram_text}

Context: Provide a concise, modern business or life strategy insight based on this result. Focus on practical wisdom that can be applied today.

**Please provide the response in {target_language}.**
"""

                # Call DeepSeek (OpenAI Compatible)
                try:
                    with st.spinner("🔮 Consulting the AI Oracle..."):
                        client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
                        stream = client.chat.completions.create(
                            model="deepseek-chat",
                            messages=[{"role": "user", "content": prompt}],
                            stream=True,
                        )

                        st.markdown("### 🤖 AI Oracle Interpretation")
                        st.write_stream(stream)
                except Exception as e:
                    st.error(f"❌ AI Error: {e}")

        # Raw data for reference
        with st.expander("🔍 詳細數據 | Raw Data"):
            result_data = {
                "tosses": st.session_state.tosses,
                "primary_hexagram": {
                    "binary": binary,
                    "chinese": hex_chinese,
                    "pinyin": hex_pinyin,
                    "english": hex_english
                },
                "changing_lines": changing_positions,
            }
            if has_changing:
                result_data["changed_hexagram"] = {
                    "binary": changed_binary,
                    "chinese": changed_chinese,
                    "pinyin": changed_pinyin,
                    "english": changed_english
                }
            st.json(result_data)

    # Footer
    st.divider()
    st.caption("易經占卜 | I Ching Divination Tool | Built with Streamlit")
