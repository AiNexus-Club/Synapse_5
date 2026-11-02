import argparse
import csv
from ipaddress import ip_address
from pathlib import Path
import sys

from flows import read
from report import console, write_html
from rules import KINDS, scan, select

ROOT = Path(__file__).resolve().parent


def line_limit(value):
    count = int(value)
    if count < 0:
        raise argparse.ArgumentTypeError("expected zero or more")
    return count


def host_arg(value):
    try:
        return str(ip_address(value))
    except ValueError as error:
        raise argparse.ArgumentTypeError("expected an IP address") from error


def arguments():
    parser = argparse.ArgumentParser(description="Read a firewall flow export.")
    parser.add_argument("csv", nargs="?", type=Path, default=ROOT / "data" / "flows.csv")
    parser.add_argument("--output", type=Path, default=Path("out/network.html"),
                        help="HTML report path, defaults to out/network.html")
    parser.add_argument("--kind", choices=KINDS, help="show one type of alert")
    parser.add_argument("--host", type=host_arg, help="show alerts for one source address")
    parser.add_argument("--limit", type=line_limit, default=30,
                        help="maximum alerts to show in the terminal, default 30")
    return parser.parse_args()


def main():
    args = arguments()
    try:
        if args.csv.resolve() == args.output.resolve():
            raise ValueError("choose an output path different from the input")
        export = read(args.csv)
        alerts = select(scan(export), kind=args.kind, host=args.host)
        write_html(args.output, export, alerts)
    except (OSError, ValueError, csv.Error) as error:
        print(f"Could not finish the report: {error}", file=sys.stderr)
        return 1
    print(console(export, alerts, args.limit))
    print(f"Report: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
