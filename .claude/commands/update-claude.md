---
description: Update CLAUDE.md to reflect current project state
allowed-tools: Read, Edit, Write, Glob, Grep, Bash
---

# Update CLAUDE.md

Update the CLAUDE.md file to reflect the current state of the project. Follow these steps:

1. **Read the current CLAUDE.md file** to understand what's already documented

2. **Explore the codebase** to detect changes:
   - Check package.json/requirements.txt/pyproject.toml for new dependencies
   - Look for new major directories or structural changes
   - Examine Makefile or similar for new commands
   - Check for new configuration files (.env.example, config files)
   - Look for new architectural patterns in key files
   - Check for new testing setups or frameworks

3. **Identify what needs updating**:
   - New development commands added or removed
   - New dependencies that should be mentioned
   - Architectural changes (new layers, components, patterns)
   - New environment variables or configuration options
   - Changed file structure or organization
   - New important technical details or patterns
   - Updated testing approaches

4. **Update CLAUDE.md** by:
   - Preserving the overall structure and existing content that's still accurate
   - Adding new sections or updating existing ones with current information
   - Removing outdated information
   - Keeping the tone concise and technical
   - Focusing on "big picture" architecture that requires reading multiple files
   - NOT listing every component or obvious practices
   - Including actual file paths and command examples

5. **Use Edit tool** to make targeted updates to CLAUDE.md rather than rewriting the entire file

**Important**: Only make updates if there are substantive changes. Don't update timestamps or make cosmetic changes if the documentation is still accurate.
