"""
Skill Slash Commands Extension

Intercepts user messages and detects Claude-style slash commands for skills.
When a user types `/skill-name` at the start of a message, this extension:
1. Finds the matching skill (by name from frontmatter, or directory name as fallback)
2. Loads the skill into the agent's loaded_skills data
3. Strips the slash command from the message before it reaches the agent

This mimics Claude Code's behavior where:
- Skills in .claude/skills/<name>/SKILL.md create a /name invocation path
- The name field in frontmatter becomes the slash command (directory name if omitted)
- Skill description stays in context for auto-selection
- Full skill body loads only when invoked
"""

import re
from typing import Any, Optional

from helpers.extension import Extension
from helpers import skills as skills_helper


# Regex to match slash commands at the start of a message
# Matches: /skillname or /skill-name (optionally followed by space and rest of message)
SLASH_COMMAND_PATTERN = re.compile(r"^/([a-zA-Z0-9_-]+)\s*(.*)$", re.DOTALL)


class SlashCommandExtension(Extension):
    """
    Extension that processes user messages for slash commands.
    
    Runs in user_message_ui extension point, which fires when a message
    is sent from the UI (before it enters the agent loop).
    """

    async def execute(
        self,
        text: str = "",
        data: dict = None,
        **kwargs: Any,
    ) -> None:
        """
        Process the user message for slash commands.
        
        The extension receives `data` dict with 'message' and 'attachment_paths'.
        We modify data["message"] in-place to strip slash commands.
        
        Args:
            text: The user's message text (also available as data["message"])
            data: Dict containing 'message' and 'attachment_paths' to modify in-place
            **kwargs: Additional arguments (agent, etc.)
        """
        if data is None:
            return
            
        message = data.get("message", "")
        if not message:
            return

        if not self.agent:
            return

        # Check for slash command at the start
        match = SLASH_COMMAND_PATTERN.match(message.strip())
        if not match:
            return

        skill_name = match.group(1).lower().strip()
        remaining_text = match.group(2).strip()

        # Try to find the skill
        skill = self._find_skill(skill_name)
        if not skill:
            # Not a valid skill, pass through unchanged
            # The agent will see the /skill-name and can respond appropriately
            return

        # Load the skill into agent.data for the skills_tool mechanism
        from tools.skills_tool import DATA_NAME_LOADED_SKILLS
        
        if not self.agent.data.get(DATA_NAME_LOADED_SKILLS):
            self.agent.data[DATA_NAME_LOADED_SKILLS] = []
        loaded = self.agent.data[DATA_NAME_LOADED_SKILLS]
        
        # Remove if already loaded (to move to end for priority)
        if skill.name in loaded:
            loaded.remove(skill.name)
        loaded.append(skill.name)
        
        # Log the slash command detection
        from helpers.print_style import PrintStyle
        PrintStyle(
            font_color="#1B4F72",
            padding=True,
            background_color="white",
            bold=True,
        ).print(f"{self.agent.agent_name}: Slash command detected, loading skill '{skill.name}'")

        # Modify the message in-place (strip the slash command)
        # If empty, use a space to avoid issues with empty messages
        data["message"] = remaining_text if remaining_text else " "

    def _find_skill(self, skill_name: str) -> Optional[skills_helper.Skill]:
        """
        Find a skill by name (case-insensitive).
        
        Matches against:
        1. The 'name' field in SKILL.md frontmatter (normalized to lowercase)
        2. The directory name (normalized to lowercase)
        
        Args:
            skill_name: The skill name from the slash command (lowercase)
            
        Returns:
            Skill object if found, None otherwise
        """
        if not self.agent:
            return None
            
        skills = skills_helper.list_skills(agent=self.agent, include_content=False)
        
        # Normalize the search name
        normalized_search = skill_name.lower().replace("-", "_").replace(" ", "_")
        
        for skill in skills:
            # Check frontmatter name (normalized)
            skill_fm_name = skill.name.lower().replace("-", "_").replace(" ", "_")
            if skill_fm_name == normalized_search:
                return skill
            
            # Check directory name (normalized)
            skill_dir_name = skill.path.name.lower().replace("-", "_").replace(" ", "_")
            if skill_dir_name == normalized_search:
                return skill
        
        return None
