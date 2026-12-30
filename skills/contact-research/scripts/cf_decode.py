"""Decode a Cloudflare email-protection hex string.

Usage: python3 -I cf_decode.py <hex>   (the part after /cdn-cgi/l/email-protection#)
"""
import sys


def cf_decode(h):
    k = int(h[:2], 16)
    return ''.join(chr(int(h[i:i + 2], 16) ^ k) for i in range(2, len(h), 2))


if __name__ == "__main__":
    for h in sys.argv[1:]:
        print(cf_decode(h.split("#")[-1]))
