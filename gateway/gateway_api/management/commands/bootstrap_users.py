import os
from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group


class Command(BaseCommand):
    help = "Create default groups and test users"

    def handle(self, *args, **options):
        User = get_user_model()

        # Create groups
        viewer_group, _ = Group.objects.get_or_create(name="viewer")
        operator_group, _ = Group.objects.get_or_create(name="operator")

        self.stdout.write(self.style.SUCCESS("Groups are ready."))

        # Read credentials from environment variables
        users = [
            {
                "username": "viewer_user",
                "password": os.getenv("VIEWER_PASSWORD"),
                "group": viewer_group,
            },
            {
                "username": "operator_user",
                "password": os.getenv("OPERATOR_PASSWORD"),
                "group": operator_group,
            },
        ]

        for user_data in users:
            username = user_data["username"]
            password = user_data["password"]
            group = user_data["group"]

            if not password:
                raise CommandError(
                    f"Password for {username} is not configured."
                )

            user, created = User.objects.get_or_create(
                username=username,
                defaults={"is_active": True},
            )

            if created:
                user.set_password(password)
                user.save()

                self.stdout.write(
                    self.style.SUCCESS(f"User {username} created.")
                )
            else:
                self.stdout.write(
                    f"User {username} already exists."
                )

            user.groups.add(group)

            self.stdout.write(
                self.style.SUCCESS(
                    f"User {username} assigned to {group.name}."
                )
            )

        self.stdout.write(
            self.style.SUCCESS("Bootstrap completed successfully.")
        )