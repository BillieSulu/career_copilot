def test_configuration_values_are_available():
    from app.core import config

    assert config.GEMINI_API_KEY
    assert config.GEMINI_MODEL
    assert config.DATABASE_URL
    assert config.LOG_LEVEL in {
        "DEBUG",
        "INFO",
        "WARNING",
        "ERROR",
        "CRITICAL",
    }
    assert config.MAX_FILE_SIZE_MB >= 1