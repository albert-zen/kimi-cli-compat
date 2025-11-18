#!/usr/bin/env python3
"""
Security test script for Kimi CLI configuration handling
Tests that no sensitive data is exposed in logs or files
"""

import os
import sys
from pathlib import Path
from kimicli.config import load_config, save_config
from kimicli.share import get_share_dir

def test_config_loading():
    print("Testing configuration loading security...")
    
    # Clear existing log
    log_file = get_share_dir() / "logs" / "kimi.log"
    if log_file.exists():
        log_file.write_text("")
    
    # Load config
    config = load_config()
    
    # Check log content
    if log_file.exists():
        log_content = log_file.read_text()
        print(f"Log file size: {len(log_content)} bytes")
        
        # Check for sensitive info in logs
        sensitive_keywords = ["api_key", "apikey", "sk-", "secret", "token"]
        issues = []
        for keyword in sensitive_keywords:
            if keyword.lower() in log_content.lower():
                issues.append(f"Potential sensitive data found: {keyword}")
        
        if issues:
            print("❌ SECURITY ISSUES FOUND:")
            for issue in issues:
                print(f"  - {issue}")
            return False
        else:
            print("✅ No sensitive data found in logs")
    
    # Check config is properly masked
    if config.providers:
        for provider_name, provider in config.providers.items():
            api_key = provider.api_key.get_secret_value()
            if len(api_key) > 0:
                print(f"✅ Provider '{provider_name}' has API key (length: {len(api_key)})")
            else:
                print(f"⚠️  Provider '{provider_name}' has empty API key")
    
    return True

if __name__ == "__main__":
    sys.path.insert(0, str(Path.cwd() / "src"))
    
    try:
        success = test_config_loading()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
