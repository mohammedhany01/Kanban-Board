from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Board, Card, Column


class AuthTests(APITestCase):
    def test_register_creates_user(self):
        res = self.client.post(
            "/api/auth/register/", {"username": "mohammed", "password": "pass1234"}
        )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username="mohammed").exists())

    def test_login_returns_jwt(self):
        User.objects.create_user(username="mohammed", password="pass1234")
        res = self.client.post(
            "/api/auth/login/", {"username": "mohammed", "password": "pass1234"}
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("access", res.data)
        self.assertIn("refresh", res.data)

    def test_api_requires_auth(self):
        res = self.client.get("/api/boards/")
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)


class BoardTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="mohammed", password="pass1234")
        self.other = User.objects.create_user(username="ahmed", password="pass1234")
        self.client.force_authenticate(self.user)

    def test_create_board_adds_default_columns(self):
        res = self.client.post("/api/boards/", {"title": "My Board"})
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        board = Board.objects.get(pk=res.data["id"])
        titles = list(board.columns.values_list("title", flat=True))
        self.assertEqual(titles, ["To Do", "In Progress", "Done"])

    def test_boards_are_private_per_user(self):
        board = Board.objects.create(owner=self.user, title="Mine")
        Board.objects.create(owner=self.other, title="Not mine")

        res = self.client.get("/api/boards/")
        self.assertEqual([b["title"] for b in res.data], ["Mine"])

        self.client.force_authenticate(self.other)
        res = self.client.get(f"/api/boards/{board.id}/")
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)


class ColumnAndCardTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="mohammed", password="pass1234")
        self.other = User.objects.create_user(username="ahmed", password="pass1234")
        self.client.force_authenticate(self.user)
        self.board = Board.objects.create(owner=self.user, title="My Board")
        self.todo = Column.objects.create(board=self.board, title="To Do", position=0)
        self.done = Column.objects.create(board=self.board, title="Done", position=1)

    def test_create_card(self):
        res = self.client.post(
            "/api/cards/", {"column": self.todo.id, "title": "Task 1", "position": 0}
        )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Card.objects.count(), 1)

    def test_move_card_to_another_column(self):
        card = Card.objects.create(column=self.todo, title="Task 1", position=0)
        res = self.client.post(
            f"/api/cards/{card.id}/move/", {"column": self.done.id, "position": 0}
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        card.refresh_from_db()
        self.assertEqual(card.column, self.done)

    def test_cannot_move_card_to_other_users_column(self):
        other_board = Board.objects.create(owner=self.other, title="Other")
        other_col = Column.objects.create(board=other_board, title="X", position=0)
        card = Card.objects.create(column=self.todo, title="Task 1", position=0)
        res = self.client.post(
            f"/api/cards/{card.id}/move/", {"column": other_col.id, "position": 0}
        )
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)

    def test_cannot_touch_other_users_cards(self):
        other_board = Board.objects.create(owner=self.other, title="Other")
        other_col = Column.objects.create(board=other_board, title="X", position=0)
        other_card = Card.objects.create(column=other_col, title="Secret", position=0)
        res = self.client.delete(f"/api/cards/{other_card.id}/")
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)
        self.assertTrue(Card.objects.filter(pk=other_card.id).exists())
