> #### ВАЖНО
> Код, представленный в методичке и в материалах к ней, проверен и готов к копированию с целью дальнейшего использования, в случае возникновения каких-либо проблем обратитесь за помощью к специалисту.\
> ОС: ubuntu/debian Linux.\
> Язык программирования: python 3.10.14.
# ***Как обучить свою нейросеть на обнаружение объектов?***

Здесь Вы сможете изучить порядок действий для обучения **YOLO11** с разметкой фотографий в **Simple Annotator**. Все необходимые материалы находятся в `materials`.\
Пожалуйста, используйте среду разработки **PyCharm** 2021 года и старше.\
Вперед! Создайте собственную модель, детектирующую любой объект по Вашим фотографиям.

### ПОШАГОВЫЙ ПЛАН
***
0. ***Подготовка среды разработки PyCharm***
   - Зайдите на официальный GitHub репозиторий JetBrains и установите PyCharm. https://github.com/JetBrains/intellij-community/releases 
   - Создайте новый проект в среде разработки в удобной для Вас папке.
***
1. ***Установка зависимостей Python и пакета Pyenv***
   - Откройте **терминал** и установите зависимости `python`.
   ```bash
   sudo apt update
   sudo apt install -y build-essential libssl-dev zlib1g-dev libbz2-dev libreadline-dev libsqlite3-dev libffi-dev liblzma-dev libgl1 libglib2.0-0 
   ```
   - Установите пакет **pyenv**.
   ```bash
   sudo apt install pyenv
   ```
   - Если первый вариант выдаёт ошибку, то выполните:
   ```bash
   curl https://pyenv.run | bash
   echo 'export PYENV_ROOT="$HOME/.pyenv"' >> ~/.bashrc
   echo 'export PATH="$PYENV_ROOT/bin:$PATH"' >> ~/.bashrc
   echo 'eval "$(pyenv init -)"' >> ~/.bashrc
   source ~/.bashrc
   ```
   - Перезапустите **терминал** и проверьте установку.
   ```bash
   pyenv --version # pyenv 2.6.8
   ```
> **Все последующие терминальные команды вводите именно в терминале среды разработки созданного проекта!**
***
2. ***Подготовка виртуального окружения***
   - Установите нужную версию `python`.
   ```bash
   pyenv install 3.10.14
   ```
   - Сделайте её локальной для этого проекта.
   ```bash
   pyenv local 3.10.14
   ```
   - Проверьте версию `python`
   ```bash
   pyenv version # 3.10.14
   python3 --version # 3.10.14, иначе перезапустите терминал
   ```
   
   - Создайте виртуальное окружение на базе нужной версии `python`.
   ```bash
   python -m venv yolo11-env
   ```
   - Активируйте виртуальную среду.
   ```bash
   source yolo11-env/bin/activate
   ```
   - Установите необходимые зависимости для дальнейшей работы. Дождитесь завершения установки.
   ```bash
   pip install --upgrade pip 
   pip install ultralytics
    ```
***
   > ##### ЗАМЕТКИ
   ```bash
    source yolo11-env/bin/activate # Активация виртуальной среды
    
    deactivate # Деактивация виртуальной среды
   ```

***
3. ***Выбор интерпретатора***
      - В правом нижнем углу выбираем __Add New Interpreter__ или **No interpreter**.

      ![img_1.png](materials/media/img_1.png)
      - Выбираем **Add Local Interpreter**.
      
      ![img_2.png](materials/media/img_2.png)
      
      - В появившемся окне выберите **Select existing** и укажите путь к установленному бинарному файлу python (*.../yolo11-env/bin/python*).
   
      ![img_3.png](materials/media/img_3.png)
   >    **На этом настройка среды разработки завершена!**
***
4. ***Сбор и подготовка датасета***
      - Соберите изображения (формат **JPG/PNG**). Желательно иметь хотя бы **100–300 кадров** на класс.
      >**Совет: используйте программу Free Video to JPG converter через Wine для раскадровки видео.\
   >Или воспользуйтесь консольной утилитой ffmpeg:**
   >```bash
   ># Пример
   >sudo apt install -y ffmpeg # Установка
   >mkdir -p frames # Создаём папку для сохранения кадров 
   >ffmpeg -i video.mp4 -vf fps=2 frames/frame_%04d.jpg   # 2 кадра в секунду
   >```
   
      - Разделите на выборки: 
        - *70 – 80%* для train (**~70 - 210 штук**)
        - *15 – 20%* для val (**~20 - 70штук**)
        - *5 – 10%* для test  (**~5 - 30 штук**)
      - Создайте структуру папок в новом проекте PyCharm:

        ```
        dataset/
             images/
                 train/
                 val/
                 test/
        ```
      - Скопируйте и сгруппируйте изображения в соответствующие папки ***images/train***, ***images/val***, ***images/test***.
      - Добавьте файл ***SimpleAnnotator.py*** в папку **dataset**.
