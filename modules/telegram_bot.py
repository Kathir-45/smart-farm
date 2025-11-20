from telegram import Bot, Update
from telegram.ext import Application, CommandHandler, ContextTypes
import asyncio
from datetime import datetime

class TelegramBot:
    def __init__(self, token):
        self.token = token
        self.bot = None
        self.app = None
        self.chat_ids = set()
        self.active = False
        
        if token and token != 'your_telegram_bot_token_here':
            self.setup_bot()
    
    def setup_bot(self):
        """Initialize Telegram bot"""
        try:
            self.app = Application.builder().token(self.token).build()
            self.bot = self.app.bot
            
            # Add command handlers
            self.app.add_handler(CommandHandler("start", self.cmd_start))
            self.app.add_handler(CommandHandler("stop", self.cmd_stop))
            self.app.add_handler(CommandHandler("status", self.cmd_status))
            
            self.active = True
            print('✓ Telegram bot initialized')
        except Exception as e:
            print(f'⚠ Telegram bot error: {e}')
            self.active = False
    
    async def cmd_start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        chat_id = update.effective_chat.id
        self.chat_ids.add(chat_id)
        
        message = (
            '🌱 Welcome to Smart Farm Monitor!\n\n'
            'You will receive alerts when sensor readings go out of range.\n\n'
            'Commands:\n'
            '/start - Subscribe to alerts\n'
            '/status - Get current sensor readings\n'
            '/stop - Unsubscribe from alerts'
        )
        await update.message.reply_text(message)
        print(f'New subscriber: {chat_id}')
    
    async def cmd_stop(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /stop command"""
        chat_id = update.effective_chat.id
        self.chat_ids.discard(chat_id)
        await update.message.reply_text('👋 You have been unsubscribed from alerts.')
        print(f'Unsubscribed: {chat_id}')
    
    async def cmd_status(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /status command"""
        await update.message.reply_text('📊 Fetching current sensor readings...')
    
    def send_alert(self, message, data=None):
        """Send alert to all subscribers"""
        if not self.active or not self.bot:
            return
        
        full_message = f'⚠️ SENSOR ALERT\n\n{message}'
        
        if data:
            full_message += f'\n\n📊 Current Readings:\n'
            full_message += f'🌡️ Temperature: {data["temperatureC"]}°C\n'
            full_message += f'💧 Humidity: {data["humidityPct"]}%\n'
            full_message += f'🌱 Soil Moisture: {data["moisturePct"]}%\n'
            full_message += f'💨 Gas Level: {data["gasPpm"]} ppm'
        
        full_message += f'\n\n⏰ {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}'
        
        # Send to all subscribers
        async def send_messages():
            for chat_id in self.chat_ids:
                try:
                    await self.bot.send_message(chat_id=chat_id, text=full_message)
                except Exception as e:
                    print(f'Failed to send to {chat_id}: {e}')
        
        try:
            asyncio.create_task(send_messages())
        except:
            pass
    
    def start(self):
        """Start bot polling"""
        if self.active and self.app:
            import threading
            def run():
                # Create new event loop for this thread
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                loop.run_until_complete(self.app.run_polling())
            
            thread = threading.Thread(target=run, daemon=True)
            thread.start()
    
    def is_active(self):
        """Check if bot is active"""
        return self.active
    
    def get_subscriber_count(self):
        """Get number of subscribers"""
        return len(self.chat_ids)
