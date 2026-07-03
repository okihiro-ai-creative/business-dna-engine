import os
import json
import sys

class KeyManager:
    """
    Manages API keys for Gemini, including loading and rotation.
    """
    def __init__(self, project_root):
        self.project_root = project_root
        self.keys_file_path = os.environ.get('GEMINI_API_KEYS_FILE', os.path.join(project_root, 'config', 'gemini_api_keys.txt'))
        self.state_file_path = os.path.join(project_root, 'runtime_state', '.api_key_state.json')
        self.keys = self._load_keys()
        self.state = self._load_state()

    def _load_keys(self):
        """Loads API keys from the text file."""
        if not os.path.exists(self.keys_file_path):
            return []
        try:
            with open(self.keys_file_path, 'r', encoding='utf-8') as f:
                # Filter out empty lines and comments
                keys = [line.strip() for line in f if line.strip() and not line.strip().startswith('#')]
            return keys
        except Exception as e:
            print(f"APIキーファイルの読み込み中にエラーが発生しました: {e}", file=sys.stderr)
            return []

    def _load_state(self):
        """Loads the last used key index from the state file."""
        if not os.path.exists(self.state_file_path):
            return {'last_used_index': -1}
        try:
            with open(self.state_file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {'last_used_index': -1}

    def _save_state(self):
        """Saves the current state (last used key index) to a file."""
        try:
            os.makedirs(os.path.dirname(self.state_file_path), exist_ok=True)
            with open(self.state_file_path, 'w', encoding='utf-8') as f:
                json.dump(self.state, f)
        except Exception as e:
            print(f"APIキー状態の保存中にエラー: {e}", file=sys.stderr)

    def get_keys(self):
        """Returns the list of loaded API keys."""
        return self.keys

    def get_next_key(self):
        """Gets the next API key in a round-robin fashion."""
        if not self.keys:
            return None, -1
        
        last_index = self.state.get('last_used_index', -1)
        next_index = (last_index + 1) % len(self.keys)
        
        self.state['last_used_index'] = next_index
        self._save_state()
        
        return self.keys[next_index], next_index

    def update_state(self, key_index, is_success):
        """
        Placeholder for more advanced state management (e.g., tracking faulty keys).
        """
        pass