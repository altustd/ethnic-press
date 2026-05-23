import argparse
import sys
from src.api import LANGUAGES
from src.models import newspapers_df, active_by_year, pages_df
from src.export import to_csv


def main() -> None:
    parser = argparse.ArgumentParser(description="Ethnic Press Atlas — CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    # newspapers
    np_p = sub.add_parser("newspapers", help="List immigrant newspapers")
    np_p.add_argument("--language", choices=list(LANGUAGES.keys()), default="German")
    np_p.add_argument("--state", default="", metavar="STATE")
    np_p.add_argument("--output", default="", metavar="FILE.csv")

    # timeline
    tl_p = sub.add_parser("timeline", help="Active newspapers per year")
    tl_p.add_argument("--language", choices=list(LANGUAGES.keys()), default="German")
    tl_p.add_argument("--state", default="", metavar="STATE")
    tl_p.add_argument("--start", type=int, default=1770)
    tl_p.add_argument("--end", type=int, default=1963)
    tl_p.add_argument("--output", default="", metavar="FILE.csv")

    # search
    sr_p = sub.add_parser("search", help="Search article snippets")
    sr_p.add_argument("terms", help="Search terms")
    sr_p.add_argument("--language", choices=list(LANGUAGES.keys()), default="German")
    sr_p.add_argument("--state", default="", metavar="STATE")
    sr_p.add_argument("--start", type=int, default=1770)
    sr_p.add_argument("--end", type=int, default=1963)
    sr_p.add_argument("--output", default="", metavar="FILE.csv")

    args = parser.parse_args()
    lang = LANGUAGES[args.language]

    if args.command == "newspapers":
        df = newspapers_df(state=args.state, language=lang)
        if df.empty:
            print("No results.")
            sys.exit(0)
        print(df[["title", "city", "state", "start_year", "end_year"]].to_string(index=False))
        if args.output:
            print(f"\nSaved: {to_csv(df, args.output)}")

    elif args.command == "timeline":
        df = newspapers_df(state=args.state, language=lang)
        tl = active_by_year(df, args.start, args.end)
        print(tl.to_string(index=False))
        if args.output:
            print(f"\nSaved: {to_csv(tl, args.output)}")

    elif args.command == "search":
        df = pages_df(
            terms=args.terms,
            language=lang,
            state=args.state,
            year_start=args.start,
            year_end=args.end,
        )
        if df.empty:
            print("No results.")
            sys.exit(0)
        print(df[["title", "date", "city", "state", "snippet"]].to_string(index=False))
        if args.output:
            print(f"\nSaved: {to_csv(df, args.output)}")


if __name__ == "__main__":
    main()
