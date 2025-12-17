import os
import logging
import json
from datetime import datetime
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ChatMemberHandler,
    ContextTypes,
    filters
)

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Загрузка переменных окружения
load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
CHANNEL_ID = os.getenv("CHANNEL_ID", "")
CHANNEL_USERNAME = os.getenv("CHANNEL_USERNAME", "")

# Файл для хранения состояния бота
STATE_FILE = "bot_state.json"

# Информация для меню
MENU_INFO = {
    "main_menu": {
        "text": "🏛 *Администрация Клинцовского района*\n\nВыберите раздел:",
        "buttons": [
            [{"text": "Режим работы", "callback_data": "work_hours"}],
            [{"text": "Контакты", "callback_data": "contacts"}],
            [{"text": "Задать вопрос", "callback_data": "ask_question"}],
            [{"text": "Время приема граждан", "callback_data": "reception"}],
            [{"text": "Сайт Администрации", "callback_data": "website"}],
            [{"text": "Новости и объявления", "callback_data": "news"}],
            [{"text": "❌ Скрыть меню бота", "callback_data": "hide_menu"}],
        ]
    },
    "work_hours": {
        "text": (
            "🏛 *Режим работы администрации Клинцовского района:*\n\n"
            "• **Понедельник – четверг:** 8:00 до 17:45\n"
            "• **Пятница:** 8:00 до 16:45\n"
            "• **Обеденный перерыв:** 13:00 до 14:00\n"
            "• **Суббота, воскресенье:** выходные дни\n\n"
            "*Прием граждан руководством:*\n"
            "• Вторник: 10:00 до 13:00"
        ),
        "back_button": True
    },
    "contacts": {
        "text": (
            "📞 *Контактная информация:*\n\n"
            "**Глава администрации:**\n"
            "• Телефон: 8 (48336) 4‑46‑15\n"
            "• Электронная почта: priymnay@mail.ru\n\n"
            "**Приёмная:**\n"
            "• Телефон/факс: 8 (48336) 4‑46‑15\n"
            "• Почтовый адрес: 243140, Брянская область, г. Клинцы, ул. Октябрьская, 42\n\n"
            "**Отдел ЗАГС:**\n"
            "• Телефон: 8 (48336) 4‑11‑26\n\n"
            "**Отдел образования:**\n"
            "• Телефон: 8 (48336) 4‑19‑74"
        ),
        "back_button": True
    },
    "ask_question": {
        "text": (
            "📝 *Как задать вопрос администрации:*\n\n"
            "**1. Интернет-приёмная:**\n"
            "• Официальный сайт: https://klinrai32.gosuslugi.ru/\n"
            "• Раздел 'Обращения граждан'\n\n"
            "**2. Электронная почта:**\n"
            "• Общие вопросы: priymnay@mail.ru\n"
            "• Приёмная: priymnay@mail.ru\n\n"
            "**3. Телефонный звонок:**\n"
            "• Единый справочный: 8 (48336) 4‑46‑15\n"
            "• Пн-Чт: 8:00-17:45, Пт: 8:00-16:45\n\n"
            "**4. Личный приём:**\n"
            "• Адрес: ул. Октябрьская, 42, каб. 25\n"
            "• Запись по телефону: 8 (48336) 4‑46‑15"
        ),
        "back_button": True
    },
    "reception": {
        "text": (
            "🕒 *График приёма граждан:*\n\n"
            "**Руководитель администрации:**\n"
            "• День приёма: каждый вторник\n"
            "• Время: 10:00 - 13:00\n"
            "• Место: ул. Октябрьская, 42, кабинет 25\n"
            "• Запись: 8 (48336) 4‑46‑15\n\n"
            "**Заместители руководителя:**\n"
            "• По предварительной записи\n"
            "• Телефон для записи: 8 (48336) 4‑46‑15\n\n"
            "**Отдел ЗАГС:**\n"
            "• Пн-Чт: 8:00-17:00\n"
            "• Пт: 8:00-16:00\n"
            "• Обед: 13:00-14:00\n\n"
            "*При себе иметь документ, удостоверяющий личность*"
        ),
        "back_button": True
    },
    "website": {
        "text": (
            "🌐 *Официальные интернет-ресурсы:*\n\n"
            "**Основной сайт администрации:**\n"
            "• https://klinrai32.gosuslugi.ru/\n\n"
            "**Разделы сайта:**\n"
            "• Новости и объявления\n"
            "• Нормативные документы\n"
            "• Структура администрации\n"
            "• План мероприятий\n"
            "• Электронные услуги\n\n"
            "**Госуслуги:**\n"
            "• Портал госуслуг: www.gosuslugi.ru\n"
            "• МФЦ Клинцовского района\n\n"
            "*Сайт обновляется регулярно, актуальная информация всегда доступна онлайн*"
        ),
        "back_button": True
    },
    "news": {
        "text": (
            "📢 *Новости и объявления:*\n\n"
            "**Актуальная информация публикуется:**\n"
            "• На официальном сайте: https://klinrai32.gosuslugi.ru/\n"
            "• В газете 'Труд' (районное издание)\n"
            "• На информационных стендах в администрации\n\n"
            "**Ближайшие мероприятия:**\n"
            "• График отключения горячей воды\n"
            "• Приём документов на субсидии\n"
            "• Общественные слушания\n\n"
            "*Для получения уведомлений подпишитесь на наш канал*"
        ),
        "back_button": True
    }
}

