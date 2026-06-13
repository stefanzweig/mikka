"""LLM client wrapper."""

import os
from openai import OpenAI


class LLM:
    """Simple LLM client using OpenAI-compatible API."""
    
    def __init__(self, model: str = "gpt-4o", api_key: str = None, base_url: str = None):
        self.model = model
        self.api_key = api_key
        self.base_url = base_url
        self._client = None
    
    @property
    def client(self):
        if self._client is None:
            import os
            key = self.api_key or os.environ.get("OPENAI_API_KEY")
            if not key:
                raise RuntimeError("No API key. Set OPENAI_API_KEY or pass api_key=")
            self._client = OpenAI(
                api_key=key,
                base_url=self.base_url or os.environ.get("OPENAI_BASE_URL"),
            )
        return self._client
    
    def chat(self, messages: list, stream: bool = True) -> str:
        """Send messages to LLM and return response."""
        if stream:
            return self._chat_stream(messages)
        else:
            return self._chat_sync(messages)
    
    def _chat_sync(self, messages: list) -> str:
        """Non-streaming chat."""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
        )
        return response.choices[0].message.content or ""
    
    def _chat_stream(self, messages: list) -> str:
        """Streaming chat with progress display."""
        stream = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            stream=True,
        )
        
        content = []
        for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content:
                text = chunk.choices[0].delta.content
                content.append(text)
                print(text, end="", flush=True)
        
        print()  # newline at end
        return "".join(content)
