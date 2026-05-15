#!/usr/bin/env python
# encoding: utf-8
"""
@author: Datawhale
@file: main_mind.py
@time: 2025/7/21 13:57
@project: resonant-soul
@desc: 
"""

import gradio as gr

from api.apps.admin_app import get_all_users, update_user_status, delete_user
from api.apps.conversation_app import process_user_input
from api.apps.emotion_app import get_all_emotion_records
from api.apps.sas_app import process_sas_scores
from api.apps.statistics_app import generate_stats_charts, get_stats_text
from api.apps.user_app import user_login, user_register, get_user_info_by_username, update_password, get_user_info_by_id

# SAS焦虑自评量表题目
sas_questions = [
    "我感到比平常更加紧张和焦虑",
    "我无缘无故地感到害怕",
    "我容易心烦意乱或感到恐慌",
    "我感到我的身体好像被分成几块",
    "我感到一切都很好，不会发生什么不幸"
]

# 放松训练指导内容
relaxation_guides = {
    "呼吸放松": """
    1. 找一个安静、舒适的地方坐下
    2. 缓慢吸气，数4秒
    3. 屏住呼吸，数4秒
    4. 缓慢呼气，数6秒
    5. 重复以上步骤5-10次
    """,
    "渐进性肌肉放松": """
    1. 从脚趾开始，绷紧肌肉5秒
    2. 完全放松10秒
    3. 逐渐向上移动到小腿、大腿
    4. 继续到腹部、胸部、手臂
    5. 最后是面部肌肉
    """,
    "正念冥想": """
    1. 选择一个安静的环境
    2. 采用舒适的坐姿
    3. 闭上眼睛，关注呼吸
    4. 让思绪自然流动
    5. 温和地将注意力带回呼吸
    """
}

is_logged_in = False


