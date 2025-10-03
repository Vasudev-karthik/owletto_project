from django.contrib.auth.models import User
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from blog.models import Blog,author

class BlogAPITestCase(APITestCase):
    def setUp(self):
        
        self.user_one = User.objects.create_user(username="user_one", password="pass1234")
        self.user_two = User.objects.create_user(username="user_two", password="pass1234")

        self.author_one = author.objects.create(name="Author One", user=self.user_one)
        self.author_two = author.objects.create(name="Author Two", user=self.user_two)

        self.post_one_published = Blog.objects.create(
            title="Published Post by User One",
            body="Content",
            status="published",
            author=self.author_one
        )
        self.post_one_draft = Blog.objects.create(
            title="Draft Post by User One",
            body="Draft Content",
            status="draft",
            author=self.author_one
        )
        self.post_two_published = Blog.objects.create(
            title="Published Post by User Two",
            body="Content",
            status="published",
            author=self.author_two
        )

        self.client = APIClient()

    def test_anonymous_visibility(self):
        """Anonymous users should see only published posts."""
        response = self.client.get("/api/posts/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)  # only published posts
        titles = [post["title"] for post in response.data]
        self.assertIn(self.post_one_published.title, titles)
        self.assertIn(self.post_two_published.title, titles)
        self.assertNotIn(self.post_one_draft.title, titles)

    def test_author_visibility(self):
        """Authenticated author should see their own draft."""
        self.client.login(username="user_one", password="pass1234")
        response = self.client.get("/api/posts/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        titles = [post["title"] for post in response.data]
        self.assertIn(self.post_one_draft.title, titles)  # draft included
        self.assertIn(self.post_one_published.title, titles)
        self.assertIn(self.post_two_published.title, titles)

    def test_cross_user_security_delete(self):
        """Author cannot delete another user's post."""
        self.client.login(username="user_one", password="pass1234")
        response = self.client.delete(f"/api/posts/{self.post_two_published.id}/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_cross_user_security_put(self):
        """Author cannot update another user's post."""
        self.client.login(username="user_one", password="pass1234")
        response = self.client.put(
            f"/api/posts/{self.post_two_published.id}/",
            {"title": "Hack Attempt", "body": "Hack", "status": "published"},
            format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_author_permissions_put(self):
        """Author can update their own post."""
        self.client.login(username="user_one", password="pass1234")
        response = self.client.put(
            f"/api/posts/{self.post_one_published.id}/",
            {"title": "Updated Title", "body": "Updated Content", "status": "published"},
            format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.post_one_published.refresh_from_db()
        self.assertEqual(self.post_one_published.title, "Updated Title")
