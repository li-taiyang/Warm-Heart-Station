#!/usr/bin/env python
# encoding: utf-8
"""
@author: Datawhale
@file: conversation_app.py
@time: 2025/7/21 15:20
@project: resonant-soul
@desc:
"""
from camel.messages import BaseMessage
from camel.societies import RolePlaying

from api.apps.emotion_app import analyze_emotion, save_emotion_record, generate_emotion_chart
from api.db.services.conversation_service import ConversationService
from api.settings import CHAT_MDL

# 每个用户的持久会话
_user_sessions = {}


def process_user_input(current_user, user_input, history: list):
    user_id = current_user['id']
    emotions = analyze_emotion(user_input)
    save_emotion_record(emotions, user_input, user_id)

    session = _user_sessions.get(user_id)
    if session is None:
        task_prompt = "作为心灵疗愈之旅AI心理健康助手，直接以第一人称与大学生进行心理健康对话"
        session = RolePlaying(
            assistant_role_name="心灵疗愈之旅AI心理健康助手",
            assistant_agent_kwargs=dict(model=CHAT_MDL),
            user_role_name="在校大学生",
            user_agent_kwargs=dict(model=CHAT_MDL),
            task_prompt=task_prompt,
            with_task_specify=True,
            task_specify_agent_kwargs=dict(model=CHAT_MDL),
            output_language='中文'
        )
        input_msg = session.init_chat()
    else:
        input_msg = BaseMessage.make_user_message(
            role_name="在校大学生",
            content="",
        )

    input_msg.content = f"""
    Instruction: 请以心灵疗愈之旅AI心理健康助手的第一人称身份回应。根据检测到的情绪 {emotions}，提供针对性的支持和建议。
    Input: {user_input}
    """

    assistant_response, _ = session.step(input_msg)
    response_content = assistant_response.msg.content

    _user_sessions[user_id] = session

    if "Solution:" in response_content:
        response_content = response_content.split("Solution:")[1]
        response_content = response_content.split("Next request.")[0].strip()
        response_content = response_content.split("next request.")[0].strip()

    third_person_phrases = [
        "作为心理咨询师，",
        "作为一名心理咨询师，",
        "作为您的心理健康助手，",
        "作为一个AI助手，",
        "作为心灵疗愈之旅，"
    ]

    for phrase in third_person_phrases:
        response_content = response_content.replace(phrase, "")

    ConversationService.save_conversation(user_input, response_content, user_id)

    new_history = history + [
        {"role": "user", "content": user_input},
        {"role": "assistant", "content": response_content}
    ]

    return new_history, generate_emotion_chart()
