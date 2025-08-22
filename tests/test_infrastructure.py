"""
Validation tests to verify the testing infrastructure is working correctly.
"""
import sys
from pathlib import Path
import pytest


class TestInfrastructureValidation:
    """Tests to validate the testing infrastructure setup."""
    
    @pytest.mark.unit
    def test_pytest_is_working(self):
        """Verify that pytest is installed and working."""
        assert True, "Basic pytest assertion should work"
    
    @pytest.mark.unit
    def test_project_structure_exists(self):
        """Verify that the expected project structure exists."""
        project_root = Path(__file__).parent.parent
        
        # Check main directories exist
        assert project_root.exists(), "Project root should exist"
        assert (project_root / "tests").exists(), "Tests directory should exist"
        assert (project_root / "tests" / "unit").exists(), "Unit tests directory should exist"
        assert (project_root / "tests" / "integration").exists(), "Integration tests directory should exist"
        
        # Check configuration files exist
        assert (project_root / "pyproject.toml").exists(), "pyproject.toml should exist"
        assert (project_root / "tests" / "conftest.py").exists(), "conftest.py should exist"
    
    @pytest.mark.unit 
    def test_fixtures_are_available(self, temp_dir, mock_config, mock_logger):
        """Verify that custom fixtures from conftest.py are available."""
        # Test temp_dir fixture
        assert temp_dir.exists(), "Temporary directory should be created"
        assert temp_dir.is_dir(), "temp_dir should be a directory"
        
        # Test mock_config fixture
        assert isinstance(mock_config, dict), "mock_config should be a dictionary"
        assert "debug" in mock_config, "mock_config should contain expected keys"
        assert mock_config["debug"] is True, "mock_config values should be accessible"
        
        # Test mock_logger fixture
        assert hasattr(mock_logger, "info"), "mock_logger should have info method"
        assert hasattr(mock_logger, "error"), "mock_logger should have error method"
    
    @pytest.mark.unit
    def test_temp_file_fixture(self, temp_file):
        """Verify that temp_file fixture creates a file correctly."""
        assert temp_file.exists(), "Temporary file should exist"
        assert temp_file.is_file(), "temp_file should be a file"
        assert temp_file.read_text() == "test content", "File should contain expected content"
    
    @pytest.mark.unit
    def test_python_path_includes_project_root(self):
        """Verify that the project root is in the Python path."""
        project_root = str(Path(__file__).parent.parent)
        assert project_root in sys.path, "Project root should be in Python path"
    
    @pytest.mark.unit
    def test_markers_are_registered(self, request):
        """Verify that custom markers are properly registered."""
        markers = request.config.getini("markers")
        marker_lines = [m.strip() for m in markers]
        
        # Check that our custom markers are registered
        assert any("unit:" in m for m in marker_lines), "unit marker should be registered"
        assert any("integration:" in m for m in marker_lines), "integration marker should be registered"
        assert any("slow:" in m for m in marker_lines), "slow marker should be registered"
    
    @pytest.mark.unit
    def test_all_fixtures_exist(self, request):
        """Verify that all expected fixtures are available."""
        expected_fixtures = [
            "temp_dir",
            "temp_file", 
            "mock_config",
            "mock_logger",
            "mock_file_system",
            "sample_image_data",
            "sample_audio_data",
            "mock_mqtt_client",
            "mock_gpio",
            "env_vars",
            "capture_logs"
        ]
        
        # Get all available fixtures
        available_fixtures = request.session._fixturemanager._arg2fixturedefs.keys()
        
        for fixture_name in expected_fixtures:
            assert fixture_name in available_fixtures, \
                f"Fixture '{fixture_name}' should be available"
    
    @pytest.mark.integration
    def test_coverage_configuration(self):
        """Verify that coverage is properly configured."""
        project_root = Path(__file__).parent.parent
        pyproject_path = project_root / "pyproject.toml"
        
        assert pyproject_path.exists(), "pyproject.toml should exist"
        
        content = pyproject_path.read_text()
        
        # Check for coverage configuration
        assert "[tool.coverage.run]" in content, "Coverage run configuration should exist"
        assert "[tool.coverage.report]" in content, "Coverage report configuration should exist"
        # Coverage threshold is set to 0 for infrastructure setup, should be changed to 80 when adding actual tests
        assert "fail_under = " in content, "Coverage threshold should be configured"
    
    @pytest.mark.integration
    def test_pytest_configuration(self):
        """Verify that pytest is properly configured."""
        project_root = Path(__file__).parent.parent
        pyproject_path = project_root / "pyproject.toml"
        
        content = pyproject_path.read_text()
        
        # Check for pytest configuration
        assert "[tool.pytest.ini_options]" in content, "Pytest configuration should exist"
        assert '"--strict-markers"' in content, "Strict markers should be enabled"
        assert '"--cov-fail-under=' in content, "Coverage threshold should be configured"
        assert 'testpaths = ["tests"]' in content, "Test path should be configured"
    
    @pytest.mark.slow
    def test_slow_marker_works(self):
        """Test that the slow marker is working (this test is skipped by default)."""
        import time
        time.sleep(0.1)  # Simulate a slow operation
        assert True, "Slow test should work when run with --run-slow"