AUTH_CSS = """
/* ===== CSS Variables: Light & Dark ===== */
:root {
    --bg-page: #fef3e8;
    --bg-gradient: linear-gradient(135deg, #fef3e8 0%, #ffe8d6 30%, #fce4d4 60%, #fdf0e6 100%);
    --bg-card: #ffffff;
    --bg-input: #fdfaf7;
    --bg-tab-nav: #faf5f0;
    --bg-tab-active: #ffffff;
    --text-title: #e07b3c;
    --text-subtitle: #b8a08a;
    --text-label: #6b5a4e;
    --text-body: #444444;
    --text-status: #5a9e6f;
    --border-input: #f0e0d0;
    --border-focus: #f08c4b;
    --shadow-card: 0 4px 6px rgba(240,140,75,0.06), 0 10px 40px rgba(240,140,75,0.10);
    --shadow-btn: 0 4px 14px rgba(240,140,75,0.28);
    --shadow-btn-hover: 0 6px 20px rgba(240,140,75,0.38);
    --shadow-tab: 0 2px 8px rgba(240,140,75,0.12);
    --btn-gradient: linear-gradient(135deg, #f08c4b 0%, #f5a623 100%);
    --btn-gradient-hover: linear-gradient(135deg, #e07b3c 0%, #f08c4b 100%);
    --toggle-bg: #faf5f0;
    --toggle-text: #b8a08a;
}

.dark {
    --bg-page: #121212;
    --bg-gradient: linear-gradient(135deg, #0f0f1a 0%, #16162a 50%, #0f0f1a 100%);
    --bg-card: #1e1e2e;
    --bg-input: #2a2a3e;
    --bg-tab-nav: #2a2a3e;
    --bg-tab-active: #3a3a50;
    --text-title: #f0a060;
    --text-subtitle: #8888a0;
    --text-label: #a0a0b8;
    --text-body: #c0c0d0;
    --text-status: #6fcf8f;
    --border-input: #3a3a50;
    --border-focus: #f0a060;
    --shadow-card: 0 4px 6px rgba(0,0,0,0.3), 0 10px 40px rgba(0,0,0,0.4);
    --shadow-btn: 0 4px 14px rgba(240,160,96,0.2);
    --shadow-btn-hover: 0 6px 20px rgba(240,160,96,0.3);
    --shadow-tab: 0 2px 8px rgba(0,0,0,0.3);
    --btn-gradient: linear-gradient(135deg, #e08040 0%, #f0a060 100%);
    --btn-gradient-hover: linear-gradient(135deg, #d07030 0%, #e09050 100%);
    --toggle-bg: #2a2a3e;
    --toggle-text: #8888a0;
}

/* ===== Global ===== */
html, body, .gradio-container, .contain, .app, #root {
    background: var(--bg-page) !important;
    color: var(--text-body) !important;
    transition: background 0.35s ease, color 0.35s ease;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, "Noto Sans SC", sans-serif;
}
.gradio-container {
    max-width: 100% !important;
    padding: 0 !important;
}
/* base button resets */
button, .gr-button {
    border-radius: 10px !important;
    font-weight: 500 !important;
    transition: all 0.2s ease !important;
}
button:hover, .gr-button:hover {
    opacity: 0.9;
}
/* textarea / input base */
textarea, input[type="text"], input[type="password"], input[type="number"] {
    border-radius: 10px !important;
    padding: 10px 14px !important;
    font-size: 14px !important;
}
/* markdown / prose */
.prose, .md, .markdown {
    color: var(--text-body) !important;
}
/* dataframes */
table, .dataframe {
    border-radius: 12px !important;
    overflow: hidden !important;
}
th {
    background: var(--bg-tab-nav) !important;
    color: var(--text-label) !important;
    font-weight: 600 !important;
    padding: 10px 14px !important;
}
td {
    padding: 8px 14px !important;
    border-color: var(--border-input) !important;
}
/* slider */
.gr-slider input[type="range"] {
    accent-color: var(--border-focus);
}
/* radio */
.gr-radio label {
    color: var(--text-label) !important;
}

/* ===== Theme Toggle Button ===== */
#theme-toggle-wrap {
    display: flex;
    justify-content: flex-end;
    margin-bottom: 0;
    position: relative;
    z-index: 10;
}
#theme-toggle {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 6px 14px;
    font-size: 13px;
    font-weight: 500;
    color: var(--toggle-text);
    background: var(--toggle-bg);
    border: 1.5px solid var(--border-input);
    border-radius: 20px;
    cursor: pointer;
    transition: all 0.3s ease;
    outline: none;
    line-height: 1;
}
#theme-toggle:hover {
    border-color: var(--border-focus);
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
}
#theme-toggle .icon-sun, #theme-toggle .icon-moon {
    font-size: 16px;
    line-height: 1;
}
.dark #theme-toggle .icon-sun  { display: inline; }

/* Light mode (default): show moon, hide sun */
#theme-toggle .icon-moon { display: inline; }
#theme-toggle .icon-sun  { display: none;  }
.dark #theme-toggle .icon-moon { display: none;  }

/* ===== Auth Panel ===== */
#auth-panel {
    min-height: 100vh;
    background: var(--bg-gradient);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 20px;
    box-sizing: border-box;
    transition: background 0.35s ease;
}
#auth-card {
    width: 100%;
    max-width: 440px;
    background: var(--bg-card);
    border-radius: 24px;
    box-shadow: var(--shadow-card);
    padding: 44px 40px 36px;
    margin: 0 auto;
    box-sizing: border-box;
    transition: background 0.35s ease, box-shadow 0.35s ease;
}
#auth-header {
    text-align: center;
    margin-bottom: 32px;
}
#auth-header .icon {
    font-size: 48px;
    margin-bottom: 8px;
    display: block;
}
#auth-header .title {
    font-size: 26px;
    font-weight: 700;
    color: var(--text-title);
    margin: 0 0 6px;
    letter-spacing: 0.02em;
    transition: color 0.35s ease;
}
#auth-header .subtitle {
    font-size: 14px;
    color: var(--text-subtitle);
    font-weight: 400;
    margin: 0;
    transition: color 0.35s ease;
}

/* ===== Tabs ===== */
#auth-tabs {
    border: none;
}
#auth-tabs .tab-nav {
    display: flex;
    justify-content: center;
    gap: 0;
    margin-bottom: 28px;
    background: var(--bg-tab-nav);
    border-radius: 12px;
    padding: 4px;
    transition: background 0.35s ease;
}
#auth-tabs button {
    flex: 1;
    padding: 10px 0;
    font-size: 15px;
    font-weight: 500;
    border: none;
    border-radius: 10px;
    cursor: pointer;
    color: var(--toggle-text);
    background: transparent;
    transition: all 0.25s ease;
}
#auth-tabs button.selected {
    background: var(--bg-tab-active);
    color: var(--text-title);
    font-weight: 600;
    box-shadow: var(--shadow-tab);
}

/* ===== Form Inputs ===== */
#auth-card input[type="text"],
#auth-card input[type="password"] {
    border: 1.5px solid var(--border-input) !important;
    border-radius: 12px !important;
    padding: 12px 16px !important;
    font-size: 15px !important;
    background: var(--bg-input) !important;
    color: var(--text-body) !important;
    transition: border-color 0.25s, box-shadow 0.25s, background 0.35s, color 0.35s !important;
    width: 100% !important;
    box-sizing: border-box !important;
}
#auth-card input[type="text"]:focus,
#auth-card input[type="password"]:focus {
    border-color: var(--border-focus) !important;
    box-shadow: 0 0 0 3px rgba(240,140,75,0.10) !important;
    outline: none !important;
}
#auth-card label {
    font-size: 14px;
    font-weight: 500;
    color: var(--text-label);
    margin-bottom: 6px;
}

/* ===== Buttons ===== */
#login-btn, #register-btn {
    width: 100% !important;
    padding: 13px 0 !important;
    font-size: 16px !important;
    font-weight: 600 !important;
    border-radius: 12px !important;
    border: none !important;
    background: var(--btn-gradient) !important;
    color: #ffffff !important;
    cursor: pointer !important;
    transition: all 0.25s ease !important;
    letter-spacing: 0.03em !important;
    box-shadow: var(--shadow-btn) !important;
    margin-top: 8px !important;
}
#login-btn:hover, #register-btn:hover {
    transform: translateY(-1px) !important;
    box-shadow: var(--shadow-btn-hover) !important;
    background: var(--btn-gradient-hover) !important;
}

/* ===== Status Text ===== */
#login-status label,
#reg-status label {
    display: none !important;
}
#login-status textarea,
#reg-status textarea {
    text-align: center !important;
    margin-top: 8px !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    border: none !important;
    background: transparent !important;
    resize: none !important;
    color: var(--text-status) !important;
}

/* ===== Tab Container ===== */
#auth-tabs .tab-container {
    padding: 0 !important;
}

/* ===== Dark mode: Gradio component overrides ===== */
.dark .gradio-container,
.dark .contain,
.dark .app {
    background: var(--bg-page) !important;
}
.dark .gradio-container *,
.dark .prose,
.dark .markdown,
.dark p,
.dark h1, .dark h2, .dark h3,
.dark h4, .dark h5, .dark h6 {
    color: var(--text-body) !important;
}
.dark label {
    color: var(--text-label) !important;
}
.dark textarea,
.dark input[type="text"],
.dark input[type="password"],
.dark input[type="number"],
.dark select {
    background: var(--bg-input) !important;
    color: var(--text-body) !important;
    border-color: var(--border-input) !important;
}
.dark .tab-nav {
    background: var(--bg-tab-nav) !important;
}
.dark .tab-nav button {
    color: var(--text-subtitle) !important;
}
.dark .tab-nav button.selected {
    background: var(--bg-tab-active) !important;
    color: var(--text-title) !important;
}
.dark table,
.dark .dataframe,
.dark .table-wrap {
    background: var(--bg-card) !important;
    color: var(--text-body) !important;
}
.dark th {
    background: var(--bg-tab-nav) !important;
    color: var(--text-label) !important;
}
.dark td {
    border-color: var(--border-input) !important;
}
.dark button:not(#login-btn):not(#register-btn) {
    background: var(--bg-tab-nav) !important;
    color: var(--text-body) !important;
    border-color: var(--border-input) !important;
}

/* ===== Cartoon Mascot ===== */
.mascot-area {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 20px;
    padding: 20px 20px 12px;
    flex-wrap: wrap;
    position: relative;
}
.mascot-wrap {
    position: relative;
    width: 110px;
    height: 130px;
    flex-shrink: 0;
}
.mascot {
    position: relative;
    animation: mascot-float 3s ease-in-out infinite;
}
@keyframes mascot-float {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-10px); }
}
.mascot-body {
    width: 90px;
    height: 96px;
    background: linear-gradient(180deg, #ffb347 0%, #f08c4b 100%);
    border-radius: 45px 45px 40px 40px;
    position: relative;
    margin: 0 auto;
    box-shadow: 0 6px 20px rgba(240,140,75,0.30), inset 0 -8px 16px rgba(0,0,0,0.08);
}
/* ears */
.mascot-body::before,
.mascot-body::after {
    content: '';
    position: absolute;
    top: -14px;
    width: 26px;
    height: 30px;
    background: #f08c4b;
    border-radius: 50% 50% 30% 30%;
    z-index: -1;
}
.mascot-body::before { left: 8px; transform: rotate(-15deg); }
.mascot-body::after  { right: 8px; transform: rotate(15deg); }
/* inner ear */
.mascot-inner-ear {
    position: absolute;
    top: -8px;
    width: 14px;
    height: 16px;
    background: #fdd6b0;
    border-radius: 50% 50% 30% 30%;
    z-index: -1;
}
.mascot-inner-ear.left  { left: 14px; transform: rotate(-15deg); }
.mascot-inner-ear.right { right: 14px; transform: rotate(15deg); }
/* eyes */
.mascot-eyes {
    display: flex;
    justify-content: center;
    gap: 20px;
    padding-top: 28px;
    position: relative;
    z-index: 2;
}
.mascot-eye {
    width: 14px;
    height: 16px;
    background: #3d2b1f;
    border-radius: 50%;
    position: relative;
    animation: mascot-blink 4s ease-in-out infinite;
}
@keyframes mascot-blink {
    0%, 45%, 55%, 100% { transform: scaleY(1); }
    50% { transform: scaleY(0.1); }
}
.mascot-eye::after {
    content: '';
    position: absolute;
    width: 5px;
    height: 5px;
    background: #fff;
    border-radius: 50%;
    top: 3px;
    left: 3px;
}
/* cheeks */
.mascot-cheeks {
    display: flex;
    justify-content: center;
    gap: 38px;
    position: relative;
    z-index: 2;
    margin-top: 4px;
}
.mascot-cheek {
    width: 16px;
    height: 10px;
    background: rgba(255,150,150,0.45);
    border-radius: 50%;
}
/* mouth */
.mascot-mouth {
    width: 16px;
    height: 8px;
    border-bottom: 2.5px solid #c06a3a;
    border-radius: 0 0 10px 10px;
    margin: 6px auto 0;
    position: relative;
    z-index: 2;
}
/* belly */
.mascot-belly {
    width: 46px;
    height: 36px;
    background: rgba(255,255,255,0.2);
    border-radius: 50%;
    position: absolute;
    bottom: 12px;
    left: 50%;
    transform: translateX(-50%);
}
/* ground shadow */
.mascot-shadow {
    width: 64px;
    height: 10px;
    background: rgba(0,0,0,0.08);
    border-radius: 50%;
    margin: 6px auto 0;
    animation: shadow-pulse 3s ease-in-out infinite;
}
@keyframes shadow-pulse {
    0%, 100% { transform: scale(1); opacity: 0.6; }
    50% { transform: scale(0.75); opacity: 0.35; }
}

/* floating decorations */
.float-decos { position: absolute; width: 100%; height: 100%; top: 0; left: 0; pointer-events: none; }
.deco { position: absolute; font-size: 16px; animation: deco-float 3s ease-in-out infinite; opacity: 0.7; }
.deco.d1 { top: 10px; left: -10px; animation-delay: 0s; font-size: 14px; }
.deco.d2 { top: -5px; right: -8px; animation-delay: 0.8s; font-size: 12px; }
.deco.d3 { top: 45px; left: -18px; animation-delay: 1.6s; font-size: 11px; }
.deco.d4 { top: 35px; right: -16px; animation-delay: 2.2s; font-size: 13px; }
@keyframes deco-float {
    0%, 100% { transform: translateY(0) rotate(0deg); }
    50% { transform: translateY(-8px) rotate(10deg); }
}

/* welcome banner beside mascot */
.mascot-banner {
    flex: 1;
    min-width: 200px;
    max-width: 440px;
    background: var(--bg-card);
    border-radius: 20px;
    padding: 16px 20px;
    box-shadow: var(--shadow-card);
    position: relative;
    transition: background 0.35s ease;
}
.mascot-banner::before {
    content: '';
    position: absolute;
    left: -10px;
    top: 40px;
    width: 0;
    height: 0;
    border-top: 10px solid transparent;
    border-bottom: 10px solid transparent;
    border-right: 12px solid var(--bg-card);
    transition: border-right-color 0.35s ease;
}
.mascot-banner .greeting {
    font-size: 18px;
    font-weight: 700;
    color: var(--text-title);
    margin: 0 0 4px;
}
.mascot-banner .tip {
    font-size: 13px;
    color: var(--text-subtitle);
    margin: 0;
    line-height: 1.5;
}

/* ===== Enhanced Main Panel ===== */
#main_panel {
    min-height: 100vh;
    background: var(--bg-page);
    transition: background 0.35s ease;
}
#main_panel > .wrap {
    max-width: 1100px;
    margin: 0 auto;
    padding: 0 16px;
}

/* playful tab styling for main panel */
#main_panel .tab-nav {
    background: var(--bg-tab-nav) !important;
    border-radius: 14px !important;
    padding: 4px !important;
    gap: 2px !important;
    transition: background 0.35s ease;
}
#main_panel .tab-nav button {
    border-radius: 11px !important;
    padding: 10px 20px !important;
    font-weight: 500 !important;
    transition: all 0.25s ease !important;
    color: var(--text-subtitle) !important;
}
#main_panel .tab-nav button.selected {
    background: var(--bg-tab-active) !important;
    color: var(--text-title) !important;
    font-weight: 600 !important;
    box-shadow: var(--shadow-tab) !important;
}

/* chatbot area */
#main_panel .chatbot {
    border-radius: 16px !important;
    overflow: hidden !important;
}

/* ===== Dark mode: Chatbot ===== */
.dark .chatbot,
.dark .chatbot > div {
    background: #1a1a2a !important;
}
.dark .chatbot .message-wrap,
.dark .chatbot .bubble-wrap {
    background: transparent !important;
}
/* user messages (right side) */
.dark .chatbot .user,
.dark .chatbot .user-message,
.dark .chatbot [class*="user"] .bubble,
.dark .chatbot .bubble-row.user {
    background: #3a2a1a !important;
    color: #f0d0b0 !important;
}
.dark .chatbot .user .message,
.dark .chatbot .user-message .message {
    color: #f0d0b0 !important;
}
/* bot messages (left side) */
.dark .chatbot .bot,
.dark .chatbot .bot-message,
.dark .chatbot [class*="bot"] .bubble,
.dark .chatbot .bubble-row.bot,
.dark .chatbot .assistant-message {
    background: #2a2a3e !important;
    color: #d0d0e0 !important;
}
.dark .chatbot .bot .message,
.dark .chatbot .bot-message .message,
.dark .chatbot .assistant-message .message {
    color: #d0d0e0 !important;
}
/* message bubble common */
.dark .chatbot .bubble {
    background: #2a2a3e !important;
    color: #d0d0e0 !important;
    border: 1px solid #3a3a50 !important;
}
/* chatbot input area */
.dark .chatbot .input-area,
.dark .chatbot .chat-input,
.dark .chatbot footer {
    background: #1e1e2e !important;
    border-top: 1px solid #3a3a50 !important;
}
.dark .chatbot input[type="text"],
.dark .chatbot textarea {
    background: #2a2a3e !important;
    color: #d0d0e0 !important;
    border-color: #3a3a50 !important;
}
/* message content */
.dark .chatbot .message p,
.dark .chatbot .message div,
.dark .chatbot .message span {
    color: inherit !important;
}
"""