class AdminInfoBot:
    def __init__(self):
        self.token = BOT_TOKEN
        self.channel_id = CHANNEL_ID
        self.channel_username = CHANNEL_USERNAME
        self.pinned_message_id = None
        self.menu_shown = True
        
        self.load_state()
        
        if not self.token:
            logger.error("❌ BOT_TOKEN не установлен! Создайте файл .env")
            raise ValueError("BOT_TOKEN не установлен")
    
    def load_state(self):
        """Загружает сохранённое состояние бота"""
        try:
            if os.path.exists(STATE_FILE):
                with open(STATE_FILE, 'r', encoding='utf-8') as f:
                    state = json.load(f)
                    self.pinned_message_id = state.get('pinned_message_id')
                    self.menu_shown = state.get('menu_shown', True)
                    logger.info(f"✅ Состояние загружено: pinned_message_id={self.pinned_message_id}, menu_shown={self.menu_shown}")
        except Exception as e:
            logger.error(f"❌ Ошибка загрузки состояния: {e}")
    
    def save_state(self):
        """Сохраняет состояние бота"""
        try:
            state = {
                'pinned_message_id': self.pinned_message_id,
                'menu_shown': self.menu_shown,
                'last_update': datetime.now().isoformat()
            }
            with open(STATE_FILE, 'w', encoding='utf-8') as f:
                json.dump(state, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"❌ Ошибка сохранения состояния: {e}")
    
    def create_keyboard(self, menu_type="main_menu", is_private=False):
        """Создаёт клавиатуру для указанного типа меню"""
        keyboard = []
        
        if menu_type == "main_menu":
            menu = MENU_INFO["main_menu"]
            for button_row in menu["buttons"]:
                row = []
                for button in button_row:
                    row.append(InlineKeyboardButton(
                        button["text"], 
                        callback_data=button["callback_data"]
                    ))
                keyboard.append(row)
        else:
            keyboard.append([InlineKeyboardButton("🔙 Назад в меню", callback_data="main_menu")])
        
        if is_private and self.channel_username:
            keyboard.append([
                InlineKeyboardButton(
                    "📢 Вернуться на канал", 
                    url=f"https://t.me/dimonmaxx1991"
                )
            ])
        
        return InlineKeyboardMarkup(keyboard)
    
    def create_welcome_keyboard(self):
        """Создает клавиатуру для приветственного сообщения"""
        keyboard = [
            [InlineKeyboardButton("📋 Открыть меню", callback_data="main_menu")]
        ]
        
        if self.channel_username:
            keyboard.append([
                InlineKeyboardButton(
                    "📢 Вернуться на канал", 
                    url=f"https://t.me/dimonmaxx1991"
                )
            ])
        
        return InlineKeyboardMarkup(keyboard)
    
    async def welcome_new_member(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Приветствует нового подписчика ТОЛЬКО в личных сообщениях"""
        try:
            chat_member = update.chat_member
            if not chat_member:
                return
            
            new_status = chat_member.new_chat_member.status
            old_status = chat_member.old_chat_member.status
            
            # Проверяем, что пользователь только что присоединился
            if (old_status in ("left", "kicked", "banned") and 
                new_status in ("member", "administrator", "creator")):
                
                user = chat_member.new_chat_member.user
                
                # Пытаемся отправить приветствие в ЛИЧНЫЕ СООБЩЕНИЯ
                try:
                    # Получаем информацию о боте для создания ссылки
                    bot_info = await context.bot.get_me()
                    bot_username = bot_info.username
                    
                    welcome_text = (
                        f"👋 Добро пожаловать, {user.first_name}!\n\n"
                        f"*Администрация Клинцовского района* приветствует вас на канале. "
                        f"Здесь вы найдёте актуальную информацию о работе администрации, "
                        f"новостях района и важных объявлениях.\n\n"
                        f"*Используйте меню бота для получения информации:*\n"
                        f"• Режим работы администрации\n• Контактная информация\n"
                        f"• График приёма граждан\n• Способы обращения с вопросами\n"
                        f"• Официальный сайт\n• Новости и объявления\n\n"
                        f"Чтобы открыть меню, нажмите на кнопку ниже или используйте ссылку:\n"
                        f"[Открыть меню](https://t.me/{bot_username}?start=show_menu)"
                    )
                    
                    # Отправляем сообщение в ЛИЧНЫЕ СООБЩЕНИЯ пользователю
                    await context.bot.send_message(
                        chat_id=user.id,
                        text=welcome_text,
                        reply_markup=self.create_welcome_keyboard(),
                        parse_mode='Markdown',
                        disable_web_page_preview=True
                    )
                    
                    logger.info(f"✅ Приветственное сообщение отправлено в личные сообщения пользователю: {user.id} ({user.username})")
                    
                except Exception as e:
                    # Если не удалось отправить сообщение в личные сообщения
                    # Просто логируем и не отправляем ничего в канал
                    logger.warning(f"⚠️ Не удалось отправить приветствие в личные сообщения пользователю {user.id}: {e}")
                    # НИКАКИХ сообщений в канал не отправляем!
                    
        except Exception as e:
            logger.error(f"❌ Ошибка в welcome_new_member: {e}")
    
    async def send_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Отправляет главное меню"""
        try:
            chat_id = update.effective_chat.id
            menu_text = MENU_INFO["main_menu"]["text"]
            
            chat_type = update.effective_chat.type
            private_chat = (chat_type == 'private')
            
            await context.bot.send_message(
                chat_id=chat_id,
                text=menu_text,
                reply_markup=self.create_keyboard("main_menu", private_chat),
                parse_mode='Markdown'
            )
        except Exception as e:
            logger.error(f"❌ Ошибка отправки меню: {e}")
    
    async def button_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обрабатывает нажатия на кнопки"""
        query = update.callback_query
        await query.answer()
        
        chat_type = query.message.chat.type
        is_private = (chat_type == 'private')
        
        if query.data == "main_menu":
            menu_text = MENU_INFO["main_menu"]["text"]
            await query.edit_message_text(
                text=menu_text,
                reply_markup=self.create_keyboard("main_menu", is_private),
                parse_mode='Markdown'
            )
        
        elif query.data == "hide_menu":
            try:
                bot_info = await context.bot.get_me()
                bot_username = bot_info.username
                
                hide_text = (
                    "🏛 *Администрация Клинцовского района*\n\n"
                    "*Меню скрыто*\n\n"
                    "Чтобы показать меню бота, нажмите на ссылку:\n\n"
                    f"[Открыть меню](https://t.me/{bot_username}?start=show_menu)\n\n"
                    "Для получения информации используйте команды:\n"
                    "/start - Начало работы\n"
                    "/help - Справка"
                )
                
                await query.edit_message_text(
                    text=hide_text,
                    parse_mode='Markdown',
                    disable_web_page_preview=True
                )
                
                self.menu_shown = False
                self.save_state()
                
                await query.answer("✅ Меню скрыто. Чтобы показать его снова, используйте ссылку для открытия меню", show_alert=True)
                logger.info(f"✅ Меню скрыто пользователем {query.from_user.id}")
                
            except Exception as e:
                logger.error(f"❌ Ошибка при скрытии меню: {e}")
                await query.answer("⚠️ Не удалось скрыть меню", show_alert=True)
        
        else:
            if query.data in MENU_INFO:
                info = MENU_INFO[query.data]
                await query.edit_message_text(
                    text=info["text"],
                    reply_markup=self.create_keyboard(query.data, is_private),
                    parse_mode='Markdown',
                    disable_web_page_preview=True
                )
            else:
                await query.edit_message_text(
                    text="Информация временно недоступна",
                    reply_markup=self.create_keyboard("main_menu", is_private)
                )
        
        logger.info(f"✅ Обработан запрос: {query.data}")
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /start"""
        chat_type = update.effective_chat.type
        
        start_args = context.args
        show_menu = len(start_args) > 0 and start_args[0] == "show_menu"
        
        if chat_type == 'private':
            if show_menu:
                await self.send_menu(update, context)
            else:
                # Получаем информацию о боте для создания ссылки
                bot_info = await context.bot.get_me()
                bot_username = bot_info.username
                
                welcome_text = (
                    "🏛 *Бот Администрации Клинцовского района*\n\n"
                    "Я предоставляю информацию о работе администрации:\n"
                    "• Режим работы\n• Контакты\n• График приёма граждан\n"
                    "• Способы обращения\n• Новости и объявления\n\n"
                    "Используйте кнопку ниже для получения информации."
                )
                
                keyboard = [
                    [InlineKeyboardButton("📋 Открыть меню", callback_data="main_menu")]
                ]
                
                if self.channel_username:
                    keyboard.append([
                        InlineKeyboardButton(
                            "📢 Вернуться на канал", 
                            url=f"https://t.me/dimonmaxx1991"
                        )
                    ])
                
                reply_markup = InlineKeyboardMarkup(keyboard)
                
                await update.message.reply_text(
                    welcome_text,
                    reply_markup=reply_markup,
                    parse_mode='Markdown'
                )
        else:
            if show_menu:
                await self.send_menu(update, context)
            else:
                bot_info = await context.bot.get_me()
                bot_username = bot_info.username
                
                channel_text = (
                    "🏛 *Администрация Клинцовского района*\n\n"
                    "Для получения информации используйте меню бота.\n\n"
                    "*Как открыть меню:*\n"
                    f"Нажмите на ссылку: [Открыть меню](https://t.me/{bot_username}?start=show_menu)"
                )
                
                await update.message.reply_text(
                    channel_text,
                    parse_mode='Markdown',
                    disable_web_page_preview=True
                )
    
    async def menu_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /menu для вызова меню"""
        chat_type = update.effective_chat.type
        
        if chat_type == 'private':
            await self.send_menu(update, context)
        else:
            if self.menu_shown:
                await self.send_menu(update, context)
            else:
                bot_info = await context.bot.get_me()
                bot_username = bot_info.username
                
                info_text = (
                    "🏛 *Администрация Клинцовского района*\n\n"
                    "Меню бота скрыто. Чтобы показать его:\n\n"
                    f"Нажмите на ссылку: [Открыть меню](https://t.me/{bot_username}?start=show_menu)"
                )
                
                await update.message.reply_text(
                    info_text,
                    parse_mode='Markdown',
                    disable_web_page_preview=True
                )
    
    async def show_menu_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда для принудительного показа меню"""
        await self.send_menu(update, context)
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /help"""
        bot_info = await context.bot.get_me()
        bot_username = bot_info.username
        
        help_text = (
            "📋 *Доступные команды:*\n\n"
            "/start - Начало работы с ботом\n"
            "/menu - Открыть главное меню\n"
            "/help - Справка\n\n"
            "*Информационные разделы:*\n"
            "• Режим работы администрации\n"
            "• Контактная информация\n"
            "• График приёма граждан\n"
            "• Способы обращения с вопросами\n"
            "• Официальный сайт\n"
            "• Новости и объявления\n\n"
            "*Как открыть меню:*\n"
            f"Нажмите на ссылку: [Открыть меню](https://t.me/{bot_username}?start=show_menu)\n\n"
            "*Для связи с администрацией:*\n"
            "📞 8 (48336) 4‑46‑15\n"
            "📧 priymnay@mail.ru"
        )
        
        keyboard = []
        
        if update.effective_chat.type == 'private' and self.channel_username:
            keyboard.append([
                InlineKeyboardButton(
                    "📢 Вернуться на канал", 
                    url=f"https://t.me/dimonmaxx1991"
                )
            ])
        
        reply_markup = InlineKeyboardMarkup(keyboard) if keyboard else None
        
        await update.message.reply_text(
            help_text,
            parse_mode='Markdown',
            disable_web_page_preview=True,
            reply_markup=reply_markup
        )
    
    async def setup_pinned_message(self, application):
        """Настраивает закреплённое сообщение при запуске бота"""
        try:
            if self.channel_id:
                bot_info = await application.bot.get_me()
                bot_username = bot_info.username
                
                if self.menu_shown:
                    menu_text = (
                        "🏛 *Администрация Клинцовского района*\n\n"
                        "Добро пожаловать! Используйте меню для получения информации:\n\n"
                        "• Режим работы и контакты\n• График приёма граждан\n"
                        "• Способы обращения\n• Официальный сайт\n• Новости\n\n"
                        "*Как открыть меню:*\n"
                        f"[Открыть меню](https://t.me/{bot_username}?start=show_menu)"
                    )
                    reply_markup = self.create_keyboard("main_menu", is_private=False)
                else:
                    menu_text = (
                        "🏛 *Администрация Клинцовского района*\n\n"
                        "*Меню скрыто*\n\n"
                        "Чтобы показать меню бота, нажмите на ссылку:\n\n"
                        f"[Открыть меню](https://t.me/{bot_username}?start=show_menu)\n\n"
                        "Для получения информации используйте команды:\n"
                        "/start - Начало работы\n"
                        "/help - Справка"
                    )
                    reply_markup = None
                
                message = await application.bot.send_message(
                    chat_id=self.channel_id,
                    text=menu_text,
                    reply_markup=reply_markup,
                    parse_mode='Markdown',
                    disable_web_page_preview=True
                )
                
                await message.pin(disable_notification=True)
                self.pinned_message_id = message.message_id
                self.save_state()
                
                logger.info(f"✅ Закреплённое сообщение установлено (меню показано: {self.menu_shown})")
        except Exception as e:
            logger.error(f"❌ Ошибка настройки закреплённого сообщения: {e}")
    
    def run(self):
        """Запуск бота"""
        application = Application.builder().token(self.token).build()
        
        application.add_handler(CommandHandler("start", self.start_command))
        application.add_handler(CommandHandler("menu", self.menu_command))
        application.add_handler(CommandHandler("help", self.help_command))
        application.add_handler(CommandHandler("showmenu", self.show_menu_command))
        
        # Обработчик новых участников
        application.add_handler(
            ChatMemberHandler(self.welcome_new_member, ChatMemberHandler.CHAT_MEMBER)
        )
        
        application.add_handler(CallbackQueryHandler(self.button_callback))
        
        async def post_init(application):
            await self.setup_pinned_message(application)
        
        application.post_init = post_init
        
        logger.info("✅ Бот запущен и готов к работе 24/7...")
        application.run_polling(
            allowed_updates=Update.ALL_TYPES,
            drop_pending_updates=True
        )

def main():
    """Главная функция"""
    try:
        bot = AdminInfoBot()
        bot.run()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Бот остановлен")
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")
        raise

if __name__ == '__main__':
    main()