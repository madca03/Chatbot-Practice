---
description: Document a new feature in CLAUDE.md
argument-hint: [feature-name]
allowed-tools: Read, Edit, Write, Glob, Grep
---

# Document a Feature

Document a new feature in CLAUDE.md. The user will describe the feature they want documented.

**Process:**

1. **Read the current CLAUDE.md** to understand the documentation structure and existing content

2. **Ask the user** to clarify:
   - What is the feature called?
   - What files/components were added or modified?
   - Are there new commands to run it?
   - Are there new environment variables?
   - How does it integrate with existing architecture?

3. **Explore the codebase** to understand:
   - The implementation details
   - Key files and their roles
   - Integration points with existing code
   - Any configuration or setup required

4. **Update CLAUDE.md** by:
   - Adding the feature to the appropriate section (architecture, commands, technical details, etc.)
   - Including file paths, command examples, and code references
   - Explaining how it fits into the existing architecture
   - Noting any dependencies or prerequisites
   - Keeping descriptions concise and technical

**Use the Edit tool** to make targeted additions to CLAUDE.md.
