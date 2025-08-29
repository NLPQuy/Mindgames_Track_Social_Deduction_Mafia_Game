"""
Voting tool for function calling during voting phases
"""

class VotingTool:
    """Function calling tool for voting phases"""
    
    @staticmethod
    def get_voting_function():
        return {
            "name": "cast_vote",
            "description": "Cast a vote to eliminate a player",
            "parameters": {
                "type": "object",
                "properties": {
                    "target_player": {
                        "type": "integer",
                        "description": "The player number to vote for (0-5)"
                    },
                    "reasoning": {
                        "type": "string",
                        "description": "Brief reasoning for the vote"
                    }
                },
                "required": ["target_player"]
            }
        }
    
    @staticmethod
    def get_night_action_function():
        return {
            "name": "night_action",
            "description": "Perform night action (kill, protect, or investigate)",
            "parameters": {
                "type": "object",
                "properties": {
                    "target_player": {
                        "type": "integer",
                        "description": "The player number to target (0-5)"
                    },
                    "action_type": {
                        "type": "string",
                        "enum": ["kill", "protect", "investigate"],
                        "description": "Type of night action"
                    },
                    "reasoning": {
                        "type": "string",
                        "description": "Brief reasoning for the action"
                    }
                },
                "required": ["target_player", "action_type"]
            }
        }
