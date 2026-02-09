#!/usr/bin/env python3
"""
Explore and introspect TA-Lib Abstract API functions.

Lists all available indicators, shows their metadata, and demonstrates
the introspection capabilities of the Abstract API.

Usage:
    python scripts/explore_functions.py
    python scripts/explore_functions.py --group "Momentum Indicators"
    python scripts/explore_functions.py --describe BBANDS
    python scripts/explore_functions.py --list-groups
    python scripts/explore_functions.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.abstract_api import get_available_functions, get_function_groups, get_function_info
from src.abstract_api.introspection import (
    describe_function,
    list_parameters,
    list_input_requirements,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--list-groups",
        action="store_true",
        help="List all function groups and their indicator counts",
    )
    parser.add_argument(
        "--group",
        type=str,
        default=None,
        help="Show all indicators in a specific group",
    )
    parser.add_argument(
        "--describe",
        type=str,
        default=None,
        help="Show detailed info for a specific indicator (e.g. BBANDS)",
    )
    parser.add_argument(
        "--search",
        type=str,
        default=None,
        help="Search for indicators by name substring",
    )
    args = parser.parse_args()

    if args.describe:
        print(describe_function(args.describe))
        print()
        print("Input requirements:")
        reqs = list_input_requirements(args.describe)
        for key, val in reqs.items():
            print(f"  {key}: {val}")
        print()
        print("Default parameters:")
        params = list_parameters(args.describe)
        for key, val in params.items():
            print(f"  {key}: {val}")
        return

    if args.list_groups:
        groups = get_function_groups()
        print(f"TA-Lib Function Groups ({len(groups)} groups):\n")
        for name, funcs in sorted(groups.items()):
            print(f"  {name} ({len(funcs)} indicators)")
        print(f"\nTotal: {sum(len(f) for f in groups.values())} indicators")
        return

    if args.group:
        groups = get_function_groups()
        if args.group not in groups:
            print(f"Unknown group: {args.group}")
            print(f"Available: {', '.join(sorted(groups.keys()))}")
            sys.exit(1)
        funcs = groups[args.group]
        print(f"{args.group} ({len(funcs)} indicators):\n")
        for name in funcs:
            info = get_function_info(name)
            print(f"  {name:20s} {info['display_name']}")
        return

    if args.search:
        query = args.search.upper()
        all_funcs = get_available_functions()
        matches = [f for f in all_funcs if query in f]
        if matches:
            print(f"Indicators matching '{args.search}' ({len(matches)} results):\n")
            for name in matches:
                info = get_function_info(name)
                print(f"  {name:20s} {info['display_name']:40s} [{info['group']}]")
        else:
            print(f"No indicators matching '{args.search}'")
        return

    # Default: show overview
    all_funcs = get_available_functions()
    groups = get_function_groups()
    print(f"TA-Lib Abstract API — {len(all_funcs)} indicators in {len(groups)} groups\n")
    print("Use --list-groups, --group, --describe, or --search for details.")
    print(f"\nExample: python {sys.argv[0]} --describe BBANDS")


if __name__ == "__main__":
    main()
