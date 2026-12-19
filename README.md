# Businnect Python SDK

A Python client for the Businnect API. It needs Python 3.9 or later and uses `requests` and `pydantic`.

## API Documentation

For the underlying REST API, endpoints and authentication, see the official documentation:

- API guide: https://docs.businnect.com/developers/api/
- Blog endpoints: https://docs.businnect.com/developers/blog-endpoints/
- Outbound webhooks: https://docs.businnect.com/developers/outbound-webhooks/

## Features

- Posts: Create posts, comments and nested responses, with tags, polls, AMAs, links and media. Vote and delete.
- Blog Articles: Read published articles, and write, edit and list your own.
- Image Upload: Store an image for a cover or an article and get its link.
- Group Messages: Send a message to a group you belong to.
- Outbound Webhooks: Create, update and delete endpoints, read deliveries and rotate the secret.
- Account: Your username, your communities, and revoking the token.
- Error Handling: Non-success responses raise an error with the HTTP status and the raw response body.

## API Token

Create a token in your account settings, as shown in https://docs.businnect.com/developers/create-api-token/. The API needs an active paid membership. Keep the token on your server, never in a browser or an app.

## Installation

```bash
pip install businnect
```

## Quick Start

### Initialize the Client

```python
import os
from businnect import create_client

client = create_client(api_token=os.environ["BUSINNECT_API_TOKEN"])
```

### Create a Post

```python
post = client.micropost.create(title="We just launched", body="Our new product is live.", tags=["product"])
print(post.public_id, post.link)
```

### Comment, Vote and Delete

```python
client.micropost.create(body="Thank you all.", parent_micropost_public_id=post.public_id)
client.micropost.vote(post.public_id)
client.micropost.delete(post.public_id)
```

### Write a Blog Article

```python
with open("cover.png", "rb") as f:
    cover = client.file.upload(f.read(), mime_type="image/png")
article = client.blog.create(
    title="How we started",
    category="GUIDE",
    body="# Our first month",
    cover_image=cover.file,
    submit_for_review=False,
)
published = client.blog.list(language="EN", limit=10)
```

Set the review field to true to publish at once. With false the article stays a private draft.

### Receive Webhooks

```python
endpoint = client.webhook.create(name="My server", url="https://example.com/webhooks", event_types=["COMMENT_CREATED"])
print(endpoint.secret)
```

Store the secret when it is created. Later reads leave it out.

## Error Handling

```python
from businnect import BusinnectApiError

try:
    client.account.me()
except BusinnectApiError as error:
    print(error.status, error, error.body)
```

`401` means the token is not valid, `402` means there is no active paid membership, `422` means a field is not accepted, and `429` means too many requests.

## Rate Limits

Each token may send 60 requests per minute.

## Tests

```bash
pip install requests pydantic
python -m unittest discover -s businnect/tests -t .
```

The tests use a local mock and send nothing to Businnect. Set `BUSINNECT_TEST_TOKEN` to also run one live test, which only reads your username.

## License

MIT
