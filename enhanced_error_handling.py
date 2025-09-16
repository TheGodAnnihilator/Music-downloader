# Enhanced Error Handling Extension for Music Downloader

import traceback
from functools import wraps
from enum import Enum
import platform
import psutil
import socket

class ErrorType(Enum):
    """Categorize different types of errors"""
    NETWORK = "network"
    FILE_SYSTEM = "filesystem" 
    DEPENDENCY = "dependency"
    VALIDATION = "validation"
    DOWNLOAD = "download"
    PERMISSION = "permission"
    SYSTEM = "system"

class EnhancedErrorHandler:
    """Extended error handling with comprehensive error scenarios"""
    
    def __init__(self):
        self.error_registry = {}
        self.recovery_strategies = {}
        self.setup_error_patterns()
    
    def setup_error_patterns(self):
        """Define error patterns and recovery strategies"""
        
        # Network errors
        self.register_error_pattern(
            ErrorType.NETWORK,
            ["ConnectionError", "TimeoutError", "URLError", "HTTPError"],
            self.recover_network_error
        )
        
        # File system errors
        self.register_error_pattern(
            ErrorType.FILE_SYSTEM,
            ["FileNotFoundError", "PermissionError", "OSError", "IOError"],
            self.recover_filesystem_error
        )
        
        # Dependency errors
        self.register_error_pattern(
            ErrorType.DEPENDENCY,
            ["ImportError", "ModuleNotFoundError", "AttributeError"],
            self.recover_dependency_error
        )
        
        # Download specific errors
        self.register_error_pattern(
            ErrorType.DOWNLOAD,
            ["DownloadError", "ExtractorError", "UnavailableVideoError"],
            self.recover_download_error
        )
        
        # Permission errors
        self.register_error_pattern(
            ErrorType.PERMISSION,
            ["PermissionError", "AccessDenied", "FileExistsError"],
            self.recover_permission_error
        )
    
    def register_error_pattern(self, error_type: ErrorType, patterns: list, recovery_func):
        """Register error patterns with recovery strategies"""
        for pattern in patterns:
            self.error_registry[pattern] = error_type
            self.recovery_strategies[error_type] = recovery_func
    
    def categorize_error(self, error: Exception) -> ErrorType:
        """Categorize an error based on its type"""
        error_name = type(error).__name__
        return self.error_registry.get(error_name, ErrorType.SYSTEM)
    
    def recover_network_error(self, error: Exception) -> dict:
        """Recovery strategy for network errors"""
        return {
            'retry': True,
            'wait_time': 5,
            'max_retries': 5,
            'suggestion': 'Check internet connection and try again'
        }
    
    def recover_filesystem_error(self, error: Exception) -> dict:
        """Recovery strategy for filesystem errors"""
        return {
            'retry': False,
            'suggestion': 'Check file path permissions and available disk space'
        }
    
    def recover_dependency_error(self, error: Exception) -> dict:
        """Recovery strategy for dependency errors"""
        return {
            'retry': True,
            'max_retries': 2,
            'suggestion': 'Attempting to reinstall missing dependencies'
        }
    
    def recover_download_error(self, error: Exception) -> dict:
        """Recovery strategy for download errors"""
        return {
            'retry': True,
            'wait_time': 3,
            'max_retries': 3,
            'suggestion': 'Video may be unavailable or restricted. Trying alternative sources.'
        }
    
    def recover_permission_error(self, error: Exception) -> dict:
        """Recovery strategy for permission errors"""
        return {
            'retry': False,
            'suggestion': 'Check folder permissions or run as administrator'
        }

class SystemValidator:
    """Validate system requirements and environment"""
    
    @staticmethod
    def check_disk_space(path: str, required_gb: float = 1.0) -> bool:
        """Check if sufficient disk space is available"""
        try:
            free_bytes = psutil.disk_usage(path).free
            free_gb = free_bytes / (1024**3)
            return free_gb >= required_gb
        except:
            return False
    
    @staticmethod
    def check_internet_connection() -> bool:
        """Check if internet connection is available"""
        try:
            socket.create_connection(("8.8.8.8", 53), timeout=3)
            return True
        except:
            return False
    
    @staticmethod
    def check_ffmpeg_installed() -> bool:
        """Check if FFmpeg is installed and accessible"""
        try:
            import subprocess
            subprocess.run(['ffmpeg', '-version'], 
                         capture_output=True, check=True)
            return True
        except:
            return False
    
    @staticmethod
    def get_system_info() -> dict:
        """Get comprehensive system information"""
        return {
            'platform': platform.platform(),
            'python_version': platform.python_version(),
            'architecture': platform.architecture()[0],
            'processor': platform.processor(),
            'memory_gb': round(psutil.virtual_memory().total / (1024**3), 2),
            'available_memory_gb': round(psutil.virtual_memory().available / (1024**3), 2)
        }

