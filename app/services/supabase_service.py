from typing import Any

from supabase import Client, create_client

from app.core.backend_config import (
    SUPABASE_PUBLISHABLE_KEY,
    SUPABASE_URL,
)
from app.services.config_service import ConfigService


class SupabaseService:
    def __init__(
        self,
        config_service: ConfigService,
    ) -> None:
        self.config_service = config_service

        if (
            not SUPABASE_URL
            or SUPABASE_URL == "test1"
            or not SUPABASE_PUBLISHABLE_KEY
            or SUPABASE_PUBLISHABLE_KEY == "test2"
        ):
            raise RuntimeError(
                "Debes reemplazar test1 y test2 en "
                "app/core/backend_config.py antes de ejecutar MVP."
            )

        self.client: Client = create_client(
            SUPABASE_URL,
            SUPABASE_PUBLISHABLE_KEY,
        )

    def sign_up(self, email: str, password: str) -> Any:
        return self.client.auth.sign_up(
            {
                "email": email.strip(),
                "password": password,
            }
        )

    def sign_in(self, email: str, password: str) -> Any:
        return self.client.auth.sign_in_with_password(
            {
                "email": email.strip(),
                "password": password,
            }
        )

    def sign_out(self) -> None:
        self.client.auth.sign_out()

    def send_password_reset(self, email: str) -> Any:
        return self.client.auth.reset_password_for_email(
            email.strip()
        )

    def change_password(self, new_password: str) -> Any:
        if len(new_password) < 8:
            raise ValueError(
                "La nueva contraseña debe tener al menos 8 caracteres."
            )

        return self.client.auth.update_user(
            {"password": new_password}
        )

    def current_user(self) -> Any:
        return self.client.auth.get_user().user

    @property
    def user_id(self) -> str:
        user = self.current_user()
        if not user:
            raise RuntimeError(
                "No hay una sesión activa."
            )
        return user.id

    @property
    def user_email(self) -> str:
        user = self.current_user()
        return user.email if user else ""

    def list_rows(self, table: str) -> list[dict]:
        response = (
            self.client.table(table)
            .select("*")
            .order("updated_at", desc=True)
            .execute()
        )
        return response.data or []

    def insert_row(
        self,
        table: str,
        data: dict,
    ) -> dict:
        payload = dict(data)
        payload["user_id"] = self.user_id

        response = (
            self.client.table(table)
            .insert(payload)
            .execute()
        )

        if not response.data:
            raise RuntimeError(
                f"No se pudo crear el registro en {table}."
            )

        return response.data[0]

    def update_row(
        self,
        table: str,
        row_id: str,
        data: dict,
    ) -> dict:
        response = (
            self.client.table(table)
            .update(data)
            .eq("id", row_id)
            .execute()
        )

        if not response.data:
            raise RuntimeError(
                f"No se pudo actualizar el registro en {table}."
            )

        return response.data[0]

    def delete_row(
        self,
        table: str,
        row_id: str,
    ) -> None:
        (
            self.client.table(table)
            .delete()
            .eq("id", row_id)
            .execute()
        )

    def count_rows(self, table: str) -> int:
        response = (
            self.client.table(table)
            .select("id", count="exact")
            .execute()
        )
        return int(response.count or 0)

    def dashboard_counts(self) -> dict[str, int]:
        mapping = {
            "scripts": "scripts",
            "documents": "documents",
            "workspaces": "workspaces",
            "vault": "vault_items",
        }

        return {
            name: self.count_rows(table)
            for name, table in mapping.items()
        }
