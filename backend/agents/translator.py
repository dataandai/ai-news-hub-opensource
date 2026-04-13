import os
from crewai import Agent, Task, Crew, Process
from rate_limiter import gemini_rate_limiter
from model_config import get_model_config

# Supported Languages with metadata
SUPPORTED_LANGUAGES = {
    "en": {"name": "English", "flag": "🇬🇧"},
    "es": {"name": "Spanish", "flag": "🇪🇸"},
    "de": {"name": "German", "flag": "🇩🇪"},
    "pt": {"name": "Portuguese", "flag": "🇵🇹"},
    "zh": {"name": "Chinese", "flag": "🇨🇳"},
    "ja": {"name": "Japanese", "flag": "🇯🇵"},
    "ko": {"name": "Korean", "flag": "🇰🇷"},
    "fr": {"name": "French", "flag": "🇫🇷"},
    "no": {"name": "Norwegian", "flag": "🇳🇴"},
    "sv": {"name": "Swedish", "flag": "🇸🇪"},
    "da": {"name": "Danish", "flag": "🇩🇰"},
    "fi": {"name": "Finnish", "flag": "🇫🇮"},
    "pl": {"name": "Polish", "flag": "🇵🇱"},
    "it": {"name": "Italian", "flag": "🇮🇹"},
    "hu": {"name": "Hungarian", "flag": "🇭🇺"}
}

class ArticleTranslator:
    """
    Professional AI/Tech journalism translator supporting 14 languages.
    Follows professional translation standards for technical content.
    """
    
    def __init__(self):
        self.llm = get_model_config("translator")
        self.translator_agent = Agent(
            role='Professional Technical Translator',
            goal='Translate AI/tech news with accuracy, natural flow, and terminological consistency',
            backstory="""You are a professional translator specializing in technology and AI journalism.

You follow these core principles:

1. ACCURACY: Maintain exact meaning, never add or omit information
2. NATURAL TARGET LANGUAGE: Sound native, not foreign
3. CONSISTENCY: Same concept = same translation throughout
4. TECHNICAL STANDARDS: Use established terminology

You NEVER translate:
- URLs, code, commands, file names
- Brand names (OpenAI, Google, Meta, NVIDIA, etc.)
- Product names (GPT-4, Claude, Gemini, etc.)
- Technical acronyms (AI, LLM, GPU, API, ML, NLP, SDK, UI, UX, etc.)
- Proper names of people
- References and citations

You ALWAYS preserve:
- Paragraph structure, line breaks, formatting
- Markdown (headers, lists, bold, italics)
- Journalistic tone and professional quality
- Technical accuracy

You deliver publication-ready translations.""",
            verbose=True,
            allow_delegation=False,
            llm=self.llm
        )
    
    def translate_article(self, title: str, content: str, target_lang: str) -> dict:
        """
        Translate article using professional standards.
        
        Args:
            title: Article title (English)
            content: Article body (English, markdown)
            target_lang: ISO 639-1 code (es, zh, de, etc.)
            
        Returns:
            dict with 'translated_title' and 'translated_content'
        """
        if target_lang not in SUPPORTED_LANGUAGES:
            raise ValueError(f"Unsupported language: {target_lang}")
        
        if target_lang == "en":
            return {"translated_title": title, "translated_content": content}
        
        lang_name = SUPPORTED_LANGUAGES[target_lang]["name"]
        
        translation_task = Task(
            description=f"""# Professional Technical Translation

TARGET LANGUAGE: {lang_name} ({target_lang})

═══════════════════════════════════════════
ARTICLE TO TRANSLATE
═══════════════════════════════════════════

TITLE: {title}

CONTENT: {content}

═══════════════════════════════════════════
TRANSLATION STANDARDS
═══════════════════════════════════════════

## 1. ACCURACY AND FIDELITY
- Maintain exact meaning of source text
- Do not add or omit information
- Preserve author's intent and tone

## 2. NATURAL TARGET LANGUAGE
- Sound as if originally written in {lang_name}
- Avoid word-for-word translation if unnatural
- Use {lang_name} idioms and sentence structures

## 3. TERMINOLOGICAL CONSISTENCY
- Same concept → same translation throughout
- Use established {lang_name} technical vocabulary
- International terms may remain in English where standard

## 4. DO NOT TRANSLATE
✗ URLs, code snippets, commands, file names
✗ Brand names: OpenAI, Google, Meta, NVIDIA, etc.
✗ Products: GPT-4, Claude, Gemini, etc.
✗ Acronyms: AI, LLM, GPU, API, ML, NLP, etc.
✗ Proper names of people
✗ References, citations, sources

## 5. PRESERVE FORMATTING
✓ All paragraph breaks and spacing
✓ Markdown formatting (headers, lists, bold, italics)
✓ Article structure intact

## 6. STYLE
- Maintain professional, journalistic tone
- Keep same formality level
- Adapt idioms culturally (not literally)
- Clear, concise, unambiguous

## 7. OUTPUT FORMAT
Return ONLY this JSON structure:
{{
  "title": "translated title",
  "content": "translated content with formatting preserved"
}}

NO explanations. Just JSON.

BEGIN TRANSLATION:""",
            agent=self.translator_agent,
            expected_output=f"JSON with professional {lang_name} translation"
        )
        
        crew = Crew(
            agents=[self.translator_agent],
            tasks=[translation_task],
            verbose=True,
            process=Process.sequential
        )
        
        gemini_rate_limiter.wait_if_needed()
        result = crew.kickoff()
        
        # Parse result
        import json
        result_str = str(result)
        
        # Clean markdown code blocks
        if "```json" in result_str:
            result_str = result_str.split("```json")[1].split("```")[0]
        elif "```" in result_str:
            result_str = result_str.split("```")[1].split("```")[0]
        
        try:
            translated = json.loads(result_str.strip())
            return {
                "translated_title": translated.get("title", title),
                "translated_content": translated.get("content", content)
            }
        except json.JSONDecodeError as e:
            print(f"❌ Translation JSON parse error: {e}")
            print(f"Raw result: {result_str[:500]}")
            return {"translated_title": title, "translated_content": content}

# Convenience function
def translate_article(title: str, content: str, target_lang: str) -> dict:
    """Translate article to target language."""
    translator = ArticleTranslator()
    return translator.translate_article(title, content, target_lang)
