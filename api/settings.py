#!/usr/bin/env python
# encoding: utf-8
"""
@author: Datawhale
@file: settings.py
@time: 2025/7/21 14:58
@project: resonant-soul
@desc:
"""
import os

from camel.models import ModelFactory
from camel.types import ModelPlatformType
from dotenv import load_dotenv

from api.db.db_models import DBManager
from api.utils import get_base_config
from api.utils.t_crypt import decrypt_api_key, generate_key

EMOTION_RECORDS = []
databaseConn = None
CHAT_MDL = None
ADMIN_USER = None


def init_settings():
    global EMOTION_RECORDS, databaseConn, CHAT_MDL, ADMIN_USER
    databaseConn = DBManager()

    load_dotenv(dotenv_path='.env')

    LLM = get_base_config("llm")
    api_key = os.getenv('LLM_API_KEY') or LLM.get('api_key', '')
    if not api_key:
        raise ValueError(
            "LLM_API_KEY 未设置。请在项目根目录的 .env 文件中设置 LLM_API_KEY=你的API密钥"
        )
    if not api_key.startswith('sk-') and not api_key.startswith('fk'):
        try:
            api_key = decrypt_api_key(api_key, generate_key())
        except Exception:
            pass

    CHAT_MDL = ModelFactory.create(
        model_platform=ModelPlatformType.OPENAI_COMPATIBLE_MODEL,
        model_type=os.getenv('LLM_MODEL_TYPE') or LLM['model_type'],
        url=os.getenv('LLM_MODEL_URL') or LLM['model_url'],
        api_key=api_key
    )

    admin_config = get_base_config("admin")
    ADMIN_USER = {
        'username': os.getenv('ADMIN_USERNAME') or admin_config['username'],
        'password': os.getenv('ADMIN_PASSWORD') or admin_config['password'],
        'name_nick': os.getenv('ADMIN_NICKNAME') or admin_config['name_nick'],
    }
