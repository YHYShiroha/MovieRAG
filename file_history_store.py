from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.messages import messages_from_dict, message_to_dict, BaseMessage
from collections.abc import Sequence
import json
import os

def get_message_history(session_id):
    """
    获取会话消息历史的函数，根据 session_id 创建一个 FileChatMessageHistory 实例
    """
    return FileChatMessageHistory("./history", session_id)

class FileChatMessageHistory(BaseChatMessageHistory):
    def __init__(self, storage_path, session_id):
        """
        长期记忆类，基于文件系统实现会话消息的持久化存储
        Args:
            storage_path (str): 消息存储的目录路径
            session_id (str): 会话的唯一标识，用于区分不同会话的消息存储
        """
        self.storage_path = storage_path   # 会话存储路径
        self.session_id = session_id     # 会话 id

    # 获取消息（json -> dict -> BaseMessage）
    @property
    def messages(self) -> list[BaseMessage]:
        try:
            with open(
                os.path.join(self.storage_path, self.session_id),   # 拼接后的完整路径，文件名为 session_id
                "r",
                encoding="utf-8",
            ) as f:
                messages_data = json.load(f)
            return messages_from_dict(messages_data)
        except FileNotFoundError:
            return []

    # 合并新旧消息并写入文件（BaseMessage -> dict -> json）
    def add_messages(self, messages: Sequence[BaseMessage]) -> None:
        all_messages = list(self.messages)  # Existing messages
        all_messages.extend(messages)  # Add new messages

        serialized = [message_to_dict(message) for message in all_messages]
        file_path = os.path.join(self.storage_path, self.session_id)
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(serialized, f)

    # 清空消息，通过向文件写入空 list 实现
    def clear(self) -> None:
        file_path = os.path.join(self.storage_path, self.session_id)
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump([], f)