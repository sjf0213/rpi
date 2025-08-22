"""
Pytest configuration and shared fixtures for all tests.
"""
import os
import sys
import tempfile
import shutil
from pathlib import Path
from typing import Generator, Dict, Any
import pytest
from unittest.mock import Mock, MagicMock, patch

# Add project root to Python path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """
    Create a temporary directory for test files.
    
    Yields:
        Path: Path to the temporary directory
    """
    temp_path = Path(tempfile.mkdtemp())
    try:
        yield temp_path
    finally:
        if temp_path.exists():
            shutil.rmtree(temp_path)


@pytest.fixture
def temp_file(temp_dir: Path) -> Generator[Path, None, None]:
    """
    Create a temporary file in the temp directory.
    
    Args:
        temp_dir: Temporary directory fixture
        
    Yields:
        Path: Path to the temporary file
    """
    temp_file_path = temp_dir / "test_file.txt"
    temp_file_path.write_text("test content")
    yield temp_file_path


@pytest.fixture
def mock_config() -> Dict[str, Any]:
    """
    Provide a mock configuration dictionary.
    
    Returns:
        Dict containing mock configuration values
    """
    return {
        "debug": True,
        "timeout": 30,
        "retry_count": 3,
        "api_key": "test_key_123",
        "base_url": "http://localhost:8000",
        "log_level": "DEBUG",
        "features": {
            "feature_a": True,
            "feature_b": False
        }
    }


@pytest.fixture
def mock_logger():
    """
    Create a mock logger for testing.
    
    Returns:
        Mock logger object with common logging methods
    """
    logger = MagicMock()
    logger.debug = MagicMock()
    logger.info = MagicMock()
    logger.warning = MagicMock()
    logger.error = MagicMock()
    logger.critical = MagicMock()
    return logger


@pytest.fixture
def mock_file_system(monkeypatch):
    """
    Mock file system operations.
    
    Args:
        monkeypatch: Pytest monkeypatch fixture
        
    Returns:
        Dictionary with mocked file operations
    """
    mock_open = MagicMock()
    mock_exists = MagicMock(return_value=True)
    mock_isfile = MagicMock(return_value=True)
    mock_isdir = MagicMock(return_value=False)
    
    monkeypatch.setattr("builtins.open", mock_open)
    monkeypatch.setattr("os.path.exists", mock_exists)
    monkeypatch.setattr("os.path.isfile", mock_isfile)
    monkeypatch.setattr("os.path.isdir", mock_isdir)
    
    return {
        "open": mock_open,
        "exists": mock_exists,
        "isfile": mock_isfile,
        "isdir": mock_isdir
    }


@pytest.fixture
def sample_image_data() -> bytes:
    """
    Provide sample image data for testing image processing.
    
    Returns:
        Bytes representing a minimal valid PNG image
    """
    # Minimal 1x1 PNG image
    return (
        b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00'
        b'\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\r'
        b'IDATx\x9cc\xf8\x0f\x00\x00\x01\x01\x00\x05\xb8\xca\xfb\x00'
        b'\x00\x00\x00IEND\xaeB`\x82'
    )


@pytest.fixture
def sample_audio_data() -> bytes:
    """
    Provide sample audio data for testing audio processing.
    
    Returns:
        Bytes representing a minimal valid WAV file header
    """
    # Minimal WAV file header
    return (
        b'RIFF$\x00\x00\x00WAVEfmt \x10\x00\x00\x00\x01\x00\x01\x00'
        b'\x00\x00\x00\x00\x00\x00\x00\x00\x01\x00\x08\x00data\x00\x00\x00\x00'
    )


@pytest.fixture
def mock_mqtt_client():
    """
    Create a mock MQTT client for testing MQTT functionality.
    
    Returns:
        Mock MQTT client with common methods
    """
    client = MagicMock()
    client.connect = MagicMock(return_value=(0, "Connected"))
    client.disconnect = MagicMock()
    client.publish = MagicMock(return_value=(0, 1))
    client.subscribe = MagicMock(return_value=(0, 1))
    client.loop_start = MagicMock()
    client.loop_stop = MagicMock()
    client.on_connect = None
    client.on_message = None
    client.on_disconnect = None
    return client


@pytest.fixture
def mock_gpio():
    """
    Mock Raspberry Pi GPIO for testing.
    
    Returns:
        Mock GPIO module
    """
    gpio = MagicMock()
    gpio.setmode = MagicMock()
    gpio.setup = MagicMock()
    gpio.output = MagicMock()
    gpio.input = MagicMock(return_value=1)
    gpio.cleanup = MagicMock()
    gpio.BCM = 11
    gpio.BOARD = 10
    gpio.OUT = 0
    gpio.IN = 1
    gpio.HIGH = 1
    gpio.LOW = 0
    return gpio


@pytest.fixture(autouse=True)
def reset_singletons():
    """
    Reset any singleton instances between tests.
    This fixture runs automatically before each test.
    """
    # Add any singleton reset logic here if needed
    yield


@pytest.fixture
def env_vars(monkeypatch):
    """
    Set up test environment variables.
    
    Args:
        monkeypatch: Pytest monkeypatch fixture
        
    Returns:
        Dictionary of environment variables set for testing
    """
    test_env = {
        "TEST_MODE": "true",
        "LOG_LEVEL": "DEBUG",
        "API_KEY": "test_api_key",
        "DATABASE_URL": "sqlite:///:memory:",
        "CACHE_ENABLED": "false"
    }
    
    for key, value in test_env.items():
        monkeypatch.setenv(key, value)
    
    return test_env


@pytest.fixture
def capture_logs(caplog):
    """
    Fixture to capture and assert on log messages.
    
    Args:
        caplog: Pytest caplog fixture
        
    Returns:
        The caplog fixture configured for testing
    """
    caplog.set_level("DEBUG")
    return caplog


# Markers for test organization
def pytest_configure(config):
    """
    Register custom markers for pytest.
    """
    config.addinivalue_line(
        "markers", "unit: mark test as a unit test"
    )
    config.addinivalue_line(
        "markers", "integration: mark test as an integration test"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )


# Hooks for test execution
def pytest_runtest_setup(item):
    """
    Called before running each test.
    Skip slow tests unless explicitly requested.
    """
    if "slow" in item.keywords and not item.config.getoption("--run-slow", default=False):
        pytest.skip("Skipping slow test. Use --run-slow to run.")


def pytest_addoption(parser):
    """
    Add custom command line options.
    """
    parser.addoption(
        "--run-slow",
        action="store_true",
        default=False,
        help="Run slow tests"
    )