def create_gradio_interface():
    with gr.Blocks(
        title="暖心驿站 - AI心理健康助手",
        theme=gr.themes.Base(),
        css=AUTH_CSS,
        head="""
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>html{visibility:hidden;}</style>
        <script>
        (function() {
            var saved = localStorage.getItem('rs-theme') || 'light';
            if (saved === 'dark') document.documentElement.classList.add('dark');
            document.documentElement.style.visibility = 'visible';
            window.__toggleTheme = function() {
                var isDark = document.documentElement.classList.toggle('dark');
                localStorage.setItem('rs-theme', isDark ? 'dark' : 'light');
            };
        })();
        </script>
        """
    ) as _interface:
        current_user = gr.State({"id": None, "name": None, "is_admin": False})

        # 用户认证面板
        with gr.Column(visible=True, elem_id="auth-panel") as auth_panel:
            with gr.Column(elem_id="auth-card"):
                gr.HTML("""
                <div id="theme-toggle-wrap">
                    <button id="theme-toggle" onclick="__toggleTheme()" title="切换浅色/深色主题">
                        <span class="icon-sun">☀️</span>
                        <span class="icon-moon">🌙</span>
                        <span class="toggle-label">主题</span>
                    </button>
                </div>
                <div id="auth-header">
                    <span class="icon">🏠</span>
                    <h1 class="title">暖心驿站</h1>
                    <p class="subtitle">您的 AI 心理健康助手 · 随时倾听，温暖陪伴</p>
                </div>
                """)
                with gr.Tabs(elem_id="auth-tabs"):
                    with gr.Tab("登录", id="login"):
                        login_username = gr.Textbox(
                            label="用户名",
                            placeholder="请输入您的用户名",
                            elem_id="login-username"
                        )
                        login_password = gr.Textbox(
                            label="密码",
                            type="password",
                            placeholder="请输入您的密码",
                            elem_id="login-password"
                        )
                        login_btn = gr.Button("登  录", elem_id="login-btn")
                        login_status = gr.Textbox(
                            label="登录状态",
                            interactive=False,
                            visible=True,
                            elem_id="login-status"
                        )

                    with gr.Tab("注册", id="register"):
                        register_username = gr.Textbox(
                            label="用户名",
                            placeholder="请设置用户名（字母数字组合）",
                            elem_id="reg-username"
                        )
                        register_name_nick = gr.Textbox(
                            label="昵称",
                            placeholder="希望我们怎么称呼您？",
                            elem_id="reg-nickname"
                        )
                        register_password = gr.Textbox(
                            label="密码",
                            type="password",
                            placeholder="请设置密码（至少8位）",
                            elem_id="reg-password"
                        )
                        register_btn = gr.Button("注  册", elem_id="register-btn")
                        register_status = gr.Textbox(
                            label="注册状态",
                            interactive=False,
                            visible=True,
                            elem_id="reg-status"
                        )

        with gr.Column(visible=False, elem_id="main_panel") as main_panel:
            # 主题切换按钮（登录后可见）
            gr.HTML("""
            <div id="theme-toggle-wrap" style="padding: 8px 12px;">
                <button id="theme-toggle" onclick="__toggleTheme()" title="切换浅色/深色主题">
                    <span class="icon-sun">☀️</span>
                    <span class="icon-moon">🌙</span>
                    <span class="toggle-label">主题</span>
                </button>
            </div>
            """)
            # 卡通吉祥物区域
            gr.HTML("""
            <div class="mascot-area">
                <div class="mascot-wrap">
                    <div class="mascot">
                        <div class="mascot-body">
                            <div class="mascot-inner-ear left"></div>
                            <div class="mascot-inner-ear right"></div>
                            <div class="mascot-eyes">
                                <div class="mascot-eye"></div>
                                <div class="mascot-eye"></div>
                            </div>
                            <div class="mascot-cheeks">
                                <div class="mascot-cheek"></div>
                                <div class="mascot-cheek"></div>
                            </div>
                            <div class="mascot-mouth"></div>
                            <div class="mascot-belly"></div>
                        </div>
                        <div class="mascot-shadow"></div>
                    </div>
                    <div class="float-decos">
                        <span class="deco d1">❤️</span>
                        <span class="deco d2">✨</span>
                        <span class="deco d3">💕</span>
                        <span class="deco d4">🌟</span>
                    </div>
                </div>
                <div class="mascot-banner">
                    <p class="greeting">你好呀，我是小暖！</p>
                    <p class="tip">无论你此刻心情如何，我都在这儿陪着你。来和我聊聊天吧 ~</p>
                </div>
            </div>
            """)
            current_user_display = gr.Markdown("### 当前用户：未登录")
            # 主对话选项卡
            with gr.Tab("主对话"):
                gr.Markdown("## 💬 和 小暖 聊聊天吧")
                with gr.Row():
                    with gr.Column(scale=3):
                        chatbot = gr.Chatbot(height=400, type='messages', label="🤖 和小暖对话中")
                        input_text = gr.Textbox(label="💭 在这里输入您想说的话...",
                                                placeholder="请告诉我您的想法或感受...",
                                                submit_btn=True,
                                                stop_btn=True)
                    with gr.Column(scale=1):
                        emotion_chart = gr.Plot(label="🌈 情绪趋势")

            with gr.Tab("📋 心理评估"):
                gr.Markdown("## 📋 焦虑自评量表 (SAS)")
                gr.Markdown("""
                ### 评分说明：
                1 = 很少或没有</br>
                2 = 有时</br>
                3 = 经常</br>
                4 = 总是如此</br>
                </br>
                请根据最近一周的感受进行评分。
                """)

                sas_scores = []
                with gr.Column():
                    for i, q in enumerate(sas_questions, 1):
                        sas_scores.append(
                            gr.Slider(
                                minimum=1,
                                maximum=4,
                                step=1,
                                value=1,
                                label=f"{i}. {q}",
                                interactive=True
                            )
                        )
                    sas_submit = gr.Button("提交评估", variant="primary")
                    sas_result = gr.Markdown(label="评估结果")

                    def process_sas_scores_wapper(current_user, *sas_scores):
                        user_id = current_user['id']
                        return process_sas_scores(user_id, *sas_scores)

                    sas_submit.click(
                        process_sas_scores_wapper,
                        inputs=[current_user, *sas_scores],
                        outputs=sas_result
                    )

            with gr.Tab("🧘 放松训练"):
                relaxation_type = gr.Radio(
                    choices=list(relaxation_guides.keys()),
                    label="选择放松训练类型"
                )
                relaxation_guide = gr.Textbox(label="训练指导", value="请选择一种放松训练方式")

            def update_diary(current_user):
                user_id = current_user['id']
                DIARY_ENTRIES = get_all_emotion_records(user_id)
                data = [[entry['date'], entry['content'], ', '.join(entry['emotions'])]
                        for entry in DIARY_ENTRIES]
                return data

            with gr.Tab("📔 情绪日记"):
                gr.Markdown("## 📔 我的情绪日记")
                diary_list = gr.Dataframe(
                    headers=["日期", "内容", "情绪"],
                    label="日记记录"
                )
                # 添加刷新按钮
                refresh_diary_btn = gr.Button("刷新日记")
                refresh_diary_btn.click(update_diary,
                                        inputs=current_user,
                                        outputs=diary_list)
                # 在界面加载时更新日记数据
                _interface.load(update_diary,
                                inputs=current_user,
                                outputs=diary_list)

            # 添加统计分析标签页
            with gr.Tab("📊 统计分析"):
                gr.Markdown("## 📊 使用统计")
                stats_plot = gr.Plot()
                refresh_btn = gr.Button("刷新统计数据")

                # 统计信息文本显示
                stats_text = gr.Markdown()

                def update_stats(current_user):
                    user_id = current_user['id']
                    return generate_stats_charts(user_id), get_stats_text(user_id)

                refresh_btn.click(
                    update_stats,
                    inputs=current_user,
                    outputs=[stats_plot, stats_text]
                )
                user_id = current_user.value['id']
                # 初始加载统计数据
                stats_plot.value = generate_stats_charts(user_id)
                stats_text.value = get_stats_text(user_id)

            with gr.Tab("👤 用户信息"):
                gr.Markdown("## 👤 个人信息管理")

                # 用户信息展示
                with gr.Column():
                    user_info = gr.Textbox(label="用户名", interactive=False)
                    nick_info = gr.Textbox(label="用户昵称", interactive=False)
                    reg_date_info = gr.Textbox(label="注册时间", interactive=False)

                # 密码修改模块
                with gr.Column():
                    with gr.Row():
                        new_password = gr.Textbox(label="新密码", type="password")
                        confirm_password = gr.Textbox(label="确认新密码", type="password")
                    update_pwd_btn = gr.Button("修改密码", variant="primary")
                    pwd_status = gr.Textbox(label="操作结果", interactive=False)

                # 信息更新函数
                def update_user_info(current_user):
                    if current_user is not None:
                        user = get_user_info_by_id(current_user['id'])
                        if user:
                            return [
                                user['username'],
                                user['name'],
                                user['created_at']
                            ]
                    return ["", "", ""]

                # 密码修改处理
                def change_password(current_user, new_pwd, confirm_pwd):
                    if new_pwd != confirm_pwd:
                        return "新密码与确认密码不一致"
                    if len(new_pwd) < 8:
                        return "密码长度至少8位"

                    try:
                        update_password(current_user['id'], new_pwd)
                        return "密码修改成功"
                    except Exception as e:
                        return f"密码修改失败：{str(e)}"

                # 绑定事件
                update_pwd_btn.click(
                    change_password,
                    inputs=[current_user, new_password, confirm_password],
                    outputs=pwd_status
                )

            # 添加管理员标签页
            with gr.Tab("⚙️ 管理员功能", visible=False) as admin_tab:
                gr.Markdown("## 用户管理")

                # 用户列表
                users_table = gr.Dataframe(
                    headers=["用户ID", "用户名", "昵称", "状态", "注册时间"],  # 新增操作列
                    label="用户列表",
                    interactive=False,
                    value=get_all_users()  # 直接在创建时加载数据
                )

                with gr.Row():
                    refresh_users_btn = gr.Button("刷新用户列表", variant="primary")

                with gr.Row():
                    with gr.Column(scale=1):
                        selected_user_id = gr.Number(label="选择用户ID", precision=0, minimum=1, value=2)
                    with gr.Column(scale=1):
                        # 将单选按钮改为操作选择下拉菜单
                        user_actions = gr.Radio(
                            choices=[
                                ("🛑启用用户", "enable"),
                                ("✅禁用用户", "disable"),
                                ("❌删除用户", "delete")
                            ],
                            label="选择操作",
                            type="value"
                        )
                    with gr.Column(scale=1):
                        execute_action_btn = gr.Button("执行操作", variant="secondary")

                operation_status = gr.Textbox(label="操作结果", interactive=False)

                # 更新用户列表函数
                def update_users_list():
                    users = get_all_users()
                    if users:
                        return [[
                            user['id'],
                            user['username'],
                            user['name'],
                            user['status'],
                            user['created_at'],
                        ] for user in users]
                    return []

                # 绑定事件
                refresh_users_btn.click(
                    update_users_list,
                    outputs=users_table
                )

                # 新增统一操作处理函数
                def handle_user_action(user_id, action):
                    if not user_id:
                        return "请选择用户ID", None
                    try:
                        if action == "disable":
                            result = update_user_status(user_id, False)
                        elif action == "enable":
                            result = update_user_status(user_id, True)
                        elif action == "delete":
                            result = delete_user(user_id)
                        else:
                            return "无效的操作类型", None

                        if result:
                            return f"操作成功：{action}", update_users_list()
                        return "操作失败", None
                    except Exception as e:
                        return f"操作出错：{str(e)}", None

                # 绑定新的事件
                execute_action_btn.click(
                    handle_user_action,
                    inputs=[selected_user_id, user_actions],
                    outputs=[operation_status, users_table]
                )

        # 事件处理
        def login(username, password):
            user_data = user_login(username, password)
            if not user_data:
                return "用户名或密码错误", None
            if user_data.get("error"):
                return user_data["error"], None

            # 获取完整的用户信息
            user = get_user_info_by_username(username)
            return "登录成功", user

        login_event = lambda method: method(
            login,
            inputs=[login_username, login_password],
            outputs=[login_status, current_user]
        ).success(
            # 根据登录结果决定面板显示状态
            lambda status, user: (
                gr.Column(visible=user is None),
                gr.Column(visible=user is not None),
                gr.Tab(visible=user and user.get('is_admin', False))
            ),
            inputs=[login_status, current_user],
            outputs=[auth_panel, main_panel, admin_tab]
        ).success(
            # 更新用户显示
            fn=lambda user: gr.Markdown(
                f"### 当前用户：{user['name']} {'(管理员)' if user.get('is_admin') else ''}"
                if user else "### 当前用户：未登录"
            ),
            inputs=[current_user],
            outputs=current_user_display
        ).success(
            # 更新用户信息
            fn=update_user_info,
            inputs=current_user,
            outputs=[user_info, nick_info, reg_date_info]
        ).success(
            fn=update_diary,
            inputs=current_user,
            outputs=diary_list
        ).success(
            # 如果是管理员，刷新用户列表
            fn=lambda user: update_users_list() if user and user.get('is_admin') else None,
            inputs=[current_user],
            outputs=users_table
        )

        # 应用统一处理到两个登录入口
        login_event(login_btn.click)
        login_event(login_password.submit)

        # 注册功能事件绑定
        def register(username, name_nick, password):
            result = user_register(username, name_nick, password)
            if result and 'id' in result:
                return "注册成功", result
            return "注册失败，用户名已存在", None

        register_btn.click(
            register,
            inputs=[register_username, register_name_nick, register_password],
            outputs=[register_status, current_user]
        ).success(
            # 根据注册结果动态显示面板
            lambda status, user: (gr.Column(visible=user is None), gr.Column(visible=user is not None)),
            inputs=[register_status, current_user],
            outputs=[auth_panel, main_panel]
        ).success(
            # 添加空值检查
            fn=lambda user: gr.Markdown(f"### 当前用户：{user['name']}" if user else "### 当前用户：未登录"),
            inputs=[current_user],
            outputs=current_user_display
        ).success(
            # 更新用户信息
            fn=update_user_info,
            inputs=current_user,
            outputs=[user_info, nick_info, reg_date_info]
        )

        def update_relaxation_guide(choice):
            return relaxation_guides[choice]

        # 绑定事件
        relaxation_type.change(update_relaxation_guide, relaxation_type, relaxation_guide)

        # 主对话功能
        welcome_message = "你好呀！我是小暖，你的专属心灵小伙伴~ 无论你想聊聊心事、放松一下，还是随便说点什么，我都在这儿认真听着呢！今天过得怎么样呀？"

        def set_welcome_message():
            return [{"role": "assistant", "content": welcome_message}]

        input_text.submit(
            fn=process_user_input,
            inputs=[current_user, input_text, chatbot],
            outputs=[chatbot, emotion_chart],
            queue=False
        ).then(
            fn=lambda: "",
            inputs=None,
            outputs=input_text,
            queue=False
        ).then(
            fn=update_diary,
            inputs=current_user,
            outputs=diary_list
        )

        # 在界面加载时设置欢迎消息
        _interface.load(set_welcome_message, outputs=chatbot)

    return _interface


if __name__ == "__main__":
    interface = create_gradio_interface()
    interface.launch()
