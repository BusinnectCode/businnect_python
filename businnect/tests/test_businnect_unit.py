import json
import threading
import unittest
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, HTTPServer

import requests

from businnect import Businnect, BusinnectApiError, PostType, create_client

ID = "11111111-2222-3333-4444-555555555555"
BLOG = {"id": ID, "title": "T", "slug": "t", "body": "B", "category": "GUIDE", "is_featured": False, "status": "DRAFT",
        "published_at": "2026-12-01T00:00:00", "vote_count": 2, "author": None}
HOOK = {"id": ID, "name": "n", "url": "https://x.test", "event_types": ["COMMENT_CREATED"], "is_active": True}
HOOKS = "/api/v1/client/outbound-webhooks"


def page(row):
    return {"list": [row], "total_list": 1, "total_pages": 1}


@contextmanager
def mock(status, body):
    """A local server that answers every call with a fixed status and body and records what it saw."""
    seen = []

    class Handler(BaseHTTPRequestHandler):
        def answer(self):
            data = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            seen.append((self.command + " " + self.path, self.headers.get("USER-API-TOKEN"), data))
            out = b"" if status == 204 else json.dumps(body).encode()
            self.send_response(status)
            if status != 204:
                self.send_header("Content-Length", str(len(out)))
            self.end_headers()
            self.wfile.write(out)

        do_GET = do_POST = do_PATCH = do_DELETE = answer

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        yield create_client("test-token", base_url="http://127.0.0.1:%d/" % server.server_port), seen
    finally:
        server.shutdown()
        server.server_close()


