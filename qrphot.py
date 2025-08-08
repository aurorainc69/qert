import cv2
import telebot
import os

TOKEN = '8274993549:AAFs7Pkk-maL8AcXLRU6dkhu5GRjl-nxPEM'
bot = telebot.TeleBot(TOKEN)

@bot.message_handler(content_types=['photo'])
def handle_photo(message):
    try:
        file_info = bot.get_file(message.photo[-1].file_id)
        downloaded_file = bot.download_file(file_info.file_path)

        filename = 'temp.jpg'
        with open(filename, 'wb') as f:
            f.write(downloaded_file)

        img = cv2.imread(filename)
        if img is None:
            bot.reply_to(message, 'Не удалось загрузить изображение.')
            return

        detector = cv2.QRCodeDetector()

        # Шаг 1: обнаруживаем QR-код и получаем его точки
        retval, points = detector.detect(img)

        if retval:
            # Если нашли QR-код, вырезаем область
            points = points[0]  # points shape: (4, 2)
            pts = points.astype(int)

            # Получаем bounding rect
            x, y, w, h = cv2.boundingRect(pts)

            qr_roi = img[y:y+h, x:x+w]

            # Шаг 2: декодируем QR-код из ROI
            data, _, _ = detector.detectAndDecode(qr_roi)

            if data:
                bot.reply_to(message, f'QR код: {data}')
            else:
                bot.reply_to(message, 'QR код не удалось распознать после обнаружения.')
        else:
            bot.reply_to(message, 'QR код не найден на фото.')

        os.remove(filename)

    except Exception as e:
        bot.reply_to(message, f'Ошибка: {e}')

bot.polling()
