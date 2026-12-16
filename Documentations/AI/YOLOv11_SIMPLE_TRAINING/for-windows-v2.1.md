> #### ВАЖНО
> Код, представленный в методичке и в материалах к ней, проверен и готов к копированию с целью дальнейшего использования, в случае возникновения каких-либо проблем напишите @DeTiggg (Telegram).\
> ОС: windows 10/11.\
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
1. ***Установка Pyenv***
   - Установите пакет **pyenv** с официального репозитория GitHub в папку **Загрузки**. https://github.com/pyenv-win/pyenv-win/archive/refs/heads/master.zip
   - Запустите **PowerShell** и введите следующие команды для установки пакета:
   ```powershell
   cd $env:USERPROFILE
   Unblock-File "$env:USERPROFILE\Downloads\pyenv-win-master.zip"
   New-Item -ItemType Directory -Force "$env:USERPROFILE\.pyenv"
   Expand-Archive -Path "$env:USERPROFILE\Downloads\pyenv-win-master.zip" -DestinationPath "$env:USERPROFILE\.pyenv"
   ```
   - Поменяйте структуру папок.
   ```powershell
   Move-Item "$env:USERPROFILE\.pyenv\pyenv-win-master\pyenv-win" "$env:USERPROFILE\.pyenv\" -Force
   Remove-Item "$env:USERPROFILE\.pyenv\pyenv-win-master" -Recurse -Force
   ```
   - Установите переменные окружения.
   ```powershell
   [Environment]::SetEnvironmentVariable('PYENV', "$env:USERPROFILE\.pyenv\pyenv-win\", 'User')
   [Environment]::SetEnvironmentVariable('PYENV_HOME', "$env:USERPROFILE\.pyenv\pyenv-win\", 'User')
   $p = [Environment]::GetEnvironmentVariable('Path', 'User')
   [Environment]::SetEnvironmentVariable('Path', "$env:USERPROFILE\.pyenv\pyenv-win\bin;$env:USERPROFILE\.pyenv\pyenv-win\shims;$p", 'User')
   ```
   - Добавьте файл с версией.
   ```powershell
   Set-Content "$env:USERPROFILE\.pyenv\.version" "3.1.1"
   ```
   - Измените политику выполнения скриптов.
   ```powershell
   Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
   ```
   - Перезапустите **PowerShell** и проверьте установку.
   ```powershell
   pyenv --version # pyenv 3.1.1
   pyenv install -l # много строчек
   ```
> **Все последующие терминальные команды вводите именно в терминале среды разработки созданного проекта!**
***
2. ***Подготовка виртуального окружения***
   - Установите нужную версию `python`.
   ```powershell
   pyenv install 3.10.14
   ```
   - Сделайте её локальной для этого проекта.
   ```powershell
   pyenv local 3.10.14
   ```
   - Проверьте версию `python`
   ```powershell
   pyenv version # 3.10.14
   python --version # 3.10.14, иначе перезапустите
   ```
   
   - Создайте виртуальное окружение на базе нужной версии `python`.
   ```powershell
   python -m venv yolo11-env
   ```
   - Установите необходимые зависимости для дальнейшей работы. Дождитесь завершения установки.
   ```powershell
   pip install --upgrade pip 
   pip install ultralytics
    ```
***
   > ##### РУЧНОЕ УПРАВЛЕНИЕ ВИРТУАЛЬНЫМ ОКРУЖЕНИЕМ.
   ```cmd
    # Активация
    .\yolo11-env\Scripts\Activate.ps1 # PowerShell
    .\yolo11-env\Scripts\Activate.ps1 # cmd
    
    # Деактивация
    deactivate 
   ```
- Вернитесь к этому пункту **только в том случае**, если после шага **3** в терминале PyCharm в начале пригласительной строчки у Вас не появился префикс. Пример:
```cmd
(yolo11-env) PS C:\Users\Админ\...>
```

***
3. ***Выбор интерпретатора***
      - В правом нижнем углу выбираем __Add New Interpreter__ или **No interpreter**.

      ![img_1.png](materials/media/img_1.png)
      - Выбираем **Add Local Interpreter**.
      
      ![img_2.png](materials/media/img_2.png)
      
      - В появившемся окне выберите **Select existing** и укажите путь к установленному бинарному файлу python (*...\yolo11-env\Scripts\python.exe*).
   
      ![img_3.png](materials/media/img_3.png)
   >    **На этом настройка среды разработки завершена!**
***
4. ***Сбор и подготовка датасета***
      - Соберите изображения (формат **JPG/PNG**). Желательно иметь хотя бы **100–300 кадров** на класс.
      >**Совет: используйте программу Free Video to JPG converter для раскадровки видео.**
   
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
    path: C:/полный/путь/к/dataset # Замените на свой путь к папке dataset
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
   IMAGE_FOLDER = 'C:/полный/путь/к/проекту/dataset/images/test'  # Папка с фото
   OUTPUT_FOLDER = 'C:/полный/путь/к/проекту/dataset/labels/test'  # Папка для txt файлов с разметкой
   CLASS_ID = 0  # ID класса
   # ------------------
   ```
   
   - Для всего датасета __(train, val и test)__ проведите разметку фотографий, выделяя нужный объект прямоугольником.
   > __После обработки всех фотографий из папки поменяйте путь к следующей папке в настройках. Если у Вас несколько классов, то не забывайте размечивать все.__
***
7. ***Запуск обучения***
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
