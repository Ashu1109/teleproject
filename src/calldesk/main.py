from __future__ import annotations

import logging
import sys

from calldesk.bot.app import create_bot
from calldesk.config import load_config
from calldesk.db.connection import create_connection
from calldesk.db.repositories.employee_repo import EmployeeRepository
from calldesk.db.repositories.job_repo import JobRepository
from calldesk.db.repositories.log_repo import LogRepository
from calldesk.db.repositories.task_repo import TaskRepository
from calldesk.db.schema import initialize_db
from calldesk.extraction.claude_client import ClaudeClient
from calldesk.extraction.service import ExtractionService
from calldesk.matching.service import MatchingService
from calldesk.pipeline.processor import AudioProcessor
from calldesk.transcription.service import TranscriptionService
from calldesk.transcription.whisper_client import WhisperClient

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger(__name__)


def main() -> None:
    """Application entry point."""
    logger.info("Starting CallDesk...")

    # Load config
    config = load_config()
    logger.info("Configuration loaded")

    # Initialize database
    conn = create_connection(config.database_url)
    initialize_db(conn)
    logger.info("Database initialized")

    # Create repositories
    job_repo = JobRepository(conn)
    task_repo = TaskRepository(conn)
    employee_repo = EmployeeRepository(conn)
    log_repo = LogRepository(conn)

    # Create API clients
    # Whisper uses OpenAI directly
    whisper_client = WhisperClient(
        api_key=config.openai_api_key.get_secret_value(),
        model=config.whisper_model,
    )
    # Task extraction uses OpenRouter
    claude_client = ClaudeClient(
        api_key=config.openrouter_api_key.get_secret_value(),
        base_url=config.openrouter_base_url,
        model=config.task_extraction_model,
    )

    # Create services
    transcription_service = TranscriptionService(whisper_client)
    extraction_service = ExtractionService(claude_client)
    matching_service = MatchingService(employee_repo)

    # Create pipeline processor
    processor = AudioProcessor(
        transcription_service=transcription_service,
        extraction_service=extraction_service,
        matching_service=matching_service,
        job_repo=job_repo,
        task_repo=task_repo,
        employee_repo=employee_repo,
        log_repo=log_repo,
        temp_dir=config.temp_dir,
    )

    # Create and run bot
    app = create_bot(
        config=config,
        processor=processor,
        job_repo=job_repo,
        task_repo=task_repo,
        employee_repo=employee_repo,
    )

    logger.info("Bot starting polling...")
    app.run_polling(
        poll_interval=2.0,
        drop_pending_updates=True,
    )


if __name__ == "__main__":
    main()
