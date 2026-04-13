"""
Military-Grade Multi-Vendor LLM Configuration System
=====================================================
Supports: Google Gemini, Anthropic Claude, OpenAI GPT

Environment Variables:
- LLM_PROVIDER: "google" | "anthropic" | "openai" (default: google)
- GOOGLE_API_KEY: Google Gemini API key
- ANTHROPIC_API_KEY: Anthropic Claude API key  
- OPENAI_API_KEY: OpenAI GPT API key
- MODEL_OVERRIDE: Force specific model (overrides all settings)
- LLM_TEMPERATURE: Model temperature (default: 0.7)
- LLM_MAX_TOKENS: Max output tokens (default: 4096)
"""

import os
from typing import Optional, Dict, Any
from crewai import LLM
from enum import Enum


class LLMProvider(Enum):
    """Supported LLM Providers"""
    GOOGLE = "google"
    ANTHROPIC = "anthropic"
    OPENAI = "openai"


# =============================================================================
# MODEL CATALOG - All available models per provider
# =============================================================================

MODELS = {
    LLMProvider.GOOGLE: {
        "default": "gemini/gemini-2.5-flash-lite",
        "fast": "gemini/gemini-2.5-flash-lite",
        "standard": "gemini/gemini-2.5-flash-lite",
        "pro": "gemini/gemini-2.5-flash-lite",
        "experimental": "gemini/gemini-2.5-flash-lite",
    },
    LLMProvider.ANTHROPIC: {
        "default": "anthropic/claude-sonnet-4-20250514",
        "fast": "anthropic/claude-3-5-haiku-latest",
        "standard": "anthropic/claude-sonnet-4-20250514",
        "pro": "anthropic/claude-sonnet-4-20250514",
        "opus": "anthropic/claude-3-opus-latest",
        "sonnet4": "anthropic/claude-sonnet-4-20250514",
    },
    LLMProvider.OPENAI: {
        "default": "openai/gpt-4o-mini",
        "fast": "openai/gpt-4o-mini",
        "standard": "openai/gpt-4o",
        "pro": "openai/gpt-4-turbo",
        "o1": "openai/o1-preview",
    },
}


# =============================================================================
# AGENT-SPECIFIC CONFIGURATION
# =============================================================================

AGENT_CONFIG = {
    # Agent-specific provider overrides (if different from global)
    "editor": {"tier": "pro"},      # Editor uses best available
    "grandmaster": {"tier": "pro"}, # Grand Master uses best available
    "reddit": {"tier": "fast"},     # Reddit uses fast model
    "medical": {"tier": "standard"},
    "science": {"tier": "standard"},
    "coding": {"tier": "standard"},
    "china": {"tier": "standard"},
    "north_america": {"tier": "standard"},
    "business": {"tier": "standard"},
}


# =============================================================================
# PROVIDER CONFIGURATION
# =============================================================================

def get_provider() -> LLMProvider:
    """Get the active LLM provider from environment."""
    provider_str = os.getenv("LLM_PROVIDER", "google").lower()
    
    provider_map = {
        "google": LLMProvider.GOOGLE,
        "gemini": LLMProvider.GOOGLE,
        "anthropic": LLMProvider.ANTHROPIC,
        "claude": LLMProvider.ANTHROPIC,
        "openai": LLMProvider.OPENAI,
        "gpt": LLMProvider.OPENAI,
    }
    
    return provider_map.get(provider_str, LLMProvider.GOOGLE)


def get_api_key(provider: LLMProvider) -> Optional[str]:
    """Get the API key for a specific provider."""
    key_map = {
        # GEMINI_API_KEY for Google AI Studio, fallback to GOOGLE_API_KEY
        LLMProvider.GOOGLE: os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY"),
        LLMProvider.ANTHROPIC: os.getenv("ANTHROPIC_API_KEY"),
        LLMProvider.OPENAI: os.getenv("OPENAI_API_KEY"),
    }
    return key_map.get(provider)


def get_model_name(provider: LLMProvider, tier: str = "default") -> str:
    """Get the model name for a provider and tier."""
    provider_models = MODELS.get(provider, MODELS[LLMProvider.GOOGLE])
    return provider_models.get(tier, provider_models["default"])


# =============================================================================
# MAIN LLM FACTORY
# =============================================================================

