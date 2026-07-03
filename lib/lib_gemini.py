import os
import sys
import time
import warnings
from google import genai
from google.genai import types

warnings.simplefilter('ignore')

from lib.lib_api_key_manager import KeyManager

def generate_content_with_rotation(project_root, model_name, prompt, safety_settings=None):
    key_manager = KeyManager(project_root)
    api_keys = key_manager.get_keys()

    if not api_keys:
        print("エラー: Gemini APIキーが system/api_keys_gemini.txt に設定されていません。", file=sys.stderr)
        return None

    if safety_settings is None:
        safety_settings = [
            types.SafetySetting(category='HARM_CATEGORY_HARASSMENT', threshold='OFF'),
            types.SafetySetting(category='HARM_CATEGORY_HATE_SPEECH', threshold='OFF'),
            types.SafetySetting(category='HARM_CATEGORY_SEXUALLY_EXPLICIT', threshold='OFF'),
            types.SafetySetting(category='HARM_CATEGORY_DANGEROUS_CONTENT', threshold='OFF'),
        ]
    elif isinstance(safety_settings, dict):
        new_settings = []
        for category, threshold in safety_settings.items():
            mapped_threshold = 'OFF' if threshold == 'BLOCK_NONE' else threshold
            new_settings.append(types.SafetySetting(category=category, threshold=mapped_threshold))
        safety_settings = new_settings
    
    config = types.GenerateContentConfig(
        safety_settings=safety_settings,
        temperature=0.7
    )

    max_key_rotation = len(api_keys)
    max_retries_per_key = 3

    for rotation_count in range(max_key_rotation):
        api_key, key_index = key_manager.get_next_key()
        if not api_key:
            break
        
        print(f"   > APIキー {key_index + 1}/{len(api_keys)} を使用して試行します...")

        try:
            client = genai.Client(api_key=api_key)

            for attempt in range(max_retries_per_key):
                try:
                    response = client.models.generate_content(
                        model=model_name,
                        contents=prompt,
                        config=config
                    )
                    
                    if not response.text:
                        print(f"警告 (試行 {attempt + 1}/{max_retries_per_key}): AIから空の応答を受け取りました。")
                        if attempt < max_retries_per_key - 1:
                            time.sleep(2)
                            continue
                        else:
                            break

                    key_manager.update_state(key_index, is_success=True)
                    return response

                except Exception as e:
                    error_str = str(e).lower()
                    if "quota" in error_str or "429" in error_str:
                        print(f"警告: APIキー {key_index + 1} のリクエスト上限に達しました。")
                        break
                    elif "api_key_invalid" in error_str or "403" in error_str:
                        print(f"エラー: APIキー {key_index + 1} が無効です。")
                        break
                    else:
                        print(f"警告 (試行 {attempt + 1}/{max_retries_per_key}): エラーが発生しました: {type(e).__name__}")
                        if attempt < max_retries_per_key - 1:
                            time.sleep(5)
                        else:
                            break
            
            key_manager.update_state(key_index, is_success=False)

        except Exception as e:
            print(f"エラー: クライアント初期化エラー: {e}")
            key_manager.update_state(key_index, is_success=False)

    print("\nエラー: 全てのAPIキーでコンテンツ生成に失敗しました。", file=sys.stderr)
    return None