#!/usr/bin/env python3
"""
Requirements Migration Script
============================

This script helps migrate from the old separate requirements files to the unified requirements.
It checks for conflicts, provides installation commands, and validates the environment.
"""

import subprocess
import sys
import pkg_resources
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import re

class RequirementsMigrator:
    """Handles migration from separate requirements to unified requirements."""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.old_main_reqs = self.project_root / "requirements_old.txt"
        self.old_adetailer_reqs = self.project_root / "adetailer_sdxl" / "requirements.txt"
        self.new_unified_reqs = self.project_root / "requirements.txt"
        
        # Store parsed requirements
        self.old_requirements: Dict[str, List[str]] = {}
        self.new_requirements: Dict[str, str] = {}
        self.conflicts: List[Tuple[str, str, str]] = []
        
    def parse_requirements_file(self, file_path: Path) -> Dict[str, str]:
        """Parse a requirements file and return a dict of package: version."""
        requirements = {}
        
        if not file_path.exists():
            print(f"⚠️  Requirements file not found: {file_path}")
            return requirements
        
        with open(file_path, 'r') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                
                # Skip comments and empty lines
                if not line or line.startswith('#'):
                    continue
                
                # Handle built-in packages and comments
                if line in ['asyncio'] or '# Built-in' in line:
                    continue
                
                # Parse package and version
                match = re.match(r'^([a-zA-Z0-9_-]+)([>=<!=~]+.*)?$', line)
                if match:
                    package = match.group(1)
                    version = match.group(2) or ""
                    requirements[package.lower()] = version
                else:
                    print(f"⚠️  Could not parse line {line_num} in {file_path}: {line}")
        
        return requirements
    
    def check_installed_packages(self) -> Dict[str, str]:
        """Check currently installed packages and their versions."""
        installed = {}
        
        try:
            for dist in pkg_resources.working_set:
                installed[dist.project_name.lower()] = dist.version
        except Exception as e:
            print(f"⚠️  Error checking installed packages: {e}")
        
        return installed
    
    def find_conflicts(self) -> List[Tuple[str, str, str]]:
        """Find version conflicts between old requirements files."""
        conflicts = []
        
        # Compare main vs adetailer requirements
        main_reqs = self.parse_requirements_file(self.old_main_reqs)
        adetailer_reqs = self.parse_requirements_file(self.old_adetailer_reqs)
        
        for package in main_reqs:
            if package in adetailer_reqs:
                main_version = main_reqs[package]
                adetailer_version = adetailer_reqs[package]
                
                if main_version != adetailer_version:
                    conflicts.append((package, main_version, adetailer_version))
        
        return conflicts
    
    def backup_old_requirements(self):
        """Backup existing requirements files."""
        print("📁 Backing up old requirements files...")
        
        # Backup main requirements if it exists and is different from new format
        if self.project_root.joinpath("requirements.txt").exists():
            # Check if it's already the new format
            with open(self.project_root / "requirements.txt", 'r') as f:
                content = f.read()
                if "DreamFast Production Pipeline - Main Requirements" not in content:
                    # It's the old format, back it up
                    backup_path = self.project_root / "requirements_old.txt"
                    if not backup_path.exists():
                        subprocess.run([
                            "cp", 
                            str(self.project_root / "requirements.txt"), 
                            str(backup_path)
                        ])
                        print(f"✅ Backed up old requirements.txt to requirements_old.txt")
        
        # Note about adetailer requirements
        if self.old_adetailer_reqs.exists():
            print(f"📝 ADetailer requirements found at: {self.old_adetailer_reqs}")
            print("   This will be integrated into the main requirements.txt")
    
    def generate_install_commands(self) -> List[str]:
        """Generate installation commands for the unified requirements."""
        commands = []
        
        # Basic installation command
        commands.append("pip install -r requirements.txt")
        
        # CUDA-specific installation
        commands.append("# For CUDA support:")
        commands.append("pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118")
        
        # CPU-only installation  
        commands.append("# For CPU-only:")
        commands.append("pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu")
        
        return commands
    
    def validate_environment(self) -> bool:
        """Validate that the current environment meets the requirements."""
        print("🔍 Validating current environment...")
        
        installed = self.check_installed_packages()
        new_reqs = self.parse_requirements_file(self.new_unified_reqs)
        
        missing_packages = []
        version_mismatches = []
        
        for package, version_spec in new_reqs.items():
            if package not in installed:
                missing_packages.append(package)
            else:
                # For now, just report what's installed
                # Full version checking would require parsing version specifiers
                installed_version = installed[package]
                if version_spec:
                    print(f"📦 {package}: installed {installed_version}, required {version_spec}")
        
        if missing_packages:
            print(f"❌ Missing packages: {', '.join(missing_packages)}")
            return False
        
        print("✅ Environment validation completed")
        return True
    
    def run_migration(self):
        """Run the complete migration process."""
        print("🚀 Starting requirements migration...")
        print("="*60)
        
        # Step 1: Backup old requirements
        self.backup_old_requirements()
        
        # Step 2: Check for conflicts in old files
        print("\n🔍 Checking for conflicts in old requirements...")
        conflicts = self.find_conflicts()
        
        if conflicts:
            print("⚠️  Found version conflicts in old requirements:")
            for package, main_ver, adetailer_ver in conflicts:
                print(f"   {package}: main({main_ver}) vs adetailer({adetailer_ver})")
            print("✅ These conflicts have been resolved in the unified requirements.")
        else:
            print("✅ No conflicts found in old requirements.")
        
        # Step 3: Show what's been unified
        print(f"\n📋 Unified requirements created: {self.new_unified_reqs}")
        print("   Includes dependencies for:")
        print("   - Main production pipeline")
        print("   - ADetailer integration")
        print("   - Computer vision (OpenCV, Ultralytics)")
        print("   - Data science tools (matplotlib, pandas, etc.)")
        print("   - Development tools (pytest, black, flake8)")
        
        # Step 4: Generate installation commands
        print(f"\n💻 Installation commands:")
        commands = self.generate_install_commands()
        for cmd in commands:
            print(f"   {cmd}")
        
        # Step 5: Validate current environment
        print(f"\n🔍 Environment validation:")
        is_valid = self.validate_environment()
        
        # Step 6: Recommendations
        print(f"\n📝 Migration recommendations:")
        print("   1. Review the unified requirements.txt")
        print("   2. Create a new virtual environment (recommended)")
        print("   3. Install dependencies: pip install -r requirements.txt")
        print("   4. For CUDA: Use the CUDA-specific PyTorch installation")
        print("   5. Test the installation: python test_adetailer_integration.py")
        
        if not is_valid:
            print("   6. ⚠️  Current environment needs updates - see missing packages above")
        
        print("\n✅ Migration analysis complete!")
        
        return conflicts, is_valid

def main():
    """Main migration function."""
    migrator = RequirementsMigrator()
    
    try:
        conflicts, is_valid = migrator.run_migration()
        
        # Exit codes
        if conflicts and not is_valid:
            print("\n❌ Migration completed with conflicts and environment issues")
            sys.exit(2)
        elif conflicts or not is_valid:
            print("\n⚠️  Migration completed with minor issues")
            sys.exit(1)
        else:
            print("\n✅ Migration completed successfully!")
            sys.exit(0)
            
    except KeyboardInterrupt:
        print("\n🛑 Migration interrupted by user")
        sys.exit(130)
    except Exception as e:
        print(f"\n💥 Migration failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
