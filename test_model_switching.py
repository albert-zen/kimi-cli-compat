#!/usr/bin/env python3
"""Test script for model switching functionality."""

import subprocess
import sys


def run_command(cmd, input_data=None):
    """Run a command and return its output."""
    print(f"\n{'=' * 80}")
    print(f"Running: {' '.join(cmd)}")
    print(f"{'=' * 80}")

    result = subprocess.run(cmd, input=input_data, text=True, capture_output=True, timeout=30)
    print(result.stdout)
    if result.stderr:
        print("STDERR:", result.stderr, file=sys.stderr)
    return result


def test_cli_model_selection():
    """Test CLI model selection with --model parameter."""
    print("\n### Test 1: CLI model selection with --model parameter ###")

    # Test with valid model name
    cmd = [
        "uv",
        "run",
        "python",
        "-m",
        "kimi_cli.cli",
        "kimi",
        "--model",
        "test-gpt4",
        "-c",
        "/version",
    ]
    result = run_command(cmd)

    if result.returncode == 0:
        print("✓ Successfully used --model parameter")
    else:
        print("✗ Failed to use --model parameter")
        return False

    # Test with invalid model name
    cmd = [
        "uv",
        "run",
        "python",
        "-m",
        "kimi_cli.cli",
        "kimi",
        "--model",
        "nonexistent",
        "-c",
        "/version",
    ]
    result = run_command(cmd)

    if result.returncode != 0:
        print("✓ Correctly rejected invalid model name")
    else:
        print("✗ Should have failed with invalid model name")
        return False

    return True


def test_model_config_commands():
    """Test model configuration commands."""
    print("\n### Test 2: Model configuration commands ###")

    # List models
    cmd = ["uv", "run", "python", "-m", "kimi_cli.cli", "config", "model", "list"]
    result = run_command(cmd)

    if result.returncode == 0 and "test-gpt4" in result.stdout:
        print("✓ Model list command works")
    else:
        print("✗ Model list command failed")
        return False

    # Add a new model
    cmd = [
        "uv",
        "run",
        "python",
        "-m",
        "kimi_cli.cli",
        "config",
        "model",
        "add",
        "test-cli-model",
        "--provider",
        "test-openai",
        "--model-id",
        "gpt-3.5-turbo",
        "--max-context",
        "16000",
    ]
    result = run_command(cmd)

    if result.returncode == 0:
        print("✓ Successfully added a new model via CLI")
    else:
        print("✗ Failed to add new model via CLI")
        print("STDOUT:", result.stdout)
        print("STDERR:", result.stderr)
        return False

    # Set default model
    cmd = [
        "uv",
        "run",
        "python",
        "-m",
        "kimi_cli.cli",
        "config",
        "model",
        "set-default",
        "test-cli-model",
    ]
    result = run_command(cmd)

    if result.returncode == 0:
        print("✓ Successfully changed default model")
    else:
        print("✗ Failed to change default model")
        return False

    # Verify the change
    cmd = ["uv", "run", "python", "-m", "kimi_cli.cli", "config", "show"]
    result = run_command(cmd)

    if "test-cli-model (default)" in result.stdout:
        print("✓ Default model change verified")
    else:
        print("✗ Default model was not changed correctly")
        print("Output:", result.stdout)
        return False

    # Reset to original
    cmd = [
        "uv",
        "run",
        "python",
        "-m",
        "kimi_cli.cli",
        "config",
        "model",
        "set-default",
        "kimi-for-coding",
    ]
    run_command(cmd)

    return True


def test_provider_commands():
    """Test provider management commands."""
    print("\n### Test 3: Provider management commands ###")

    # List providers
    cmd = ["uv", "run", "python", "-m", "kimi_cli.cli", "config", "provider", "list"]
    result = run_command(cmd)

    if result.returncode == 0 and "test-openai" in result.stdout:
        print("✓ Provider list command works")
    else:
        print("✗ Provider list command failed")
        return False

    # Try to remove a provider that's in use (should fail)
    cmd = [
        "uv",
        "run",
        "python",
        "-m",
        "kimi_cli.cli",
        "config",
        "provider",
        "remove",
        "test-openai",
    ]
    result = run_command(cmd)

    if result.returncode != 0 and "used by models" in result.stderr:
        print("✓ Correctly prevented removal of provider in use")
    else:
        print("✗ Should have prevented removal of provider in use")
        print("STDERR:", result.stderr)
        return False

    return True


def main():
    """Run all tests."""
    print("Testing Kimi CLI Model Configuration and Switching")
    print("=" * 80)

    all_passed = True

    try:
        # Test 1: CLI model selection
        all_passed &= test_cli_model_selection()

        # Test 2: Model configuration commands
        all_passed &= test_model_config_commands()

        # Test 3: Provider management
        all_passed &= test_provider_commands()

    except subprocess.TimeoutExpired as e:
        print(f"\n✗ Test timed out: {e}")
        all_passed = False
    except Exception as e:
        print(f"\n✗ Test failed with exception: {e}")
        all_passed = False

    print("\n" + "=" * 80)
    if all_passed:
        print("✓ All tests passed! Model configuration and switching is working correctly.")
    else:
        print("✗ Some tests failed. Please check the output above.")

    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
