# Skill Slash Commands Plugin

Adds Claude-style slash commands for Agent Zero skills.

## Usage

Type `/skill-name` at the start of a message to auto-load a skill:

```
/caveman
/caveman help me write a commit message
/create-skill build a new skill for playwright testing
```

## How It Works

1. When you send a message starting with `/skill-name`, the plugin:
   - Finds the matching skill by name (from `name` in SKILL.md frontmatter, or directory name as fallback)
   - Loads the skill into the agent's context
   - Strips the slash command from the message before it reaches the agent

2. The skill's instructions are then available in the agent's context for the current conversation.

## Skill Name Matching

Skill names are matched case-insensitively with these normalizations:
- Hyphens (`-`) and spaces are converted to underscores (`_`)
- Example: `/create-skill` matches a skill named `create_skill` or `create-skill`

## Integration with Agent Zero

This plugin integrates with Agent Zero's native skills system:
- Skills are discovered from all skill roots (usr/skills, skills/, plugins/*/skills, etc.)
- Loaded skills appear in the EXTRAS section just like manually loaded skills
- The agent follows skill instructions when relevant

## Comparison with Claude Code

Similar to Claude Code's behavior:
| Feature | Claude Code | This Plugin |
|---------|-------------|-------------|
| Slash command syntax | `/skill-name` | `/skill-name` |
| Name from frontmatter | ✅ | ✅ |
| Fallback to directory name | ✅ | ✅ |
| Strip command from message | ✅ | ✅ |
| Skill description in context | ✅ | ✅ (via Agent Zero skills system) |
| Full skill body on invoke | ✅ | ✅ (via Agent Zero skills system) |

## Installation

This plugin should be placed in `/a0/usr/plugins/skill_slash_commands/`.

No additional configuration needed - the plugin activates automatically when Agent Zero starts.
