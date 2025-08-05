import cv2
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QImage, QPixmap


def init_camera_system(instance):
    instance.cap = None
    instance.timer = QTimer()
    instance.recording = False
    instance.video_writer = None
    instance.camera_active = False  # Kamera durumu için flag

    instance.button_camera_start.clicked.connect(lambda: start_camera(instance))
    instance.button_camera_stop.clicked.connect(lambda: stop_camera(instance))
    instance.button_camera_record.clicked.connect(lambda: toggle_recording(instance))

    instance.timer.timeout.connect(lambda: update_frame(instance))


def start_camera(instance):
    instance.cap = cv2.VideoCapture(0)
    if not instance.cap.isOpened():
        print("Hata: Kamera açılamadı.")
        instance.cap = None
        return
    instance.camera_active = True
    instance.timer.start(30)


def update_frame(instance):
    if not instance.camera_active or instance.cap is None:
        return
    ret, frame = instance.cap.read()
    if not ret:
        print("Hata: Kameradan frame okunamadı.")
        return
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    h, w, ch = rgb.shape
    qimg = QImage(rgb.data, w, h, ch * w, QImage.Format_RGB888)
    scaled_pixmap = QPixmap.fromImage(qimg).scaled(
        instance.label_camera.size(),
        Qt.KeepAspectRatio,
        Qt.SmoothTransformation
    )
    instance.label_camera.setPixmap(scaled_pixmap)

    if instance.recording and instance.video_writer is not None:
        instance.video_writer.write(frame)


def stop_camera(instance):
    instance.timer.stop()
    instance.camera_active = False
    if instance.cap:
        instance.cap.release()
        instance.cap = None
    instance.label_camera.clear()


def toggle_recording(instance):
    if not instance.recording:
        instance.recording = True
        fourcc = cv2.VideoWriter_fourcc(*'XVID')
        instance.video_writer = cv2.VideoWriter("output.avi", fourcc, 20.0, (640, 480))
        instance.button_camera_record.setText("Durdur Kaydı")
    else:
        instance.recording = False
        instance.video_writer.release()
        instance.video_writer = None
        instance.button_camera_record.setText("Kayda Al")
