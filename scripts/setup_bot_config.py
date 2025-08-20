#!/usr/bin/env python3
"""
Script to setup bot configuration
"""

import shutil
import os
import sys

def setup_bot_config(bot_number):
    """Setup configuration for specific bot"""
    
    config_files = {
        1: "../config/config.env.bot1",  # Quantum2Trading_bot - сигналы около уровня
        2: "../config/config.env.bot2",  # Quantum2Trading2_bot - сигналы движения к уровню  
        3: "../config/config.env.bot3"   # Quantum2Rise_bot - канал уведомлений
    }
    
    bot_descriptions = {
        1: "Quantum2Trading_bot - сигналы около уровня (signals near level)",
        2: "Quantum2Trading2_bot - сигналы движения к уровню (signals movement to level)",
        3: "Quantum2Rise_bot - канал уведомлений (notification channel)"
    }
    
    if bot_number not in config_files:
        print("Error: Invalid bot number. Choose 1, 2, or 3")
        return False
    
    source_file = config_files[bot_number]
    target_file = "../config.env"
    
    if not os.path.exists(source_file):
        print(f"Error: {source_file} not found!")
        return False
    
    try:
        shutil.copy2(source_file, target_file)
        print(f"✅ Successfully configured for {bot_descriptions[bot_number]}")
        print(f"✅ Copied {source_file} to {target_file}")
        return True
    except Exception as e:
        print(f"Error copying configuration: {e}")
        return False

def main():
    print("🤖 Bot Configuration Setup")
    print("=" * 50)
    print("Available bots:")
    print("1. Quantum2Trading_bot - сигналы около уровня")
    print("2. Quantum2Trading2_bot - сигналы движения к уровню") 
    print("3. Quantum2Rise_bot - канал уведомлений")
    print("=" * 50)
    
    if len(sys.argv) > 1:
        try:
            bot_number = int(sys.argv[1])
            setup_bot_config(bot_number)
        except ValueError:
            print("Error: Invalid bot number provided")
    else:
        try:
            bot_number = int(input("Enter bot number (1-3): "))
            setup_bot_config(bot_number)
        except (ValueError, KeyboardInterrupt):
            print("\nSetup cancelled")

if __name__ == "__main__":
    main()