def get_model_config(
    agent_name: Optional[str] = None,
    provider: Optional[LLMProvider] = None,
    tier: Optional[str] = None,
    temperature: Optional[float] = None,
    max_tokens: Optional[int] = None,
) -> LLM:
    """
    Military-Grade LLM Factory
    
    Priority for model selection:
    1. MODEL_OVERRIDE env var (absolute override)
    2. Explicit provider/tier parameters
    3. Agent-specific configuration
    4. Global defaults from environment
    
    Args:
        agent_name: Agent identifier for agent-specific config
        provider: Force specific provider (overrides env)
        tier: Model tier ("fast", "standard", "pro")
        temperature: Override temperature
        max_tokens: Override max tokens
    
    Returns:
        Configured LLM instance ready for use
    """
    
    # 1. Check for absolute model override
    model_override = os.getenv("MODEL_OVERRIDE")
    if model_override:
        print(f"🔧 MODEL_OVERRIDE active: {model_override}")
        active_provider = _detect_provider_from_model(model_override)
        api_key = get_api_key(active_provider)
        return _create_llm(model_override, api_key, temperature, max_tokens)
    
    # 2. Determine provider
    if provider is None:
        provider = get_provider()
    
    # 3. Get API key
    api_key = get_api_key(provider)
    if not api_key:
        print(f"⚠️ WARNING: No API key for {provider.value}. Check environment variables.")
        # Try fallback to another provider
        for fallback_provider in LLMProvider:
            fallback_key = get_api_key(fallback_provider)
            if fallback_key:
                print(f"↩️ Falling back to {fallback_provider.value}")
                provider = fallback_provider
                api_key = fallback_key
                break
    
    # 4. Determine model tier
    if tier is None:
        if agent_name and agent_name.lower() in AGENT_CONFIG:
            tier = AGENT_CONFIG[agent_name.lower()].get("tier", "default")
        else:
            tier = os.getenv("LLM_TIER", "default")
    
    # 5. Get model name
    model_name = get_model_name(provider, tier)
    
    # 6. Log configuration
    _log_config(agent_name, provider, model_name, tier)
    
    return _create_llm(model_name, api_key, temperature, max_tokens)


def _create_llm(
    model: str,
    api_key: Optional[str],
    temperature: Optional[float] = None,
    max_tokens: Optional[int] = None,
) -> LLM:
    """Create LLM instance with given configuration."""
    
    # Get defaults from environment
    temp = temperature if temperature is not None else float(os.getenv("LLM_TEMPERATURE", "0.7"))
    tokens = max_tokens if max_tokens is not None else int(os.getenv("LLM_MAX_TOKENS", "4096"))
    
    return LLM(
        model=model,
        api_key=api_key,
        temperature=temp,
        max_tokens=tokens,
    )


def _detect_provider_from_model(model: str) -> LLMProvider:
    """Detect provider from model string."""
    model_lower = model.lower()
    if "claude" in model_lower or "anthropic" in model_lower:
        return LLMProvider.ANTHROPIC
    elif "gpt" in model_lower or "openai" in model_lower or "o1" in model_lower:
        return LLMProvider.OPENAI
    else:
        return LLMProvider.GOOGLE


def _log_config(agent_name: Optional[str], provider: LLMProvider, model: str, tier: str):
    """Log the active configuration."""
    agent_str = f"[{agent_name}]" if agent_name else "[Default]"
    print(f"🤖 LLM Config {agent_str}: {provider.value}/{tier} → {model}")


# =============================================================================
# UTILITY FUNCTIONS
# =============================================================================

def list_available_models() -> Dict[str, Dict[str, str]]:
    """List all available models grouped by provider."""
    return {
        provider.value: models
        for provider, models in MODELS.items()
    }


def get_provider_status() -> Dict[str, Any]:
    """Get status of all configured providers."""
    status = {}
    for provider in LLMProvider:
        key = get_api_key(provider)
        status[provider.value] = {
            "configured": bool(key),
            "key_preview": f"{key[:8]}...{key[-4:]}" if key and len(key) > 12 else "Not set",
            "default_model": get_model_name(provider, "default"),
        }
    return status


def switch_provider(new_provider: str) -> str:
    """
    Switch the active provider (for runtime use).
    Note: This sets the environment variable for the current process only.
    """
    os.environ["LLM_PROVIDER"] = new_provider
    provider = get_provider()
    return f"Switched to {provider.value}: {get_model_name(provider)}"


# =============================================================================
# QUICK ACCESS FUNCTIONS
# =============================================================================

def get_google_llm(tier: str = "default", agent_name: str = None) -> LLM:
    """Quick access to Google Gemini."""
    return get_model_config(agent_name=agent_name, provider=LLMProvider.GOOGLE, tier=tier)


def get_anthropic_llm(tier: str = "default", agent_name: str = None) -> LLM:
    """Quick access to Anthropic Claude."""
    return get_model_config(agent_name=agent_name, provider=LLMProvider.ANTHROPIC, tier=tier)


def get_openai_llm(tier: str = "default", agent_name: str = None) -> LLM:
    """Quick access to OpenAI GPT."""
    return get_model_config(agent_name=agent_name, provider=LLMProvider.OPENAI, tier=tier)


# =============================================================================
# DEBUG / STATUS
# =============================================================================

if __name__ == "__main__":
    print("\n" + "="*60)
    print("🔧 LLM Configuration Status")
    print("="*60)
    
    print(f"\n📡 Active Provider: {get_provider().value}")
    print(f"🌡️  Temperature: {os.getenv('LLM_TEMPERATURE', '0.7')}")
    print(f"📝 Max Tokens: {os.getenv('LLM_MAX_TOKENS', '4096')}")
    
    print("\n📊 Provider Status:")
    for provider, status in get_provider_status().items():
        icon = "✅" if status["configured"] else "❌"
        print(f"   {icon} {provider}: {status['key_preview']} → {status['default_model']}")
    
    print("\n📚 Available Models:")
    for provider, models in list_available_models().items():
        print(f"\n   {provider.upper()}:")
        for tier, model in models.items():
            print(f"      {tier}: {model}")
    
    print("\n" + "="*60)
