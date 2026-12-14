"""
:author: DeTiggg (Евгений Еськов)
:license: MIT
:python-version: 3.10.14
"""

import cv2
import os
import glob
# Не используйте кириллицу в ваших проектах!

# --- НАСТРОЙКИ ---
IMAGE_FOLDER = 'УКАЖИТЕ ПОЛНЫЙ ПУТЬ К ПАПКЕ В ЗАВИСИМОСТИ ОТ ВАШЕЙ ОС'  # Папка с фото
OUTPUT_FOLDER = 'УКАЖИТЕ ПОЛНЫЙ ПУТЬ К ПАПКЕ В ЗАВИСИМОСТИ ОТ ВАШЕЙ ОС'  # Папка для txt файлов с разметкой
CLASS_ID = 0  # ID класса
# ------------------

# Создаем папки, если нет
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# Получаем список изображений
image_paths = sorted(glob.glob(os.path.join(IMAGE_FOLDER, '*.jpg')) +
                     glob.glob(os.path.join(IMAGE_FOLDER, '*.png')))

if not image_paths:
    print(f"Ошибка: Не найдено изображений в папке {IMAGE_FOLDER}")
    exit()

current_idx = 0
drawing = False
start_point = (0, 0)
end_point = (0, 0)
temp_img = None


def get_label_filename(image_path):
    """Превращает image.jpg в image.txt"""
    return os.path.join(OUTPUT_FOLDER, os.path.splitext(os.path.basename(image_path))[0] + '.txt')


def save_annotation(img_shape, start, end):
    h, w = img_shape[:2]
    # Нормализация координат для YOLO
    x_center = (start[0] + end[0]) / (2 * w)
    y_center = (start[1] + end[1]) / (2 * h)
    width = abs(end[0] - start[0]) / w
    height = abs(end[1] - start[1]) / h

    # Защита от выхода за границы
    x_center = max(0.0, min(1.0, x_center))
    y_center = max(0.0, min(1.0, y_center))
    width = max(0.0, min(1.0, width))
    height = max(0.0, min(1.0, height))

    label_path = get_label_filename(image_paths[current_idx])
    with open(label_path, 'w') as f:
        f.write(f"{CLASS_ID} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}\n")

    print(f"Разметка сохранена: {label_path}")


def mouse_callback(event, x, y, flags, param):
    global drawing, start_point, end_point, temp_img, is_draw
    if not is_draw:
        if event == cv2.EVENT_LBUTTONDOWN:
            drawing = True
            start_point = (x, y)
            # Делаем копию текущего кадра, чтобы рисовать поверх, не портя оригинал
            temp_img = img.copy()

        elif event == cv2.EVENT_MOUSEMOVE:
            if drawing:
                temp_img = img.copy()
                cv2.rectangle(temp_img, start_point, (x, y), (0, 255, 0), 2)

        elif event == cv2.EVENT_LBUTTONUP:
            drawing = False
            is_draw = True
            end_point = (x, y)
            # Финальный рисунок
            cv2.rectangle(img, start_point, end_point, (0, 255, 0), 2)
            save_annotation(img.shape, start_point, end_point)


# Основной цикл
while current_idx < len(image_paths):
    img_path = image_paths[current_idx]
    img = cv2.imread(img_path)
    is_draw = False

    if img is None:
        print(f"Не удалось загрузить {img_path}")
        current_idx += 1
        continue

    # Загружаем существующую разметку, если она есть
    existing_label = get_label_filename(img_path)
    if os.path.exists(existing_label):
        with open(existing_label) as f:
            for line in f:
                data = list(map(float, line.strip().split()))
                if len(data) == 5:
                    c, xc, yc, w, h = data
                    h_img, w_img = img.shape[:2]
                    x1 = int((xc - w / 2) * w_img)
                    y1 = int((yc - h / 2) * h_img)
                    x2 = int((xc + w / 2) * w_img)
                    y2 = int((yc + h / 2) * h_img)
                    cv2.rectangle(img, (x1, y1), (x2, y2), (0, 0, 255), 2)  # Красный цвет для старых рамок

    cv2.namedWindow('Annotator', cv2.WINDOW_NORMAL)
    cv2.setMouseCallback('Annotator', mouse_callback)

    while True:
        # Показываем текущее состояние
        display_frame = temp_img if drawing else img
        cv2.imshow('Annotator', display_frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord('q'):  # Выйти
            exit()
        elif key == ord('n'):  # Следующая
            current_idx += 1
            break
        elif key == ord('p'):  # Предыдущая
            if current_idx > 0:
                current_idx -= 1
                break
        elif key == ord('r'):  # Сбросить
            img = cv2.imread(img_path)  # Перезагружаем фото без рамок
            is_draw = False
            # Очищаем файл разметки
            if os.path.exists(existing_label):
                os.remove(existing_label)
            print("Разметка сброшена")

    temp_img = None  # Сброс временного изображения

cv2.destroyAllWindows()
print("Готово!")
