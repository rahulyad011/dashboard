"""
LLM Manager - Handles LLM client initialization and configuration
Supports LiteLLM (OpenAI, Gemini, etc.) and OCI GenAI
"""
import os
from typing import Optional, Callable, Any
from utils.config_loader import get_config


class LLMManager:
    """Manages LLM client initialization and configuration"""
    
    def __init__(self):
        self.config = get_config()
        self.llm_callable: Optional[Callable] = None
        self.model_name: str = ""
        self._initialize_llm()
    
    def _initialize_llm(self):
        """Initialize LLM client based on configuration"""
        llm_config = self.config.get('llm', {})
        self.model_name = llm_config.get('model_name', os.getenv('LITELLM_MODEL', 'openai/gpt-4o-mini'))
        
        # Check if OCI GenAI is configured
        oci_config = llm_config.get('oci', {})
        
        if oci_config.get('enabled', False) and os.getenv('OCI_COMPARTMENT_ID') and os.getenv('OCI_GENAI_ENDPOINT'):
            try:
                import oci
                from utils.oci_llm import configure_llm_chat
                
                # Load OCI config
                oci_config_obj = oci.config.from_file()
                
                # Configure OCI GenAI LLM
                self.llm_callable = configure_llm_chat(
                    config=oci_config_obj,
                    model_id=oci_config.get('model_id', os.getenv('OCI_MODEL_ID', 'cohere.command-r-plus')),
                    service_endpoint=oci_config.get('endpoint', os.getenv('OCI_GENAI_ENDPOINT')),
                    compartment_id=oci_config.get('compartment_id', os.getenv('OCI_COMPARTMENT_ID')),
                    max_tokens=int(oci_config.get('max_tokens', os.getenv('OCI_MAX_TOKENS', '2000')))
                )
                print(f"[DEBUG] Using OCI GenAI: {oci_config.get('model_id', os.getenv('OCI_MODEL_ID', 'cohere.command-r-plus'))}")
                return
            except Exception as e:
                print(f"[DEBUG] Warning: Could not configure OCI GenAI: {e}")
                print(f"[DEBUG] Falling back to LiteLLM with model: {self.model_name}")
                self.llm_callable = None
        else:
            print(f"[DEBUG] LLM Model: {self.model_name}")
        
        # Initialize LiteLLM if OCI not available or not configured
        if self.llm_callable is None:
            try:
                from litellm import completion
                self.llm_callable = completion
                print(f"[DEBUG] Using LiteLLM with model: {self.model_name}")
            except ImportError:
                print("[DEBUG] Warning: LiteLLM not installed. LLM features will be disabled.")
                self.llm_callable = None
    
    def generate_text(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Generate text using configured LLM
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            temperature: Temperature for generation (uses config default if None)
            max_tokens: Max tokens for generation (uses config default if None)
        
        Returns:
            Generated text
        """
        if self.llm_callable is None:
            raise RuntimeError("LLM not configured. Please check your configuration.")
        
        llm_config = self.config.get('llm', {})
        temperature = temperature or llm_config.get('temperature', 0.7)
        max_tokens = max_tokens or llm_config.get('max_tokens', 2000)
        
        # Check if using OCI GenAI (ChatOCIGenAI)
        if hasattr(self.llm_callable, 'invoke'):
            # OCI GenAI LangChain interface
            from langchain_core.messages import HumanMessage, SystemMessage
            
            messages = []
            if system_prompt:
                messages.append(SystemMessage(content=system_prompt))
            messages.append(HumanMessage(content=prompt))
            
            response = self.llm_callable.invoke(messages)
            return response.content
        else:
            # LiteLLM interface
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            response = self.llm_callable(
                model=self.model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            # Extract content from response
            if hasattr(response, 'choices') and len(response.choices) > 0:
                return response.choices[0].message.content
            elif isinstance(response, dict) and 'choices' in response:
                return response['choices'][0]['message']['content']
            else:
                return str(response)
    
    def is_available(self) -> bool:
        """Check if LLM is available and configured"""
        return self.llm_callable is not None
    
    def get_model_info(self) -> dict:
        """Get information about the configured LLM"""
        llm_config = self.config.get('llm', {})
        oci_config = llm_config.get('oci', {})
        
        info = {
            "model_name": self.model_name,
            "provider": "oci" if oci_config.get('enabled', False) and self.llm_callable else "litellm",
            "available": self.is_available()
        }
        
        if oci_config.get('enabled', False):
            info["oci_model_id"] = oci_config.get('model_id', 'N/A')
        
        return info


# Global LLM manager instance
_llm_manager_instance: Optional[LLMManager] = None


def get_llm_manager() -> LLMManager:
    """
    Get global LLM manager instance (singleton pattern)
    
    Returns:
        LLMManager instance
    """
    global _llm_manager_instance
    if _llm_manager_instance is None:
        _llm_manager_instance = LLMManager()
    return _llm_manager_instance
