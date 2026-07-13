from app.services.config_service import ConfigService


class AIService:
    ACTIONS = {
        "Explicar": (
            "Explica el contenido en español, incluyendo objetivo, "
            "requisitos y riesgos."
        ),
        "Optimizar": (
            "Optimiza el script y mejora validaciones, errores y "
            "legibilidad."
        ),
        "Documentar": (
            "Genera documentación Markdown con propósito, requisitos, "
            "ejecución, rollback y troubleshooting."
        ),
        "Buscar errores": (
            "Audita errores, riesgos de seguridad, casos límite y "
            "compatibilidad."
        ),
        "Agregar comentarios": (
            "Devuelve el script con comentarios útiles en español sin "
            "alterar su intención."
        ),
    }

    def __init__(self, config_service: ConfigService) -> None:
        self.config_service = config_service

    @property
    def available(self) -> bool:
        return bool(self.config_service.openai_key())

    def run(self, action: str, content: str) -> str:
        api_key = self.config_service.openai_key()

        if not api_key:
            raise RuntimeError(
                "OpenAI no está configurado. Abre Configuración en MVP."
            )

        if not content.strip():
            raise ValueError("No hay contenido para analizar.")

        from openai import OpenAI

        client = OpenAI(api_key=api_key, timeout=60.0)
        response = client.responses.create(
            model=self.config_service.openai_model(),
            instructions=(
                "Eres experto en infraestructura, ciberseguridad y "
                "automatización. No inventes resultados."
            ),
            input=(
                f"{self.ACTIONS.get(action, self.ACTIONS['Explicar'])}"
                f"\n\n{content}"
            ),
        )

        text = getattr(response, "output_text", None)
        if text:
            return text

        parts: list[str] = []
        for item in getattr(response, "output", []) or []:
            for block in getattr(item, "content", []) or []:
                value = getattr(block, "text", None)
                if value:
                    parts.append(value)

        return "\n".join(parts) or "La API no devolvió texto."