class TestMockFixtures:
    """Tests to validate mock fixtures work correctly."""
    
    @pytest.mark.unit
    def test_mock_file_system_fixture(self, mock_file_system):
        """Test that mock file system fixture works correctly."""
        # Test that mocks are properly configured
        assert mock_file_system["exists"].return_value is True
        assert mock_file_system["isfile"].return_value is True
        assert mock_file_system["isdir"].return_value is False
        
        # Test that mocks can be called
        mock_file_system["open"]("test.txt", "r")
        mock_file_system["open"].assert_called_once_with("test.txt", "r")
    
    @pytest.mark.unit
    def test_mock_mqtt_client_fixture(self, mock_mqtt_client):
        """Test that mock MQTT client fixture works correctly."""
        # Test connect method
        result = mock_mqtt_client.connect("localhost", 1883)
        assert result == (0, "Connected")
        mock_mqtt_client.connect.assert_called_once_with("localhost", 1883)
        
        # Test publish method
        result = mock_mqtt_client.publish("topic/test", "message")
        assert result == (0, 1)
    
    @pytest.mark.unit
    def test_mock_gpio_fixture(self, mock_gpio):
        """Test that mock GPIO fixture works correctly."""
        # Test GPIO constants
        assert mock_gpio.BCM == 11
        assert mock_gpio.HIGH == 1
        assert mock_gpio.LOW == 0
        
        # Test GPIO methods
        mock_gpio.setmode(mock_gpio.BCM)
        mock_gpio.setmode.assert_called_once_with(11)
        
        result = mock_gpio.input(4)
        assert result == 1
    
    @pytest.mark.unit
    def test_env_vars_fixture(self, env_vars):
        """Test that environment variables fixture works correctly."""
        import os
        
        # Check that environment variables are set
        assert os.environ.get("TEST_MODE") == "true"
        assert os.environ.get("LOG_LEVEL") == "DEBUG"
        assert os.environ.get("API_KEY") == "test_api_key"
        
        # Check that fixture returns the correct dictionary
        assert env_vars["TEST_MODE"] == "true"
        assert env_vars["CACHE_ENABLED"] == "false"


class TestDataFixtures:
    """Tests to validate data fixtures provide correct formats."""
    
    @pytest.mark.unit
    def test_sample_image_data_fixture(self, sample_image_data):
        """Test that sample image data is a valid PNG header."""
        assert isinstance(sample_image_data, bytes)
        assert sample_image_data.startswith(b'\x89PNG')  # PNG magic number
        assert b'IHDR' in sample_image_data  # PNG header chunk
        assert b'IEND' in sample_image_data  # PNG end chunk
    
    @pytest.mark.unit
    def test_sample_audio_data_fixture(self, sample_audio_data):
        """Test that sample audio data is a valid WAV header."""
        assert isinstance(sample_audio_data, bytes)
        assert sample_audio_data.startswith(b'RIFF')  # WAV/RIFF header
        assert b'WAVE' in sample_audio_data  # WAV format identifier
        assert b'fmt ' in sample_audio_data  # Format chunk


if __name__ == "__main__":
    # Run tests when executed directly
    pytest.main([__file__, "-v", "--tb=short"])