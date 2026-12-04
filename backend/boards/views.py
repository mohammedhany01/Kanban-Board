from django.contrib.auth.models import User
from rest_framework import generics, permissions, status, viewsets
from rest_framework.response import Response
from rest_framework.decorators import action

from .models import Board, Card, Column
from .serializers import (
    BoardSerializer,
    CardSerializer,
    ColumnSerializer,
    RegisterSerializer,
)


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class BoardViewSet(viewsets.ModelViewSet):
    serializer_class = BoardSerializer

    def get_queryset(self):
        return Board.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        board = serializer.save(owner=self.request.user)
        for i, title in enumerate(["To Do", "In Progress", "Done"]):
            Column.objects.create(board=board, title=title, position=i)


class ColumnViewSet(viewsets.ModelViewSet):
    serializer_class = ColumnSerializer

    def get_queryset(self):
        return Column.objects.filter(board__owner=self.request.user)


class CardViewSet(viewsets.ModelViewSet):
    serializer_class = CardSerializer

    def get_queryset(self):
        return Card.objects.filter(column__board__owner=self.request.user)

    @action(detail=True, methods=["post"])
    def move(self, request, pk=None):
        """Move a card to another column / position (used by drag and drop)."""
        card = self.get_object()
        column_id = request.data.get("column")
        position = request.data.get("position")

        if column_id is None or position is None:
            return Response(
                {"detail": "column and position are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            target = Column.objects.get(pk=column_id, board__owner=request.user)
        except Column.DoesNotExist:
            return Response(
                {"detail": "Target column not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        card.column = target
        card.position = int(position)
        card.save()
        return Response(CardSerializer(card).data)
