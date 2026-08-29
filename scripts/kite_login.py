"""Run this once each morning to generate today's Kite access token.

Kite Connect access tokens expire every day, so this can't be a one-time
setup step - it's a daily login. This script never stores or prints your
api_secret; it only prints the access_token you then export for the rest
of the day's session:

    export KITE_ACCESS_TOKEN=<printed token>

Requires KITE_API_KEY and KITE_API_SECRET as environment variables.
"""
import os
import sys

from kiteconnect import KiteConnect


def main() -> None:
    api_key = os.environ.get("KITE_API_KEY")
    api_secret = os.environ.get("KITE_API_SECRET")
    if not api_key or not api_secret:
        sys.exit("Set KITE_API_KEY and KITE_API_SECRET environment variables first.")

    kite = KiteConnect(api_key=api_key)
    print("1. Open this URL, log in, and approve access:")
    print(f"   {kite.login_url()}")
    print("2. After approval you'll be redirected to your app's redirect URL")
    print("   with a `request_token` query parameter. Paste it below.")
    request_token = input("request_token: ").strip()

    session = kite.generate_session(request_token, api_secret=api_secret)
    access_token = session["access_token"]

    print("\nAccess token generated. Export it for this session:\n")
    print(f"  export KITE_ACCESS_TOKEN={access_token}")


if __name__ == "__main__":
    main()
