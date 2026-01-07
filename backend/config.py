"""Configuration management for AETHER system."""
import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # API Configuration
    openrouter_api_key: str = ""
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    
    # Model Configuration
    primary_model: str = "deepseek/deepseek-chat"
    fallback_models: list[str] = [
        "meta-llama/llama-3.1-70b-instruct",
        "anthropic/claude-3-5-sonnet"
    ]
    max_tokens: int = 6500
    temperature: float = 0.7
    
    # Content Requirements
    min_word_count: int = 4500
    target_word_count: int = 5000
    max_continuation_attempts: int = 3
    
    # Paths
    base_dir: Path = Path(__file__).parent.parent
    output_dir: Path = base_dir / "outputs"
    templates_dir: Path = base_dir / "backend" / "templates"
    static_dir: Path = base_dir / "backend" / "static"
    
    # Server Configuration
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = True
    
    # Visual Engine Configuration
    color_palettes: dict = {
        "technology": {"primary": "#0a192f", "accent": "#64ffda", "text": "#ccd6f6"},
        "biology": {"primary": "#1a4d2e", "accent": "#4f9d69", "text": "#e8f5e9"},
        "finance": {"primary": "#1a237e", "accent": "#ffd700", "text": "#e3f2fd"},
        "energy": {"primary": "#bf360c", "accent": "#ff6f00", "text": "#fff3e0"},
        "healthcare": {"primary": "#4a148c", "accent": "#ba68c8", "text": "#f3e5f5"},
        "default": {"primary": "#212121", "accent": "#2196f3", "text": "#f5f5f5"}
    }
    
    font_pairs: dict = {
        "technical": {"heading": "Roboto Mono", "body": "Inter"},
        "persuasive": {"heading": "Montserrat", "body": "Merriweather"},
        "explanatory": {"heading": "Poppins", "body": "Source Sans Pro"},
        "default": {"heading": "Inter", "body": "Georgia"}
    }
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "allow"
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Create output directory if it doesn't exist
        self.output_dir.mkdir(parents=True, exist_ok=True)


# Global settings instance
settings = Settings()
