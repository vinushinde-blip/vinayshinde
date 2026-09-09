"""Generate a Zerodha Kite Connect access token.

Usage:
  1. export KITE_API_KEY=...        # from your Kite Connect app
     export KITE_API_SECRET=...
  2. python scripts/kite_auth.py
  3. Open the printed login URL, log in, and copy the `request_token`
     from the redirect URL's query string.
  4. Paste the request_token when prompted.

The script prints the resulting access_token, valid until the next
market day's login window resets. Export it as KITE_ACCESS_TOKEN for
use by other scripts:

  export KITE_ACCESS_TOKEN=<printed token>
"""

import os
import sys

from kiteconnect import KiteConnect


def main() -> None:
    api_key = os.environ.get("KITE_API_KEY")
    api_secret = os.environ.get("KITE_API_SECRET")

    if not api_key or not api_secret:
        sys.exit("Error: set KITE_API_KEY and KITE_API_SECRET environment variables first.")

    kite = KiteConnect(api_key=api_key)

    print("Log in at this URL, then copy the request_token from the redirect URL:")
    print(kite.login_url())

    request_token = input("\nrequest_token: ").strip()
    if not request_token:
        sys.exit("Error: request_token is required.")

    session = kite.generate_session(request_token, api_secret=api_secret)
    access_token = session["access_token"]

    print(f"\naccess_token: {access_token}")
    print("Export it with:")
    print(f"  export KITE_ACCESS_TOKEN={access_token}")


if __name__ == "__main__":
    main()
