#!/usr/bin/env python3
"""
Test script for the channel management feature.
"""

import asyncio
import logging
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_telegram_helpers():
    """Test the Telegram helper utilities."""
    try:
        from utils.telegram_helpers import (
            extract_channel_identifier, 
            validate_channel_identifier,
            format_channel_status_message
        )
        
        logger.info("Testing Telegram helpers...")
        
        # Test channel identifier extraction
        test_cases = [
            "@testchannel",
            "testchannel", 
            "-1001234567890",
            "invalid_channel",
            "@a",  # Too short
            ""
        ]
        
        for test_case in test_cases:
            result = extract_channel_identifier(test_case)
            validation = validate_channel_identifier(test_case)
            logger.info(f"  '{test_case}' -> Extract: {result}, Valid: {validation['valid']}")
        
        # Test channel status message formatting
        sample_channel = {
            'channel_id': -1001234567890,
            'channel_name': 'Test Movie Channel',
            'channel_username': 'testmovies',
            'is_monitored': True,
            'is_searchable': False,
            'created_at': None
        }
        
        status_message = await format_channel_status_message(sample_channel)
        logger.info(f"✅ Status message formatted: {len(status_message)} characters")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Telegram helpers test error: {e}")
        return False


async def test_channel_manager():
    """Test the channel manager functionality."""
    try:
        from config.channel_manager import (
            get_all_channels,
            get_active_channels_count,
            channel_manager
        )
        
        logger.info("Testing channel manager...")
        
        # Test getting channels (should work even with no database)
        channels = await get_all_channels()
        logger.info(f"✅ Retrieved {len(channels)} channels")
        
        # Test getting active channels count
        count = await get_active_channels_count()
        logger.info(f"✅ Active channels count: {count}")
        
        # Test channel manager instance
        if channel_manager:
            logger.info(f"✅ Channel manager instance available")
        else:
            logger.warning("⚠️ Channel manager instance not available")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Channel manager test error: {e}")
        return False


async def test_admin_manager():
    """Test the admin manager integration."""
    try:
        from config.admin_manager import is_admin, is_super_admin
        
        logger.info("Testing admin manager integration...")
        
        # Test with dummy user ID
        test_user_id = 123456789
        
        is_admin_result = await is_admin(test_user_id)
        is_super_admin_result = await is_super_admin(test_user_id)
        
        logger.info(f"✅ Admin check for user {test_user_id}: {is_admin_result}")
        logger.info(f"✅ Super admin check for user {test_user_id}: {is_super_admin_result}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Admin manager test error: {e}")
        return False


async def test_channel_handler():
    """Test the channel handler."""
    try:
        from handlers.admin.channel_handler import channel_handler
        
        logger.info("Testing channel handler...")
        
        # Test handler instance
        if channel_handler:
            logger.info(f"✅ Channel handler instance available")
            logger.info(f"   Handler type: {type(channel_handler)}")
            
            # Test pending operations dict
            if hasattr(channel_handler, 'pending_operations'):
                logger.info(f"✅ Pending operations dict available")
            
            return True
        else:
            logger.error("❌ Channel handler instance not available")
            return False
        
    except Exception as e:
        logger.error(f"❌ Channel handler test error: {e}")
        return False


async def test_database_integration():
    """Test database integration."""
    try:
        from config.mongodb import get_collection, test_mongodb_connection
        
        logger.info("Testing database integration...")
        
        # Test MongoDB connection
        connection_result = test_mongodb_connection()
        logger.info(f"✅ MongoDB connection test: {connection_result.get('status', 'unknown')}")
        
        # Test collections access
        channels_collection = get_collection('channels')
        users_collection = get_collection('users')
        
        if channels_collection:
            logger.info("✅ Channels collection accessible")
        else:
            logger.warning("⚠️ Channels collection not accessible")
        
        if users_collection:
            logger.info("✅ Users collection accessible")
        else:
            logger.warning("⚠️ Users collection not accessible")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Database integration test error: {e}")
        return False


async def test_bot_integration():
    """Test bot integration."""
    try:
        from bot import CognitoBot
        
        logger.info("Testing bot integration...")
        
        # Test bot class instantiation (without actually starting)
        try:
            bot = CognitoBot()
            logger.info("✅ Bot class instantiation successful")
            
            if hasattr(bot, 'bot_token'):
                logger.info("✅ Bot token configuration available")
            
            return True
            
        except ValueError as e:
            if "BOT_TOKEN not found" in str(e):
                logger.warning("⚠️ Bot token not configured (expected in test environment)")
                return True
            else:
                raise
        
    except Exception as e:
        logger.error(f"❌ Bot integration test error: {e}")
        return False


async def run_all_tests():
    """Run all channel management feature tests."""
    logger.info("🚀 Starting channel management feature tests...")
    
    tests = [
        ("Telegram Helpers", test_telegram_helpers),
        ("Channel Manager", test_channel_manager),
        ("Admin Manager Integration", test_admin_manager),
        ("Channel Handler", test_channel_handler),
        ("Database Integration", test_database_integration),
        ("Bot Integration", test_bot_integration),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        logger.info(f"\n📋 Running {test_name} test...")
        try:
            result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            logger.error(f"❌ {test_name} test failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    logger.info("\n📊 Test Results Summary:")
    logger.info("=" * 50)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        logger.info(f"{status} - {test_name}")
        if result:
            passed += 1
    
    logger.info("=" * 50)
    logger.info(f"Total: {passed}/{total} tests passed")
    
    if passed == total:
        logger.info("🎉 All tests passed! Channel management feature is ready!")
        return True
    else:
        logger.error(f"💥 {total - passed} tests failed. Please fix issues before proceeding.")
        return False


if __name__ == "__main__":
    asyncio.run(run_all_tests())
