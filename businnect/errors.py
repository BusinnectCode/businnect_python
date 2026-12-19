import requests


class BusinnectApiError(requests.HTTPError):
    """Raised for every non-success answer, with the HTTP status and the parsed response body.

    It is also a requests.HTTPError, which version 0.0.2 raised, so older code that catches that keeps working.
    """

    def __init__(self, response):
        try:
            self.body = response.json()
        except ValueError:
            self.body = response.text
        self.status = response.status_code
        self.detail = self.body.get("detail") if isinstance(self.body, dict) else None
        super().__init__(self.detail or f"Request failed with {self.status}", response=response)