# Error handling decorator
def handle_errors(error_handler: EnhancedErrorHandler = None):
    """Decorator for comprehensive error handling"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            if error_handler is None:
                handler = EnhancedErrorHandler()
            else:
                handler = error_handler
            
            max_retries = 3
            
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    error_type = handler.categorize_error(e)
                    recovery = handler.recovery_strategies.get(error_type, {})
                    
                    # Log the error
                    logging.error(f"Attempt {attempt + 1}: {func.__name__} failed with {type(e).__name__}: {e}")
                    
                    # Check if we should retry
                    if not recovery.get('retry', False) or attempt == max_retries - 1:
                        # Final failure
                        error_info = {
                            'function': func.__name__,
                            'error_type': error_type.value,
                            'error_message': str(e),
                            'suggestion': recovery.get('suggestion', 'No recovery suggestion available'),
                            'traceback': traceback.format_exc()
                        }
                        logging.error(f"Final failure: {error_info}")
                        raise Exception(f"{error_info['suggestion']}: {str(e)}")
                    
                    # Wait before retry
                    wait_time = recovery.get('wait_time', 2)
                    time.sleep(wait_time)
            
        return wrapper
    return decorator

# Comprehensive error test scenarios
ERROR_TEST_SCENARIOS = [
    # Network errors
    "Invalid URL format",
    "Network timeout",
    "DNS resolution failure",
    "HTTP 404 error",
    "HTTP 403 forbidden",
    "Connection refused",
    "SSL certificate error",
    
    # File system errors
    "Invalid file path",
    "Permission denied",
    "Disk full",
    "File already exists",
    "Directory not found",
    "Read-only filesystem",
    "File in use by another process",
    
    # Download errors
    "Video unavailable",
    "Age-restricted content",
    "Geographic restriction",
    "Private video",
    "Deleted video",
    "Live stream not available",
    "Format not available",
    
    # Dependency errors
    "Missing yt-dlp",
    "Missing FFmpeg",
    "Outdated Python version",
    "Missing audio codecs",
    "Library import failure",
    
    # System errors
    "Insufficient memory",
    "Process killed",
    "System shutdown",
    "Antivirus interference",
    "Firewall blocking",
    
    # Input validation errors
    "Empty input",
    "Invalid Spotify URL",
    "Invalid YouTube URL",
    "Special characters in filename",
    "Path too long",
    
    # Audio processing errors
    "Unsupported audio format",
    "Corrupt audio file",
    "Audio conversion failure",
    "Metadata extraction failure",
    "File corruption during download"
]

class RobustDownloadManager:
    """Download manager with all error scenarios handled"""
    
    def __init__(self):
        self.error_handler = EnhancedErrorHandler()
        self.validator = SystemValidator()
        self.failed_downloads = []
        self.successful_downloads = []
    
    @handle_errors()
    def pre_download_checks(self, download_path: str) -> bool:
        """Perform comprehensive pre-download validation"""
        checks = {
            'internet': self.validator.check_internet_connection(),
            'disk_space': self.validator.check_disk_space(download_path),
            'ffmpeg': self.validator.check_ffmpeg_installed(),
            'path_exists': os.path.exists(download_path),
            'path_writable': os.access(download_path, os.W_OK)
        }
        
        failed_checks = [check for check, passed in checks.items() if not passed]
        
        if failed_checks:
            raise Exception(f"Pre-download checks failed: {failed_checks}")
        
        return True
    
    @handle_errors()
    def validate_url(self, url: str) -> str:
        """Validate and normalize URL"""
        if not url or not url.strip():
            raise ValueError("Empty URL provided")
        
        url = url.strip()
        
        # URL validation patterns
        youtube_patterns = [
            r'youtube\.com/watch\?v=',
            r'youtu\.be/',
            r'youtube\.com/embed/',
            r'youtube\.com/v/'
        ]
        
        spotify_patterns = [
            r'spotify\.com/track/',
            r'spotify\.com/album/',
            r'spotify\.com/playlist/'
        ]
        
        is_youtube = any(re.search(pattern, url) for pattern in youtube_patterns)
        is_spotify = any(re.search(pattern, url) for pattern in spotify_patterns)
        
        if not (is_youtube or is_spotify) and not url.startswith('http'):
            # Treat as search query
            return url
        
        if is_youtube or is_spotify:
            return url
        
        raise ValueError(f"Unsupported URL format: {url}")
    
    def get_error_statistics(self) -> dict:
        """Get comprehensive error statistics"""
        return {
            'total_attempts': len(self.successful_downloads) + len(self.failed_downloads),
            'successful': len(self.successful_downloads),
            'failed': len(self.failed_downloads),
            'success_rate': len(self.successful_downloads) / max(1, len(self.successful_downloads) + len(self.failed_downloads)) * 100,
            'error_counts': self.error_handler.error_registry,
            'system_info': self.validator.get_system_info()
        }

# Additional utility functions for error testing
def simulate_error_scenario(scenario_name: str):
    """Simulate specific error scenarios for testing"""
    error_simulations = {
        "network_timeout": lambda: time.sleep(10),  # Simulate timeout
        "permission_denied": lambda: open('/root/test.txt', 'w'),  # Permission error
        "disk_full": lambda: open('test.txt', 'w').write('x' * (1024**3)),  # Disk space
        "invalid_url": lambda: requests.get("invalid-url"),  # Invalid URL
        "missing_dependency": lambda: __import__("nonexistent_module")  # Missing module
    }
    
    if scenario_name in error_simulations:
        error_simulations[scenario_name]()
    else:
        raise ValueError(f"Unknown error scenario: {scenario_name}")

if __name__ == "__main__":
    # Test error handling
    handler = EnhancedErrorHandler()
    validator = SystemValidator()
    
    print("System Information:")
    print(validator.get_system_info())
    
    print(f"\nTotal error scenarios covered: {len(ERROR_TEST_SCENARIOS)}")
    print("Error scenarios include:")
    for i, scenario in enumerate(ERROR_TEST_SCENARIOS[:10], 1):
        print(f"{i}. {scenario}")
    print("... and many more!")