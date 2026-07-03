import os
import sys
import pickle
import re
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLIENT_SECRETS_FILE = os.environ.get("GOOGLE_OAUTH_CLIENT_FILE", os.path.join(project_root, "config", "google_oauth_client.json"))
TOKENS_DIR = os.environ.get("YOUTUBE_TOKEN_DIR", os.path.join(project_root, "runtime_tokens", "youtube"))
SCOPES = [
    "https://www.googleapis.com/auth/youtube",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
    "https://www.googleapis.com/auth/yt-analytics-monetary.readonly"
]

def get_authenticated_service(api_name="youtube", api_version="v3", profile_name=None, token_dir=None):
    # Use provided token_dir, otherwise fallback to default
    target_token_dir = token_dir if token_dir else TOKENS_DIR
    os.makedirs(target_token_dir, exist_ok=True)
    
    if not os.path.exists(CLIENT_SECRETS_FILE):
        return None

    if not profile_name or profile_name in ["Default", "+ 新規チャンネルを追加...", "読込中..."]:
        existing = list_profiles(target_token_dir)
        profile_name = existing[0] if existing else "default"

    token_path = os.path.join(target_token_dir, f"token_{profile_name}.pickle")
    
    credentials = None
    if os.path.exists(token_path):
        with open(token_path, 'rb') as token:
            credentials = pickle.load(token)
    
    if not credentials or not credentials.valid:
        if credentials and credentials.expired and credentials.refresh_token:
            try:
                credentials.refresh(Request())
            except Exception:
                credentials = None
        
        if not credentials:
            flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRETS_FILE, SCOPES)
            # CRITICAL: access_type='offline' and prompt='consent' are required to get a refresh token
            credentials = flow.run_local_server(
                port=0,
                authorization_params={
                    'access_type': 'offline',
                    'prompt': 'consent'
                }
            )
            
            temp_youtube = build("youtube", "v3", credentials=credentials)
            actual_name = get_channel_title(temp_youtube)
            token_path = os.path.join(target_token_dir, f"token_{actual_name}.pickle")
        
        with open(token_path, 'wb') as token:
            pickle.dump(credentials, token)

    return build(api_name, api_version, credentials=credentials)

def list_profiles(token_dir=None):
    target_token_dir = token_dir if token_dir else TOKENS_DIR
    if not os.path.exists(target_token_dir): return []
    files = [f for f in os.listdir(target_token_dir) if f.startswith("token_") and f.endswith(".pickle")]
    return [f.replace("token_", "").replace(".pickle", "") for f in files]

def get_channel_title(youtube):
    try:
        request = youtube.channels().list(part="snippet", mine=True)
        response = request.execute()
        if response.get("items"):
            title = response["items"][0]["snippet"]["title"]
            return re.sub(r'[\\/*?:"<>|]', "", title).replace(" ", "_")
    except Exception: pass
    return "Unknown_Channel"

def delete_credentials(profile_name, token_dir=None):
    target_token_dir = token_dir if token_dir else TOKENS_DIR
    token_path = os.path.join(target_token_dir, f"token_{profile_name}.pickle")
    if os.path.exists(token_path):
        try:
            os.remove(token_path)
            return True
        except Exception: return False
    return False