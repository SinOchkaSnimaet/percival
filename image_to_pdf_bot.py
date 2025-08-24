import telebot
from PIL import Image
import io
from img2pdf import convert

# Замени YOUR_BOT_TOKEN на токен своего бота
BOT_TOKEN = '8487238912:AAHTa25LrDkN3wqRydtf0ay_1NoZmS769NU'

bot = telebot.TeleBot(BOT_TOKEN)


@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, """
Привет! Я бот, который конвертирует изображения в PDF. Просто отправь мне изображение!
    """)


@bot.message_handler(content_types=['document', 'photo'])
def handle_docs_photos(message):
    try:
        if message.document:
            file_info = bot.get_file(message.document.file_id)
            downloaded_file = bot.download_file(file_info.file_path)
            filename = message.document.file_name

            if filename.endswith(('.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff')):
                # конвертируем в пдф
                try:
                    pdf_bytes = convert_image_to_pdf(downloaded_file)
                    bot.send_document(message.chat.id, document=('converted.pdf', pdf_bytes))

                except Exception as e:
                    bot.reply_to(message, f"Произошла ошибка при конвертации: {e}")
            else:
                bot.reply_to(message, "Я могу конвертировать только изображения.")

        elif message.photo:
            #  самый большой вариант изображения
            file_id = message.photo[-1].file_id
            file_info = bot.get_file(file_id)
            downloaded_file = bot.download_file(file_info.file_path)

            try:
                pdf_bytes = convert_image_to_pdf(downloaded_file)
                bot.send_document(message.chat.id, document=('converted.pdf', pdf_bytes))

            except Exception as e:
                bot.reply_to(message, f"Произошла ошибка при конвертации: {e}")

    except Exception as e:
        bot.reply_to(message, f"Произошла ошибка: {e}")


def convert_image_to_pdf(image_bytes):
    """Конвертирует изображение (в байтах) в PDF (в байтах)"""
    try:
        image = Image.open(io.BytesIO(image_bytes))
        img_bytes = io.BytesIO()
        image.save(img_bytes, format='PNG')  #  Преобразуем в PNG, чтобы избежать проблем с форматами
        img_bytes.seek(0)

        pdf_bytes = convert(img_bytes)
        return pdf_bytes
    except Exception as e:
        raise e


print("Бот запущен...")
bot.infinity_polling()