class Tests(unittest.TestCase):
    def field(self, name, value):
        return ('name="%s"\r\n\r\n%s\r\n' % (name, value)).encode()

    def test_token_is_needed(self):
        with self.assertRaises(ValueError):
            Businnect(api_token="")

    def test_error(self):
        with mock(402, {"detail": "An active paid membership is required"}) as (c, _):
            with self.assertRaises(BusinnectApiError) as e:
                c.account.me()
            self.assertEqual((e.exception.status, str(e.exception)), (402, "An active paid membership is required"))
            self.assertIsInstance(e.exception, requests.HTTPError)

    def test_account(self):
        with mock(200, {"username": "someone"}) as (c, seen):
            self.assertEqual(c.account.me().username, "someone")
            self.assertEqual(seen[0][:2], ("GET /api/v1/client/me", "test-token"))
        with mock(200, page({"name": "founders", "total_members": 3})) as (c, seen):
            self.assertEqual(c.account.communities(limit=5).list[0].total_members, 3)
            self.assertEqual(seen[0][0], "GET /api/v1/client/community/list?limit=5")
        with mock(204, None) as (c, seen):
            c.account.revoke_token()
            self.assertEqual(seen[0][0], "DELETE /api/v1/client/api-token")

    def test_create_post_leaves_out_what_is_not_set(self):
        with mock(201, {"public_id": "p1", "link": "/post/p1"}) as (c, seen):
            post = c.micropost.create(title="Hello", body="First post", tags=["product", "ai"], is_promotion=True)
            self.assertEqual((post.public_id, post.link), ("p1", "/post/p1"))
            self.assertEqual(seen[0][0], "POST /api/v1/client/micropost")
            for name, value in (("title", "Hello"), ("post_type", "TEXT"), ("tags", '["product", "ai"]'), ("is_promotion", "true")):
                self.assertIn(self.field(name, value), seen[0][2])
            self.assertNotIn(b"allow_comments", seen[0][2])

    def test_create_comment_with_file_under_the_old_name(self):
        with mock(201, {"public_id": "p2", "link": "/post/p2"}) as (c, seen):
            c.micropost.client_create_micropost(body="Nice", post_type=PostType.MEDIA, parent_micropost_public_id="p1",
                                                parent_micropost_comment_public_id="c1", file=("a.png", b"abc", "image/png"))
            self.assertIn(self.field("parent_micropost_public_id", "p1"), seen[0][2])
            self.assertIn(self.field("parent_micropost_comment_public_id", "c1"), seen[0][2])
            self.assertIn(b'name="file"; filename="a.png"\r\nContent-Type: image/png\r\n\r\nabc\r\n', seen[0][2])

    def test_delete_and_vote_name_the_post_in_the_query(self):
        with mock(204, None) as (c, seen):
            c.micropost.delete("a b")
            self.assertEqual(seen[0][0], "DELETE /api/v1/client/micropost?public_id=a+b")
        with mock(200, {"user_voted": True}) as (c, seen):
            self.assertTrue(c.micropost.client_vote_micropost(public_id=ID).user_voted)
            self.assertEqual(seen[0][0], "PATCH /api/v1/client/micropost/vote?public_id=" + ID)

    def test_chat(self):
        with mock(201, {"public_id": "m1", "link": "/chat/thread/7"}) as (c, seen):
            self.assertEqual(c.chat.send_message("7", "Hello").link, "/chat/thread/7")
            self.assertEqual(seen[0][0], "POST /api/v1/client/chat/thread/message")
            self.assertEqual(json.loads(seen[0][2]), {"thread_public_id": "7", "message": "Hello"})

    def test_published_blogs_come_from_the_public_route(self):
        with mock(200, page(BLOG)) as (c, seen):
            self.assertEqual(c.blog.list(category="GUIDE", limit=5).list[0].vote_count, 2)
            self.assertEqual(seen[0][0], "GET /api/public/admin/blog/list?category=GUIDE&limit=5")
        with mock(200, None) as (c, seen):
            self.assertIsNone(c.blog.get("none"))
            self.assertEqual(seen[0][0], "GET /api/public/admin/blog?slug=none")

    def test_own_blogs(self):
        with mock(201, BLOG) as (c, seen):
            self.assertEqual(c.blog.create(title="T", category="GUIDE", body="B").status, "DRAFT")
            self.assertEqual(seen[0][0], "POST /api/v1/client/blog")
            self.assertEqual(json.loads(seen[0][2]), {"title": "T", "category": "GUIDE", "body": "B", "submit_for_review": False})
        with mock(200, BLOG) as (c, seen):
            c.blog.update(ID, title="T", category="GUIDE", body="B", submit_for_review=True)
            self.assertEqual(seen[0][0], "PATCH /api/v1/client/blog")
            self.assertEqual(json.loads(seen[0][2])["id"], ID)
        with mock(200, page(BLOG)) as (c, seen):
            self.assertEqual(c.blog.list_mine(skip=0, limit=20).list[0].id, ID)
            self.assertEqual(seen[0][0], "GET /api/v1/client/blog/list?skip=0&limit=20")

    def test_upload(self):
        with mock(201, {"id": ID, "file": "https://x.test/a.png"}) as (c, seen):
            self.assertEqual(c.file.upload(b"abc", mime_type="image/jpeg").file, "https://x.test/a.png")
            self.assertEqual(seen[0][0], "POST /api/v1/client/file")
            self.assertIn(self.field("file", "data:image/jpeg;base64,YWJj"), seen[0][2])

    def test_webhooks(self):
        with mock(200, [HOOK]) as (c, seen):
            self.assertEqual(c.webhook.list()[0].event_types, ["COMMENT_CREATED"])
            self.assertEqual(seen[0][0], "GET " + HOOKS)
        with mock(201, dict(HOOK, secret="s")) as (c, seen):
            self.assertEqual(c.webhook.create("n", "https://x.test", ["COMMENT_CREATED"]).secret, "s")
            self.assertEqual(json.loads(seen[0][2]), {"name": "n", "url": "https://x.test", "event_types": ["COMMENT_CREATED"]})
            self.assertEqual(c.webhook.rotate_secret(ID).secret, "s")
            self.assertEqual(seen[1][0], "POST %s/%s/rotate-secret" % (HOOKS, ID))
        with mock(200, HOOK) as (c, seen):
            self.assertIsNone(c.webhook.get(ID).secret)
            c.webhook.update(ID, is_active=False)
            self.assertEqual((seen[1][0], json.loads(seen[1][2])), ("PATCH %s/%s" % (HOOKS, ID), {"is_active": False}))
        with mock(204, None) as (c, seen):
            c.webhook.delete(ID)
            self.assertEqual(seen[0][0], "DELETE %s/%s" % (HOOKS, ID))
        with mock(200, {"list": [{"id": "d", "payload": {"event_id": "e"}, "attempt_count": 1}]}) as (c, seen):
            self.assertEqual(c.webhook.deliveries(ID, limit=10)[0].payload, {"event_id": "e"})
            self.assertEqual(seen[0][0], "GET %s/%s/deliveries?limit=10" % (HOOKS, ID))


if __name__ == "__main__":
    unittest.main()
