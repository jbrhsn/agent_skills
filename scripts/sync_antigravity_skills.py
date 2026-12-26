#!/usr/bin/env python3
"""Sync Antigravity skills from agent_skills repo to ~/.gemini/config/skills."""

import sys
from common import get_dest, parse_args, sync_skills

if __name__ == "__main__":
    args = parse_args("Sync Antigravity skills to ~/.gemini/config/skills")
    dest = get_dest("ANTIGRAVITY_SKILLS", ".gemini/config/skills")
    sf = [s.strip() for s in args.skills.split(",") if s.strip()] if args.skills else None
    sys.exit(sync_skills("Antigravity", dest, args.dry_run, args.verify, skills_filter=sf, adopt=args.adopt))

