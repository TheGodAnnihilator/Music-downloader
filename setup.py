# Setup and Installation Script for Retro Music Downloader

import subprocess
import sys
import os
import platform
from pathlib import Path

def install_dependencies():
    """Install all required dependencies automatically"""
    
    dependencies = [
        'yt-dlp>=2023.7.6',
        'spotipy>=2.22.1',
        'requests>=2.31.0',
        'mutagen>=1.47.0',
        'psutil>=5.9.0'
    ]
    
    print("🎵 Retro Music Downloader - Setup Script 🎵")
    print("=" * 50)
    print("Installing required dependencies...")
    
    for dep in dependencies:
        try:
            print(f"Installing {dep}...")
            subprocess.check_call([
                sys.executable, '-m', 'pip', 'install', dep, '--upgrade'
            ])
            print(f"✅ {dep} installed successfully")
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install {dep}: {e}")
            return False
    
    return True

def install_ffmpeg():
    """Install FFmpeg based on the operating system"""
    
    system = platform.system().lower()
    
    print("\nInstalling FFmpeg...")
    
    if system == "windows":
        print("📝 For Windows:")
        print("1. Download FFmpeg from https://ffmpeg.org/download.html#build-windows")
        print("2. Extract to C:\\ffmpeg")
        print("3. Add C:\\ffmpeg\\bin to your PATH environment variable")
        print("4. Restart your command prompt/terminal")
        
    elif system == "darwin":  # macOS
        try:
            subprocess.check_call(['brew', '--version'])
            subprocess.check_call(['brew', 'install', 'ffmpeg'])
            print("✅ FFmpeg installed via Homebrew")
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("📝 For macOS:")
            print("1. Install Homebrew: /bin/bash -c \"$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\"")
            print("2. Run: brew install ffmpeg")
            
    elif system == "linux":
        print("📝 For Linux:")
        print("Ubuntu/Debian: sudo apt update && sudo apt install ffmpeg")
        print("CentOS/RHEL: sudo yum install ffmpeg")
        print("Arch Linux: sudo pacman -S ffmpeg")
        
    else:
        print(f"❓ Unknown system: {system}")
        print("Please install FFmpeg manually from https://ffmpeg.org/")

def create_desktop_shortcut():
    """Create a desktop shortcut for easy access"""
    
    desktop = Path.home() / "Desktop"
    script_dir = Path(__file__).parent.absolute()
    
    if platform.system().lower() == "windows":
        shortcut_path = desktop / "Retro Music Downloader.bat"
        with open(shortcut_path, 'w') as f:
            f.write(f'@echo off\n')
            f.write(f'cd /d "{script_dir}"\n')
            f.write(f'python music_downloader.py\n')
            f.write(f'pause\n')
    else:
        shortcut_path = desktop / "retro_music_downloader.sh"
        with open(shortcut_path, 'w') as f:
            f.write(f'#!/bin/bash\n')
            f.write(f'cd "{script_dir}"\n')
            f.write(f'python3 music_downloader.py\n')
        os.chmod(shortcut_path, 0o755)
    
    print(f"✅ Desktop shortcut created: {shortcut_path}")

def verify_installation():
    """Verify that all components are installed correctly"""
    
    print("\n🔍 Verifying installation...")
    
    # Check Python packages
    packages_to_check = ['yt_dlp', 'spotipy', 'requests', 'mutagen', 'psutil']
    
    for package in packages_to_check:
        try:
            __import__(package)
            print(f"✅ {package} - OK")
        except ImportError:
            print(f"❌ {package} - MISSING")
            return False
    
    # Check FFmpeg
    try:
        subprocess.run(['ffmpeg', '-version'], 
                      capture_output=True, check=True)
        print("✅ FFmpeg - OK")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("⚠️ FFmpeg - NOT FOUND (required for audio conversion)")
        print("   The application will still work but may have limited format support")
    
    return True

def main():
    """Main setup function"""
    
    print("🎵 Welcome to Retro Music Downloader Setup! 🎵")
    print()
    
    # Step 1: Install Python dependencies
    if not install_dependencies():
        print("❌ Setup failed during dependency installation")
        return
    
    # Step 2: Install FFmpeg
    install_ffmpeg()
    
    # Step 3: Create desktop shortcut
    try:
        create_desktop_shortcut()
    except Exception as e:
        print(f"⚠️ Could not create desktop shortcut: {e}")
    
    # Step 4: Verify installation
    if verify_installation():
        print("\n🎉 Setup completed successfully!")
        print("\n📋 Next steps:")
        print("1. Run the application: python music_downloader.py")
        print("2. Or use the desktop shortcut if created")
        print("3. Enter a song name or URL to start downloading!")
        print("\n💡 Tips:")
        print("- Use song names for best results (e.g., 'Bohemian Rhapsody Queen')")
        print("- Paste YouTube or Spotify URLs directly")
        print("- Choose your download folder using the Browse button")
        print("- The app will automatically download in the highest quality available")
    else:
        print("\n❌ Setup completed with some issues")
        print("Please check the error messages above and resolve them")

if __name__ == "__main__":
    main()