***
5. ***Создание конфигурационного файла***
   - В корне проекта создайте файл __data.yaml__ и вставьте в него следующую конфигурацию:
    ```yaml
    path: /полный/путь/к/dataset # Замените на свой путь к папке dataset
    train: images/train
    val: images/val
    test: images/test
   
    nc: 1 # Укажите количество различных классов
    names:
      0: NAME_OF_OBJECT # Имя класса детектируемого объекта и его айди
      1: ... # Может быть несколько
    ```
   > __Отредактируйте шаблон под свои параметры и создайте файл в корне проекта!__
***
6. ***Разметка фотографий в Simple Annotator***
   - Запустите **SimpleAnnotator.py**
   - Навигация по кнопкам 
   > - __ЛКМ__ - _выделить объект_
   > - __r__ - _сбросить текущую разметку_
   > - __n__ - _следующая фотография_
   > - __p__ - _предыдущая фотография_
   > - __q__ - _выйти_
   
   - Блок настроек в коде
   ```python
   # --- НАСТРОЙКИ ---
   IMAGE_FOLDER = '/полный/путь/к/проекту/dataset/images/test'  # Папка с фото
   OUTPUT_FOLDER = '/полный/путь/к/проекту/dataset/labels/test'  # Папка для txt файлов с разметкой (она создастся сама)
   CLASS_ID = 0  # ID класса
   # ------------------
   ```
   
   - Для всего датасета __(train, val и test)__ проведите разметку фотографий, выделяя нужный объект прямоугольником.
   > __После обработки всех фотографий из папки поменяйте путь к следующей папке в настройках. Если у Вас несколько классов, то не забывайте размечивать все.__
***
7. ***Запуск обучения***
   - Если у вас видеокарта от Nvidia, проверьте наличие драйверов:
   ```bash
   nvidia-smi
   ```
   - Создайте файл ***training.py*** в корне проекта со следующим содержимым, после запустите:
   ```python
   from ultralytics import YOLO

   # Загружаем предобученную модель YOLO11n
   model = YOLO("yolo11n.pt")
   
   """
   Также доступны и другие модели:
      n - 39,5 % · 1,5 мс
      s - 47,0 % · 2,5 мс
      m - 51,5 % · 4,7 мс
      l - 53,4 % · 6,2 мс
      x - 54,7 % · 11,3 мс
   """
   
   # Обучаем
   results = model.train(
       data="data.yaml",
       epochs=300,          # Редактируйте в диапазоне от 100 до 500
       imgsz=640,           # Размер изображения
       batch=4,            # Подберите под вашу видеокарту
       device=0,            # 0 — GPU, 'cpu' — процессор
       workers=6,           # Число потоков для загрузки данных
       patience=30,         # Остановка, если нет улучшений
       project="runs",      # Папка для результатов
       name="yolo_project"
   )
   ```
   > __Подбирайте *epochs*, *imgsz* и *batch* под свои ресурсы (GPU/CPU) и сложность задачи.__
***
8. ***Как пользоваться обученной моделью?***
   - Раскройте дерево папки __yolo_project__ и найдите веса обученной модели __best.pt__ во вложенных папках, скопируйте абсолютный (полный) путь до них.

   - В корне проекта создайте файл __test.py__ и вставьте в него следующий код:
   ```python
   from ultralytics import YOLO
   import cv2
   import logging
   
   # Отключаем логи Ultralytics
   logging.getLogger('ultralytics').setLevel(logging.WARNING)
   logging.getLogger('ultralytics.utils.logging').setLevel(logging.WARNING)
   
   model = YOLO('Вставьте абсолютный путь до найденных весов.')  
   cap = cv2.VideoCapture(0) # Видео с камеры ноутбука, компьютера
   
   while True:
       ret, frame  = cap.read()
       if not ret:
           break
   
       """
       Параметры модели при обработке кадра:
       conf (0.0 <-> 1.0) - порог уверенности модели
       iou (0.0 <-> 1.0) - пересечение по объединению, метрика степени перекрытия двух рамок
       """
       
       results = model(frame, conf=0.7, iou=0.8)
   
       for result in results:
           for box in result.boxes:
               x1, y1, x2, y2 = map(int, box.xyxy[0])
               conf = box.conf[0]
               cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
               cv2.putText(frame, f'OBJECT    probability:{conf:.2f}', (x1, y1-10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
   
   
       cv2.imshow('Object detection', frame)
       if cv2.waitKey(1) & 0xFF == ord('q'): break
   
   cv2.destroyAllWindows()
   ```
   - Запустите код.
***
> __Тестируйте свою модель, изменяйте параметры и улучшайте детектор, удачи!__

`@DeTiggg`

**2026г.**
   
