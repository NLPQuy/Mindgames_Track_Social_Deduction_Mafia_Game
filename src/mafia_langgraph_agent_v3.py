"""
Compatibility wrapper for MafiaLangGraphAgentV3
Maintains backward compatibility with existing agent interface
"""

try:
    # Try relative import first (when used as package)
    from .mafia_agent import MafiaLangGraphAgentV3 as _MafiaLangGraphAgentV3
except ImportError:
    # Fall back to absolute import (when run directly)
    from mafia_agent import MafiaLangGraphAgentV3 as _MafiaLangGraphAgentV3

# Export the main class for direct import
MafiaLangGraphAgentV3 = _MafiaLangGraphAgentV3

# For compatibility with existing codebase
class Agent:
    """
    Compatibility wrapper that follows the original agent interface
    """
    def __init__(self):
        self.agent = _MafiaLangGraphAgentV3()
    
    def __call__(self, observation: str) -> str:
        return self.agent(observation)
