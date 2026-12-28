#!/usr/bin/env python3
"""Sync Cursor skills from agent_skills repo to ~/.cursor/skills."""

import sys
from common import get_dest, parse_args, sync_skills

if __name__ == "__main__":
    args = parse_args("Sync Cursor skills to ~/.cursor/skills")
    dest = get_dest("CURSOR_SKILLS", ".cursor/skills")
    sf = [s.strip() for s in args.skills.split(",") if s.strip()] if args.skills else None
    sys.exit(sync_skills("Cursor", dest, args.dry_run, args.verify, skills_filter=sf, adopt=args.adopt))

