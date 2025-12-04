import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'oodaip-chatroom-secret-key-2023'
    
    # Server configuration list
    SERVERS = [
        {'code': 'server1', 'name': '电信一区 (CN-1)'},
        {'code': 'server2', 'name': '联通一区 (CN-2)'},
        {'code': 'server3', 'name': '海外节点 (Global)'}
    ]

    # DeepSeek API Configuration
    # Detected SiliconFlow Key (starts with sk- and is long)
    # NOTE: When deploying to Render, set DEEPSEEK_API_KEY in Environment Variables!
    # We use a fallback here for local testing so it works immediately for you
    DEEPSEEK_API_KEY = os.environ.get('DEEPSEEK_API_KEY') or 'sk-vcodoumlelgrqczkucdaxrhnozfqafbdllqpkudjktozrdfm'
    
    # SiliconFlow Configuration
    DEEPSEEK_BASE_URL = 'https://api.siliconflow.cn/v1'
    DEEPSEEK_MODEL = 'deepseek-ai/DeepSeek-R1'  # SiliconFlow model name for R1
