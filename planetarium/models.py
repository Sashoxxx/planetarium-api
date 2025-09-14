import os
import uuid

from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils.text import slugify


class ShowTheme(models.Model):
    name = models.CharField(unique=True, max_length=255)

    def __str__(self):
        return self.name


def upload_image_file_path(instance, filename):
    _, extension = os.path.splitext(filename)
    base_name = slugify(
        getattr(instance, 'title', instance.__class__.__name__)
    )
    unique_id = uuid.uuid4()
    filename = f"{base_name}-{unique_id}{extension}"

    upload_path = f"uploads/{instance._meta.model_name}/"
    return os.path.join(upload_path, filename)


class AstronomyShow(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    themes = models.ManyToManyField(
        ShowTheme, related_name="astronomy_shows", blank=True
    )
    image = models.ImageField(null=True, upload_to=upload_image_file_path)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ["title"]


class PlanetariumDome(models.Model):
    name = models.CharField(max_length=255)
    rows = models.PositiveIntegerField()
    seats_in_row = models.PositiveIntegerField()
    image = models.ImageField(null=True, upload_to=upload_image_file_path)

    def __str__(self):
        return self.name

    @property
    def capacity(self) -> int:
        return self.rows * self.seats_in_row


class ShowSession(models.Model):
    astronomy_show = models.ForeignKey(
        AstronomyShow, on_delete=models.CASCADE, related_name="sessions"
    )
    planetarium_dome = models.ForeignKey(
        PlanetariumDome, on_delete=models.CASCADE, related_name="sessions"
    )
    show_time = models.DateTimeField()

    def __str__(self):
        return f"{self.astronomy_show.title} @ {self.show_time}"

    class Meta:
        ordering = ["-show_time"]


class Reservation(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="reservations"
    )

    def __str__(self):
        return f"Reservation {self.id} by {self.user.username}"

    class Meta:
        ordering = ["-created_at"]


class Ticket(models.Model):
    show_session = models.ForeignKey(
        ShowSession, on_delete=models.CASCADE, related_name="tickets"
    )
    reservation = models.ForeignKey(
        Reservation, on_delete=models.CASCADE, related_name="tickets"
    )
    row = models.PositiveIntegerField()
    seat = models.PositiveIntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["show_session", "row", "seat"],
                name="unique_ticket_per_session"
            )
        ]
        ordering = ["row", "seat"]

    @staticmethod
    def validate_ticket(row, seat, dome, error_to_raise):
        for ticket_attr_value, ticket_attr_name, dome_attr_name in [
            (row, "row", "rows"),
            (seat, "seat", "seats_in_row"),
        ]:
            count_attrs = getattr(dome, dome_attr_name)
            if not (1 <= ticket_attr_value <= count_attrs):
                raise error_to_raise(
                    {
                        ticket_attr_name:
                            f"{ticket_attr_name} number must be in "
                        f"available range: (1, {count_attrs})"
                    }
                )

    def clean(self):
        Ticket.validate_ticket(
            self.row,
            self.seat,
            self.show_session.planetarium_dome,
            ValidationError,
        )

    def save(
        self,
        *args,
        force_insert=False,
        force_update=False,
        using=None,
        update_fields=None,
    ):
        self.full_clean()
        return super().save(force_insert, force_update, using, update_fields)

    def __str__(self):
        return (
            f"Ticket for {self.show_session} -"
            f" Row {self.row}, Seat {self.seat}"
        )
