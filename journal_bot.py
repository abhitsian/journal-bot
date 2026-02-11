from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters
import os

# Get your token from BotFather on Telegram
TELEGRAM_TOKEN = "7740084117:AAEbg9HerEzytPFOYQ7DtDayQkoIFTSYNM8"

class Journal:
    def __init__(self):
        self.entries = {}  # Dictionary to store entries with timestamps as keys
    
    def add_entry(self, content):
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.entries[timestamp] = content

class JournalBot:
    def __init__(self):
        self.journal = Journal()

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Send a message when the command /start is issued."""
        welcome_message = """
Welcome to your Personal Journal Bot! 📝

Available commands:
/add - Add a new journal entry
/view - View your recent entries
/help - Show this help message
        """
        await update.message.reply_text(welcome_message)

    async def help(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Send a message when the command /help is issued."""
        await self.start(update, context)

    async def add_entry(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Start the process of adding a new entry."""
        await update.message.reply_text("Please write your journal entry:")
        context.user_data['expecting_entry'] = True

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle incoming messages."""
        try:
            print("Type of context:", type(context))  # Debug print
            print("Type of self.journal:", type(self.journal))  # Debug print
            
            if not hasattr(context, 'user_data'):
                context.user_data = {}
            
            if context.user_data.get('expecting_entry'):
                print("Adding entry:", update.message.text)  # Debug print
                self.journal.add_entry(update.message.text)
                context.user_data['expecting_entry'] = False
                await update.message.reply_text("Entry saved successfully! 📝")
                return

            await update.message.reply_text("Use /add to create a new entry or /view to see your entries.")
        except Exception as e:
            print(f"Error in handle_message: {str(e)}")  # Debug print
            await update.message.reply_text("Sorry, something went wrong. Please try again.")

    async def view_entries(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show recent entries."""
        if not self.journal.entries:
            await update.message.reply_text("No entries found.")
            return

        # Get the 5 most recent entries
        recent_entries = list(self.journal.entries.items())[-5:]
        
        message = "📔 Your Recent Entries:\n\n"
        for timestamp, content in recent_entries:
            message += f"📅 {timestamp}\n"
            message += f"{'─' * 20}\n"
            message += f"{content}\n"
            message += f"{'─' * 20}\n\n"

        await update.message.reply_text(message)

def main():
    """Start the bot."""
    # Create the Application and pass it your bot's token
    journal_bot = JournalBot()
    application = Application.builder().token(TELEGRAM_TOKEN).build()

    # Add command handlers
    application.add_handler(CommandHandler("start", journal_bot.start))
    application.add_handler(CommandHandler("help", journal_bot.help))
    application.add_handler(CommandHandler("add", journal_bot.add_entry))
    application.add_handler(CommandHandler("view", journal_bot.view_entries))
    
    # Add message handler
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, journal_bot.handle_message))

    # Start the Bot
    application.run_polling()

if __name__ == '__main__':
    main()