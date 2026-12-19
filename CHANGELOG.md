# Changelog

## 0.0.3

- `delete` and `vote` now send the post id in the address, as the server expects. In 0.0.2 both calls failed.
- Published articles are read through the public route, and every article category is accepted. `get` takes the slug.
- New: your own articles, image upload, group messages, outbound webhooks, your account and communities.
- New post fields: tags, polls, AMAs, links, promotion and AI labels, and language.
- Errors are raised as `BusinnectApiError` with the status and the response body. It is still a `requests.HTTPError`.
- Shorter names such as `micropost.create`. The old `client_` names keep working.
- `requests-toolbelt` is no longer needed.

## 0.0.2

Posts, comments, votes and published articles.
