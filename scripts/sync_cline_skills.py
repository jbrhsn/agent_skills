#!/usr/bin/env python3
"""Sync Cline skills from agent_skills repo to ~/.cline/skills."""

import sys
from common import get_dest, parse_args, sync_skills

if __name__ == "__main__":
    args = parse_args("Sync Cline skills to ~/.cline/skills")
    dest = get_dest("CLINE_SKILLS", ".cline/skills")
    sf = [s.strip() for s in args.skills.split(",") if s.strip()] if args.skills else None
    sys.exit(sync_skills("Cline", dest, args.dry_run, args.verify, skills_filter=sf, adopt=args.adopt))

