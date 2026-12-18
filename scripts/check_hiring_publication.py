"""Compare the live portfolio, screenshots and interactive demos with this build."""
import json
from urllib.parse import quote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from check_publication import HOST, ROOT, hiring_inventory, wait_for_publication


class SameOrigin(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urlsplit(newurl)
        if target.scheme != 'https' or target.netloc != HOST:
            raise ValueError('Unexpected publication redirect')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(relative: str, size: int, timeout: float) -> bytes:
    request = Request(f'https://{HOST}/' + quote(relative, safe='/'),
                      headers={'Cache-Control': 'no-cache', 'User-Agent': 'Portfolio-hiring-check'})
    with build_opener(SameOrigin()).open(request, timeout=timeout) as response:
        if response.status != 200:
            raise OSError(f'Unexpected HTTP status for {relative}: {response.status}')
        return response.read(size + 1)


if __name__ == '__main__':
    print(json.dumps(wait_for_publication(hiring_inventory(ROOT), fetch=fetch, timeout=240, interval=8)))
