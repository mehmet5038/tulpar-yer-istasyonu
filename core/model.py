from PyQt5.QtGui import QPixmap, QTransform
from PyQt5.QtCore import Qt


def update_attitude_display(self, pitch, roll, yaw):
    # Görseli döndür (Yaw ekseni için)
    pixmap = QPixmap("assets/attitude_arrow.png")
    if not pixmap.isNull():
        transform = QTransform().rotate(yaw)
        rotated = pixmap.transformed(transform, Qt.SmoothTransformation)
        self.label_attitude.setPixmap(rotated.scaled(
            self.label_attitude.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
        ))

    # Alt etiketleri güncelle ve stil uygula
    style = "color: white; font-size: 14pt; font-weight: bold;"
    self.label_pitch.setText(f"Pitch: {pitch:.1f}°")
    self.label_pitch.setStyleSheet(style)
    self.label_roll.setText(f"Roll: {roll:.1f}°")
    self.label_roll.setStyleSheet(style)
    self.label_yaw.setText(f"Yaw: {yaw:.1f}°")
    self.label_yaw.setStyleSheet(style)
